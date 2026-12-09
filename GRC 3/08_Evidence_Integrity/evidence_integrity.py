import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = OUTPUT_DIR / "evidence_integrity_manifest.json"

EVIDENCE_FILES = [
    "01_TPRM_Engine/vendor_risk_register.csv",
    "04_Validation_Evidence/BCDR_Backup_Audit_20261201_065632.csv",
    "04_Validation_Evidence/Data_Protection_Audit_Evidence.csv",
    "05_Control_Mapping/controls_map.yaml",
    "05_Control_Mapping/control_gap_report.md",
    "05_Control_Mapping/control_traceability_matrix.csv",
    "05_Control_Mapping/control_traceability_matrix.md",
    "06_OPA_Rego/grc_policies.rego",
    "06_OPA_Rego/grc_policies_test.rego",
    "06_OPA_Rego/parity_check.py",
    "07_FAIR_Risk_Quantification/fair_monte_carlo.py",
    "07_FAIR_Risk_Quantification/risk_model_assumptions.md",
    "07_FAIR_Risk_Quantification/risk_simulation_results.csv",
    "07_FAIR_Risk_Quantification/loss_exceedance.csv",
    "07_FAIR_Risk_Quantification/loss_exceedance.png",
]


def sha256_file(file_path):
    digest = hashlib.sha256()

    with file_path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def resolve_evidence_path(relative_path):
    candidate = (PROJECT_ROOT / relative_path).resolve()

    try:
        candidate.relative_to(PROJECT_ROOT)
    except ValueError:
        raise ValueError(
            f"Evidence path is outside the project root: {relative_path}"
        )

    return candidate


def generate_manifest():
    records = []

    for relative_path in EVIDENCE_FILES:
        file_path = resolve_evidence_path(relative_path)

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Required evidence file is missing: {relative_path}"
            )

        records.append({
            "path": relative_path,
            "size_bytes": file_path.stat().st_size,
            "sha256": sha256_file(file_path),
        })

    manifest = {
        "manifest_version": 1,
        "hash_algorithm": "SHA-256",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "project_root": str(PROJECT_ROOT),
        "file_count": len(records),
        "files": records,
    }

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=4) + "\n",
        encoding="utf-8",
    )

    print("SHA-256 manifest generated successfully.")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Files recorded: {len(records)}")


def verify_manifest():
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Manifest not found: {MANIFEST_PATH}"
        )

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    if manifest.get("hash_algorithm") != "SHA-256":
        raise ValueError("Unsupported or missing hash algorithm.")

    records = manifest.get("files")

    if not isinstance(records, list):
        raise ValueError("Manifest 'files' entry is not a valid list.")

    if manifest.get("file_count") != len(records):
        raise ValueError("Manifest file_count does not match its records.")

    if len(records) != len(EVIDENCE_FILES):
        raise ValueError(
            f"Expected {len(EVIDENCE_FILES)} evidence records; "
            f"found {len(records)}."
        )

    recorded_paths = [record.get("path") for record in records]

    if len(set(recorded_paths)) != len(recorded_paths):
        raise ValueError("Manifest contains duplicate file paths.")

    if set(recorded_paths) != set(EVIDENCE_FILES):
        raise ValueError(
            "Manifest file list does not match the approved evidence list."
        )

    passed = 0
    failed = 0

    print("===== SHA-256 EVIDENCE VERIFICATION =====")

    for record in records:
        relative_path = record["path"]
        file_path = resolve_evidence_path(relative_path)

        if not file_path.is_file():
            print(f"FAIL - MISSING: {relative_path}")
            failed += 1
            continue

        actual_size = file_path.stat().st_size
        actual_hash = sha256_file(file_path)

        expected_size = record.get("size_bytes")
        expected_hash = record.get("sha256")

        if actual_size == expected_size and actual_hash == expected_hash:
            print(f"PASS - MATCH: {relative_path}")
            passed += 1
        else:
            print(f"FAIL - CHANGED: {relative_path}")
            if actual_size != expected_size:
                print(
                    f"  Size: expected {expected_size}, "
                    f"actual {actual_size}"
                )
            if actual_hash != expected_hash:
                print("  SHA-256 hash does not match the manifest.")
            failed += 1

    print("\n===== VERIFICATION SUMMARY =====")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed:
        print("RESULT: FAIL - Evidence integrity discrepancies detected.")
        return 1

    print("RESULT: PASS - All recorded evidence files match the manifest.")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Generate or verify SHA-256 hashes for selected GRC evidence."
    )
    parser.add_argument(
        "action",
        choices=["generate", "verify"],
        help="Generate a baseline manifest or verify files against it.",
    )

    args = parser.parse_args()

    try:
        if args.action == "generate":
            generate_manifest()
            return 0

        return verify_manifest()

    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
