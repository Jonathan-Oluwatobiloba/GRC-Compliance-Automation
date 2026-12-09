import csv
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fair_monte_carlo as fair


class TestFAIRMonteCarlo(unittest.TestCase):

    def test_triangular_sample_stays_within_defined_bounds(self):
        rng = random.Random(42)
        parameters = (2.0, 4.0, 6.0)

        for _ in range(100):
            value = fair.triangular_sample(rng, parameters)
            self.assertGreaterEqual(value, 2.0)
            self.assertLessEqual(value, 6.0)

    def test_poisson_sample_returns_zero_for_zero_or_negative_rate(self):
        rng = random.Random(42)

        self.assertEqual(fair.poisson_sample(rng, 0), 0)
        self.assertEqual(fair.poisson_sample(rng, -1), 0)

    def test_percentile_uses_nearest_rank(self):
        values = [10, 20, 30, 40, 50]

        self.assertEqual(fair.percentile(values, 0.95), 50)
        self.assertEqual(fair.percentile(values, 0.40), 20)

    def test_simulation_returns_requested_number_of_nonnegative_losses(self):
        risk = fair.RISKS[0]

        with patch.object(fair, "ITERATIONS", 50):
            losses = fair.simulate_risk(random.Random(42), risk)

        self.assertEqual(len(losses), 50)
        self.assertTrue(all(loss >= 0 for loss in losses))

    def test_generate_results_returns_five_reproducible_risks(self):
        with patch.object(fair, "ITERATIONS", 30):
            results_a, losses_a = fair.generate_results(
                random.Random(42)
            )
            results_b, losses_b = fair.generate_results(
                random.Random(42)
            )

        self.assertEqual(len(results_a), 5)
        self.assertEqual(set(losses_a), {"R01", "R02", "R03", "R04", "R05"})
        self.assertEqual(results_a, results_b)
        self.assertEqual(losses_a, losses_b)

        for result in results_a:
            self.assertEqual(result["iterations"], 30)
            self.assertEqual(result["currency"], "NGN")
            self.assertGreaterEqual(
                result["95th_percentile_annual_loss_ngn"], 0
            )

    def test_results_csv_contains_expected_records(self):
        results = [{
            "risk_id": "R01",
            "risk_name": "Test risk",
            "source": "Test source",
            "iterations": 10,
            "mean_annual_loss_ngn": 100.0,
            "95th_percentile_annual_loss_ngn": 200.0,
            "currency": "NGN",
        }]

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(fair, "OUTPUT_DIR", Path(temp_dir)):
                output = fair.write_results_csv(results)

            with output.open(
                "r", encoding="utf-8-sig", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["risk_id"], "R01")
        self.assertEqual(rows[0]["currency"], "NGN")

    def test_exceedance_csv_writes_all_risk_loss_records(self):
        all_losses = {
            risk["id"]: [100.0, 200.0, 300.0]
            for risk in fair.RISKS
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(fair, "OUTPUT_DIR", Path(temp_dir)):
                with patch.object(fair, "ITERATIONS", 3):
                    output = fair.write_exceedance_csv(all_losses)

            with output.open(
                "r", encoding="utf-8-sig", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 15)
        self.assertEqual(
            set(row["risk_id"] for row in rows),
            {"R01", "R02", "R03", "R04", "R05"},
        )
        self.assertEqual(
            rows[0]["annual_loss_threshold_ngn"], "300.0"
        )

    def test_png_chart_has_valid_signature_and_dimensions(self):
        all_losses = {
            risk["id"]: [100.0, 200.0, 300.0]
            for risk in fair.RISKS
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "test_chart.png"
            fair.create_png(output, all_losses)

            content = output.read_bytes()

        self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(len(content[:24]), 24)
        self.assertEqual(
            int.from_bytes(content[16:20], "big"), 1200
        )
        self.assertEqual(
            int.from_bytes(content[20:24], "big"), 800
        )


if __name__ == "__main__":
    unittest.main()
