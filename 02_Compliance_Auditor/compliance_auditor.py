import json
import csv
import math
from pathlib import Path
from datetime import datetime
from remediation_sync import sync_remediation_register

# Compliance auditor project directory
BASE_DIR = Path(__file__).parent

# Evidence output directory
EVIDENCE_DIR = BASE_DIR.parent / "04_Validation_Evidence"

# Compliance assessment results
AUDIT_RESULTS = []

# Pending legal confirmation; do not assume any foreign jurisdiction is approved.
APPROVED_ADEQUACY_JURISDICTIONS = []

def check_data_encryption(system):
    """
    Check encryption of sensitive data at rest and all systems in transit.
    Invalid sensitive-data classifications require review.
    """
    findings = []
    sensitive = system.get("handles_sensitive_data")

    if type(sensitive) is not bool:
        findings.append(
            "REVIEW: Sensitive-data classification is missing or invalid."
        )
    elif sensitive is True:
        if system.get("encryption_at_rest") is not True:
            findings.append(
                "FAIL: Sensitive data is not encrypted at rest."
            )
    else:
        findings.append(
            "PASS: System is classified as non-sensitive; "
            "at-rest encryption is not applicable."
        )

    # Transit encryption is checked for every system.
    if system.get("encryption_in_transit") is not True:
        findings.append(
            "FAIL: System is not encrypted in transit."
        )
    elif sensitive is True:
        findings.append(
            "PASS: Sensitive data is encrypted in transit."
        )

    if sensitive is True and not findings:
        findings.append(
            "PASS: Sensitive data is encrypted at rest and in transit."
        )

    return findings

def check_nigerian_pii_spd_transfer(system):
    """
    Assess Nigerian PII/SPD processed outside Nigeria.
    Approved jurisdictions remain subject to legal confirmation.
    """
    findings = []
    sensitive = system.get("handles_sensitive_data")

    if sensitive is False:
        return []

    if type(sensitive) is not bool:
        return [
            "REVIEW: Sensitive-data classification is missing or invalid."
        ]

    data_origin = system.get("data_origin_country")
    processing_country = system.get("processing_country")
    data_categories = system.get("data_categories")

    if not isinstance(data_origin, str) or not data_origin.strip():
        return ["REVIEW: Data origin is missing or invalid."]

    if data_origin.strip().casefold() != "nigeria":
        return []

    if not isinstance(data_categories, list) or not data_categories:
        return ["REVIEW: Data categories are missing or invalid."]

    if any(
        not isinstance(category, str) or not category.strip()
        for category in data_categories
    ):
        return ["REVIEW: Data categories contain invalid values."]

    categories = {category.strip().upper() for category in data_categories}

    if not categories.intersection({"PII", "SPD"}):
        return []

    if not isinstance(processing_country, str) or not processing_country.strip():
        return ["REVIEW: Processing country is missing or invalid."]

    if processing_country.strip().casefold() == "nigeria":
        return []

    if not APPROVED_ADEQUACY_JURISDICTIONS:
        findings.append(
            "REVIEW: Approved adequacy jurisdictions are not configured."
        )

    elif processing_country.strip() not in APPROVED_ADEQUACY_JURISDICTIONS:
        findings.append(
            "REVIEW: Processing country is not on the configured approved "
            "adequacy jurisdictions list."
        )

    if system.get("transfer_safeguards_documented") is not True:
        findings.append(
            "FAIL: Nigerian PII/SPD is processed outside Nigeria without "
            "documented transfer safeguards."
        )

    if system.get("encryption_in_transit") is not True:
        findings.append(
            "FAIL: Nigerian PII/SPD is processed outside Nigeria without "
            "encryption in transit."
        )

    if not findings:
        findings.append(
            "PASS: Nigerian PII/SPD transfer requirements are satisfied."
        )

    return findings
def check_cross_border_transfer(system):
    """
    Check whether cross-border data transfers have documented safeguards.
    Invalid transfer classifications require review.
    """
    findings = []
    cross_border = system.get("cross_border_transfer")

    if type(cross_border) is not bool:
        return [
            "REVIEW: Cross-border transfer status is missing or invalid."
        ]

    if cross_border is False:
        return [
            "PASS: No cross-border data transfer reported."
        ]

    if system.get("transfer_safeguards_documented") is not True:
        findings.append(
            "FAIL: Cross-border transfer lacks documented safeguards."
        )

    if system.get("transfer_approved") is not True:
        findings.append(
            "FAIL: Cross-border transfer lacks documented approval."
        )

    if not findings:
        findings.append(
            "PASS: Cross-border transfer has documented safeguards and approval."
        )

    return findings
