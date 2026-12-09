from pathlib import Path
import os
import shutil
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
AUDITOR_DIR = ROOT / "02_Compliance_Auditor"
POLICY_FILE = ROOT / "06_OPA_Rego" / "grc_policies.rego"
OPA = Path(os.environ.get("OPA_PATH") or shutil.which("opa") or r"C:\Tools\OPA\opa.exe")

sys.path.insert(0, str(AUDITOR_DIR))
import compliance_auditor as auditor

RULES = [
    ("Encryption", "check_data_encryption", "encryption_findings"),
    ("General cross-border", "check_cross_border_transfer", "transfer_findings"),
    ("Backup and RPO", "check_backup_compliance", "backup_findings"),
    ("Nigerian PII/SPD", "check_nigerian_pii_spd_transfer", "nigerian_pii_spd_findings"),
]

cases = []

def add(group, name, data):
    cases.append((group, name, data))

# ENCRYPTION
add("Encryption", "Sensitive data fully protected", {
    "handles_sensitive_data": True,
    "encryption_at_rest": True,
    "encryption_in_transit": True
})
add("Encryption", "Sensitive data missing at-rest encryption", {
    "handles_sensitive_data": True,
    "encryption_at_rest": False,
    "encryption_in_transit": True
})
add("Encryption", "Sensitive data missing transit encryption", {
    "handles_sensitive_data": True,
    "encryption_at_rest": True,
    "encryption_in_transit": False
})
add("Encryption", "Non-sensitive system", {
    "handles_sensitive_data": False,
    "encryption_in_transit": True
})
add("Encryption", "Missing sensitive classification", {
    "encryption_at_rest": True,
    "encryption_in_transit": True
})
add("Encryption", "Invalid sensitive classification", {
    "handles_sensitive_data": "true",
    "encryption_in_transit": False
})

# GENERAL CROSS-BORDER TRANSFER
add("General cross-border", "No transfer", {
    "cross_border_transfer": False
})
add("General cross-border", "Transfer fully approved", {
    "cross_border_transfer": True,
    "transfer_safeguards_documented": True,
    "transfer_approved": True
})
add("General cross-border", "Missing safeguards", {
    "cross_border_transfer": True,
    "transfer_safeguards_documented": False,
    "transfer_approved": True
})
add("General cross-border", "Missing approval", {
    "cross_border_transfer": True,
    "transfer_safeguards_documented": True,
    "transfer_approved": False
})
add("General cross-border", "Both controls missing", {
    "cross_border_transfer": True
})
add("General cross-border", "Invalid transfer classification", {
    "cross_border_transfer": "yes"
})

# BACKUP AND RPO
backup_base = {
    "backup_copies": 3,
    "storage_types": 2,
    "offline_or_immutable_backup": True,
    "asset_name": "Customer Database",
    "actual_rpo_minutes": 15
}

add("Backup and RPO", "Fully compliant backup", dict(backup_base))
add("Backup and RPO", "Insufficient backup copies", {
    **backup_base, "backup_copies": 2
})
add("Backup and RPO", "Insufficient storage types", {
    **backup_base, "storage_types": 1
})
add("Backup and RPO", "Missing offline backup", {
    **backup_base, "offline_or_immutable_backup": False
})
add("Backup and RPO", "Missing backup copy evidence", {
    **backup_base, "backup_copies": None
})
add("Backup and RPO", "Boolean backup copies", {
    **backup_base, "backup_copies": True
})
add("Backup and RPO", "Negative RPO", {
    **backup_base, "actual_rpo_minutes": -1
})
add("Backup and RPO", "RPO exceeds target", {
    **backup_base, "actual_rpo_minutes": 16
})
add("Backup and RPO", "RPO exactly at target", {
    **backup_base, "actual_rpo_minutes": 15
})
add("Backup and RPO", "Unknown asset", {
    **backup_base, "asset_name": "Unregistered System"
})
add("Backup and RPO", "Missing RPO evidence", {
    **backup_base, "actual_rpo_minutes": None
})
add("Backup and RPO", "Fractional RPO", {
    **backup_base, "actual_rpo_minutes": 15.5
})

# NIGERIAN PII/SPD TRANSFER
nigeria_base = {
    "handles_sensitive_data": True,
    "data_origin_country": "Nigeria",
    "data_categories": ["PII"],
    "processing_country": "United Kingdom",
    "transfer_safeguards_documented": True,
    "encryption_in_transit": True
}

