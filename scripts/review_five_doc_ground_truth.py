"""Local, prediction-blind review queue for BENCH-5DOC-001 Ground Truth.

Primary and secondary submissions are stored separately outside Git. The
secondary reviewer never receives primary values. Reconciliation copies values
into the canonical sidecar only when every required independent check agrees.
"""

# ruff: noqa: E501 - the dependency-free review page is intentionally embedded below.

from __future__ import annotations

import argparse
import copy
import json
import mimetypes
import secrets
import unicodedata
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from scripts.prepare_five_doc_benchmark import (
    BenchmarkPreparationError,
    _file_sha256,
    _read_object,
    _write_json_atomic,
    seal_private_bundle,
    validate_bundle,
    verify_private_bundle,
)

REVIEW_SCHEMA_VERSION = "five-doc-review-submission/1.0.0"
REVIEW_FILES = {
    "primary": "primary-review.json",
    "secondary": "secondary-review.json",
}
MAX_REQUEST_BYTES = 2 * 1024 * 1024


class ReviewError(ValueError):
    """Raised without echoing Ground Truth values or source paths."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    initialize = subparsers.add_parser("init", help="Create independent review drafts")
    status = subparsers.add_parser("status", help="Print aggregate review progress")
    seed_history = subparsers.add_parser(
        "seed-history",
        help="Prefill development-only primary reviews from source-hash-matched history",
    )
    serve = subparsers.add_parser("serve", help="Run one reviewer-only localhost UI")
    reconcile = subparsers.add_parser("reconcile", help="Merge agreeing reviews")
    for command in (initialize, status, seed_history, serve, reconcile):
        command.add_argument("--private-root", type=Path, required=True)
    seed_history.add_argument("--history-root", action="append", type=Path, required=True)
    for command in (serve, reconcile):
        command.add_argument("--dataset-root", type=Path, required=True)
    serve.add_argument("--role", choices=tuple(REVIEW_FILES), required=True)
    serve.add_argument("--reviewer-id", required=True)
    serve.add_argument("--port", type=int, default=8776)
    reconcile.add_argument("--seal", action="store_true")
    return parser.parse_args()


def initialize_reviews(private_root: Path) -> None:
    private_root = private_root.resolve(strict=True)
    ground_truth = _load_ground_truth(private_root)
    for role, filename in REVIEW_FILES.items():
        path = private_root / filename
        if path.exists():
            raise ReviewError("review submissions already exist")
        _write_json_atomic(path, _new_submission(ground_truth, role))


def review_status(private_root: Path) -> dict[str, Any]:
    private_root = private_root.resolve(strict=True)
    ground_truth = _load_ground_truth(private_root)
    submissions = {
        role: _load_submission(private_root, role) for role in REVIEW_FILES
    }
    result: dict[str, Any] = {
        "schemaVersion": REVIEW_SCHEMA_VERSION,
        "groundTruthStatus": ground_truth["review"]["groundTruthStatus"],
        "predictionsOpened": ground_truth["review"]["predictionsOpened"],
        "caseCount": len(ground_truth["cases"]),
        "roles": {},
    }
    for role, submission in submissions.items():
        queue = _queue(ground_truth, submission, role, submissions.get("primary"))
        result["roles"][role] = {
            "reviewerAssigned": bool(submission.get("reviewerId")),
            "completedCases": sum(item["complete"] for item in queue),
            "totalCases": len(queue),
            "completedFields": sum(item["completedFields"] for item in queue),
            "requiredFields": sum(item["requiredFields"] for item in queue),
            "completedOcrPages": sum(item["completedOcrPages"] for item in queue),
            "requiredOcrPages": sum(item["requiredOcrPages"] for item in queue),
        }
    return result


def seed_historical_prefill(
    private_root: Path, historical_roots: list[Path]
) -> dict[str, Any]:
    """Seed only development cases from confirmed source-hash-matched history."""
    private_root = private_root.resolve(strict=True)
    ground_truth = _load_ground_truth(private_root)
    primary = _load_submission(private_root, "primary")
    if primary.get("reviewerId") is not None:
        raise ReviewError("historical prefill is closed after primary review starts")
    history_by_hash: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for root in historical_roots:
        historical = _read_object(root.resolve(strict=True) / "ground-truth.json")
        review = historical.get("review")
        if not isinstance(review, dict) or review.get("status") != "CONFIRMED":
            raise ReviewError("historical Ground Truth is not confirmed")
        cases = historical.get("cases")
        if not isinstance(cases, list):
            raise ReviewError("historical Ground Truth cases are invalid")
        for case in cases:
            if not isinstance(case, dict) or not isinstance(case.get("sourceSha256"), str):
                raise ReviewError("historical Ground Truth source hash is invalid")
            history_by_hash.setdefault(case["sourceSha256"], []).append((root.name, case))

    primary_cases = {str(case["caseId"]): case for case in primary["cases"]}
    imported_cases: list[dict[str, str | int]] = []
    skipped_non_development = 0
    for current_case in ground_truth["cases"]:
        matches = history_by_hash.get(str(current_case["sourceSha256"]), [])
        if not matches:
            continue
        if current_case["split"] != "DEVELOPMENT":
            skipped_non_development += 1
            continue
        primary_case = primary_cases[str(current_case["caseId"])]
        if any(field["status"] != "PENDING" for field in primary_case["fields"]):
            raise ReviewError("historical prefill would overwrite a primary review")
        names = [str(field["name"]) for field in current_case["fields"]]
        resolved: list[tuple[str, dict[str, Any]]] = []
        for source_name, historical_case in matches:
            fields = historical_case.get("fields")
            if (
                historical_case.get("documentType") != current_case["documentType"]
                or not isinstance(fields, list)
                or [field.get("name") for field in fields if isinstance(field, dict)] != names
                or any(field.get("reviewStatus") != "CONFIRMED" for field in fields)
            ):
                raise ReviewError("historical Ground Truth does not match source schema")
            resolved.append((source_name, historical_case))
        values = [
            _review_text(field.get("value"), required=True)
            for field in resolved[0][1]["fields"]
        ]
        for _source_name, historical_case in resolved[1:]:
            if [
                _review_text(field.get("value"), required=True)
                for field in historical_case["fields"]
            ] != values:
                raise ReviewError("historical Ground Truth values disagree for one source hash")
        sources = ",".join(sorted(source_name for source_name, _ in resolved))
        primary_fields = {str(field["name"]): field for field in primary_case["fields"]}
        for field, value in zip(current_case["fields"], values, strict=True):
            field.update(
                disposition="PRESENT",
                value=value,
                provenance=f"historical confirmed import: {sources}",
            )
            primary_fields[str(field["name"])].update(
                disposition="PRESENT",
                value=value,
                prefillSource=f"historical confirmed import: {sources}",
            )
        imported_cases.append(
            {
                "caseId": str(current_case["caseId"]),
                "sourceSha256": str(current_case["sourceSha256"]),
                "historicalSources": sources,
                "fieldCount": len(values),
            }
        )
    if not imported_cases:
        raise ReviewError("no development source-hash matches are eligible for import")
    _write_json_atomic(private_root / "ground-truth.json", ground_truth)
    _write_json_atomic(private_root / REVIEW_FILES["primary"], primary)
    _write_json_atomic(
        private_root / "historical-gt-prefill.json",
        {
            "schemaVersion": "five-doc-historical-gt-prefill/1.0.0",
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "predictionsOpened": False,
            "developmentOnly": True,
            "caseCount": len(imported_cases),
            "fieldCount": sum(int(item["fieldCount"]) for item in imported_cases),
            "skippedNonDevelopmentMatches": skipped_non_development,
            "cases": imported_cases,
        },
    )
    return {
        "seededCases": len(imported_cases),
        "seededFields": sum(int(item["fieldCount"]) for item in imported_cases),
        "skippedNonDevelopmentMatches": skipped_non_development,
        "predictionsOpened": False,
    }


def save_case_review(
    private_root: Path,
    *,
    role: str,
    reviewer_id: str,
    case_id: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    private_root = private_root.resolve(strict=True)
    ground_truth = _load_ground_truth(private_root)
    submission = _load_submission(private_root, role)
    _lock_reviewer_identity(private_root, submission, role, reviewer_id)
    gt_case = _case_by_id(ground_truth, case_id)
    review_case = _case_by_id(submission, case_id)
    primary = (
        submission
        if role == "primary"
        else _load_submission(private_root, "primary")
    )
    required_names = _required_field_names(gt_case, role, _case_by_id(primary, case_id))
    fields = payload.get("fields")
    if not isinstance(fields, dict) or set(fields) != required_names:
        raise ReviewError("all and only required fields must be supplied")
    if payload.get("classificationConfirmed") is not True:
        raise ReviewError("classification must be confirmed from the source queue")
    now = datetime.now(timezone.utc).isoformat()
    by_name = {str(field["name"]): field for field in review_case["fields"]}
    for name in required_names:
        item = fields[name]
        if not isinstance(item, dict):
            raise ReviewError("field review payload is invalid")
        disposition = item.get("disposition")
        if disposition not in {"PRESENT", "NOT_PRESENT", "OUT_OF_SCOPE"}:
            raise ReviewError("field disposition is invalid")
        value = item.get("value")
        if disposition == "PRESENT":
            value = _review_text(value, required=True)
        elif value not in {None, ""}:
            raise ReviewError("non-present field must not contain a value")
        else:
            value = None
        provenance = (
            _review_text(item.get("provenance"), required=True)
            if role == "primary"
            else None
        )
        by_name[name].update(
            {
                "disposition": disposition,
                "value": value,
                "provenance": provenance,
                "ambiguous": bool(item.get("ambiguous", False)),
                "status": "CONFIRMED",
                "reviewedAt": now,
            }
        )
    review_case["classification"].update(status="CONFIRMED", reviewedAt=now)
    transcription = review_case["ocrTranscription"]
    if transcription["required"]:
        pages = payload.get("ocrPages")
        if not isinstance(pages, list) or len(pages) != len(transcription["pages"]):
            raise ReviewError("all OCR transcription pages must be supplied")
        normalized_pages = []
        for expected_page, item in enumerate(pages, start=1):
            if not isinstance(item, dict) or item.get("pageNumber") != expected_page:
                raise ReviewError("OCR transcription page order is invalid")
            normalized_pages.append(
                {
                    "pageNumber": expected_page,
                    "text": _review_text(item.get("text"), required=True),
                }
            )
        transcription.update(
            pages=normalized_pages,
            status="CONFIRMED",
            reviewedAt=now,
        )
    submission["reviewerId"] = reviewer_id
    submission["updatedAt"] = now
    _write_json_atomic(private_root / REVIEW_FILES[role], submission)
    queue = _queue(ground_truth, submission, role, primary)
    current = next(item for item in queue if item["caseId"] == case_id)
    return {
        "saved": True,
        "caseId": case_id,
        "role": role,
        "complete": current["complete"],
    }


def reconcile_reviews(
    dataset_root: Path, private_root: Path, *, seal: bool
) -> dict[str, Any]:
    dataset_root = dataset_root.resolve(strict=True)
    private_root = private_root.resolve(strict=True)
    verify_private_bundle(dataset_root, private_root, require_sealed=False)
    ground_truth = _load_ground_truth(private_root)
    primary = _load_submission(private_root, "primary")
    secondary = _load_submission(private_root, "secondary")
    primary_id = _reviewer_id(primary)
    secondary_id = _reviewer_id(secondary)
    if primary_id == secondary_id:
        raise ReviewError("primary and secondary reviewers must be different people")
    missing = _missing_review_count(ground_truth, primary, secondary)
    if missing:
        raise ReviewError(f"review queue is incomplete: remainingChecks={missing}")

    candidate = copy.deepcopy(ground_truth)
    disagreements: list[dict[str, str]] = []
    primary_cases = {str(case["caseId"]): case for case in primary["cases"]}
    secondary_cases = {str(case["caseId"]): case for case in secondary["cases"]}
    for gt_case in candidate["cases"]:
        case_id = str(gt_case["caseId"])
        first = primary_cases[case_id]
        second = secondary_cases[case_id]
        first_fields = {str(field["name"]): field for field in first["fields"]}
        second_fields = {str(field["name"]): field for field in second["fields"]}
        for field in gt_case["fields"]:
            name = str(field["name"])
            first_field = first_fields[name]
            second_field = second_fields[name]
            secondary_required = bool(field["secondaryReviewRequired"]) or bool(
                first_field["ambiguous"]
            )
            if secondary_required and _field_answer(first_field) != _field_answer(
                second_field
            ):
                disagreements.append({"caseId": case_id, "fieldName": name})
                continue
            field.update(
                value=first_field["value"],
                disposition=first_field["disposition"],
                provenance=first_field["provenance"],
                ambiguous=bool(first_field["ambiguous"]),
                secondaryReviewRequired=secondary_required,
                primaryReview={
                    "status": "CONFIRMED",
                    "reviewer": primary_id,
                    "reviewedAt": first_field["reviewedAt"],
                },
                secondaryReview=(
                    {
                        "status": "CONFIRMED",
                        "reviewer": secondary_id,
                        "reviewedAt": second_field["reviewedAt"],
                    }
                    if secondary_required
                    else {"status": "NOT_REQUIRED", "reviewer": None, "reviewedAt": None}
                ),
            )
        gt_case["classificationReview"] = {
            "status": "CONFIRMED",
            "reviewer": primary_id,
            "reviewedAt": first["classification"]["reviewedAt"],
        }
        if gt_case["ocrTranscription"]["required"]:
            first_pages = first["ocrTranscription"]["pages"]
            second_pages = second["ocrTranscription"]["pages"]
            for first_page, second_page in zip(first_pages, second_pages, strict=True):
                if first_page["text"] != second_page["text"]:
                    disagreements.append(
                        {
                            "caseId": case_id,
                            "ocrPage": str(first_page["pageNumber"]),
                        }
                    )
            gt_case["ocrTranscription"].update(
                pages=first_pages,
                primaryReview={
                    "status": "CONFIRMED",
                    "reviewer": primary_id,
                    "reviewedAt": first["ocrTranscription"]["reviewedAt"],
                },
                secondaryReview={
                    "status": "CONFIRMED",
                    "reviewer": secondary_id,
                    "reviewedAt": second["ocrTranscription"]["reviewedAt"],
                },
            )
    if disagreements:
        _write_json_atomic(
            private_root / "review-disagreements.json",
            {
                "schemaVersion": "five-doc-review-disagreements/1.0.0",
                "count": len(disagreements),
                "items": disagreements,
                "valuesIncluded": False,
            },
        )
        raise ReviewError(f"independent reviews disagree: count={len(disagreements)}")

    inventory = _read_object(private_root / "inventory.json")
    split = _read_object(private_root / "split.json")
    validate_bundle(inventory, split, candidate, require_sealed=False)
    _write_json_atomic(private_root / "ground-truth.json", candidate)
    _write_json_atomic(
        private_root / "review-reconciliation.json",
        {
            "schemaVersion": "five-doc-review-reconciliation/1.0.0",
            "reconciledAt": datetime.now(timezone.utc).isoformat(),
            "primaryReviewer": primary_id,
            "secondaryReviewer": secondary_id,
            "disagreementCount": 0,
            "predictionsOpened": False,
            "groundTruthSha256": _file_sha256(private_root / "ground-truth.json"),
        },
    )
    verify_private_bundle(dataset_root, private_root, require_sealed=False)
    if seal:
        seal_private_bundle(dataset_root, private_root)
    return {
        "reconciled": True,
        "sealed": seal,
        "disagreementCount": 0,
        "predictionsOpened": False,
    }


def _new_submission(ground_truth: dict[str, Any], role: str) -> dict[str, Any]:
    cases = []
    for gt_case in ground_truth["cases"]:
        cases.append(
            {
                "caseId": gt_case["caseId"],
                "documentType": gt_case["documentType"],
                "sourceFormat": gt_case["sourceFormat"],
                "pageCount": gt_case["pageCount"],
                "classification": {
                    "expectedDocumentType": gt_case["documentType"],
                    "status": "PENDING",
                    "reviewedAt": None,
                },
                "fields": [
                    {
                        "name": field["name"],
                        "required": role == "primary"
                        or bool(field["secondaryReviewRequired"]),
                        "disposition": "PENDING",
                        "value": None,
                        "provenance": None,
                        "ambiguous": False,
                        "status": "PENDING",
                        "reviewedAt": None,
                    }
                    for field in gt_case["fields"]
                ],
                "ocrTranscription": {
                    "required": gt_case["ocrTranscription"]["required"],
                    "pages": [
                        {"pageNumber": page["pageNumber"], "text": None}
                        for page in gt_case["ocrTranscription"]["pages"]
                    ],
                    "status": (
                        "PENDING"
                        if gt_case["ocrTranscription"]["required"]
                        else "NOT_REQUIRED"
                    ),
                    "reviewedAt": None,
                },
            }
        )
    return {
        "schemaVersion": REVIEW_SCHEMA_VERSION,
        "role": role.upper(),
        "reviewerId": None,
        "datasetContentDigest": ground_truth["dataset"]["contentDigest"],
        "splitDigest": ground_truth["splitDigest"],
        "predictionsOpened": False,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": None,
        "cases": cases,
    }


def _queue(
    ground_truth: dict[str, Any],
    submission: dict[str, Any],
    role: str,
    primary: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    gt_by_id = {str(case["caseId"]): case for case in ground_truth["cases"]}
    primary_by_id = {
        str(case["caseId"]): case for case in (primary or submission)["cases"]
    }
    queue = []
    for case in submission["cases"]:
        case_id = str(case["caseId"])
        required_names = _required_field_names(
            gt_by_id[case_id], role, primary_by_id[case_id]
        )
        fields = [field for field in case["fields"] if field["name"] in required_names]
        completed_fields = sum(field["status"] == "CONFIRMED" for field in fields)
        ocr_pages = len(case["ocrTranscription"]["pages"])
        completed_ocr = (
            ocr_pages if case["ocrTranscription"]["status"] == "CONFIRMED" else 0
        )
        complete = (
            case["classification"]["status"] == "CONFIRMED"
            and completed_fields == len(fields)
            and completed_ocr == ocr_pages
        )
        queue.append(
            {
                "caseId": case_id,
                "documentType": case["documentType"],
                "sourceFormat": case["sourceFormat"],
                "complete": complete,
                "completedFields": completed_fields,
                "requiredFields": len(fields),
                "completedOcrPages": completed_ocr,
                "requiredOcrPages": ocr_pages,
            }
        )
    return queue


def _case_detail(
    private_root: Path, role: str, case_id: str
) -> dict[str, Any]:
    ground_truth = _load_ground_truth(private_root)
    submission = _load_submission(private_root, role)
    primary = submission if role == "primary" else _load_submission(private_root, "primary")
    gt_case = _case_by_id(ground_truth, case_id)
    review_case = _case_by_id(submission, case_id)
    required_names = _required_field_names(
        gt_case, role, _case_by_id(primary, case_id)
    )
    fields = [
        field for field in review_case["fields"] if field["name"] in required_names
    ]
    return {
        "caseId": case_id,
        "documentType": review_case["documentType"],
        "sourceFormat": review_case["sourceFormat"],
        "pageCount": review_case["pageCount"],
        "classification": review_case["classification"],
        "fields": fields,
        "ocrTranscription": review_case["ocrTranscription"],
        "sourceUrl": f"/source?id={case_id}",
        "predictionsVisible": False,
    }


def _required_field_names(
    gt_case: dict[str, Any], role: str, primary_case: dict[str, Any]
) -> set[str]:
    if role == "primary":
        return {str(field["name"]) for field in gt_case["fields"]}
    primary_fields = {
        str(field["name"]): field for field in primary_case["fields"]
    }
    return {
        str(field["name"])
        for field in gt_case["fields"]
        if field["secondaryReviewRequired"]
        or bool(primary_fields[str(field["name"])]["ambiguous"])
    }


def _missing_review_count(
    ground_truth: dict[str, Any],
    primary: dict[str, Any],
    secondary: dict[str, Any],
) -> int:
    missing = 0
    for role, submission in (("primary", primary), ("secondary", secondary)):
        queue = _queue(ground_truth, submission, role, primary)
        missing += sum(not item["complete"] for item in queue)
    return missing


def _field_answer(field: dict[str, Any]) -> tuple[object, object]:
    return field.get("disposition"), field.get("value")


def _lock_reviewer_identity(
    private_root: Path,
    submission: dict[str, Any],
    role: str,
    reviewer_id: str,
) -> None:
    reviewer_id = reviewer_id.strip()
    if not reviewer_id or len(reviewer_id) > 100:
        raise ReviewError("reviewer ID is invalid")
    current = submission.get("reviewerId")
    if current not in {None, reviewer_id}:
        raise ReviewError("review submission is locked to another reviewer")
    other_role = "secondary" if role == "primary" else "primary"
    other = _load_submission(private_root, other_role)
    if other.get("reviewerId") == reviewer_id:
        raise ReviewError("primary and secondary reviewer IDs must differ")


def _reviewer_id(submission: dict[str, Any]) -> str:
    value = submission.get("reviewerId")
    if not isinstance(value, str) or not value.strip():
        raise ReviewError("reviewer identity is not assigned")
    return value


def _review_text(value: object, *, required: bool) -> str | None:
    if value is None:
        if required:
            raise ReviewError("review text is required")
        return None
    if not isinstance(value, str):
        raise ReviewError("review text must be a string")
    normalized = unicodedata.normalize("NFC", value.replace("\r\n", "\n")).strip()
    if required and not normalized:
        raise ReviewError("review text is required")
    if len(normalized) > 100_000:
        raise ReviewError("review text is too large")
    return normalized or None


def _load_ground_truth(private_root: Path) -> dict[str, Any]:
    ground_truth = _read_object(private_root / "ground-truth.json")
    review = ground_truth.get("review")
    if not isinstance(review, dict) or review.get("predictionsOpened") is not False:
        raise ReviewError("Ground Truth is not prediction-blind")
    if review.get("groundTruthStatus") != "DRAFT":
        raise ReviewError("Ground Truth review queue is not a draft")
    return ground_truth


def _load_submission(private_root: Path, role: str) -> dict[str, Any]:
    try:
        filename = REVIEW_FILES[role]
    except KeyError as error:
        raise ReviewError("review role is invalid") from error
    submission = _read_object(private_root / filename)
    if (
        submission.get("schemaVersion") != REVIEW_SCHEMA_VERSION
        or submission.get("role") != role.upper()
        or submission.get("predictionsOpened") is not False
    ):
        raise ReviewError("review submission contract is invalid")
    ground_truth = _read_object(private_root / "ground-truth.json")
    expected_case_ids = [case.get("caseId") for case in ground_truth.get("cases", [])]
    actual_case_ids = [case.get("caseId") for case in submission.get("cases", [])]
    if (
        submission.get("datasetContentDigest")
        != ground_truth.get("dataset", {}).get("contentDigest")
        or submission.get("splitDigest") != ground_truth.get("splitDigest")
        or actual_case_ids != expected_case_ids
    ):
        raise ReviewError("review submission does not match the frozen benchmark")
    return submission


def _case_by_id(payload: dict[str, Any], case_id: str) -> dict[str, Any]:
    cases = payload.get("cases")
    if not isinstance(cases, list):
        raise ReviewError("review cases are invalid")
    matches = [case for case in cases if isinstance(case, dict) and case.get("caseId") == case_id]
    if len(matches) != 1:
        raise ReviewError("review case ID is invalid")
    return matches[0]


class ReviewServer(ThreadingHTTPServer):
    dataset_root: Path
    private_root: Path
    role: str
    reviewer_id: str
    csrf_token: str


class ReviewHandler(BaseHTTPRequestHandler):
    server: ReviewServer

    def do_GET(self) -> None:  # noqa: N802
        try:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._send_text(HTTPStatus.OK, REVIEW_HTML, "text/html; charset=utf-8")
                return
            if parsed.path == "/api/queue":
                ground_truth = _load_ground_truth(self.server.private_root)
                submission = _load_submission(self.server.private_root, self.server.role)
                primary = (
                    submission
                    if self.server.role == "primary"
                    else _load_submission(self.server.private_root, "primary")
                )
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "role": self.server.role,
                        "reviewerId": self.server.reviewer_id,
                        "csrfToken": self.server.csrf_token,
                        "predictionsVisible": False,
                        "documents": _queue(
                            ground_truth, submission, self.server.role, primary
                        ),
                    },
                )
                return
            query = parse_qs(parsed.query)
            case_id = query.get("id", [""])[0]
            if parsed.path == "/api/case":
                self._send_json(
                    HTTPStatus.OK,
                    _case_detail(self.server.private_root, self.server.role, case_id),
                )
                return
            if parsed.path == "/source":
                self._send_source(case_id)
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
        except (ReviewError, BenchmarkPreparationError, OSError) as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def do_POST(self) -> None:  # noqa: N802
        try:
            if self.path != "/api/case":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            if self.headers.get("X-Review-Token") != self.server.csrf_token:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "invalid review token"})
                return
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_REQUEST_BYTES:
                raise ReviewError("review request size is invalid")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                raise ReviewError("review payload must be an object")
            case_id = payload.get("caseId")
            if not isinstance(case_id, str):
                raise ReviewError("review case ID is invalid")
            result = save_case_review(
                self.server.private_root,
                role=self.server.role,
                reviewer_id=self.server.reviewer_id,
                case_id=case_id,
                payload=payload,
            )
            self._send_json(HTTPStatus.OK, result)
        except (ReviewError, BenchmarkPreparationError, OSError, json.JSONDecodeError) as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def log_message(self, format: str, *args: object) -> None:
        del format, args

    def _send_source(self, case_id: str) -> None:
        ground_truth = _load_ground_truth(self.server.private_root)
        case = _case_by_id(ground_truth, case_id)
        source = (
            self.server.dataset_root / Path(str(case["sourceRelativePath"]))
        ).resolve(strict=True)
        if not source.is_relative_to(self.server.dataset_root) or not source.is_file():
            raise ReviewError("source path escapes dataset root")
        if _file_sha256(source) != case["sourceSha256"]:
            raise ReviewError("source hash drift")
        content = source.read_bytes()
        media_type = mimetypes.guess_type(source.name)[0] or "application/octet-stream"
        disposition = (
            "inline"
            if media_type.startswith(("image/", "application/pdf"))
            else "attachment"
        )
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Content-Disposition", f'{disposition}; filename="{source.name}"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
        self._send_text(
            status,
            json.dumps(payload, ensure_ascii=False),
            "application/json; charset=utf-8",
        )

    def _send_text(self, status: HTTPStatus, value: str, content_type: str) -> None:
        content = value.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'unsafe-inline'; "
            "script-src 'unsafe-inline'; frame-src 'self'",
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(content)


REVIEW_HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VinHRIS - Ground Truth Review</title><style>
:root{font-family:Inter,Segoe UI,sans-serif;color:#172033;background:#f4f6f8}body{margin:0}header{padding:18px 24px;background:#173b57;color:#fff}header h1{margin:0 0 4px;font-size:21px}header p{margin:0;color:#d7e8f2}.layout{display:grid;grid-template-columns:300px 1fr;min-height:calc(100vh - 82px)}aside{padding:16px;background:#fff;border-right:1px solid #dce2e8;overflow:auto}.progress{font-size:13px;margin-bottom:12px}.doc{display:block;width:100%;text-align:left;padding:10px;margin:0 0 7px;border:1px solid #dce2e8;border-radius:8px;background:#fff;cursor:pointer}.doc.done{border-color:#2e7d5b;background:#edf8f3}.doc.active{outline:2px solid #2474a6}main{padding:18px 22px;overflow:auto}.notice{padding:10px 12px;border-radius:8px;background:#fff4d8;color:#674b00;margin-bottom:14px}.grid{display:grid;grid-template-columns:minmax(340px,1fr) minmax(420px,1.1fr);gap:16px}.panel{background:#fff;border:1px solid #dce2e8;border-radius:10px;padding:14px}.source iframe,.source img{width:100%;height:70vh;border:0;object-fit:contain;background:#eef1f4}.field{padding:12px 0;border-bottom:1px solid #e7ebef}.field label{font-weight:650}.field-row{display:grid;grid-template-columns:160px 1fr;gap:8px;margin-top:7px}select,input,textarea{box-sizing:border-box;width:100%;padding:8px;border:1px solid #bcc7d0;border-radius:6px;font:inherit}textarea{min-height:70px;resize:vertical}.checks{display:flex;gap:16px;align-items:center;margin:12px 0}.checks input{width:auto}button.save{padding:10px 18px;border:0;border-radius:7px;background:#176c4c;color:#fff;font-weight:700;cursor:pointer}.error{color:#a4262c;margin:10px 0}.ok{color:#176c4c;margin:10px 0}@media(max-width:1000px){.layout{grid-template-columns:1fr}.grid{grid-template-columns:1fr}aside{max-height:260px}}
</style><style>
.layout{height:calc(100vh - 82px);min-height:0}aside,main{min-height:0}
small.prefill{display:block;color:#8b5a00;font-size:12px;margin-top:4px}
@media(max-width:1000px){.layout{height:auto}}
</style></head><body><header><h1>Ground Truth Review - 5 loại tài liệu</h1><p id="identity">Đang tải...</p></header><div class="layout"><aside><div class="progress" id="progress"></div><div id="documents"></div></aside><main><div class="notice">Chỉ đối chiếu tài liệu nguồn. Prediction/OCR output không được tải vào màn hình này.</div><div id="content">Chọn một tài liệu để bắt đầu.</div></main></div><script>
let token='',role='',active='',queue=[];const $=id=>document.getElementById(id);const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(path,opt={}){const r=await fetch(path,opt);const p=await r.json();if(!r.ok)throw new Error(p.error||'Request failed');return p}
async function loadQueue(){const p=await api('/api/queue');token=p.csrfToken;role=p.role;queue=p.documents;$('identity').textContent=`Reviewer: ${p.reviewerId} - role: ${role.toUpperCase()} - prediction: HIDDEN`;const done=queue.filter(x=>x.complete).length;$('progress').textContent=`${done}/${queue.length} tài liệu hoàn tất`;$('documents').innerHTML=queue.map(x=>`<button class="doc ${x.complete?'done':''} ${x.caseId===active?'active':''}" data-id="${esc(x.caseId)}"><strong>${esc(x.caseId)}</strong><br><small>${esc(x.sourceFormat)} - ${x.completedFields}/${x.requiredFields} field</small></button>`).join('');document.querySelectorAll('.doc').forEach(b=>b.onclick=()=>openCase(b.dataset.id))}
async function openCase(id){active=id;await loadQueue();const c=await api('/api/case?id='+encodeURIComponent(id));const image=c.sourceFormat==='IMAGE';const pdf=c.sourceFormat.startsWith('PDF');const preview=image?`<img src="${c.sourceUrl}" alt="Nguồn ${esc(id)}">`:pdf?`<iframe src="${c.sourceUrl}" title="Nguồn ${esc(id)}"></iframe>`:`<p>DOCX cần mở bằng Word.</p><p><a href="${c.sourceUrl}" target="_blank">Mở / tải tài liệu nguồn</a></p>`;const fields=c.fields.map(f=>`<div class="field" data-name="${esc(f.name)}"><label>${esc(f.name)}</label><div class="field-row"><select class="disp"><option value="PRESENT" ${f.disposition==='PRESENT'?'selected':''}>Có trong nguồn</option><option value="NOT_PRESENT" ${f.disposition==='NOT_PRESENT'?'selected':''}>Không có</option><option value="OUT_OF_SCOPE" ${f.disposition==='OUT_OF_SCOPE'?'selected':''}>Ngoài phạm vi</option></select><textarea class="value" placeholder="Giá trị đúng theo nguồn">${esc(f.value||'')}</textarea></div>${role==='primary'?`<input class="prov" placeholder="Provenance, ví dụ: trang 1 - mục Họ tên" value="${esc(f.provenance||'')}">`:''}<label class="checks"><input class="amb" type="checkbox" ${f.ambiguous?'checked':''}> Trường mơ hồ, cần secondary review</label></div>`).join('');const ocr=c.ocrTranscription.required?`<h3>Transcription OCR theo trang</h3>${c.ocrTranscription.pages.map(p=>`<label>Trang ${p.pageNumber}<textarea class="ocr" data-page="${p.pageNumber}" placeholder="Chép nguyên văn trang ${p.pageNumber}">${esc(p.text||'')}</textarea></label>`).join('')}`:'';$('content').innerHTML=`<div class="grid"><section class="panel source"><h2>${esc(id)}</h2>${preview}</section><section class="panel"><h2>Review ${esc(c.documentType)}</h2><label class="checks"><input id="classification" type="checkbox" ${c.classification.status==='CONFIRMED'?'checked':''}> Tôi xác nhận đúng loại tài liệu</label>${fields}${ocr}<div id="message"></div><button class="save" id="save">Lưu review tài liệu này</button></section></div>`;$('save').onclick=()=>saveCase(c)}
async function saveCase(c){const fields={};document.querySelectorAll('.field').forEach(el=>{const d=el.querySelector('.disp').value;fields[el.dataset.name]={disposition:d,value:d==='PRESENT'?el.querySelector('.value').value:null,provenance:role==='primary'?el.querySelector('.prov').value:null,ambiguous:el.querySelector('.amb').checked}});const ocrPages=[...document.querySelectorAll('.ocr')].map(x=>({pageNumber:Number(x.dataset.page),text:x.value}));const msg=$('message');msg.className='';msg.textContent='Đang lưu...';try{await api('/api/case',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify({caseId:c.caseId,classificationConfirmed:$('classification').checked,fields,ocrPages})});msg.className='ok';msg.textContent='Đã lưu private.';await loadQueue()}catch(e){msg.className='error';msg.textContent=e.message}}
loadQueue().catch(e=>{$('content').innerHTML=`<p class="error">${esc(e.message)}</p>`});
const sourceOnlyOpenCase=openCase;openCase=async id=>{await sourceOnlyOpenCase(id);const c=await api('/api/case?id='+encodeURIComponent(id));document.querySelectorAll('.field').forEach((el,index)=>{if(c.fields[index]?.prefillSource)el.insertAdjacentHTML('afterbegin','<small class="prefill">Gợi ý lịch sử: phải đối chiếu lại nguồn</small>')})};
</script></body></html>"""


