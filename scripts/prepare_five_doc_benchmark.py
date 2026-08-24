"""Prepare and verify the private BENCH-5DOC-001 split and Ground Truth draft.

The command reads source metadata and bytes only. It never runs a parser, OCR
engine or model, and it refuses to write private artifacts inside a Git tree.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from hcns_agent.adapters.external_dataset import count_source_format_and_pages

SCHEMA_VERSION = "five-doc-benchmark/1.0.0"
SPLIT_SEED = "BENCH-5DOC-001/2026-08-24/v1"
OCR_FORMATS = frozenset({"IMAGE", "PDF_SCAN"})
SPLITS = ("DEVELOPMENT", "VALIDATION", "HELD_OUT")

FIELD_SPECS: dict[str, tuple[tuple[str, bool], ...]] = {
    "LEAVE_REQUEST": (
        ("employeeName", True),
        ("jobTitle", False),
        ("department", False),
        ("requestDate", False),
        ("startDate", False),
        ("endDate", False),
        ("reason", True),
        ("formNumber", False),
        ("organization", False),
        ("employeeId", True),
        ("address", True),
        ("phone", True),
        ("leaveDays", False),
        ("expectedReturnDate", False),
        ("handoverTo", True),
        ("handoverDepartment", False),
        ("handoverTasks", False),
        ("approverName", True),
    ),
    "OVERTIME_REQUEST": (
        ("employeeName", True),
        ("jobTitle", False),
        ("requestDate", False),
        ("reason", True),
        ("startDate", False),
        ("endDate", False),
        ("overtimeHoursPerDay", False),
        ("overtimeStartTime", False),
        ("overtimeEndTime", False),
        ("totalOvertimeHours", False),
        ("workContent", False),
        ("formNumber", False),
        ("organization", False),
        ("employeeId", True),
        ("department", False),
        ("laborContractNumber", True),
        ("laborContractDate", False),
        ("standardWorkSchedule", False),
    ),
    "EMPLOYMENT_CONTRACT": (
        ("contract_number", False),
        ("contract_sign_date", False),
        ("effective_date", False),
        ("probation_end_date", False),
        ("employer_name", False),
        ("employer_representative", False),
        ("employee_name", True),
        ("employee_id_number", True),
        ("job_title", False),
        ("workplace", False),
        ("weekly_hours", False),
        ("probation_salary_monthly", True),
        ("allowances_summary", False),
        ("salary_payment_schedule", False),
    ),
    "CV": (
        ("full_name", True),
        ("headline", False),
        ("email", True),
        ("phone_number", True),
        ("address", True),
        ("desired_role", False),
        ("years_experience", False),
        ("experience", False),
        ("skills", False),
        ("education", False),
    ),
    "CERTIFICATE": (
        ("recipient_name", True),
        ("credential_id", False),
        ("credential_type", False),
        ("overall_score", False),
        ("issue_date", False),
    ),
}

CATEGORY_CONFIG = {
    "LEAVE_REQUEST": ("LEAVE_REQUEST", {"DEVELOPMENT": 9, "VALIDATION": 3, "HELD_OUT": 3}),
    "OVERTIME_REQUEST": (
        "OVERTIME_REQUEST",
        {"DEVELOPMENT": 9, "VALIDATION": 3, "HELD_OUT": 3},
    ),
    "CONTRACTS": (
        "EMPLOYMENT_CONTRACT",
        {"DEVELOPMENT": 17, "VALIDATION": 5, "HELD_OUT": 6},
    ),
    "CV": ("CV", {"DEVELOPMENT": 18, "VALIDATION": 6, "HELD_OUT": 6}),
    "IELTS": ("CERTIFICATE", {"DEVELOPMENT": 9, "VALIDATION": 3, "HELD_OUT": 3}),
}

# Source-equivalent groups established from normalized native text and page
# render matching without OCR. Remaining Contract sources are singletons.
CONTRACT_GROUPS = {
    "contract-biz-001": {"contract-001", "contract-017", "contract-025"},
    "contract-biz-002": {"contract-002", "contract-018", "contract-026"},
    "contract-biz-003": {"contract-003", "contract-019", "contract-027"},
    "contract-biz-004": {"contract-004", "contract-020", "contract-028"},
    "contract-biz-007": {"contract-007", "contract-015", "contract-023"},
    "contract-biz-008": {"contract-008", "contract-016", "contract-024"},
    "contract-biz-013": {"contract-013", "contract-021", "contract-022"},
}


class BenchmarkPreparationError(ValueError):
    """Raised without echoing source values or private paths."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare = subparsers.add_parser("prepare", help="Create a new private draft")
    verify = subparsers.add_parser("verify", help="Verify an existing private draft")
    seal = subparsers.add_parser("seal", help="Seal a fully reviewed private draft")
    for command in (prepare, verify, seal):
        command.add_argument("--dataset-root", type=Path, required=True)
        command.add_argument("--private-root", type=Path, required=True)
    prepare.add_argument("--source-commit", required=True)
    prepare.add_argument("--approved-by", default="repository-owner")
    prepare.add_argument("--retention-days", type=int, default=365)
    verify.add_argument("--require-sealed", action="store_true")
    return parser.parse_args()


