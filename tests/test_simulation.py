import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np

import support  # noqa: F401
import simulate as sim


class TestSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assumptions = sim.load_assumptions()
        cls.annual, cls.counts = sim.run(cls.assumptions)

    def test_seed_42_is_deterministic(self):
        again, _ = sim.run(self.assumptions)
        for risk_id, losses in self.annual.items():
            np.testing.assert_array_equal(losses, again[risk_id])

    def test_different_seed_changes_results(self):
        other, _ = sim.run(self.assumptions, seed=43)
        self.assertFalse(np.array_equal(self.annual["R1"], other["R1"]))

    def test_committed_csv_files_are_reproduced(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            sim.main(["--output", tmp, "--no-plot"])
            for name in ("risk_summary.csv", "loss_exceedance_curve.csv"):
                self.assertEqual((Path(tmp) / name).read_bytes(),
                                 (sim.HERE / "results" / name).read_bytes(), name)

    def test_means_agree_with_analytic_expectation(self):
        def mean(bounds):
            return (bounds[0] + 4 * bounds[1] + bounds[2]) / 6

        for risk in self.assumptions["risks"]:
            secondary = risk["secondary"]
            severity = (sum(mean(c["range"]) for c in risk["primary"]) + secondary["probability"]
                        * sum(mean(c["range"]) for c in secondary["components"]))
            expected = mean(risk["tef"]["range"]) * mean(risk["vulnerability"]["range"]) * severity
            self.assertAlmostEqual(self.annual[risk["id"]].mean() / expected, 1, delta=0.05)

    def test_exceedance_curve_never_rises(self):
        curve = sim.exceedance(self.annual)
        for key in [*self.annual, "PORTFOLIO"]:
            values = [float(row[key]) for row in curve]
            self.assertEqual(values, sorted(values, reverse=True))

    def test_invalid_range_is_rejected(self):
        with self.assertRaises(ValueError):
            sim.pert(np.random.default_rng(42), [5, 1, 10], 3)
