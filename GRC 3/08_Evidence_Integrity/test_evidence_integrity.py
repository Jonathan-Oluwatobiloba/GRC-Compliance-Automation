import hashlib
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import evidence_integrity as integrity


class TestEvidenceIntegrity(unittest.TestCase):

    def test_sha256_file_matches_known_digest(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "sample.txt"
            test_file.write_bytes(b"evidence test")

            expected = hashlib.sha256(b"evidence test").hexdigest()

            self.assertEqual(
                integrity.sha256_file(test_file), expected
            )

    def test_resolve_evidence_path_accepts_path_inside_project(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            with patch.object(integrity, "PROJECT_ROOT", root):
                resolved = integrity.resolve_evidence_path(
                    "evidence/sample.csv"
                )

            self.assertEqual(
                resolved, (root / "evidence/sample.csv").resolve()
            )

    def test_resolve_evidence_path_rejects_path_outside_project(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)

            with patch.object(integrity, "PROJECT_ROOT", root):
                with self.assertRaises(ValueError):
                    integrity.resolve_evidence_path(
                        "../outside.txt"
                    )

    def test_generate_manifest_records_file_hashes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            evidence_file = root / "evidence.txt"
            evidence_file.write_text(
                "approved evidence", encoding="utf-8"
            )
            manifest_path = root / "manifest.json"

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(integrity, "OUTPUT_DIR", root):
                    with patch.object(
                        integrity, "MANIFEST_PATH", manifest_path
                    ):
                        with patch.object(
                            integrity,
                            "EVIDENCE_FILES",
                            ["evidence.txt"],
                        ):
                            integrity.generate_manifest()

            manifest = json.loads(
                manifest_path.read_text(encoding="utf-8")
            )

            self.assertEqual(manifest["manifest_version"], 1)
            self.assertEqual(manifest["hash_algorithm"], "SHA-256")
            self.assertEqual(manifest["file_count"], 1)
            self.assertEqual(
                manifest["files"][0]["sha256"],
                hashlib.sha256(
                    b"approved evidence"
                ).hexdigest(),
            )

    def test_verify_manifest_passes_when_evidence_is_unchanged(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            evidence_file = root / "evidence.txt"
            evidence_file.write_text("original", encoding="utf-8")

            record = {
                "path": "evidence.txt",
                "size_bytes": evidence_file.stat().st_size,
                "sha256": integrity.sha256_file(evidence_file),
            }
            manifest_path = root / "manifest.json"
            manifest_path.write_text(
                json.dumps({
                    "manifest_version": 1,
                    "hash_algorithm": "SHA-256",
                    "file_count": 1,
                    "files": [record],
                }),
                encoding="utf-8",
            )

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(
                    integrity, "MANIFEST_PATH", manifest_path
                ):
                    with patch.object(
                        integrity, "EVIDENCE_FILES", ["evidence.txt"]
                    ):
                        output = StringIO()
                        with redirect_stdout(output):
                            result = integrity.verify_manifest()

            self.assertEqual(result, 0)
            self.assertIn("RESULT: PASS", output.getvalue())

    def test_verify_manifest_detects_changed_evidence(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            evidence_file = root / "evidence.txt"
            evidence_file.write_text("original", encoding="utf-8")

            record = {
                "path": "evidence.txt",
                "size_bytes": evidence_file.stat().st_size,
                "sha256": integrity.sha256_file(evidence_file),
            }
            manifest_path = root / "manifest.json"
            manifest_path.write_text(
                json.dumps({
                    "hash_algorithm": "SHA-256",
                    "file_count": 1,
                    "files": [record],
                }),
                encoding="utf-8",
            )
            evidence_file.write_text("modified", encoding="utf-8")

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(
                    integrity, "MANIFEST_PATH", manifest_path
                ):
                    with patch.object(
                        integrity, "EVIDENCE_FILES", ["evidence.txt"]
                    ):
                        output = StringIO()
                        with redirect_stdout(output):
                            result = integrity.verify_manifest()

            self.assertEqual(result, 1)
            self.assertIn("FAIL - CHANGED", output.getvalue())

    def test_verify_manifest_detects_missing_evidence(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest_path = root / "manifest.json"

            manifest_path.write_text(
                json.dumps({
                    "hash_algorithm": "SHA-256",
                    "file_count": 1,
                    "files": [{
                        "path": "missing.txt",
                        "size_bytes": 10,
                        "sha256": "0" * 64,
                    }],
                }),
                encoding="utf-8",
            )

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(
                    integrity, "MANIFEST_PATH", manifest_path
                ):
                    with patch.object(
                        integrity, "EVIDENCE_FILES", ["missing.txt"]
                    ):
                        output = StringIO()
                        with redirect_stdout(output):
                            result = integrity.verify_manifest()

            self.assertEqual(result, 1)
            self.assertIn("FAIL - MISSING", output.getvalue())

    def test_verify_manifest_rejects_duplicate_paths(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest_path = root / "manifest.json"

            duplicate_record = {
                "path": "evidence.txt",
                "size_bytes": 1,
                "sha256": "0" * 64,
            }

            manifest_path.write_text(
                json.dumps({
                    "hash_algorithm": "SHA-256",
                    "file_count": 2,
                    "files": [
                        duplicate_record,
                        duplicate_record,
                    ],
                }),
                encoding="utf-8",
            )

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(
                    integrity, "MANIFEST_PATH", manifest_path
                ):
                    with patch.object(
                        integrity,
                        "EVIDENCE_FILES",
                        ["evidence.txt", "other.txt"],
                    ):
                        with self.assertRaisesRegex(
                            ValueError, "duplicate file paths"
                        ):
                            integrity.verify_manifest()

    def test_verify_manifest_rejects_unsupported_hash_algorithm(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest_path = root / "manifest.json"

            manifest_path.write_text(
                json.dumps({
                    "hash_algorithm": "MD5",
                    "file_count": 1,
                    "files": [{
                        "path": "evidence.txt",
                        "size_bytes": 1,
                        "sha256": "0" * 64,
                    }],
                }),
                encoding="utf-8",
            )

            with patch.object(integrity, "PROJECT_ROOT", root):
                with patch.object(
                    integrity, "MANIFEST_PATH", manifest_path
                ):
                    with patch.object(
                        integrity, "EVIDENCE_FILES", ["evidence.txt"]
                    ):
                        with self.assertRaisesRegex(
                            ValueError, "Unsupported"
                        ):
                            integrity.verify_manifest()


if __name__ == "__main__":
    unittest.main()
