
import tempfile
import io
import csv
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
import unittest
from compliance_auditor import (
    check_backup_compliance,
    audit_backup_manifest,
    check_nigerian_pii_spd_transfer,
    check_data_encryption,
    check_cross_border_transfer,
    parse_csv_boolean,
    RPO_TARGETS
)
class TestBackupCompliance(unittest.TestCase):

    def setUp(self):
        self.system = {
            "asset_name": "Customer Database",
            "backup_copies": 3,
            "storage_types": 2,
            "offline_or_immutable_backup": True,
            "actual_rpo_minutes": 15

        }

    def test_rpo_at_target_passes(self):
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("PASS: Actual RPO" in item for item in findings)
        )

    def test_rpo_above_target_fails(self):
        self.system["actual_rpo_minutes"] = 20
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Actual RPO" in item for item in findings)
        )

    
    
    def test_missing_rpo_returns_review(self):
        self.system["actual_rpo_minutes"] = None
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("REVIEW: Actual RPO evidence missing" in item for item in findings)
        )

    
    def test_negative_rpo_fails(self):
        self.system["actual_rpo_minutes"] = -1
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Actual RPO must be" in item for item in findings)
        )

   
    
    def test_boolean_rpo_fails(self):
        self.system["actual_rpo_minutes"] = True
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Actual RPO must be" in item for item in findings)
        )

    
    def test_unknown_asset_returns_review(self):
        self.system["asset_name"] = "Unknown Asset"
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("REVIEW: Asset is missing" in item for item in findings)
        )
    def test_fewer_than_three_backup_copies_fails(self):
        self.system["backup_copies"] = 2
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Fewer than 3 backup copies" in item for item in findings)
        )

    def test_missing_backup_copies_returns_review(self):
        self.system["backup_copies"] = None
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("REVIEW: Backup copy evidence is missing" in item for item in findings)
        )

    def test_invalid_backup_copies_fails(self):
        self.system["backup_copies"] = 2.5
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Backup copies must be a valid" in item for item in findings)
        )

    def test_fewer_than_two_storage_types_fails(self):
        self.system["storage_types"] = 1
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Backups are not maintained across 2 storage types" in item for item in findings)
        )

    def test_missing_storage_types_returns_review(self):
        self.system["storage_types"] = None
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("REVIEW: Backup storage type evidence is missing" in item for item in findings)
        )

    def test_invalid_storage_types_fails(self):
        self.system["storage_types"] = 1.5
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: Storage types must be a valid" in item for item in findings)
        )

    def test_missing_offline_backup_fails(self):
        self.system["offline_or_immutable_backup"] = False
        findings = check_backup_compliance(self.system)
        self.assertTrue(
            any("FAIL: No offline or immutable backup" in item for item in findings)
        )
    def test_rpo_target_register_contains_eight_assets(self):
        self.assertEqual(len(RPO_TARGETS), 8)

    def test_extra_csv_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            manifest_path = test_dir / "backup_manifest_test.csv"

            manifest_path.write_text(
                "asset_name,backup_copies,storage_types,"
                "offline_or_immutable_backup,actual_rpo_minutes,"
                "actual_rto_hours\n"
                "Customer Database,3,2,true,15,4,EXTRA_VALUE\n",
                encoding="utf-8"
            )

            with patch("compliance_auditor.BASE_DIR", test_dir), patch("compliance_auditor.EVIDENCE_DIR", test_dir):
                with redirect_stdout(io.StringIO()):
                    audit_backup_manifest()

            evidence_files = list(test_dir.glob("BCDR_Backup_Audit_*.csv"))
            self.assertEqual(evidence_files, [])

    def test_missing_csv_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            manifest_path = test_dir / "backup_manifest_test.csv"

            manifest_path.write_text(
                "asset_name,backup_copies,storage_types,"
                "offline_or_immutable_backup,actual_rpo_minutes\n"
                "Customer Database,3,2,true\n",
                encoding="utf-8"
            )

            with patch("compliance_auditor.BASE_DIR", test_dir), patch("compliance_auditor.EVIDENCE_DIR", test_dir):
                with redirect_stdout(io.StringIO()):
                    audit_backup_manifest()

            evidence_files = list(test_dir.glob("BCDR_Backup_Audit_*.csv"))
            self.assertEqual(evidence_files, [])

    def test_invalid_rpo_csv_value_returns_fail_not_review(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            manifest_path = test_dir / "backup_manifest_test.csv"

            manifest_path.write_text(
                "asset_name,backup_copies,storage_types,"
                "offline_or_immutable_backup,actual_rpo_minutes\n"
                "Customer Database,3,2,true,abc\n",
                encoding="utf-8"
            )

            with patch("compliance_auditor.BASE_DIR", test_dir), patch("compliance_auditor.EVIDENCE_DIR", test_dir):
                with redirect_stdout(io.StringIO()):
                    audit_backup_manifest()

            evidence_files = list(test_dir.glob("BCDR_Backup_Audit_*.csv"))
            self.assertEqual(len(evidence_files), 1)

            with evidence_files[0].open(encoding="utf-8-sig", newline="") as file:
                results = list(csv.DictReader(file))

            rpo_findings = [
                row["finding"]
                for row in results
                if "Actual RPO" in row["finding"]
            ]

            self.assertTrue(
                any("FAIL:" in finding for finding in rpo_findings)
            )
            self.assertFalse(
                any("REVIEW:" in finding for finding in rpo_findings)
            )

    def test_malformed_csv_quotes_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            manifest_path = test_dir / "backup_manifest_test.csv"

            manifest_path.write_text(
                "asset_name,backup_copies,storage_types,"
                "offline_or_immutable_backup,actual_rpo_minutes,"
                "actual_rto_hours\n"
                "Customer Database,\"3,2,true,15,4\n",
                encoding="utf-8"
            )

            with patch("compliance_auditor.BASE_DIR", test_dir), patch("compliance_auditor.EVIDENCE_DIR", test_dir):
                with redirect_stdout(io.StringIO()):
                    audit_backup_manifest()

            evidence_files = list(test_dir.glob("BCDR_Backup_Audit_*.csv"))
            self.assertEqual(evidence_files, [])

class TestNigerianPIISPDTransfer(unittest.TestCase):

    def setUp(self):
        self.system = {
            "handles_sensitive_data": True,
            "data_origin_country": "Nigeria",
            "processing_country": "United States",
            "data_categories": ["PII", "SPD"],
            "transfer_safeguards_documented": False,
            "encryption_in_transit": False
        }

    def test_missing_safeguards_and_encryption_fail(self):
        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertTrue(any("FAIL:" in item and "safeguards" in item for item in findings))
        self.assertTrue(any("FAIL:" in item and "encryption" in item for item in findings))
        self.assertTrue(any("REVIEW:" in item and "jurisdictions" in item for item in findings))

    def test_nigerian_data_processed_in_nigeria(self):
        self.system["processing_country"] = "Nigeria"

        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertEqual(findings, [])

    def test_non_nigerian_data_is_not_flagged_by_rule(self):
        self.system["data_origin_country"] = "Ghana"

        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertEqual(findings, [])

    def test_missing_processing_country_returns_review(self):
        self.system["processing_country"] = ""

        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertTrue(any("REVIEW:" in item for item in findings))

    def test_invalid_category_type_returns_review(self):
        self.system["data_categories"] = "PII"

        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertTrue(any("REVIEW:" in item for item in findings))

    def test_non_sensitive_system_is_not_flagged(self):
        self.system["handles_sensitive_data"] = False

        findings = check_nigerian_pii_spd_transfer(self.system)

        self.assertEqual(findings, [])


class TestStrictBooleanValidation(unittest.TestCase):

    def test_csv_boolean_true(self):
        self.assertIs(parse_csv_boolean("true"), True)

    def test_csv_boolean_false(self):
        self.assertIs(parse_csv_boolean("false"), False)

    def test_csv_boolean_invalid_value(self):
        self.assertIsNone(parse_csv_boolean("unknown"))

    def test_csv_boolean_blank_value(self):
        self.assertIsNone(parse_csv_boolean(""))

    def test_csv_boolean_missing_value(self):
        self.assertIsNone(parse_csv_boolean(None))

    def test_invalid_sensitive_data_classification_requires_review(self):
        system = {
            "handles_sensitive_data": None
        }
        findings = check_data_encryption(system)

        self.assertTrue(
            any("REVIEW:" in item for item in findings)
        )

    def test_invalid_sensitive_data_classification_does_not_skip_transfer_check(self):
        system = {
            "handles_sensitive_data": None
        }
        findings = check_nigerian_pii_spd_transfer(system)

        self.assertTrue(
            any("REVIEW:" in item for item in findings)
        )

    def test_invalid_cross_border_status_requires_review(self):
        system = {
            "cross_border_transfer": None
        }
        findings = check_cross_border_transfer(system)

        self.assertTrue(
            any("REVIEW:" in item for item in findings)
        )

    def test_cross_border_transfer_without_safeguards_fails(self):
        system = {
            "cross_border_transfer": True,
            "transfer_safeguards_documented": False,
            "transfer_approved": False
        }
        findings = check_cross_border_transfer(system)

        self.assertTrue(
            any("FAIL:" in item for item in findings)
        )

if __name__ == "__main__":
    unittest.main()