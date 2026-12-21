import json
import re
import unittest
from pathlib import Path

from evidence.snapshot_contract import CONTRACT_VERSION, validate_snapshot

DIGEST = "b" * 64


def valid_snapshot():
    full_name = "TRTT-VOYAGE/TRTT-Spider-GitHub-Insights"
    return {
        "schema_version": CONTRACT_VERSION,
        "evidence_id": "GH-OBSERVATION-001",
        "repository": {
            "full_name": full_name,
            "repository_id": 1492815704,
            "visibility": "public",
            "default_branch": "main",
            "archived": False,
        },
        "observed_at": "2026-12-19T10:00:00Z",
        "source_url": f"https://api.github.com/repos/{full_name}",
        "snapshot_sha256": DIGEST,
    }


class SnapshotContractTests(unittest.TestCase):
    def test_schema_is_closed_and_defines_snapshot_fields(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "github-evidence-snapshot.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertFalse(schema["properties"]["repository"]["additionalProperties"])
        self.assertIn("default_branch", schema["properties"]["repository"]["properties"])

    def test_schema_and_validator_agree_on_branch_path_segments(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "github-evidence-snapshot.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        branch_pattern = re.compile(schema["properties"]["repository"]["properties"]["default_branch"]["pattern"])
        for branch in ("main", "feature/my-branch", "release/2026.12"):
            self.assertIsNotNone(branch_pattern.fullmatch(branch))
            payload = valid_snapshot()
            payload["repository"]["default_branch"] = branch
            self.assertEqual(validate_snapshot(payload)["decision"], "PASS")
        for branch in ("../main", "refs/../main", "refs/./main", "main/.."):
            self.assertIsNone(branch_pattern.fullmatch(branch))
            payload = valid_snapshot()
            payload["repository"]["default_branch"] = branch
            self.assertIn("DEFAULT_BRANCH_INVALID", validate_snapshot(payload)["reasons"])

    def test_schema_and_validator_agree_on_strict_rfc3339_utc_timestamps(self):
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "github-evidence-snapshot.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        timestamp_pattern = re.compile(schema["properties"]["observed_at"]["pattern"])
        for timestamp in ("2026-12-19T10:00:00Z", "2026-12-19T10:00:00.123456Z"):
            self.assertIsNotNone(timestamp_pattern.fullmatch(timestamp))
            payload = valid_snapshot()
            payload["observed_at"] = timestamp
            self.assertEqual(validate_snapshot(payload)["decision"], "PASS")
        for timestamp in (
            "2026-12-19 10:00:00Z",
            "2026-12-19T10:00Z",
            "2026-12-19t10:00:00Z",
            "2026-12-19T10:00:00,1Z",
            "2026-13-19T10:00:00Z",
            "2026-12-19T24:00:00Z",
        ):
            self.assertIsNone(timestamp_pattern.fullmatch(timestamp))
            payload = valid_snapshot()
            payload["observed_at"] = timestamp
            self.assertIn(
                "OBSERVED_AT_MUST_BE_RFC3339_UTC_Z",
                validate_snapshot(payload)["reasons"],
            )

    def test_valid_public_snapshot_passes(self):
        result = validate_snapshot(valid_snapshot())
        self.assertEqual(result["decision"], "PASS")
        self.assertEqual(result["accepted_evidence_id"], "GH-OBSERVATION-001")
        self.assertEqual(result["reasons"], [])

    def test_validation_is_deterministic(self):
        payload = valid_snapshot()
        self.assertEqual(validate_snapshot(payload), validate_snapshot(payload))

    def test_unknown_fields_fail_closed(self):
        payload = valid_snapshot()
        payload["private_note"] = "do-not-echo"
        result = validate_snapshot(payload)
        self.assertEqual(result["decision"], "BLOCK")
        self.assertIn("UNKNOWN_TOP_LEVEL_FIELDS", result["reasons"])
        self.assertNotIn("do-not-echo", str(result))

    def test_missing_fields_fail_closed(self):
        payload = valid_snapshot()
        del payload["snapshot_sha256"]
        self.assertIn("MISSING_TOP_LEVEL_FIELDS", validate_snapshot(payload)["reasons"])

    def test_non_object_payload_blocks(self):
        self.assertEqual(validate_snapshot("private-value")["reasons"], ["ENVELOPE_NOT_OBJECT"])

    def test_private_visibility_is_rejected(self):
        payload = valid_snapshot()
        payload["repository"]["visibility"] = "private"
        self.assertIn("REPOSITORY_NOT_PUBLIC", validate_snapshot(payload)["reasons"])

    def test_repository_namespace_is_checked(self):
        payload = valid_snapshot()
        payload["repository"]["full_name"] = "OTHER/private"
        self.assertIn("REPOSITORY_NAME_INVALID", validate_snapshot(payload)["reasons"])

    def test_repository_id_must_be_positive_integer_not_boolean(self):
        for value in (0, -1, True, "1492815704"):
            payload = valid_snapshot()
            payload["repository"]["repository_id"] = value
            self.assertIn("REPOSITORY_ID_INVALID", validate_snapshot(payload)["reasons"])

    def test_archived_flag_must_be_boolean(self):
        payload = valid_snapshot()
        payload["repository"]["archived"] = "false"
        self.assertIn("ARCHIVED_FLAG_INVALID", validate_snapshot(payload)["reasons"])

    def test_timestamp_must_be_utc_z(self):
        for value in ("2026-12-19T10:00:00+01:00", "not-a-date", "2026-12-19"):
            payload = valid_snapshot()
            payload["observed_at"] = value
            self.assertIn("OBSERVED_AT_MUST_BE_RFC3339_UTC_Z", validate_snapshot(payload)["reasons"])

    def test_source_url_must_match_repository(self):
        payload = valid_snapshot()
        payload["source_url"] = "https://api.github.com/repos/TRTT-VOYAGE/other"
        self.assertIn("SOURCE_URL_NOT_CANONICAL", validate_snapshot(payload)["reasons"])

    def test_digest_must_be_lowercase_sha256(self):
        payload = valid_snapshot()
        payload["snapshot_sha256"] = "NOT-A-DIGEST"
        self.assertIn("SNAPSHOT_DIGEST_INVALID", validate_snapshot(payload)["reasons"])

    def test_failure_does_not_echo_private_input(self):
        payload = valid_snapshot()
        payload["repository"]["full_name"] = "PRIVATE-NAME"
        result = validate_snapshot(payload)
        self.assertNotIn("PRIVATE-NAME", str(result))
        self.assertIsNone(result["accepted_evidence_id"])


if __name__ == "__main__":
    unittest.main()
