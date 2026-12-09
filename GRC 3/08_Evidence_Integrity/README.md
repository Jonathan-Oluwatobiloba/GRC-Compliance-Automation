# SHA-256 Evidence Integrity

## 1. Purpose

This component establishes a SHA-256 baseline for selected GRC project evidence and provides a verification process to detect missing or modified files.

It uses Python's standard library and does not require third-party packages.

## 2. Files

- `evidence_integrity.py` — generates the baseline manifest and verifies evidence files.
- `evidence_integrity_manifest.json` — records the SHA-256 hash and file size of each selected evidence file.
- `README.md` — documents the process, scope, usage, and validation.

## 3. Evidence scope

The manifest records these 15 files:

1. `01_TPRM_Engine/vendor_risk_register.csv`
2. `04_Validation_Evidence/BCDR_Backup_Audit_20261201_065632.csv`
3. `04_Validation_Evidence/Data_Protection_Audit_Evidence.csv`
4. `05_Control_Mapping/controls_map.yaml`
5. `05_Control_Mapping/control_gap_report.md`
6. `05_Control_Mapping/control_traceability_matrix.csv`
7. `05_Control_Mapping/control_traceability_matrix.md`
8. `06_OPA_Rego/grc_policies.rego`
9. `06_OPA_Rego/grc_policies_test.rego`
10. `06_OPA_Rego/parity_check.py`
11. `07_FAIR_Risk_Quantification/fair_monte_carlo.py`
12. `07_FAIR_Risk_Quantification/risk_model_assumptions.md`
13. `07_FAIR_Risk_Quantification/risk_simulation_results.csv`
14. `07_FAIR_Risk_Quantification/loss_exceedance.csv`
15. `07_FAIR_Risk_Quantification/loss_exceedance.png`

Temporary files, Python cache files, unrelated historical test fixtures, and unselected historical evidence snapshots are excluded.

The manifest does not hash itself. The README is also outside the manifest's evidence list.

## 4. How it works

The script uses SHA-256 to calculate a digest for each selected file. It records:

- Relative evidence file path
- File size in bytes
- SHA-256 digest
- Manifest version
- Hash algorithm
- UTC generation timestamp

During verification, the script recalculates each file's size and SHA-256 digest and compares both values with the manifest.

A missing file or a mismatch is reported as a failure.

## 5. Usage

Run commands from the GRC project root:

Generate or refresh the baseline manifest:

```powershell
python ".\08_Evidence_Integrity\evidence_integrity.py" generate
```

Verify evidence against the existing manifest:

```powershell
python ".\08_Evidence_Integrity\evidence_integrity.py" verify
```

A successful verification reports all 15 files as matching and returns exit code 0. A verification failure returns a non-zero exit code.

Regenerate the manifest only when an intentional, reviewed change to the selected evidence should establish a new baseline. Do not regenerate it merely to make an unexplained mismatch disappear.

## 6. Validation results

The completed validation checks recorded:

- Python syntax check: PASS.
- Manifest generation: PASS; 15 evidence records.
- Manifest structure: PASS; version 1, SHA-256, 15 records, no duplicate paths.
- Evidence verification: PASS; 15 matched, 0 failed.
- Controlled tamper-detection test: PASS; an untouched temporary copy matched the baseline, while a deliberately altered temporary copy produced a different hash.
- Original evidence files were not modified during the tamper-detection test.
- Temporary tamper-test copy was removed after testing.

## 7. Security considerations and limitations

SHA-256 provides a way to detect content changes when compared with a trusted baseline. It does not prove that the original evidence is truthful, authentic, or compliant.

The manifest is itself a critical reference. If an attacker can modify both the evidence and its manifest, the comparison may no longer reveal the change. Store or protect the manifest separately using appropriate access controls, restricted write permissions, or a trusted version-controlled record.

A successful hash verification confirms that the selected files match the recorded baseline; it does not replace evidence review, access control, backup, or audit procedures.