# Section 4.3: Proposed planning RPO targets (minutes)
# Subject to Business Impact Analysis (BIA) validation.
RPO_TARGETS = {
    "Identity and Authentication Services": 15,
    "Customer Database": 15,
    "Core Business Applications": 60,
    "Email and Communication Systems": 240,
    "Financial and Payment Systems": 15,
    "File Storage and Document Systems": 240,
    "Security Monitoring and Logging": 60,
    "Public Website": 240
}

# RTO targets are not enforced because organisational targets
# have not yet been approved through Business Impact Analysis (BIA).
# RTO validation remains pending formal approval.


def check_backup_compliance(system):
    """
    Check 3-2-1 backup compliance and RPO targets.
    """
    findings = []

       # Check the 3-2-1 backup rule
    backup_copies = system.get("backup_copies")

    if backup_copies is None:
        findings.append(
            "REVIEW: Backup copy evidence is missing."
        )
    elif (
        isinstance(backup_copies, bool)
        or not isinstance(backup_copies, int)
        or backup_copies < 0
    ):
        findings.append(
            "FAIL: Backup copies must be a valid non-negative integer."
        )
    elif backup_copies < 3:
        findings.append(
            "FAIL: Fewer than 3 backup copies are maintained."
        )
    else:
        findings.append(
            "PASS: At least 3 backup copies maintained."
        )

    storage_types = system.get("storage_types")

    if storage_types is None:
        findings.append(
            "REVIEW: Backup storage type evidence is missing."
        )
    elif (
        isinstance(storage_types, bool)
        or not isinstance(storage_types, int)
        or storage_types < 0
    ):
        findings.append(
            "FAIL: Storage types must be a valid non-negative integer."
        )
    elif storage_types < 2:
        findings.append(
            "FAIL: Backups are not maintained across 2 storage types."
        )
    else:
        findings.append(
            "PASS: At least 2 storage types maintained."
        )

    if system.get("offline_or_immutable_backup") is not True:
        findings.append(
            "FAIL: No offline or immutable backup is documented."
        )
    else:
        findings.append(
            "PASS: Offline or immutable backup documented."
        )

    # Check the Section 4.3 RPO target
    asset_name = system.get("asset_name")
    actual_rpo = system.get("actual_rpo_minutes")
    target_rpo = RPO_TARGETS.get(asset_name)

    if target_rpo is None:
        findings.append(
            "REVIEW: Asset is missing from the Section 4.3 RPO register."
        )
    elif actual_rpo is None:
        findings.append(
            f"REVIEW: Actual RPO evidence missing for {asset_name}."
        )
    elif (
        isinstance(actual_rpo, bool)
        or not isinstance(actual_rpo, (int, float))
        or actual_rpo < 0
    ):
        findings.append(
            "FAIL: Actual RPO must be a valid non-negative number."
        )
    elif actual_rpo <= target_rpo:
        findings.append(
            f"PASS: Actual RPO of {actual_rpo} minutes "
            f"meets the {target_rpo}-minute target."
        )
    else:
        findings.append(
            f"FAIL: Actual RPO of {actual_rpo} minutes "
            f"exceeds the {target_rpo}-minute target."
        )



    return findings



