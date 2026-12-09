
import copy
import json
import tempfile
import unittest
from pathlib import Path

import tprm_risk_engine as engine


def create_valid_vendor():
    return {
        "vendor_name": "Test Demonstration Ltd",
        "soc2_assurance": 4,
        "encryption": 4,
        "data_handling_privacy": 4,
        "incident_response": 4,
        "identity_access_management": 4,
        "business_continuity": 4,
        "subcontractor_management": 4,
        "legal_regulatory_compliance": 4,
        "encryption_at_rest": True,
        "dpa_signed": True,
        "unapproved_cross_border_transfer": False
    }


class TestCriticalRiskOverrides(unittest.TestCase):

    def test_valid_boolean_values_are_accepted(self):
        vendor = create_valid_vendor()
        overrides = engine.check_critical_overrides(vendor)
        self.assertEqual(overrides, [])

    def test_invalid_values_are_rejected_by_override(self):
        invalid_values = [None, "false", "true", 0, 1]

        for field in [
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]:
            for value in invalid_values:
                with self.subTest(field=field, value=value):
                    vendor = create_valid_vendor()
                    vendor[field] = value

                    with self.assertRaises(ValueError):
                        engine.check_critical_overrides(vendor)

    def test_missing_fields_are_rejected_by_override(self):
        critical_fields = [
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]

        for field in critical_fields:
            with self.subTest(field=field):
                vendor = create_valid_vendor()
                del vendor[field]

                with self.assertRaises(ValueError):
                    engine.check_critical_overrides(vendor)

    def test_invalid_values_are_rejected_by_loader(self):
        invalid_values = [None, "false", "true", 0, 1]

        for field in [
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]:
            for value in invalid_values:
                with self.subTest(field=field, value=value):
                    vendor = create_valid_vendor()
                    vendor[field] = value

                    with tempfile.TemporaryDirectory() as temp_dir:
                        file_path = Path(temp_dir) / "test_vendor.json"
                        file_path.write_text(
                            json.dumps(vendor),
                            encoding="utf-8"
                        )

                        with self.assertRaises(ValueError):
                            engine.load_vendor_assessment(file_path)

    def test_missing_fields_are_rejected_by_loader(self):
        critical_fields = [
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]

        for field in critical_fields:
            with self.subTest(field=field):
                vendor = create_valid_vendor()
                del vendor[field]

                with tempfile.TemporaryDirectory() as temp_dir:
                    file_path = Path(temp_dir) / "test_vendor.json"
                    file_path.write_text(
                        json.dumps(vendor),
                        encoding="utf-8"
                    )

                    with self.assertRaises(ValueError):
                        engine.load_vendor_assessment(file_path)

    def test_unencrypted_data_triggers_override(self):
        vendor = create_valid_vendor()
        vendor["encryption_at_rest"] = False

        overrides = engine.check_critical_overrides(vendor)

        self.assertTrue(
            any("not encrypted at rest" in item for item in overrides)
        )

    def test_missing_dpa_triggers_override(self):
        vendor = create_valid_vendor()
        vendor["dpa_signed"] = False

        overrides = engine.check_critical_overrides(vendor)

        self.assertTrue(
            any("Data Processing Agreement" in item for item in overrides)
        )

    def test_unapproved_transfer_triggers_override(self):
        vendor = create_valid_vendor()
        vendor["unapproved_cross_border_transfer"] = True

        overrides = engine.check_critical_overrides(vendor)

        self.assertTrue(
            any("cross-border" in item for item in overrides)
        )

class TestNigerianCrossBorderTransfers(unittest.TestCase):

    def create_nigerian_vendor(self):
        vendor = create_valid_vendor()
        vendor.update({
            "data_origin_country": "Nigeria",
            "data_categories": ["PII", "SPD"],
            "processing_country": "United States",
            "transfer_safeguards_documented": False,
            "encryption_in_transit": False
        })
        return vendor

    def test_unprotected_nigerian_transfer_triggers_override(self):
        vendor = self.create_nigerian_vendor()

        overrides = engine.check_critical_overrides(vendor)

        self.assertTrue(
            any("Nigerian PII/SPD" in item for item in overrides)
        )

    def test_manual_transfer_flag_not_required(self):
        vendor = self.create_nigerian_vendor()
        vendor["unapproved_cross_border_transfer"] = False

        overrides = engine.check_critical_overrides(vendor)

        self.assertTrue(
            any("Nigerian PII/SPD" in item for item in overrides)
        )

    def test_missing_transfer_safeguards_triggers_remediation(self):
        vendor = self.create_nigerian_vendor()

        actions = engine.generate_remediation_plan(vendor)

        self.assertTrue(
            any("lawful" in item for item in actions)
        )

    def test_missing_tls_triggers_remediation(self):
        vendor = self.create_nigerian_vendor()

        actions = engine.generate_remediation_plan(vendor)

        self.assertTrue(
            any("TLS" in item for item in actions)
        )

    def test_domestic_processing_does_not_trigger_transfer_override(self):
        vendor = self.create_nigerian_vendor()
        vendor["processing_country"] = "Nigeria"
        vendor["transfer_safeguards_documented"] = True
        vendor["encryption_in_transit"] = True

        overrides = engine.check_critical_overrides(vendor)

        self.assertFalse(
            any("Nigerian PII/SPD" in item for item in overrides)
        )

    def test_missing_transfer_information_fails_closed(self):
        vendor = self.create_nigerian_vendor()
        del vendor["encryption_in_transit"]

        with self.assertRaises(ValueError):
            engine.check_critical_overrides(vendor)

    def test_missing_data_categories_fails_closed(self):
        vendor = self.create_nigerian_vendor()
        del vendor["data_categories"]

        with self.assertRaises(ValueError):
            engine.check_critical_overrides(vendor)

    def test_empty_data_categories_fails_closed(self):
        vendor = self.create_nigerian_vendor()
        vendor["data_categories"] = []

        with self.assertRaises(ValueError):
            engine.check_critical_overrides(vendor)

    def test_invalid_data_categories_fails_closed(self):
        vendor = self.create_nigerian_vendor()
        vendor["data_categories"] = "PII"

        with self.assertRaises(ValueError):
            engine.check_critical_overrides(vendor)

class TestRiskClassification(unittest.TestCase):

    def test_score_100_is_approved(self):
        self.assertEqual(
            engine.classify_vendor(100, []),
            ("LOW RISK", "APPROVED")
        )

    def test_score_80_is_approved(self):
        self.assertEqual(
            engine.classify_vendor(80, []),
            ("LOW RISK", "APPROVED")
        )

    def test_score_79_99_is_conditional(self):
        self.assertEqual(
            engine.classify_vendor(79.99, []),
            ("MEDIUM RISK", "CONDITIONAL APPROVAL")
        )

    def test_score_60_is_conditional(self):
        self.assertEqual(
            engine.classify_vendor(60, []),
            ("MEDIUM RISK", "CONDITIONAL APPROVAL")
        )

    def test_score_59_99_is_rejected(self):
        self.assertEqual(
            engine.classify_vendor(59.99, []),
            ("HIGH RISK", "REJECTED")
        )

    def test_critical_override_rejects_high_score(self):
        self.assertEqual(
            engine.classify_vendor(
                95,
                ["Critical finding"]
            ),
            ("HIGH RISK", "REJECTED")
        )
if __name__ == "__main__":
    unittest.main(verbosity=2)