def serve_review(
    dataset_root: Path,
    private_root: Path,
    *,
    role: str,
    reviewer_id: str,
    port: int,
) -> None:
    dataset_root = dataset_root.resolve(strict=True)
    private_root = private_root.resolve(strict=True)
    verify_private_bundle(dataset_root, private_root, require_sealed=False)
    submission = _load_submission(private_root, role)
    _lock_reviewer_identity(private_root, submission, role, reviewer_id)
    if not 1024 <= port <= 65535:
        raise ReviewError("review server port is invalid")
    server = ReviewServer(("127.0.0.1", port), ReviewHandler)
    server.dataset_root = dataset_root
    server.private_root = private_root
    server.role = role
    server.reviewer_id = reviewer_id.strip()
    server.csrf_token = secrets.token_urlsafe(32)
    print(f"Review UI ready: http://127.0.0.1:{port} role={role} prediction=HIDDEN")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main() -> int:
    args = parse_args()
    try:
        if args.command == "init":
            initialize_reviews(args.private_root)
            print("Independent review drafts created: primary=0/103 secondary=0/103")
        elif args.command == "status":
            print(json.dumps(review_status(args.private_root), ensure_ascii=False, indent=2))
        elif args.command == "seed-history":
            result = seed_historical_prefill(args.private_root, args.history_root)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "serve":
            serve_review(
                args.dataset_root,
                args.private_root,
                role=args.role,
                reviewer_id=args.reviewer_id,
                port=args.port,
            )
        else:
            result = reconcile_reviews(
                args.dataset_root, args.private_root, seal=args.seal
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ReviewError, BenchmarkPreparationError) as error:
        raise SystemExit(f"BENCH-5DOC-001-REVIEW rejected: {error}") from error


if __name__ == "__main__":
    raise SystemExit(main())