def audit_backup_manifest():
    """
    Audit the backup manifest and save detailed CSV evidence.
    Invalid or missing values are reported without crashing the audit.
    """
    manifest_path = BASE_DIR / "backup_manifest_test.csv"

    if not manifest_path.exists():
        print(f"ERROR: Backup manifest not found: {manifest_path}")
        return

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    audit_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = EVIDENCE_DIR / f"BCDR_Backup_Audit_{timestamp}.csv"

    print("\nBCDR 3-2-1 and RPO Compliance Audit")
    print("===================================")

    evidence_rows = []

    required_headers = {
        "asset_name",
        "backup_copies",
        "storage_types",
        "offline_or_immutable_backup",
        "actual_rpo_minutes",
    }

    try:
        with open(
            manifest_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file, strict=True)

            if not reader.fieldnames:
                raise ValueError("CSV header row is missing.")

            missing_headers = required_headers - set(reader.fieldnames)

            if missing_headers:
                raise ValueError(
                    "Missing required CSV headers: "
                    + ", ".join(sorted(missing_headers))
                )

            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(
                        f"CSV row {row_number} contains extra values."
                    )

                missing_values = [
                    field for field in required_headers
                    if row.get(field) is None or not row.get(field).strip()
                ]

                if missing_values:
                    raise ValueError(
                        f"CSV row {row_number} is missing values for columns: "
                        + ", ".join(sorted(missing_values))
                    )
                asset_name = (row.get("asset_name") or "").strip()
                findings = []

                if not asset_name:
                    asset_name = f"Unknown asset (CSV row {row_number})"
                    findings.append(
                        "FAIL: Asset name is missing."
                    )

                def parse_non_negative_number(field_name, integer=False):
                    raw_value = (row.get(field_name) or "").strip()

                    if not raw_value:
                        return None

                    try:
                        value = float(raw_value)

                        if not math.isfinite(value):
                            raise ValueError

                        if value < 0 or (integer and not value.is_integer()):
                            raise ValueError

                        return int(value) if integer else value

                    except (ValueError, OverflowError):
                        if field_name in {
                            "backup_copies",
                            "storage_types",
                        }:
                            findings.append(
                                f"FAIL: {field_name} must contain a valid "
                                "non-negative number."
                            )
                            return None

                        return raw_value

                backup_copies = parse_non_negative_number(
                    "backup_copies", integer=True
                )
                storage_types = parse_non_negative_number(
                    "storage_types", integer=True
                )
                actual_rpo = parse_non_negative_number(
                    "actual_rpo_minutes"
                )

                raw_backup_flag = (
                    row.get("offline_or_immutable_backup") or ""
                ).strip().lower()

                if raw_backup_flag not in {"true", "false"}:
                    findings.append(
                        "FAIL: offline_or_immutable_backup must be "
                        "true or false."
                    )
                    backup_flag = None
                else:
                    backup_flag = raw_backup_flag == "true"

                system = {
                    "asset_name": asset_name,
                    "backup_copies": backup_copies,
                    "storage_types": storage_types,
                    "offline_or_immutable_backup": backup_flag,
                    "actual_rpo_minutes": actual_rpo,
                }

                findings.extend(check_backup_compliance(system))

                print(f"\nAsset: {asset_name}")

                for finding in findings:
                    print(f"  {finding}")

                    evidence_rows.append({
                        "audit_timestamp": audit_time,
                        "asset_name": asset_name,
                        "status": finding.split(":", 1)[0],
                        "finding": finding
                    })

    except (OSError, csv.Error, ValueError) as error:
        print(f"ERROR: Backup manifest could not be audited: {error}")
        return

    with open(report_path, "w", newline="", encoding="utf-8-sig") as file:
        fieldnames = [
            "audit_timestamp",
            "asset_name",
            "status",
            "finding"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(evidence_rows)

    print("\nAudit evidence saved successfully.")
    print(f"Evidence report: {report_path}")
    return evidence_rows

def parse_csv_boolean(value):
    """
    Parse CSV Boolean values strictly.
    Return None for missing or invalid values.
    """
    if not isinstance(value, str):
        return None

    normalized = value.strip().casefold()

    if normalized == "true":
        return True
    if normalized == "false":
        return False

    return None

def audit_data_protection():
    """
    Audit data encryption and cross-border transfer compliance.
    """
    audit_time = datetime.now().isoformat(timespec="seconds")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    test_file = BASE_DIR / "data_protection_test.csv"
    report_path = EVIDENCE_DIR / f"Data_Protection_Audit_{timestamp}.csv"

    evidence_rows = []

    if not test_file.exists():
        print(f"ERROR: Test file not found: {test_file}")
        return

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    print("\nDATA PROTECTION COMPLIANCE AUDIT")
    print("================================")

    with open(test_file, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            system = {
                "system_name": row["system_name"].strip(),
                "handles_sensitive_data": parse_csv_boolean(row.get("handles_sensitive_data")),
                "encryption_at_rest": parse_csv_boolean(row.get("encryption_at_rest")),
                "encryption_in_transit": parse_csv_boolean(row.get("encryption_in_transit")),
                "cross_border_transfer": parse_csv_boolean(row.get("cross_border_transfer")),
                "transfer_safeguards_documented": parse_csv_boolean(row.get("transfer_safeguards_documented")),
                "transfer_approved": parse_csv_boolean(row.get("transfer_approved")),
                "data_origin_country": row["data_origin_country"].strip(),
                "processing_country": row["processing_country"].strip(),
                "data_categories": (
                    []
                    if row["data_categories"].strip().upper() == "NONE"
                    else [
                        category.strip()
                        for category in row["data_categories"].split("|")
                        if category.strip()
                    ]
                )
            }

            findings = (
                check_data_encryption(system)
                + check_cross_border_transfer(system)
                + check_nigerian_pii_spd_transfer(system)
            )

            print(f"\nSystem: {system['system_name']}")

            for finding in findings:
                print(f"  {finding}")

                status = finding.split(":", 1)[0]

                evidence_rows.append({
                    "audit_timestamp": audit_time,
                    "system_name": system["system_name"],
                    "status": status,
                    "finding": finding
                })

    with open(report_path, "w", newline="", encoding="utf-8-sig") as file:
        fieldnames = [
            "audit_timestamp",
            "system_name",
            "status",
            "finding"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(evidence_rows)

    print("\nData Protection Audit completed.")
    print(f"Evidence report: {report_path}")
    return evidence_rows

def audit_remediation_register():
    """Audit and summarize the GRC remediation register."""

    register_path = EVIDENCE_DIR / "GRC_Remediation_Register.csv"

    if not register_path.exists():
        print("\nERROR: Remediation register not found.")
        return

    with open(register_path, "r", newline="", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    if not records:
        print("\nERROR: Remediation register is empty.")
        return

    total = len(records)

    status_counts = {}
    priority_counts = {}

    for record in records:
        status = record["Status"].strip()
        priority = record["Priority"].strip()

        status_counts[status] = status_counts.get(status, 0) + 1
        priority_counts[priority] = priority_counts.get(priority, 0) + 1

    outstanding = [
        record for record in records
        if record["Status"].strip().lower() in ("open", "under review")
    ]

    critical_high = [
        record for record in outstanding
        if record["Priority"].strip().lower() in ("critical", "high")
    ]


    today = datetime.now().date()
    overdue = []

    for record in outstanding:
        target_date_text = record["Target_Date"].strip()

        if not target_date_text:
            continue

        try:
            target_date = datetime.strptime(
                target_date_text, "%Y-%m-%d"
            ).date()

            if target_date < today:
                overdue.append(record)

        except ValueError:
            print(
                f"WARNING: Invalid target date for "
                f"{record['Finding_ID']}: {target_date_text}"
            )


    print("\nREMEDIATION TRACKING SUMMARY")
    print("============================")
    print(f"Total findings: {total}")

    print("\nStatus breakdown:")
    for status, count in sorted(status_counts.items()):
        print(f"{status}: {count}")

    print("\nPriority breakdown:")
    for priority, count in sorted(priority_counts.items()):
        print(f"{priority}: {count}")

    print(f"\nOutstanding findings: {len(outstanding)}")
    print(f"Outstanding Critical/High findings: {len(critical_high)}")

    print(f"Overdue findings: {len(overdue)}")

    for record in overdue:
        print(
            f"OVERDUE: {record['Finding_ID']} | "
            f"{record['System']} | "
            f"Deadline: {record['Target_Date']}"
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = EVIDENCE_DIR / f"Remediation_Tracking_Summary_{timestamp}.txt"

    with open(report_path, "w", encoding="utf-8") as file:
        file.write("GRC REMEDIATION TRACKING SUMMARY\n")
        file.write("================================\n")
        file.write(f"Total findings: {total}\n\n")

        file.write("Status breakdown:\n")
        for status, count in sorted(status_counts.items()):
            file.write(f"{status}: {count}\n")

        file.write("\nPriority breakdown:\n")
        for priority, count in sorted(priority_counts.items()):
            file.write(f"{priority}: {count}\n")

        file.write(f"\nOutstanding findings: {len(outstanding)}\n")
        file.write(
            f"Outstanding Critical/High findings: {len(critical_high)}\n"
        )

        file.write(f"Overdue findings: {len(overdue)}\n")

        file.write("\nOverdue finding details:\n")
        for record in overdue:
            file.write(
                f"{record['Finding_ID']} | "
                f"{record['System']} | "
                f"Deadline: {record['Target_Date']}\n"
            )

        file.write("\nOutstanding Critical/High details:\n")
        for record in critical_high:
            file.write(
                f"{record['Finding_ID']} | {record['System']} | "
                f"{record['Priority']} | {record['Status']}\n"
            )

    print(f"\nRemediation summary saved: {report_path}")



if __name__ == "__main__":
    print("GRC Compliance Auditor")
    print("======================")
    print("Auditor initialized successfully.")
    print(f"Evidence directory: {EVIDENCE_DIR}")

    bcdr_rows = audit_backup_manifest()
    data_protection_rows = audit_data_protection()

    if bcdr_rows is not None and data_protection_rows is not None:
        sync_remediation_register(
            bcdr_rows,
            data_protection_rows,
            EVIDENCE_DIR / "GRC_Remediation_Register.csv",
            EVIDENCE_DIR / "GRC_Remediation_Review_Queue.csv"
        )
    else:
        print(
            "\nWARNING: Remediation synchronisation skipped "
            "because one or more audits did not complete."
        )

    audit_remediation_register()

    audit_incomplete = (
        bcdr_rows is None or data_protection_rows is None
    )

    all_findings = (bcdr_rows or []) + (data_protection_rows or [])

    failed_findings = [
        row for row in all_findings
        if row.get("status") == "FAIL"
    ]

    if audit_incomplete or failed_findings:
        print("\nCI VALIDATION FAILED")

        if audit_incomplete:
            print("One or more audits did not complete.")

        if failed_findings:
            print(f"Failed findings: {len(failed_findings)}")

        raise SystemExit(1)

    print("\nCI VALIDATION PASSED")
