
import csv
import re
from pathlib import Path


REGISTER_FIELDS = [
    "Finding_ID",
    "Domain",
    "System",
    "Finding",
    "Corrective_Action",
    "Responsible_Owner",
    "Priority",
    "Status",
    "Target_Date",
]

REVIEW_FIELDS = [
    "Domain",
    "System",
    "Status",
    "Finding",
]

# Match known findings to their existing remediation IDs.
KNOWN_FINDINGS = {
    ("BCDR", "Customer Database", "RPO"):
        "BCDR-001",

    ("BCDR", "Security Monitoring and Logging", "offline"):
        "BCDR-002",

    ("BCDR", "Public Website", "backup copies"):
        "BCDR-003",

    ("Data Protection", "Payment Processing System", "transit"):
        "DP-001",

    ("Data Protection", "Employee Records", "at rest"):
        "DP-002",

    ("Data Protection", "Cloud Analytics Platform", "safeguards"):
        "DP-003",

    ("Data Protection", "Cloud Analytics Platform", "approval"):
        "DP-004",
}


def identify_existing_finding(domain, system, finding):
    """Return an existing finding ID when a known rule matches."""

    text = finding.lower()

    for (known_domain, known_system, keyword), finding_id in (
        KNOWN_FINDINGS.items()
    ):
        if (
            domain == known_domain
            and system == known_system
            and keyword.lower() in text
        ):
            return finding_id

    return None


def generate_finding_id(domain, records):
    """Generate the next available ID for a finding domain."""

    if domain not in ("BCDR", "Data Protection"):
        raise ValueError(f"Unsupported finding domain: {domain}")

    prefix = "BCDR" if domain == "BCDR" else "DP"
    highest_number = 0

    for record in records:
        match = re.fullmatch(
            rf"{prefix}-(\d+)",
            record.get("Finding_ID", "").strip()
        )

        if match:
            highest_number = max(
                highest_number,
                int(match.group(1))
            )

    return f"{prefix}-{highest_number + 1:03d}"