add("Nigerian PII/SPD", "Foreign PII processing with controls", dict(nigeria_base))
add("Nigerian PII/SPD", "Foreign SPD processing", {
    **nigeria_base, "data_categories": ["SPD"]
})
add("Nigerian PII/SPD", "Domestic processing", {
    **nigeria_base, "processing_country": "Nigeria"
})
add("Nigerian PII/SPD", "Non-Nigerian data origin", {
    **nigeria_base, "data_origin_country": "Ghana"
})
add("Nigerian PII/SPD", "Non-PII/SPD category", {
    **nigeria_base, "data_categories": ["PUBLIC"]
})
add("Nigerian PII/SPD", "Missing data origin", {
    **nigeria_base, "data_origin_country": None
})
add("Nigerian PII/SPD", "Missing categories", {
    **nigeria_base, "data_categories": None
})
add("Nigerian PII/SPD", "Invalid category entry", {
    **nigeria_base, "data_categories": ["PII", None]
})
add("Nigerian PII/SPD", "Missing processing country", {
    **nigeria_base, "processing_country": None
})
add("Nigerian PII/SPD", "Missing transfer safeguards", {
    **nigeria_base, "transfer_safeguards_documented": False
})
add("Nigerian PII/SPD", "Missing transit encryption", {
    **nigeria_base, "encryption_in_transit": False
})
add("Nigerian PII/SPD", "Non-sensitive classification", {
    **nigeria_base, "handles_sensitive_data": False
})

def run_opa(query, data):
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.json"
        input_file.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8"
        )

        command = [
            str(OPA),
            "eval",
            "--format=json",
            "--input", str(input_file),
            "-d", str(POLICY_FILE),
            query
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"OPA command failed.\n"
                f"Query: {query}\n"
                f"Error: {result.stderr}\n"
                f"Output: {result.stdout}"
            )

        payload = json.loads(result.stdout)
        results = payload.get("result", [])

        if not results:
            return []

        expressions = results[0].get("expressions", [])
        if not expressions:
            return []

        value = expressions[0].get("value", [])
        if value is None:
            return []

        return sorted(value)

def main():
    print("GRC PYTHON-OPA PARITY CHECK")
    print("=" * 55)

    if not OPA.is_file():
        print(f"ERROR: OPA executable not found: {OPA}")
        return 2

    if not POLICY_FILE.is_file():
        print(f"ERROR: Rego policy not found: {POLICY_FILE}")
        return 2

    if len(auditor.AUDIT_RESULTS) != 0:
        print("ERROR: Auditor import unexpectedly populated AUDIT_RESULTS.")
        return 2

    passed = 0
    failed = 0
    group_counts = {}

    for group, name, data in cases:
        python_function_name = next(
            function_name
            for label, function_name, _ in RULES
            if label == group
        )
        rego_rule = next(
            rule_name
            for label, _, rule_name in RULES
            if label == group
        )

        python_function = getattr(auditor, python_function_name)

        python_findings = sorted(python_function(data))
        opa_findings = run_opa(
            f"data.grc.policies.{rego_rule}",
            data
        )

        group_counts.setdefault(group, {"passed": 0, "failed": 0})

        if python_findings == opa_findings:
            passed += 1
            group_counts[group]["passed"] += 1
            print(f"PASS: {group} - {name}")
        else:
            failed += 1
            group_counts[group]["failed"] += 1
            print(f"FAIL: {group} - {name}")
            print("  Input:", json.dumps(data, ensure_ascii=False))
            print("  Python:", json.dumps(python_findings, ensure_ascii=False))
            print("  OPA:   ", json.dumps(opa_findings, ensure_ascii=False))

    print("\n===== PARITY SUMMARY =====")
    for group, counts in group_counts.items():
        print(
            f"{group}: "
            f"{counts['passed']} matched, "
            f"{counts['failed']} mismatched"
        )

    print(f"\nTotal cases: {len(cases)}")
    print(f"Matched: {passed}")
    print(f"Mismatched: {failed}")

    if failed == 0:
        print("\nPYTHON-OPA PARITY: PASS")
        return 0

    print("\nPYTHON-OPA PARITY: FAIL")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
