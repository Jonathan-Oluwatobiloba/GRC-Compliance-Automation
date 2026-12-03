import os
import unittest

import support  # noqa: F401
import parity_check as pc

OPA = pc.find_opa()
if not OPA and os.environ.get("REQUIRE_OPA"):
    raise RuntimeError("REQUIRE_OPA is set but the OPA CLI was not found")


@unittest.skipUnless(OPA, "OPA CLI not installed")
class TestRegoParity(unittest.TestCase):
    def assertParity(self, tally, allow_format=False):
        self.assertGreater(tally["cases"], 0)
        self.assertEqual(tally["different"][:2], [])
        if not allow_format:
            self.assertEqual(tally["exact"], tally["cases"])

    def test_project_backup_manifest(self):
        backup, _ = pc.project_records()
        self.assertEqual(len(backup), 8)
        self.assertParity(pc.compare(OPA, "backup", backup), allow_format=True)

    def test_project_data_records(self):
        _, data = pc.project_records()
        self.assertParity(pc.compare(OPA, "data", data))

    def test_backup_edge_grid_is_exact(self):
        self.assertParity(pc.compare(OPA, "backup", list(pc.edge_backup())))

    def test_data_edge_sample_is_exact(self):
        sample = list(pc.edge_data())[::37]
        self.assertParity(pc.compare(OPA, "data", sample))
        self.assertParity(pc.compare(OPA, "data", sample, ["United States"]))

    def test_known_differences_still_reproduce(self):
        for kind, title, record, _ in pc.KNOWN_DIFFERENCES:
            with self.subTest(title):
                self.assertTrue(pc.compare(OPA, kind, [record])["different"])
