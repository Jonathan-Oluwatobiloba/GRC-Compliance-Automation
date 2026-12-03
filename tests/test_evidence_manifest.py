import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
import evidence_manifest as em


class TestEvidenceManifest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / em.EVIDENCE / "sub folder"
        self.folder.mkdir(parents=True)
        self.file = self.folder / "a report.csv"
        self.file.write_bytes(b"status\nPASS\n")
        self.manifest = self.root / "manifest.sha256"
        em.generate(self.root, self.manifest)

    def problems(self):
        return {k: len(v) for k, v in em.verify(self.root, self.manifest).items()}

    def test_untouched_evidence_verifies(self):
        self.assertEqual(self.problems(), {"changed": 0, "missing": 0, "added": 0})

    def test_altered_file_is_detected(self):
        self.file.write_bytes(b"status\nFAIL\n")
        self.assertEqual(self.problems()["changed"], 1)

    def test_deleted_file_is_detected(self):
        self.file.unlink()
        self.assertEqual(self.problems()["missing"], 1)

    def test_added_file_is_detected(self):
        (self.folder / "new.txt").write_text("x")
        self.assertEqual(self.problems()["added"], 1)

    def test_malformed_manifest_is_rejected(self):
        self.manifest.write_text("not-a-hash  file\n")
        with self.assertRaises(ValueError):
            em.verify(self.root, self.manifest)

    def test_committed_manifest_matches_repository(self):
        self.assertEqual(em.verify(), {"changed": [], "missing": [], "added": []})
