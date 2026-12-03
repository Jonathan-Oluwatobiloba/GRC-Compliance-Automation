import copy
import csv
import io
import unittest

import support  # noqa: F401  (adds project folders to sys.path)
import generate_traceability as gt


class TestControlsMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue, cls.checks = gt.load()

    def test_map_is_valid_against_code_and_catalogue(self):
        self.assertEqual(gt.validate(self.catalogue, self.checks), [])

    def test_unknown_framework_item_is_rejected(self):
        broken = copy.deepcopy(self.checks)
        broken[0]["maps"]["iso27001_2022"] = ["A.9.99"]
        self.assertTrue(any("A.9.99" in e for e in gt.validate(self.catalogue, broken)))

    def test_removed_code_marker_is_detected(self):
        broken = copy.deepcopy(self.checks)
        broken[0]["code_marker"] = "message that is not in the code"
        self.assertTrue(gt.validate(self.catalogue, broken))

    def test_catalogue_sizes(self):
        self.assertEqual(len(self.catalogue["iso27001_2022"]), 93)
        self.assertEqual(len(self.catalogue["nist_ai_rmf"]), 19)

    def test_every_item_is_either_covered_or_a_gap(self):
        for framework in gt.FRAMEWORKS:
            have = set(gt.covered(self.checks, framework))
            missing = set(gt.gaps(self.catalogue, self.checks, framework))
            self.assertFalse(have & missing)
            self.assertEqual(have | missing, set(self.catalogue[framework]))

    def test_committed_outputs_are_current(self):
        for name, text in gt.render(self.catalogue, self.checks).items():
            self.assertEqual((gt.HERE / name).read_text(encoding="utf-8"), text, name)

    def test_matrix_csv_includes_every_check(self):
        text = gt.render(self.catalogue, self.checks)["traceability_matrix.csv"]
        ids = {row["check_id"] for row in csv.DictReader(io.StringIO(text))}
        self.assertEqual(ids, {c["id"] for c in self.checks})
