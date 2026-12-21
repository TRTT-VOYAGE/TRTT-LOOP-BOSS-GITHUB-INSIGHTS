"""Deterministic, offline validation for caller-supplied GitHub evidence snapshots."""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timezone
import re
from typing import Any

CONTRACT_VERSION = "1.0.0"
_REPOSITORY_RE = re.compile(r"^TRTT-VOYAGE/[A-Za-z0-9_.-]+$")
_BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")
_UTC_TIMESTAMP_RE = re.compile(
    r"^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])"
    r"T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.[0-9]+)?Z$"
)
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9._:-]{0,63}$")
_TOP_LEVEL_KEYS = {
    "schema_version", "evidence_id", "repository", "observed_at",
    "source_url", "snapshot_sha256",
}
_REPOSITORY_KEYS = {
    "full_name", "repository_id", "visibility", "default_branch", "archived",
}


def _is_utc_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not _UTC_TIMESTAMP_RE.fullmatch(value):
        return False
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() == timezone.utc.utcoffset(parsed)


def validate_snapshot(payload: Any) -> dict[str, Any]:
    """Return a stable PASS/BLOCK result without echoing caller input."""
    reasons: list[str] = []
    if not isinstance(payload, Mapping):
        return {"decision": "BLOCK", "contract_version": CONTRACT_VERSION,
                "reasons": ["ENVELOPE_NOT_OBJECT"]}

    if set(payload.keys()) != _TOP_LEVEL_KEYS:
        if set(payload.keys()) - _TOP_LEVEL_KEYS:
            reasons.append("UNKNOWN_TOP_LEVEL_FIELDS")
        if _TOP_LEVEL_KEYS - set(payload.keys()):
            reasons.append("MISSING_TOP_LEVEL_FIELDS")

    if payload.get("schema_version") != CONTRACT_VERSION:
        reasons.append("UNSUPPORTED_SCHEMA_VERSION")
    if not isinstance(payload.get("evidence_id"), str) or not _ID_RE.fullmatch(payload["evidence_id"]):
        reasons.append("EVIDENCE_ID_INVALID")

    repository = payload.get("repository")
    if not isinstance(repository, Mapping):
        reasons.append("REPOSITORY_NOT_OBJECT")
        repository = {}
    elif set(repository.keys()) != _REPOSITORY_KEYS:
        reasons.append("REPOSITORY_FIELDS_INVALID")

    full_name = repository.get("full_name")
    if not isinstance(full_name, str) or not _REPOSITORY_RE.fullmatch(full_name):
        reasons.append("REPOSITORY_NAME_INVALID")
    repository_id = repository.get("repository_id")
    if isinstance(repository_id, bool) or not isinstance(repository_id, int) or repository_id <= 0:
        reasons.append("REPOSITORY_ID_INVALID")
    if repository.get("visibility") != "public":
        reasons.append("REPOSITORY_NOT_PUBLIC")
    branch = repository.get("default_branch")
    if (
        not isinstance(branch, str)
        or not _BRANCH_RE.fullmatch(branch)
        or any(part in {".", ".."} for part in branch.split("/"))
    ):
        reasons.append("DEFAULT_BRANCH_INVALID")
    if not isinstance(repository.get("archived"), bool):
        reasons.append("ARCHIVED_FLAG_INVALID")

    if not _is_utc_timestamp(payload.get("observed_at")):
        reasons.append("OBSERVED_AT_MUST_BE_RFC3339_UTC_Z")
    expected_url = f"https://api.github.com/repos/{full_name}" if isinstance(full_name, str) else None
    if not isinstance(payload.get("source_url"), str) or payload.get("source_url") != expected_url:
        reasons.append("SOURCE_URL_NOT_CANONICAL")
    digest = payload.get("snapshot_sha256")
    if not isinstance(digest, str) or not _SHA256_RE.fullmatch(digest):
        reasons.append("SNAPSHOT_DIGEST_INVALID")

    reasons = list(dict.fromkeys(reasons))
    passed = not reasons
    return {
        "decision": "PASS" if passed else "BLOCK",
        "contract_version": CONTRACT_VERSION,
        "accepted_evidence_id": payload["evidence_id"] if passed else None,
        "reasons": [] if passed else reasons,
    }