def sync_remediation_register(
    bcdr_rows,
    data_protection_rows,
    register_path,
    review_path
):
    """
    Synchronise current audit failures with the remediation register.

    Existing ownership, priority, status and target dates are preserved.
    REVIEW findings are written to a separate review queue.
    """

    register_path = Path(register_path)
    review_path = Path(review_path)

    if not register_path.exists():
        raise FileNotFoundError(
            f"Remediation register not found: {register_path}"
        )

    with open(
        register_path,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file, strict=True)

        if not reader.fieldnames:
            raise ValueError("Remediation register has no headers.")

        missing_fields = set(REGISTER_FIELDS) - set(reader.fieldnames)

        if missing_fields:
            raise ValueError(
                "Remediation register is missing columns: "
                + ", ".join(sorted(missing_fields))
            )

        records = []

        for row in reader:
            row_number = reader.line_num

            if None in row:
                raise ValueError(
                    f"Remediation register row {row_number} contains extra values."
                )

            missing_values = [
                field for field in REGISTER_FIELDS
                if row.get(field) is None
            ]

            if missing_values:
                raise ValueError(
                    f"Remediation register row {row_number} is missing values for columns: "
                    + ", ".join(missing_values)
                )

            records.append(row)

    for record in records:
        for field in REGISTER_FIELDS:
            record[field] = (record.get(field) or "").strip()

    finding_ids = [
        record["Finding_ID"]
        for record in records
        if record["Finding_ID"]
    ]

    if len(finding_ids) != len(set(finding_ids)):
        raise ValueError(
            "Remediation register contains duplicate Finding_ID values."
        )

    existing_ids = {
        record["Finding_ID"] for record in records
    }

    existing_keys = {
        (
            record["Domain"].lower(),
            record["System"].lower(),
            record["Finding"].lower()
        )
        for record in records
    }

    audit_sources = [
        ("BCDR", bcdr_rows or []),
        ("Data Protection", data_protection_rows or []),
    ]
    for domain, evidence_rows in audit_sources:
        for row_number, evidence in enumerate(evidence_rows, start=1):
            if not isinstance(evidence, dict):
                raise ValueError(
                    f"{domain} evidence row {row_number} must be a dictionary."
                )

            raw_status = evidence.get("status")

            if not isinstance(raw_status, str) or not raw_status.strip():
                raise ValueError(
                    f"{domain} evidence row {row_number} has a missing or invalid status."
                )

            status = raw_status.strip().upper()

            if status not in ("PASS", "FAIL", "REVIEW"):
                raise ValueError(
                    f"{domain} evidence row {row_number} has unsupported status: {status}"
                )

            system = (
                evidence.get("asset_name")
                or evidence.get("system_name")
                or ""
            )

            if not isinstance(system, str) or not system.strip():
                raise ValueError(
                    f"{domain} evidence row {row_number} has no valid system name."
                )

            finding = evidence.get("finding")

            if status in ("FAIL", "REVIEW"):
                if not isinstance(finding, str) or not finding.strip():
                    raise ValueError(
                        f"{domain} evidence row {row_number} "
                        "has no valid finding description."
                    )
    review_rows = []
    added_count = 0
    matched_count = 0

    for domain, evidence_rows in audit_sources:
        for evidence in evidence_rows:
            status = (evidence.get("status") or "").strip().upper()
            system = (
                evidence.get("asset_name")
                or evidence.get("system_name")
                or ""
            ).strip()
            finding = (evidence.get("finding") or "").strip()

            if not system or not finding:
                continue

            if status == "REVIEW":
                review_rows.append({
                    "Domain": domain,
                    "System": system,
                    "Status": status,
                    "Finding": finding,
                })
                continue

            if status != "FAIL":
                continue

            known_id = identify_existing_finding(
                domain,
                system,
                finding
            )

            if known_id and known_id in existing_ids:
                matched_record = next(
                    record for record in records
                    if record["Finding_ID"] == known_id
                )

                if (
                    matched_record["Domain"].lower() != domain.lower()
                    or matched_record["System"].lower() != system.lower()
                ):
                    raise ValueError(
                        f"Finding ID {known_id} exists but belongs "
                        "to a different domain or system."
                    )

                matched_count += 1
                continue

            duplicate_key = (
                domain.lower(),
                system.lower(),
                finding.lower()
            )

            if duplicate_key in existing_keys:
                matched_count += 1
                continue

            finding_id = known_id or generate_finding_id(
                domain,
                records
            )

            while finding_id in existing_ids:
                finding_id = generate_finding_id(
                    domain,
                    records
                )

            new_record = {
                "Finding_ID": finding_id,
                "Domain": domain,
                "System": system,
                "Finding": finding,
                "Corrective_Action": (
                    "Pending GRC assessment and assignment of "
                    "corrective action."
                ),
                "Responsible_Owner": "Unassigned",
                "Priority": "Pending Assessment",
                "Status": "Under Review",
                "Target_Date": "",
            }

            records.append(new_record)
            existing_ids.add(finding_id)
            existing_keys.add(duplicate_key)
            added_count += 1

    # Write the register to a temporary file first.
    temporary_path = register_path.with_name(
        register_path.stem + ".tmp" + register_path.suffix
    )

    try:
        with open(
            temporary_path,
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

        temporary_path.replace(register_path)

    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    # Keep REVIEW findings separate from confirmed failures.
    review_path.parent.mkdir(parents=True, exist_ok=True)

    unique_reviews = {}
    for item in review_rows:
        key = (
            item["Domain"].lower(),
            item["System"].lower(),
            item["Finding"].lower()
        )
        unique_reviews[key] = item

    with open(
        review_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=REVIEW_FIELDS
        )
        writer.writeheader()
        writer.writerows(unique_reviews.values())

    print("\nREMEDIATION REGISTER SYNCHRONISATION")
    print("====================================")
    print(f"Existing findings matched: {matched_count}")
    print(f"New failures added: {added_count}")
    print(f"Review items recorded: {len(unique_reviews)}")
    print("Existing manual tracking fields preserved.")
    print("No findings were automatically closed.")

    return {
        "matched": matched_count,
        "added": added_count,
        "review": len(unique_reviews),
    }
