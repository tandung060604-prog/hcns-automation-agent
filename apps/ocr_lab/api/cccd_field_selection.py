"""Private, review-driven field selection for the shared CCCD adapter."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from typing import Any

FIELD_SELECTION_FIELDS = frozenset(
    {"fullName", "sex", "placeOfOrigin", "placeOfResidence"}
)
ALLOWED_SOURCES = frozenset({"11.9.1", "11.10.4", "BOTH_WRONG", "UNREADABLE"})
LOCK_NAME = "field-selection-lock.json"
LOCK_SHA_NAME = "field-selection-lock.sha256"


def field_selection_lock_path(root: Path) -> Path:
    return root / LOCK_NAME


def clear_field_selection_lock(root: Path) -> None:
    """Remove a stale aggregate lock while review coverage is incomplete."""

    field_selection_lock_path(root).unlink(missing_ok=True)
    (root / LOCK_SHA_NAME).unlink(missing_ok=True)


def _canonical(payload: dict[str, Any]) -> bytes:
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _digest(payload: dict[str, Any]) -> str:
    return sha256(_canonical(payload)).hexdigest()


def save_field_selection_lock(root: Path, payload: dict[str, Any]) -> dict[str, Any]:
    """Persist a PII-free lock and its sidecar digest atomically enough for local UAT."""

    fields = payload.get("fields")
    if not isinstance(fields, dict) or set(fields) - FIELD_SELECTION_FIELDS:
        raise ValueError("Field selection lock fields are invalid")
    for field_name, choice in fields.items():
        if not isinstance(choice, dict) or choice.get("sourceVersion") not in ALLOWED_SOURCES:
            raise ValueError(f"Field selection is invalid: {field_name}")
    runtime_candidates = payload.get("runtimeCandidates", {})
    if not isinstance(runtime_candidates, dict):
        raise ValueError("Runtime candidate metadata is invalid")
    safe_runtime_candidates = {
        str(version): {
            key: value
            for key, value in metadata.items()
            if key in {"modelDigest", "policyDigest", "policyVersion", "recognitionPolicySha256"}
            and isinstance(value, str)
        }
        for version, metadata in runtime_candidates.items()
        if isinstance(version, str) and isinstance(metadata, dict)
    }
    assertions = payload.get("assertions", {})
    if not isinstance(assertions, dict):
        raise ValueError("Field selection assertions are invalid")
    safe_assertions = {
        key: assertions.get(key) is True
        for key in ("comparedWithSource", "confirmedManualReview")
    }
    safe = {
        "schemaVersion": "cccd-field-selection-lock/1.0",
        "runtimeCandidates": safe_runtime_candidates,
        "fields": {
            name: {
                "sourceVersion": choice["sourceVersion"],
                "inputRequired": choice["sourceVersion"] in {"BOTH_WRONG", "UNREADABLE"},
            }
            for name, choice in fields.items()
        },
        "sourceImageHashes": payload.get("sourceImageHashes", []),
        "assertions": safe_assertions,
    }
    if not isinstance(safe["sourceImageHashes"], list):
        raise ValueError("Field selection lock metadata is invalid")
    if any(not isinstance(value, str) or len(value) != 64 for value in safe["sourceImageHashes"]):
        raise ValueError("Field selection source hashes are invalid")
    if not all(
        safe["assertions"].get(key) is True
        for key in ("comparedWithSource", "confirmedManualReview")
    ):
        raise ValueError("Field selection assertions are required")
    root.mkdir(parents=True, exist_ok=True)
    lock_path = field_selection_lock_path(root)
    lock_path.write_bytes(_canonical(safe))
    digest = _digest(safe)
    (root / LOCK_SHA_NAME).write_text(f"{digest}  {LOCK_NAME}\n", encoding="ascii")
    return {"locked": True, "sha256": digest, "path": str(lock_path)}


def load_field_selection_lock(root: Path) -> dict[str, Any] | None:
    path = field_selection_lock_path(root)
    sidecar = root / LOCK_SHA_NAME
    if not path.is_file() and not sidecar.is_file():
        return None
    if not path.is_file() or not sidecar.is_file():
        raise ValueError("CCCD field selection lock is incomplete")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schemaVersion") != (
        "cccd-field-selection-lock/1.0"
    ):
        raise ValueError("CCCD field selection lock schema is invalid")
    expected = sidecar.read_text(encoding="ascii").split()[0]
    if expected != _digest(payload):
        raise ValueError("CCCD field selection lock sha256 does not match")
    if not set(payload.get("fields", {})).issubset(FIELD_SELECTION_FIELDS):
        raise ValueError("CCCD field selection lock contains an unsupported field")
    return payload


def apply_field_selection(
    identity_card: dict[str, Any],
    lock: dict[str, Any] | None,
) -> tuple[dict[str, Any], list[str]]:
    """Apply only explicitly reviewed candidates; every result remains manual review."""

    card = json.loads(json.dumps(identity_card, ensure_ascii=False))
    warnings: list[str] = []
    if lock is None:
        warnings.append("CCCD_FIELD_SELECTION_LOCK_MISSING")
        return card, warnings
    fields = card.get("fields") if isinstance(card.get("fields"), dict) else {}
    selections = lock.get("fields") if isinstance(lock.get("fields"), dict) else {}
    for field_name in FIELD_SELECTION_FIELDS:
        selection = selections.get(field_name)
        field = fields.get(field_name)
        if not isinstance(selection, dict) or not isinstance(field, dict):
            continue
        source = selection.get("sourceVersion")
        if source in {"BOTH_WRONG", "UNREADABLE"}:
            field["inputRequired"] = True
            field["reviewStatus"] = "NEEDS_REVIEW"
            field.setdefault("errorSignals", []).append("CCCD_FIELD_SELECTION_UNRESOLVED")
            continue
        candidate = field.get(
            "phase11_10_4Candidate" if source == "11.10.4" else "phase11_9Candidate"
        )
        if not isinstance(candidate, dict):
            field["inputRequired"] = True
            field["reviewStatus"] = "NEEDS_REVIEW"
            field.setdefault("errorSignals", []).append("CCCD_SELECTED_RUNTIME_UNAVAILABLE")
            warnings.append("CCCD_SELECTED_RUNTIME_UNAVAILABLE")
            continue
        field.update(candidate)
        field["policyVersion"] = source
        field["inputRequired"] = True
        field["reviewStatus"] = "NEEDS_REVIEW"
    card["selectionPolicy"] = {
        "lockSchemaVersion": lock.get("schemaVersion"),
        "runtimeCandidates": lock.get("runtimeCandidates", {}),
        "autoAccept": False,
    }
    return card, sorted(set(warnings))