def prepare_bundle(
    dataset_root: Path,
    private_root: Path,
    *,
    source_commit: str,
    approved_by: str,
    retention_days: int,
    today: date | None = None,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    dataset_root = dataset_root.resolve(strict=True)
    private_root = private_root.resolve()
    _require_private_output(private_root)
    if not re.fullmatch(r"[0-9a-f]{40}", source_commit):
        raise BenchmarkPreparationError("source commit must be a full lowercase SHA")
    if retention_days <= 0:
        raise BenchmarkPreparationError("retention days must be positive")
    manifest_path = dataset_root / "dataset-manifest.json"
    manifest = _read_object(manifest_path)
    _validate_source_commit(dataset_root, source_commit, manifest)
    if manifest.get("datasetVersion") != "2026-08-21":
        raise BenchmarkPreparationError("unsupported dataset snapshot")
    entries = manifest.get("files")
    if not isinstance(entries, list):
        raise BenchmarkPreparationError("dataset manifest files must be an array")

    cases: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("category") not in CATEGORY_CONFIG:
            continue
        cases.append(_case_from_manifest(dataset_root, entry))
    cases.sort(key=lambda item: str(item["caseId"]))
    _validate_family_counts(cases)
    _validate_groups(cases)
    assignments = assign_splits(cases)
    for case in cases:
        case["split"] = assignments[str(case["caseId"])]

    active_date = today or date.today()
    manifest_sha = _file_sha256(manifest_path)
    content_digest = _digest(
        {
            "datasetVersion": manifest["datasetVersion"],
            "sourceCommit": source_commit,
            "cases": [
                {
                    key: case[key]
                    for key in (
                        "caseId",
                        "sourceSha256",
                        "sourceFormat",
                        "pageCount",
                        "documentType",
                        "groupId",
                        "split",
                    )
                }
                for case in cases
            ],
        }
    )
    dataset = {
        "datasetId": str(manifest.get("datasetId", "vinhris-document-ai-dataset")),
        "version": str(manifest["datasetVersion"]),
        "sourceCommit": source_commit,
        "sourceManifestSha256": manifest_sha,
        "contentDigest": content_digest,
        "documentCount": len(cases),
        "pageCount": sum(int(case["pageCount"]) for case in cases),
        "groupCount": len({str(case["groupId"]) for case in cases}),
        "authorizationStatus": "APPROVED",
        "rightsBasis": "REPOSITORY_OWNER_EXPLICIT_AUTHORIZATION_IN_CODEX_TASK",
        "approvedBy": approved_by,
        "approvedAt": active_date.isoformat(),
        "retentionUntil": (active_date + timedelta(days=retention_days)).isoformat(),
        "dataClassification": "RESTRICTED",
        "storageProtection": "UNVERIFIED_LOCAL_ONLY",
    }
    inventory = {
        "schemaVersion": SCHEMA_VERSION,
        "artifactType": "INVENTORY",
        "dataset": dataset,
        "cases": cases,
    }
    split = {
        "schemaVersion": SCHEMA_VERSION,
        "artifactType": "GROUP_AWARE_SPLIT",
        "datasetContentDigest": content_digest,
        "seed": SPLIT_SEED,
        "status": "FROZEN",
        "targets": {category: targets for category, (_, targets) in CATEGORY_CONFIG.items()},
        "cases": [
            {
                key: case[key]
                for key in (
                    "caseId",
                    "category",
                    "documentType",
                    "sourceSha256",
                    "sourceFormat",
                    "groupId",
                    "split",
                )
            }
            for case in cases
        ],
    }
    split["splitDigest"] = _digest(split["cases"])
    ground_truth = _ground_truth_draft(dataset, split, cases)
    validate_bundle(inventory, split, ground_truth, require_sealed=False)
    return inventory, split, ground_truth


def assign_splits(cases: list[dict[str, Any]]) -> dict[str, str]:
    assignments: dict[str, str] = {}
    by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in cases:
        by_category[str(case["category"])].append(case)
    for category, (_, targets) in CATEGORY_CONFIG.items():
        groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for case in by_category[category]:
            groups[str(case["groupId"])].append(case)
        require_ocr = any(
            str(case["sourceFormat"]) in OCR_FORMATS for case in by_category[category]
        )
        held_out, validation = _choose_split_groups(
            category,
            groups,
            held_out_target=targets["HELD_OUT"],
            validation_target=targets["VALIDATION"],
            require_ocr=require_ocr,
        )
        for group_id, members in groups.items():
            split = (
                "HELD_OUT"
                if group_id in held_out
                else "VALIDATION" if group_id in validation else "DEVELOPMENT"
            )
            assignments.update((str(case["caseId"]), split) for case in members)
    return assignments


def validate_bundle(
    inventory: dict[str, Any],
    split: dict[str, Any],
    ground_truth: dict[str, Any],
    *,
    require_sealed: bool,
) -> None:
    if {inventory.get("artifactType"), split.get("artifactType")} != {
        "INVENTORY",
        "GROUP_AWARE_SPLIT",
    }:
        raise BenchmarkPreparationError("private benchmark artifact types are invalid")
    if (
        inventory.get("schemaVersion") != SCHEMA_VERSION
        or split.get("schemaVersion") != SCHEMA_VERSION
    ):
        raise BenchmarkPreparationError("private benchmark schema version is invalid")
    dataset = inventory.get("dataset")
    inventory_cases = inventory.get("cases")
    split_cases = split.get("cases")
    gt_cases = ground_truth.get("cases")
    if not isinstance(dataset, dict) or not all(
        isinstance(items, list) for items in (inventory_cases, split_cases, gt_cases)
    ):
        raise BenchmarkPreparationError("private benchmark artifact shape is invalid")
    if len(inventory_cases) != 103 or len(split_cases) != 103 or len(gt_cases) != 103:
        raise BenchmarkPreparationError("private benchmark must contain 103 cases")
    if split.get("datasetContentDigest") != dataset.get("contentDigest"):
        raise BenchmarkPreparationError("split dataset digest mismatch")
    if split.get("splitDigest") != _digest(split_cases):
        raise BenchmarkPreparationError("split digest mismatch")
    split_by_id = {str(item["caseId"]): item for item in split_cases}
    gt_by_id = {str(item["caseId"]): item for item in gt_cases}
    inventory_ids = {str(item["caseId"]) for item in inventory_cases}
    if inventory_ids != set(split_by_id) or inventory_ids != set(gt_by_id):
        raise BenchmarkPreparationError("inventory, split and Ground Truth case IDs differ")
    group_splits: dict[str, set[str]] = defaultdict(set)
    counts: Counter[tuple[str, str]] = Counter()
    for case in split_cases:
        group_splits[str(case["groupId"])].add(str(case["split"]))
        counts[(str(case["category"]), str(case["split"]))] += 1
        gt = gt_by_id[str(case["caseId"])]
        for key in ("groupId", "split", "sourceSha256", "documentType"):
            if gt.get(key) != case.get(key):
                raise BenchmarkPreparationError(f"Ground Truth {key} mismatch")
    if any(len(values) != 1 for values in group_splits.values()):
        raise BenchmarkPreparationError("business group leakage across splits")
    for category, (_, targets) in CATEGORY_CONFIG.items():
        for split_name, target in targets.items():
            if counts[(category, split_name)] != target:
                raise BenchmarkPreparationError("split target count mismatch")
    review = ground_truth.get("review")
    if not isinstance(review, dict) or review.get("predictionsOpened") is not False:
        raise BenchmarkPreparationError("Ground Truth must remain prediction-blind")
    gt_dataset = ground_truth.get("dataset")
    if (
        ground_truth.get("schemaVersion") != SCHEMA_VERSION
        or ground_truth.get("artifactType") != "PREDICTION_BLIND_GROUND_TRUTH"
        or not isinstance(gt_dataset, dict)
        or gt_dataset.get("contentDigest") != dataset.get("contentDigest")
        or ground_truth.get("splitDigest") != split.get("splitDigest")
    ):
        raise BenchmarkPreparationError("Ground Truth contract does not match inventory")
    status = review.get("groundTruthStatus")
    if require_sealed and status != "SEALED":
        raise BenchmarkPreparationError("Ground Truth is not sealed")
    if status not in {"DRAFT", "SEALED"}:
        raise BenchmarkPreparationError("Ground Truth status is invalid")
    _validate_ground_truth_cases(gt_cases, require_sealed=require_sealed)


def verify_private_bundle(dataset_root: Path, private_root: Path, *, require_sealed: bool) -> None:
    dataset_root = dataset_root.resolve(strict=True)
    private_root = private_root.resolve(strict=True)
    _require_private_output(private_root)
    inventory = _read_object(private_root / "inventory.json")
    split = _read_object(private_root / "split.json")
    ground_truth = _read_object(private_root / "ground-truth.json")
    validate_bundle(inventory, split, ground_truth, require_sealed=require_sealed)
    dataset = inventory["dataset"]
    manifest_path = dataset_root / "dataset-manifest.json"
    if _file_sha256(manifest_path) != dataset.get("sourceManifestSha256"):
        raise BenchmarkPreparationError("dataset manifest hash drift")
    _validate_source_commit(dataset_root, str(dataset["sourceCommit"]), _read_object(manifest_path))
    for case in inventory["cases"]:
        relative = _safe_relative_path(str(case["sourceRelativePath"]))
        source = (dataset_root / Path(*relative.parts)).resolve(strict=True)
        if not source.is_file() or not source.is_relative_to(dataset_root):
            raise BenchmarkPreparationError("source path escapes dataset root")
        if _file_sha256(source) != case["sourceSha256"]:
            raise BenchmarkPreparationError("source hash drift")
    if require_sealed:
        marker = _read_object(private_root / "ground-truth-SEALED.json")
        if (
            marker.get("schemaVersion") != "five-doc-ground-truth-seal/1.0.0"
            or marker.get("groundTruthSha256")
            != _file_sha256(private_root / "ground-truth.json")
            or marker.get("splitDigest") != split.get("splitDigest")
            or marker.get("predictionsOpened") is not False
        ):
            raise BenchmarkPreparationError("Ground Truth seal marker is invalid")


def seal_private_bundle(dataset_root: Path, private_root: Path) -> None:
    verify_private_bundle(dataset_root, private_root, require_sealed=False)
    ground_truth_path = private_root.resolve(strict=True) / "ground-truth.json"
    ground_truth = _read_object(ground_truth_path)
    review = ground_truth.get("review")
    if not isinstance(review, dict) or review.get("groundTruthStatus") != "DRAFT":
        raise BenchmarkPreparationError("only a Ground Truth draft can be sealed")
    review["groundTruthStatus"] = "SEALED"
    review["sealedAt"] = datetime.now(timezone.utc).isoformat()
    inventory = _read_object(private_root / "inventory.json")
    split = _read_object(private_root / "split.json")
    validate_bundle(inventory, split, ground_truth, require_sealed=True)
    _write_json_atomic(ground_truth_path, ground_truth)
    _write_json_atomic(
        private_root / "ground-truth-SEALED.json",
        {
            "schemaVersion": "five-doc-ground-truth-seal/1.0.0",
            "sealedAt": review["sealedAt"],
            "datasetContentDigest": inventory["dataset"]["contentDigest"],
            "splitDigest": split["splitDigest"],
            "groundTruthSha256": _file_sha256(ground_truth_path),
            "predictionsOpened": False,
        },
    )
    verify_private_bundle(dataset_root, private_root, require_sealed=True)


def write_bundle(
    private_root: Path,
    inventory: dict[str, Any],
    split: dict[str, Any],
    ground_truth: dict[str, Any],
) -> None:
    private_root = private_root.resolve()
    _require_private_output(private_root)
    private_root.mkdir(parents=True, exist_ok=True)
    outputs = {
        "inventory.json": inventory,
        "split.json": split,
        "ground-truth.json": ground_truth,
    }
    if any((private_root / name).exists() for name in outputs):
        raise BenchmarkPreparationError("private benchmark artifacts already exist")
    for name, payload in outputs.items():
        _write_json_atomic(private_root / name, payload)


def _case_from_manifest(dataset_root: Path, entry: dict[str, Any]) -> dict[str, Any]:
    category = str(entry.get("category", ""))
    case_id = str(entry.get("id", ""))
    relative = _safe_relative_path(str(entry.get("path", "")))
    source = (dataset_root / Path(*relative.parts)).resolve(strict=True)
    if not source.is_file() or not source.is_relative_to(dataset_root):
        raise BenchmarkPreparationError("manifest source path escapes dataset root")
    content = source.read_bytes()
    actual_hash = hashlib.sha256(content).hexdigest()
    if actual_hash != entry.get("sha256") or len(content) != entry.get("sizeBytes"):
        raise BenchmarkPreparationError("source does not match dataset manifest")
    source_format, page_count = count_source_format_and_pages(source, content)
    document_type = CATEGORY_CONFIG[category][0]
    return {
        "caseId": case_id,
        "category": category,
        "documentType": document_type,
        "sourceRelativePath": relative.as_posix(),
        "sourceSha256": f"sha256:{actual_hash}",
        "sizeBytes": len(content),
        "sourceFormat": source_format.value,
        "pageCount": page_count,
        "groupId": _group_id(category, case_id),
        "groupEvidence": (
            "NORMALIZED_TEXT_AND_PAGE_RENDER_NO_OCR"
            if category in {"CONTRACTS", "CV"}
            and _group_id(category, case_id) != case_id
            else "SINGLE_SOURCE_NO_CONFIRMED_TWIN"
        ),
    }


def _group_id(category: str, case_id: str) -> str:
    if category == "CONTRACTS":
        for group_id, members in CONTRACT_GROUPS.items():
            if case_id in members:
                return group_id
        return case_id
    if category == "CV":
        match = re.fullmatch(r"cv-(\d{3})", case_id)
        if match is None:
            raise BenchmarkPreparationError("invalid CV case ID")
        index = int(match.group(1))
        business_index = index if index <= 15 else index - 15
        return f"cv-biz-{business_index:03d}"
    return case_id


def _choose_split_groups(
    category: str,
    groups: dict[str, list[dict[str, Any]]],
    *,
    held_out_target: int,
    validation_target: int,
    require_ocr: bool,
) -> tuple[set[str], set[str]]:
    group_ids = sorted(groups)
    held_out_choices = _exact_group_choices(
        group_ids, groups, held_out_target, require_ocr
    )
    held_out_choices.sort(
        key=lambda choice: _digest(
            {"seed": SPLIT_SEED, "category": category, "heldOut": choice}
        )
    )
    for held_out in held_out_choices:
        remaining = [group_id for group_id in group_ids if group_id not in held_out]
        validation_choices = _exact_group_choices(
            remaining, groups, validation_target, require_ocr
        )
        validation_choices.sort(
            key=lambda choice: _digest(
                {"seed": SPLIT_SEED, "category": category, "validation": choice}
            )
        )
        for validation in validation_choices:
            development = set(remaining) - set(validation)
            if require_ocr and not _has_ocr(development, groups):
                continue
            return set(held_out), set(validation)
    raise BenchmarkPreparationError("no valid group-aware split exists")


def _exact_group_choices(
    group_ids: list[str],
    groups: dict[str, list[dict[str, Any]]],
    target: int,
    require_ocr: bool,
) -> list[tuple[str, ...]]:
    choices: list[tuple[str, ...]] = []
    for size in range(1, len(group_ids) + 1):
        for choice in itertools.combinations(group_ids, size):
            if sum(len(groups[group_id]) for group_id in choice) != target:
                continue
            if require_ocr and not _has_ocr(set(choice), groups):
                continue
            choices.append(choice)
    return choices


def _has_ocr(group_ids: set[str], groups: dict[str, list[dict[str, Any]]]) -> bool:
    return any(
        str(case["sourceFormat"]) in OCR_FORMATS
        for group_id in group_ids
        for case in groups[group_id]
    )


def _ground_truth_draft(
    dataset: dict[str, Any],
    split: dict[str, Any],
    cases: list[dict[str, Any]],
) -> dict[str, Any]:
    non_sensitive = [
        (str(case["caseId"]), name)
        for case in cases
        for name, sensitive in FIELD_SPECS[str(case["documentType"])]
        if not sensitive
    ]
    non_sensitive.sort(key=lambda item: _digest({"seed": SPLIT_SEED, "field": item}))
    secondary_sample = set(non_sensitive[: math.ceil(len(non_sensitive) * 0.2)])
    gt_cases = []
    for case in cases:
        case_id = str(case["caseId"])
        document_type = str(case["documentType"])
        fields = []
        for name, sensitive in FIELD_SPECS[document_type]:
            secondary_required = sensitive or (case_id, name) in secondary_sample
            fields.append(
                {
                    "name": name,
                    "value": None,
                    "disposition": "PENDING",
                    "provenance": None,
                    "sensitive": sensitive,
                    "ambiguous": False,
                    "primaryReview": _review_slot(required=True),
                    "secondaryReviewRequired": secondary_required,
                    "secondaryReview": _review_slot(required=secondary_required),
                }
            )
        ocr_required = str(case["sourceFormat"]) in OCR_FORMATS
        gt_cases.append(
            {
                "caseId": case_id,
                "groupId": case["groupId"],
                "split": case["split"],
                "sourceRelativePath": case["sourceRelativePath"],
                "sourceSha256": case["sourceSha256"],
                "sourceFormat": case["sourceFormat"],
                "pageCount": case["pageCount"],
                "documentType": document_type,
                "classificationReview": _review_slot(required=True),
                "fields": fields,
                "ocrTranscription": {
                    "required": ocr_required,
                    "pages": [
                        {"pageNumber": page, "text": None}
                        for page in range(1, int(case["pageCount"]) + 1)
                    ]
                    if ocr_required
                    else [],
                    "primaryReview": _review_slot(required=ocr_required),
                    "secondaryReview": _review_slot(required=ocr_required),
                },
            }
        )
    return {
        "schemaVersion": SCHEMA_VERSION,
        "artifactType": "PREDICTION_BLIND_GROUND_TRUTH",
        "dataset": {
            key: dataset[key]
            for key in (
                "datasetId",
                "version",
                "sourceCommit",
                "contentDigest",
                "documentCount",
                "pageCount",
                "groupCount",
            )
        },
        "splitDigest": split["splitDigest"],
        "review": {
            "groundTruthStatus": "DRAFT",
            "predictionBlindness": True,
            "predictionsOpened": False,
            "reviewMethod": "SOURCE_DOCUMENT_ONLY",
            "secondaryPolicy": "ALL_SENSITIVE_AND_AMBIGUOUS_PLUS_20_PERCENT_OTHER",
            "sealedAt": None,
        },
        "cases": gt_cases,
    }


def _review_slot(*, required: bool) -> dict[str, Any]:
    return {
        "status": "PENDING" if required else "NOT_REQUIRED",
        "reviewer": None,
        "reviewedAt": None,
    }


def _validate_ground_truth_cases(
    cases: list[dict[str, Any]], *, require_sealed: bool
) -> None:
    non_sensitive_count = 0
    non_sensitive_secondary_count = 0
    for case in cases:
        document_type = str(case.get("documentType", ""))
        expected = FIELD_SPECS.get(document_type)
        fields = case.get("fields")
        if expected is None or not isinstance(fields, list):
            raise BenchmarkPreparationError("Ground Truth field contract is invalid")
        if [field.get("name") for field in fields if isinstance(field, dict)] != [
            name for name, _ in expected
        ]:
            raise BenchmarkPreparationError("Ground Truth fields do not match document type")
        _validate_review_slot(
            case.get("classificationReview"),
            required=True,
            require_confirmed=require_sealed,
        )
        for field, (_name, sensitive) in zip(fields, expected, strict=True):
            if not isinstance(field, dict) or field.get("sensitive") is not sensitive:
                raise BenchmarkPreparationError("Ground Truth sensitivity contract drift")
            disposition = field.get("disposition")
            value = field.get("value")
            if disposition not in {"PENDING", "PRESENT", "NOT_PRESENT", "OUT_OF_SCOPE"}:
                raise BenchmarkPreparationError("Ground Truth disposition is invalid")
            if disposition == "PRESENT" and (
                not isinstance(value, str) or not value.strip()
            ):
                raise BenchmarkPreparationError("present Ground Truth requires a value")
            if disposition != "PRESENT" and value is not None:
                raise BenchmarkPreparationError("non-present Ground Truth must have null value")
            primary = field.get("primaryReview")
            _validate_review_slot(
                primary,
                required=True,
                require_confirmed=require_sealed,
            )
            secondary_required = field.get("secondaryReviewRequired")
            if not isinstance(secondary_required, bool) or (sensitive and not secondary_required):
                raise BenchmarkPreparationError("secondary review policy is invalid")
            if not sensitive:
                non_sensitive_count += 1
                non_sensitive_secondary_count += int(secondary_required)
            secondary = field.get("secondaryReview")
            _validate_review_slot(
                secondary,
                required=secondary_required,
                require_confirmed=require_sealed and secondary_required,
            )
            if require_sealed:
                if disposition == "PENDING":
                    raise BenchmarkPreparationError("Ground Truth field review is incomplete")
                if (
                    secondary_required
                    and isinstance(primary, dict)
                    and isinstance(secondary, dict)
                    and primary.get("reviewer") == secondary.get("reviewer")
                ):
                    raise BenchmarkPreparationError("secondary reviewer must be independent")
        transcription = case.get("ocrTranscription")
        if not isinstance(transcription, dict):
            raise BenchmarkPreparationError("OCR transcription contract is invalid")
        ocr_required = str(case.get("sourceFormat")) in OCR_FORMATS
        pages = transcription.get("pages")
        if transcription.get("required") is not ocr_required or not isinstance(pages, list):
            raise BenchmarkPreparationError("OCR transcription requirement is invalid")
        expected_pages = int(case.get("pageCount", 0)) if ocr_required else 0
        if len(pages) != expected_pages:
            raise BenchmarkPreparationError("OCR transcription page count mismatch")
        primary = transcription.get("primaryReview")
        secondary = transcription.get("secondaryReview")
        _validate_review_slot(
            primary,
            required=ocr_required,
            require_confirmed=require_sealed and ocr_required,
        )
        _validate_review_slot(
            secondary,
            required=ocr_required,
            require_confirmed=require_sealed and ocr_required,
        )
        if require_sealed and ocr_required:
            if any(
                not isinstance(page, dict)
                or page.get("pageNumber") != index
                or not isinstance(page.get("text"), str)
                or not page["text"].strip()
                for index, page in enumerate(pages, start=1)
            ):
                raise BenchmarkPreparationError("OCR transcription review is incomplete")
            if (
                isinstance(primary, dict)
                and isinstance(secondary, dict)
                and primary.get("reviewer") == secondary.get("reviewer")
            ):
                raise BenchmarkPreparationError("OCR transcription reviewers must differ")
    if non_sensitive_secondary_count < math.ceil(non_sensitive_count * 0.2):
        raise BenchmarkPreparationError("secondary review sample is below 20 percent")


def _validate_review_slot(
    slot: object, *, required: bool, require_confirmed: bool
) -> None:
    if not isinstance(slot, dict):
        raise BenchmarkPreparationError("Ground Truth review slot is invalid")
    allowed = {"PENDING", "CONFIRMED"} if required else {"NOT_REQUIRED"}
    status = slot.get("status")
    if status not in allowed or (require_confirmed and status != "CONFIRMED"):
        raise BenchmarkPreparationError("Ground Truth review status is invalid")
    reviewer = slot.get("reviewer")
    reviewed_at = slot.get("reviewedAt")
    if status == "CONFIRMED":
        if not isinstance(reviewer, str) or not reviewer.strip() or not isinstance(
            reviewed_at, str
        ):
            raise BenchmarkPreparationError("confirmed review metadata is incomplete")
    elif reviewer is not None or reviewed_at is not None:
        raise BenchmarkPreparationError("pending review metadata must be empty")


def _validate_family_counts(cases: list[dict[str, Any]]) -> None:
    counts = Counter(str(case["category"]) for case in cases)
    expected = {
        category: sum(targets.values()) for category, (_, targets) in CATEGORY_CONFIG.items()
    }
    if counts != Counter(expected):
        raise BenchmarkPreparationError("active family counts do not match BENCH-5DOC-001")
    if len({str(case["caseId"]) for case in cases}) != len(cases):
        raise BenchmarkPreparationError("active case IDs must be unique")


def _validate_groups(cases: list[dict[str, Any]]) -> None:
    groups = defaultdict(list)
    for case in cases:
        groups[str(case["groupId"])].append(case)
    if len(groups) != 74:
        raise BenchmarkPreparationError("business group count must be 74")
    digests: dict[str, set[str]] = defaultdict(set)
    for case in cases:
        digests[str(case["sourceSha256"])].add(str(case["groupId"]))
    if any(len(group_ids) != 1 for group_ids in digests.values()):
        raise BenchmarkPreparationError("exact duplicate hashes cross business groups")


def _require_private_output(path: Path) -> None:
    if any((candidate / ".git").exists() for candidate in (path, *path.parents)):
        raise BenchmarkPreparationError("private root must be outside every Git repository")


def _safe_relative_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or "\\" in value:
        raise BenchmarkPreparationError("unsafe source path in dataset manifest")
    return path


def _validate_source_commit(
    dataset_root: Path, source_commit: str, manifest: dict[str, Any]
) -> None:
    result = subprocess.run(
        ["git", "show", f"{source_commit}:dataset-manifest.json"],
        cwd=dataset_root,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise BenchmarkPreparationError("source commit cannot be verified")
    try:
        committed = json.loads(result.stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise BenchmarkPreparationError("source commit manifest is invalid") from error
    if committed != manifest:
        raise BenchmarkPreparationError("working manifest does not match source commit")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def _digest(payload: object) -> str:
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return f"sha256:{hashlib.sha256(encoded).hexdigest()}"


def _read_object(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise BenchmarkPreparationError("private benchmark JSON is invalid") from error
    if not isinstance(payload, dict):
        raise BenchmarkPreparationError("private benchmark JSON root must be an object")
    return payload


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main(args: argparse.Namespace | None = None) -> int:
    args = args or parse_args()
    try:
        if args.command == "prepare":
            artifacts = prepare_bundle(
                args.dataset_root,
                args.private_root,
                source_commit=args.source_commit,
                approved_by=args.approved_by,
                retention_days=args.retention_days,
            )
            write_bundle(args.private_root, *artifacts)
            verify_private_bundle(args.dataset_root, args.private_root, require_sealed=False)
            inventory, split, _ = artifacts
            print(
                "BENCH-5DOC-001 prepared: "
                f"documents={inventory['dataset']['documentCount']} "
                f"pages={inventory['dataset']['pageCount']} "
                f"groups={inventory['dataset']['groupCount']} "
                f"splitDigest={split['splitDigest']} status=DRAFT"
            )
            return 0
        if args.command == "seal":
            seal_private_bundle(args.dataset_root, args.private_root)
            print("BENCH-5DOC-001 Ground Truth seal: PASS")
            return 0
        verify_private_bundle(
            args.dataset_root,
            args.private_root,
            require_sealed=args.require_sealed,
        )
        print("BENCH-5DOC-001 private bundle verification: PASS")
        return 0
    except BenchmarkPreparationError as error:
        raise SystemExit(f"BENCH-5DOC-001 rejected: {error}") from error


if __name__ == "__main__":
    raise SystemExit(main())
