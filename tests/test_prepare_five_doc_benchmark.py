import pytest

from scripts.prepare_five_doc_benchmark import (
    CATEGORY_CONFIG,
    FIELD_SPECS,
    BenchmarkPreparationError,
    _ground_truth_draft,
    _group_id,
    assign_splits,
    validate_bundle,
)


def _cases() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    definitions = (
        ("LEAVE_REQUEST", "leave-request", 15, 0, "LEAVE_REQUEST"),
        ("OVERTIME_REQUEST", "overtime-request", 15, 0, "OVERTIME_REQUEST"),
        ("CONTRACTS", "contract", 28, 14, "EMPLOYMENT_CONTRACT"),
        ("CV", "cv", 30, 15, "CV"),
        ("IELTS", "ielts", 15, 15, "CERTIFICATE"),
    )
    for category, prefix, count, ocr_after, document_type in definitions:
        for index in range(1, count + 1):
            case_id = f"{prefix}-{index:03d}"
            rows.append(
                {
                    "caseId": case_id,
                    "category": category,
                    "documentType": document_type,
                    "sourceRelativePath": f"data/{category.lower()}/{case_id}.bin",
                    "sourceSha256": f"sha256:{index:064x}",
                    "sizeBytes": 1,
                    "sourceFormat": "PDF_SCAN" if ocr_after and index > ocr_after else "DOCX",
                    "pageCount": 1,
                    "groupId": _group_id(category, case_id),
                    "groupEvidence": "SYNTHETIC",
                }
            )
    return rows


def test_five_doc_split_and_prediction_blind_draft() -> None:
    cases = _cases()
    assignments = assign_splits(cases)
    for case in cases:
        case["split"] = assignments[str(case["caseId"])]
    counts = {
        (category, split): sum(
            1
            for case in cases
            if case["category"] == category and case["split"] == split
        )
        for category in CATEGORY_CONFIG
        for split in ("DEVELOPMENT", "VALIDATION", "HELD_OUT")
    }
    for category, (_, targets) in CATEGORY_CONFIG.items():
        for split, target in targets.items():
            assert counts[(category, split)] == target
    assert all(
        len({case["split"] for case in cases if case["groupId"] == group_id}) == 1
        for group_id in {str(case["groupId"]) for case in cases}
    )

    dataset = {
        "datasetId": "synthetic-five-doc",
        "version": "v1",
        "sourceCommit": "a" * 40,
        "contentDigest": "sha256:" + "b" * 64,
        "documentCount": 103,
        "pageCount": 103,
        "groupCount": 74,
    }
    split = {
        "schemaVersion": "five-doc-benchmark/1.0.0",
        "artifactType": "GROUP_AWARE_SPLIT",
        "datasetContentDigest": dataset["contentDigest"],
        "seed": "test",
        "status": "FROZEN",
        "targets": {},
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
    from scripts.prepare_five_doc_benchmark import _digest

    split["splitDigest"] = _digest(split["cases"])
    ground_truth = _ground_truth_draft(dataset, split, cases)
    inventory = {
        "schemaVersion": "five-doc-benchmark/1.0.0",
        "artifactType": "INVENTORY",
        "dataset": dataset,
        "cases": cases,
    }
    validate_bundle(inventory, split, ground_truth, require_sealed=False)
    with pytest.raises(BenchmarkPreparationError, match="not sealed"):
        validate_bundle(inventory, split, ground_truth, require_sealed=True)
    assert ground_truth["review"]["predictionsOpened"] is False
    assert all(
        field["value"] is None and field["disposition"] == "PENDING"
        for case in ground_truth["cases"]
        for field in case["fields"]
    )
    non_sensitive = [
        field
        for case in ground_truth["cases"]
        for field in case["fields"]
        if not field["sensitive"]
    ]
    assert sum(field["secondaryReviewRequired"] for field in non_sensitive) >= 0.2 * len(
        non_sensitive
    )
    assert {case["documentType"] for case in ground_truth["cases"]} == set(FIELD_SPECS)
