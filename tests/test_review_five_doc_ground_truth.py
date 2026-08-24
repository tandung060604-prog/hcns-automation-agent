import json
from pathlib import Path

import pytest

from scripts.review_five_doc_ground_truth import (
    ReviewError,
    _new_submission,
    _write_json_atomic,
    review_status,
    save_case_review,
    seed_historical_prefill,
)


def _ground_truth() -> dict[str, object]:
    return {
        "review": {"groundTruthStatus": "DRAFT", "predictionsOpened": False},
        "dataset": {"contentDigest": "sha256:" + "a" * 64},
        "splitDigest": "sha256:" + "b" * 64,
        "cases": [
            {
                "caseId": "leave-request-001",
                "documentType": "LEAVE_REQUEST",
                "sourceFormat": "DOCX",
                "pageCount": 1,
                "fields": [
                    {
                        "name": "employeeName",
                        "secondaryReviewRequired": True,
                    },
                    {
                        "name": "reason",
                        "secondaryReviewRequired": False,
                    },
                ],
                "ocrTranscription": {"required": False, "pages": []},
            }
        ],
    }


def test_primary_and_secondary_reviews_stay_independent(tmp_path: Path) -> None:
    ground_truth = _ground_truth()
    _write_json_atomic(tmp_path / "ground-truth.json", ground_truth)
    _write_json_atomic(tmp_path / "primary-review.json", _new_submission(ground_truth, "primary"))
    _write_json_atomic(
        tmp_path / "secondary-review.json", _new_submission(ground_truth, "secondary")
    )
    primary_payload = {
        "classificationConfirmed": True,
        "fields": {
            "employeeName": {
                "disposition": "PRESENT",
                "value": "Synthetic Person",
                "provenance": "page 1",
            },
            "reason": {
                "disposition": "NOT_PRESENT",
                "value": None,
                "provenance": "all pages checked",
            },
        },
        "ocrPages": [],
    }
    save_case_review(
        tmp_path,
        role="primary",
        reviewer_id="reviewer-a",
        case_id="leave-request-001",
        payload=primary_payload,
    )
    secondary = json.loads((tmp_path / "secondary-review.json").read_text(encoding="utf-8"))
    assert all(field["value"] is None for field in secondary["cases"][0]["fields"])

    with pytest.raises(ReviewError, match="must differ"):
        save_case_review(
            tmp_path,
            role="secondary",
            reviewer_id="reviewer-a",
            case_id="leave-request-001",
            payload={
                "classificationConfirmed": True,
                "fields": {
                    "employeeName": {
                        "disposition": "PRESENT",
                        "value": "Synthetic Person",
                    }
                },
                "ocrPages": [],
            },
        )

    primary_path = tmp_path / "primary-review.json"
    primary = json.loads(primary_path.read_text(encoding="utf-8"))
    primary["splitDigest"] = "sha256:" + "c" * 64
    _write_json_atomic(primary_path, primary)
    with pytest.raises(ReviewError, match="frozen benchmark"):
        review_status(tmp_path)


def test_historical_prefill_only_seeds_hash_matched_development(tmp_path: Path) -> None:
    ground_truth = _ground_truth()
    for case, split in zip(ground_truth["cases"], ("DEVELOPMENT",), strict=True):
        case["sourceSha256"] = "sha256:" + "d" * 64
        case["split"] = split
    held_out = json.loads(json.dumps(ground_truth["cases"][0]))
    held_out["caseId"] = "leave-request-002"
    held_out["split"] = "HELD_OUT"
    ground_truth["cases"].append(held_out)
    _write_json_atomic(tmp_path / "ground-truth.json", ground_truth)
    _write_json_atomic(
        tmp_path / "primary-review.json", _new_submission(ground_truth, "primary")
    )
    _write_json_atomic(
        tmp_path / "secondary-review.json", _new_submission(ground_truth, "secondary")
    )
    history = tmp_path / "history"
    history.mkdir()
    _write_json_atomic(
        history / "ground-truth.json",
        {
            "review": {"status": "CONFIRMED"},
            "cases": [
                {
                    "sourceSha256": "sha256:" + "d" * 64,
                    "documentType": "LEAVE_REQUEST",
                    "fields": [
                        {
                            "name": "employeeName",
                            "reviewStatus": "CONFIRMED",
                            "value": "Synthetic A",
                        },
                        {"name": "reason", "reviewStatus": "CONFIRMED", "value": "Synthetic B"},
                    ],
                }
            ],
        },
    )

    result = seed_historical_prefill(tmp_path, [history])

    assert result == {
        "seededCases": 1,
        "seededFields": 2,
        "skippedNonDevelopmentMatches": 1,
        "predictionsOpened": False,
    }
    primary = json.loads((tmp_path / "primary-review.json").read_text(encoding="utf-8"))
    assert primary["cases"][0]["fields"][0]["value"] == "Synthetic A"
    assert primary["cases"][0]["fields"][0]["status"] == "PENDING"
    assert primary["cases"][1]["fields"][0]["value"] is None
