
import csv
import tempfile
import unittest
from pathlib import Path

from remediation_sync import sync_remediation_register, REGISTER_FIELDS


class TestRemediationSync(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.test_folder = Path(self.temp_directory.name)

        self.register_path = self.test_folder / "test_register.csv"
        self.review_path = self.test_folder / "test_review_queue.csv"

        self.write_register([])

    def tearDown(self):
        self.temp_directory.cleanup()

    def write_register(self, records):
        with open(
            self.register_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=REGISTER_FIELDS
            )
            writer.writeheader()
            writer.writerows(records)

    def read_register(self):
        with open(
            self.register_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            return list(csv.DictReader(file))

    def read_review_queue(self):
        with open(
            self.review_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            return list(csv.DictReader(file))

    def test_new_failure_is_added_without_duplicate(self):
        bcdr_rows = [
            {
                "asset_name": "New Test System",
                "status": "FAIL",
                "finding": "RPO exceeds the approved target."
            }
        ]

        first_result = sync_remediation_register(
            bcdr_rows,
            [],
            self.register_path,
            self.review_path
        )

        self.assertEqual(first_result["added"], 1)

        second_result = sync_remediation_register(
            bcdr_rows,
            [],
            self.register_path,
            self.review_path
        )

        self.assertEqual(second_result["added"], 0)

        records = self.read_register()

        self.assertEqual(len(records), 1)
        self.assertEqual(
            records[0]["System"],
            "New Test System"
        )
        self.assertEqual(
            records[0]["Finding_ID"],
            "BCDR-001"
        )

    def test_existing_finding_is_matched_and_preserved(self):
        existing_record = {
            "Finding_ID": "BCDR-001",
            "Domain": "BCDR",
            "System": "Customer Database",
            "Finding": "RPO exceeds 15-minute target",
            "Corrective_Action": "Improve backup frequency",
            "Responsible_Owner": "Infrastructure Team",
            "Priority": "High",
            "Status": "Open",
            "Target_Date": "2026-11-25",
        }

        self.write_register([existing_record])

        bcdr_rows = [
            {
                "asset_name": "Customer Database",
                "status": "FAIL",
                "finding": "Actual RPO exceeds the 15-minute target."
            }
        ]

        result = sync_remediation_register(
            bcdr_rows,
            [],
            self.register_path,
            self.review_path
        )

        self.assertEqual(result["matched"], 1)
        self.assertEqual(result["added"], 0)

        records = self.read_register()

        self.assertEqual(len(records), 1)
        self.assertEqual(
            records[0]["Responsible_Owner"],
            "Infrastructure Team"
        )
        self.assertEqual(records[0]["Priority"], "High")
        self.assertEqual(records[0]["Status"], "Open")
        self.assertEqual(
            records[0]["Target_Date"],
            "2026-11-25"
        )

    def test_review_is_separate_from_remediation_register(self):
        bcdr_rows = [
            {
                "asset_name": "Customer Database",
                "status": "REVIEW",
                "finding": "Actual RTO evidence is missing."
            }
        ]

        result = sync_remediation_register(
            bcdr_rows,
            [],
            self.register_path,
            self.review_path
        )

        self.assertEqual(result["added"], 0)
        self.assertEqual(result["review"], 1)

        self.assertEqual(len(self.read_register()), 0)
        self.assertEqual(len(self.read_review_queue()), 1)

    def test_pass_findings_are_not_added(self):
        bcdr_rows = [
            {
                "asset_name": "Customer Database",
                "status": "PASS",
                "finding": "Backup requirements are satisfied."
            }
        ]

        result = sync_remediation_register(
            bcdr_rows,
            [],
            self.register_path,
            self.review_path
        )

        self.assertEqual(result["added"], 0)
        self.assertEqual(result["matched"], 0)
        self.assertEqual(len(self.read_register()), 0)

    def test_missing_register_is_rejected(self):
        missing_path = self.test_folder / "missing_register.csv"

        with self.assertRaises(FileNotFoundError):
            sync_remediation_register(
                [],
                [],
                missing_path,
                self.review_path
            )

    def test_register_with_missing_columns_is_rejected(self):
        with open(
            self.register_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["Finding_ID", "Domain", "System"])

        with self.assertRaises(ValueError):
            sync_remediation_register(
                [],
                [],
                self.register_path,
                self.review_path
            )
    def test_duplicate_finding_ids_are_rejected(self):
        first_record = {
            "Finding_ID": "BCDR-001",
            "Domain": "BCDR",
            "System": "Customer Database",
            "Finding": "RPO exceeds target",
            "Corrective_Action": "Improve backups",
            "Responsible_Owner": "Infrastructure Team",
            "Priority": "High",
            "Status": "Open",
            "Target_Date": "2026-11-25",
        }

        second_record = first_record.copy()
        second_record["System"] = "Another System"

        self.write_register([first_record, second_record])

        with self.assertRaises(ValueError):
            sync_remediation_register(
                [],
                [],
                self.register_path,
                self.review_path
            )
    def test_unsupported_domain_is_rejected(self):
        with self.assertRaises(ValueError):
            from remediation_sync import generate_finding_id

            generate_finding_id(
                "Unknown Domain",
                []
            )
    def test_known_finding_id_assigned_to_wrong_system_is_rejected(self):
        incorrect_record = {
            "Finding_ID": "BCDR-001",
            "Domain": "BCDR",
            "System": "Another System",
            "Finding": "Unrelated backup finding",
            "Corrective_Action": "Investigate",
            "Responsible_Owner": "Infrastructure Team",
            "Priority": "High",
            "Status": "Open",
            "Target_Date": "2026-11-25",
        }

        self.write_register([incorrect_record])

        bcdr_rows = [
            {
                "asset_name": "Customer Database",
                "status": "FAIL",
                "finding": "Actual RPO exceeds the 15-minute target."
            }
        ]

        with self.assertRaises(ValueError):
            sync_remediation_register(
                bcdr_rows,
                [],
                self.register_path,
                self.review_path
            )

    def test_non_dictionary_evidence_is_rejected(self):
        with self.assertRaises(ValueError):
            sync_remediation_register(
                ["invalid evidence"], [], self.register_path, self.review_path
            )

    def test_missing_status_is_rejected(self):
        bcdr_rows = [{"asset_name": "Customer Database", "finding": "RPO exceeds target."}]
        with self.assertRaises(ValueError):
            sync_remediation_register(bcdr_rows, [], self.register_path, self.review_path)

    def test_unsupported_status_is_rejected(self):
        bcdr_rows = [{"asset_name": "Customer Database", "status": "UNKNOWN", "finding": "Test finding."}]
        with self.assertRaises(ValueError):
            sync_remediation_register(bcdr_rows, [], self.register_path, self.review_path)

    def test_missing_system_name_is_rejected(self):
        bcdr_rows = [{"status": "FAIL", "finding": "RPO exceeds target."}]
        with self.assertRaises(ValueError):
            sync_remediation_register(bcdr_rows, [], self.register_path, self.review_path)

    def test_fail_without_finding_is_rejected(self):
        bcdr_rows = [{"asset_name": "Customer Database", "status": "FAIL", "finding": ""}]
        with self.assertRaises(ValueError):
            sync_remediation_register(bcdr_rows, [], self.register_path, self.review_path)

    def test_review_without_finding_is_rejected(self):
        bcdr_rows = [{"asset_name": "Customer Database", "status": "REVIEW", "finding": ""}]
        with self.assertRaises(ValueError):
            sync_remediation_register(bcdr_rows, [], self.register_path, self.review_path)
    def test_extra_csv_values_are_rejected(self):
        with open(
            self.register_path,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            file.write(",".join([""] * (len(REGISTER_FIELDS) + 1)) + "\n")

        with self.assertRaisesRegex(ValueError, "extra values"):
            sync_remediation_register(
                [],
                [],
                self.register_path,
                self.review_path
            )
    def test_missing_csv_values_are_rejected(self):
        with open(
            self.register_path,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            file.write("BCDR-TEST,BCDR\n")

        with self.assertRaisesRegex(ValueError, "missing values"):
            sync_remediation_register(
                [],
                [],
                self.register_path,
                self.review_path
            )
    def test_malformed_csv_quotes_are_rejected(self):
        with open(
            self.register_path,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            file.write('"UNFINISHED_QUOTED_VALUE')

        with self.assertRaises(csv.Error):
            sync_remediation_register(
                [],
                [],
                self.register_path,
                self.review_path
            )
if __name__ == "__main__":
    unittest.main(verbosity=2)
