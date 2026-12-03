# Controls Mapping, Policy-as-Code and Quantified Risk

**Project:** GRC Compliance Automation | **Date:** 3 December 2026
**Repository:** https://github.com/Jonathan-Oluwatobiloba/GRC-Compliance-Automation
**Branch:** `controls-rego-risk`, built on `main` commit `0ab1795`. The terminal output in section 8 is from a local run; see the repository's Actions tab for GitHub results.

## 1. Summary

- **Mapping:** 20 existing checks are traced to ISO/IEC 27001:2022, NDPA 2023 and NIST AI RMF. Most framework items have no check behind them.
- **Rego:** the encryption, cross-border, 3-2-1 and RPO rules are rewritten in OPA. No unexplained differences from Python were found. Two real divergences exist at input edges (section 3.3).
- **Risk (assumed inputs):** across five open findings, the modelled mean annual loss is about **NGN 52 million** and the 95th percentile about **NGN 230 million**. The DataBridge breach scenario dominates. These are not measured figures.
- **Integrity:** 40 evidence files are hashed, and a tampered file is detected.
- **Tests:** 24 new Python tests and 14 Rego tests pass, alongside the 85 existing tests, on Python 3.12.

**Decisions needed**

1. **Which Customer Database RPO is right?** Report section 4.3 and the code say 15 minutes. The *Critical Asset and Recovery Register* in `GRC1/` says 1 hour. Under 1 hour, the 20-minute result passes and risk R3 falls away.
2. **Are the loss ranges in section 4 credible for your organisation?** Someone who knows the business should replace them.

## 2. Control mapping

Source of truth: `05_Controls_Mapping/controls_map.yaml`. The script `generate_traceability.py` checks that every mapped function and finding message still exists in the code, then writes `traceability_matrix.csv`, `traceability_matrix.md` and `gap_report.md`.

**How to read it:** *declared input* means the code evaluates a value someone typed. *Attestation* means it scores a questionnaire answer. Neither verifies the control technically. A mapping means the check **contributes evidence**, not that the requirement is met.

| Check | What it tests | Kind | ISO 27001:2022 | NDPA 2023 | NIST AI RMF |
|---|---|---|---|---|---|
| TPRM-01 | Vendor encrypts sensitive data at rest | declared input | A.5.19, A.8.24 | s.39 | - |
| TPRM-02 | Signed Data Processing Agreement exists | declared input | A.5.20 | s.29 | - |
| TPRM-03 | Nigerian PII/SPD processed abroad has safeguards and TLS | declared input | A.5.14, A.5.34, A.8.24 | s.39, s.41, s.43 | - |
| TPRM-04 | No unapproved cross-border transfer | declared input | A.5.14, A.5.19 | s.41 | - |
| DP-01 | Sensitive data encrypted at rest | declared input | A.8.24 | s.30, s.39 | - |
| DP-02 | Data encrypted in transit | declared input | A.5.14, A.8.24 | s.39 | - |
| DP-03 | Cross-border transfer has documented safeguards | declared input | A.5.14, A.5.34 | s.41, s.43 | - |
| DP-04 | Cross-border transfer has documented approval | declared input | A.5.14 | s.41 | - |
| DP-05 | Nigerian PII/SPD transfer abroad is safeguarded and encrypted | declared input | A.5.14, A.5.34, A.8.24 | s.39, s.41, s.43 | - |
| BCDR-01 | At least 3 backup copies | declared input | A.8.13 | s.39 | - |
| BCDR-02 | At least 2 storage types | declared input | A.8.13 | s.39 | - |
| BCDR-03 | Offline or immutable copy documented | declared input | A.8.13, A.5.29 | s.39 | - |
| BCDR-04 | Actual RPO within planning target | declared input | A.8.13, A.5.30 | s.39 | - |
| AI-01 | Governance questions Q1-Q5 | attestation | A.5.9, A.5.10 | - | GOVERN 1, GOVERN 2, MAP 1 |
| AI-02 | Data privacy questions Q7-Q15 | attestation | A.5.34, A.8.10, A.8.24 | s.25, s.28, s.39, s.41 | MAP 5, MEASURE 2 |
| AI-03 | Training data and model integrity Q16-Q20 | attestation | A.5.32, A.8.32 | s.24 | MAP 4, MEASURE 2 |
| AI-04 | Cybersecurity and prompt injection Q21-Q26 | attestation | A.5.15, A.5.24, A.8.15 | s.39 | MEASURE 2, MANAGE 4 |
| AI-05 | Fairness and human oversight Q27-Q31 | attestation | - | s.37 | MEASURE 2, MAP 5 |
| AI-06 | AI third-party questions Q32-Q36 | attestation | A.5.19, A.5.20, A.5.21 | s.29 | GOVERN 6, MANAGE 3 |
| AI-07 | Critical finding blocks approval; score sets decision | attestation | - | - | MANAGE 1, MEASURE 1 |

### 2.1 Gaps

| Framework | Items | With a check | Gaps |
|---|---|---|---|
| ISO/IEC 27001:2022 Annex A | 93 | 17 | 76 |
| NDPA 2023 | 21 | 9 | 12 |
| NIST AI RMF 1.0 | 19 | 11 | 8 |

The full list is in `05_Controls_Mapping/gap_report.md`.

- **ISO gaps within this project's subject area (20):** A.5.1 Policies for information security; A.5.2 Information security roles and responsibilities; A.5.12 Classification of information; A.5.18 Access rights; A.5.22 Monitoring, review and change management of supplier services; A.5.23 Information security for use of cloud services; A.5.26 Response to information security incidents; A.5.28 Collection of evidence; A.5.31 Legal, statutory, regulatory and contractual requirements; A.5.33 Protection of records; A.5.36 Compliance with policies, rules and standards; A.6.3 Information security awareness, education and training; A.6.8 Information security event reporting; A.8.2 Privileged access rights; A.8.3 Information access restriction; A.8.5 Secure authentication; A.8.11 Data masking; A.8.12 Data leakage prevention; A.8.14 Redundancy of information processing facilities; A.8.16 Monitoring activities. "Subject area" is my judgement, not a Statement of Applicability.
- **NDPA gaps (sections 24 to 44):** s.26 Consent; s.27 Provision of information to the data subject; s.31 Children or persons lacking legal capacity to consent; s.32 Data Protection Officers; s.33 Data protection compliance services; s.34 Rights of a data subject; s.35 Withdrawal of consent; s.36 Right to object; s.38 Data portability; s.40 Personal data breaches; s.42 Adequacy of protection; s.44 Registration of controllers and processors of major importance.
- **NIST AI RMF categories with no check:** GOVERN 3, GOVERN 4, GOVERN 5, MAP 2, MAP 3, MEASURE 3, MEASURE 4, MANAGE 2. All four functions have at least one check.

Scope of the catalogue: all 93 Annex A controls, NDPA sections 24 to 44, and the 19 NIST categories. Titles are short labels. The mappings need review by someone with legal and ISO knowledge.

## 3. Policy-as-code in Rego

### 3.1 Walkthrough

| File | Ports |
|---|---|
| `06_Policy_as_Code/policy/data_protection.rego` | `check_data_encryption`, `check_cross_border_transfer`, `check_nigerian_pii_spd_transfer` |
| `06_Policy_as_Code/policy/backup.rego` | `check_backup_compliance` (3-2-1, offline or immutable, RPO) |

Each Python `if` branch becomes a rule that adds a message to a set:

```rego
sensitive := field("handles_sensitive_data")

encryption contains "FAIL: Sensitive data is not encrypted at rest." if {
	sensitive == true
	field("encryption_at_rest") != true
}
```

- **Missing values fail closed.** `field(name)` is `object.get(input, name, null)`. Without it, a missing key makes a Rego expression undefined and the rule silently does not fire.
- **Strict Booleans.** `!= true` treats the string `"true"` as not true, like Python's `is not True`.
- **One set per Python function.** Two functions can raise the same message; a single set would merge them.
- **Adequacy list as data.** `data.config.approved_adequacy_jurisdictions` defaults to empty.

```rego
findings contains sprintf("FAIL: Actual RPO of %v minutes exceeds the %v-minute target.", [actual, target]) if {
	valid_rpo
	actual > target
}
```

Run: `opa test 06_Policy_as_Code/policy -v` and `python 06_Policy_as_Code/parity_check.py` (OPA 1.23.0, free).

### 3.2 Parity results

| Input set | Cases | Identical | Number format only | Different |
|---|---:|---:|---:|---:|
| Project backup manifest | 8 | 0 | 8 | 0 |
| Data protection CSV and vendor profiles | 9 | 9 | 0 | 0 |
| Edge grid: backup | 9,000 | 9,000 | 0 | 0 |
| Edge grid: data protection, no approved list | 60,480 | 60,480 | 0 | 0 |
| Edge grid: data protection, US approved | 60,480 | 60,480 | 0 | 0 |

The script captures the exact records the auditor builds from your CSV files, so both engines see the same input. Vendor profiles are used only as extra inputs to the data protection rules.

### 3.3 Differences, explained

1. **Number format (all 8 manifest rows).** The CSV loader turns RPO into a float, so Python prints `15.0 minutes`; Rego prints `15 minutes`. The finding and status are the same.
2. **Float copy count.** Given `backup_copies: 3.0` directly, Python fails it as not an integer; Rego passes it, because JSON numbers carry no int or float type. Your CSV path converts counts to integers first, so it is unaffected.
3. **Control character in text.** Python's `strip()` removes U+001F; OPA's `trim_space` does not. An origin of U+001F followed by `Nigeria` is caught by Python and missed by Rego. This is a fail-open case: clean text before evaluation.

Not compared: NaN and infinity (JSON cannot carry them), inputs that would crash Python, and Unicode case-folding variants. Parity covers the inputs tested, not every possible input.

## 4. Quantified risk

> **This is a model with assumed inputs. No number below is measured, benchmarked or sourced from your organisation.**

### 4.1 Method

For each risk, 100,000 simulated years, seed 42, one independent random stream per risk:

1. Draw threat event frequency and vulnerability from PERT distributions; their product is the loss event frequency.
2. Draw the number of events from a Poisson distribution.
3. For each event, add the primary losses; with the stated probability, add the secondary losses.
4. Sum to an annual loss. Report the mean, percentiles and the chance of exceeding each loss level.

The five risks are the only open issues in the vendor register (two vendors) and the BCDR audit (three failures), so no ranking was used to select them. IDs are labels; results show the order by size.

| ID | Risk | Source finding | Applies if |
|---|---|---|---|
| R1 | DataBridge personal-data breach | Vendor register - REJECTED (no encryption at rest, no DPA, unprotected US transfer) | DataBridge is engaged, or already holds data, in its assessed state. |
| R2 | QuickServe late or poor incident handling | Vendor register - CONDITIONAL APPROVAL (incident response rated 2 of 5) | QuickServe is engaged before incident response is improved. |
| R3 | Customer Database restore loses excess data | BCDR finding - actual RPO 20 minutes against 15-minute target | Current 20-minute RPO persists. Figures are the WHOLE restore event, not only the extra 5 minutes. |
| R4 | Security logs destroyed with no immutable copy | BCDR finding - Security Monitoring and Logging has no offline or immutable backup | No immutable or offline copy exists. |
| R5 | Public website unrecoverable with only two copies | BCDR finding - Public Website has 2 backup copies, 3 required | Only two copies are kept. |

### 4.2 Assumptions (all ASSUMED; ranges are minimum / most likely / maximum)

| ID | Threat events / yr | Vulnerability | Primary loss per event (NGN m) | Secondary chance | Secondary loss (NGN m) |
|---|---|---|---|---|---|
| R1 | 0.2/0.8/2 | 0.15/0.35/0.6 | Response and forensics 10/25/80; Notification and customer support 3/10/40 | 50% | Regulatory penalty and legal costs 10/30/200; Lost business 5/40/250 |
| R2 | 0.2/0.6/1.5 | 0.2/0.4/0.7 | Investigation and containment 2/8/30 | 30% | Late-notification regulatory and legal costs 5/15/80 |
| R3 | 0.1/0.3/1 | 0.5/0.8/0.95 | Transaction reconstruction 1/5/20; Downtime and lost revenue 2/8/40 | 15% | Customer remediation and disputes 2/10/50 |
| R4 | 0.1/0.25/0.8 | 0.3/0.5/0.8 | Extended investigation and rebuild 5/15/60 | 35% | Costs from being unable to evidence breach scope 5/25/120 |
| R5 | 0.2/0.5/1.5 | 0.02/0.08/0.2 | Rebuild effort 0.5/2/8 | 20% | Lost enquiries and reputation 0.5/2/10 |

- **R1 frequency:** ASSUMED incidents per year in which an attacker or error reaches the vendor environment.
- **R1 vulnerability:** ASSUMED chance such an incident exposes data; set high because of no at-rest or transit encryption.
- **R2 frequency:** ASSUMED vendor security incidents per year.
- **R2 vulnerability:** ASSUMED chance an incident is handled late enough to cause material loss.
- **R3 frequency:** ASSUMED events per year needing a database restore.
- **R3 vulnerability:** ASSUMED chance the restore loses transactions of business value.
- **R4 frequency:** ASSUMED destructive or ransomware attacks per year.
- **R4 vulnerability:** ASSUMED chance the attack also destroys log backups.
- **R5 frequency:** ASSUMED website data-loss events per year.
- **R5 vulnerability:** ASSUMED chance both copies are unusable at the same time.

Further assumptions: losses are to your organisation as data controller; the horizon is one year; the five risks are independent; inputs do not change during the year. For context only, NDPA section 48 sets the higher maximum penalty for controllers of major importance at the greater of NGN 10 million or 2% of annual gross revenue. I have not assumed your revenue or classification, so the penalty ranges are not tied to that cap.

Edit `07_Quantified_Risk/assumptions.yaml`, then rerun `simulate.py`.

### 4.3 Results (NGN millions)

| Risk | Chance of any loss | **Mean annual loss** | **95th percentile** | 99th percentile |
|---|---|---|---|---|
| R1 DataBridge personal-data breach | 26.9% | 34.89 | 210.16 | 323.89 |
| R2 QuickServe late or poor incident handling | 24.1% | 5.09 | 32.68 | 58.02 |
| R3 Customer Database restore loses excess data | 25.2% | 6.44 | 34.70 | 56.57 |
| R4 Security logs destroyed with no immutable copy | 14.7% | 5.52 | 40.72 | 84.88 |
| R5 Public website unrecoverable with only two copies | 5.4% | 0.19 | 1.14 | 5.09 |
| PORTFOLIO All five (assumed independent) | 66.5% | 52.12 | 229.91 | 346.77 |

![Loss exceedance curves](07_Quantified_Risk/results/loss_exceedance_curve.png)

| Loss at least (NGN m) | R1 | R2 | R3 | R4 | R5 | PORTFOLIO |
|---|---|---|---|---|---|---|
| 1.0 | 26.8% | 24.1% | 25.2% | 14.7% | 5.1% | 66.4% |
| 4.9 | 26.8% | 22.5% | 25.2% | 14.7% | 1.1% | 64.3% |
| 10.4 | 26.8% | 16.5% | 23.4% | 13.6% | 0.0% | 59.9% |
| 24.5 | 26.4% | 7.3% | 10.6% | 8.7% | 0.0% | 46.5% |
| 52.2 | 19.1% | 1.5% | 1.4% | 3.5% | 0.0% | 29.0% |
| 101.5 | 14.2% | 0.0% | 0.0% | 0.4% | 0.0% | 16.8% |
| 197.2 | 6.0% | 0.0% | 0.0% | 0.0% | 0.0% | 7.5% |
| 288.2 | 1.6% | 0.0% | 0.0% | 0.0% | 0.0% | 2.2% |

Full curve: `07_Quantified_Risk/results/loss_exceedance_curve.csv`.

**Reading it**

- The mean is the long-run average. Most years cost nothing for any single risk.
- The 95th percentile is the loss exceeded in 1 year out of 20. It is not a worst case.
- R5 loses anything in only about 5% of years, so its 95th percentile is small and unstable.
- Percentiles do not add up across risks; the portfolio row is simulated, not summed.
- R3 is the cost of a whole restore event, not only the 5 minutes above target.

### 4.4 How far to trust it

- **Random noise is small.** Across seeds 42, 1, 2, 3 and 4 the portfolio mean ranged from 51.6 to 52.1 and its 95th percentile from 228.3 to 229.9.
- **Assumptions matter far more.** Halving every threat frequency gives a portfolio mean of 26.1 and 95th percentile of 160.8. Doubling gives 103.6 and 333.2.
- **Not covered:** the Payment Processing encryption-in-transit failure, rated Critical in your remediation register, comes from the data protection audit and is outside the requested sources. Consider adding it.

## 5. Evidence integrity

`08_Evidence_Integrity/evidence_manifest.sha256` lists a SHA-256 hash for all 40 files under `04_Validation_Evidence`, including subfolders.

```
python 08_Evidence_Integrity/evidence_manifest.py verify
python 08_Evidence_Integrity/evidence_manifest.py verify --expect <recorded manifest hash>
```

**Manifest SHA-256:** `9c8a020cb5ffba59d9173a12315cd7a1f24d774f49509b99d7403e5ca9c28fc5`

**What it proves, and what it does not**

- It detects any change, deletion or addition **since 3 December 2026**, when the manifest was made. It cannot show the files were unaltered between their original audit runs and that date.
- Anyone who can edit the files can also regenerate the manifest. Give the manifest hash above to the auditor outside the repository (email, for example) and check it with `--expect`.
- Running the auditor writes into the evidence folder, so verification will then fail. That is intended: review the change, regenerate, and record the new hash.
- `.gitattributes` stops Git converting line endings in evidence files. On Windows, verify from a **fresh clone**; an older working copy may hold converted files.

## 6. Tests and CI

| Area | New tests |
|---|---:|
| Control mapping | 7 |
| Rego and Python parity | 5 |
| Simulation, including determinism | 6 |
| Evidence manifest | 6 |
| **Total** | **24** |

The workflow keeps your three test steps and adds: dependencies, OPA 1.23.0, Rego format, check and tests, parity, mapping freshness, manifest verification and the new tests. New steps run even if an earlier one fails. Python packages are pinned in `requirements.txt`. All tools are free.

## 7. Findings worth fixing

No existing code, data or evidence was changed. These came up during the work:

1. **TPRM matching is case-sensitive.** With `data_origin_country: "nigeria"`, the DataBridge transfer override disappears. The auditor ignores case; the TPRM engine does not.
2. **Non-sensitive flag skips the Nigerian transfer rule**, even when the data categories include PII.
3. **No Nigerian transfer can pass** while the approved adequacy list is empty; each gets at least a REVIEW.
4. **RPO conflict** between report section 4.3 and the asset register (section 1).
5. **RTO is not checked**, although targets are proposed in section 4.3.
6. **The earlier report's figures are out of date** compared with the current register and README.

The zip first supplied differed from GitHub (an older test file and data CSV). This work uses GitHub throughout.

## 8. Terminal output

Run on a fresh local clone with Python 3.12.3. This is a local replay of the workflow's checks, **not a GitHub Actions run**. Temporary folder paths are shortened to `$SCRATCH`. The final tamper test was run on a throwaway copy.

```text

$ python --version
Python 3.12.3
[exit 0]

$ opa version
Version: 1.23.0
Build Commit: 7c0ba9de299900febb624e46c8255fdf97847b12
Build Timestamp: 2026-11-26T17:33:33Z
Build Hostname: 
Go Version: go1.27.4
Platform: linux/amd64
Rego Version: v1
WebAssembly: available
[exit 0]

$ python -m unittest discover -s 01_TPRM_Engine -p test_*.py
.......................
----------------------------------------------------------------------
Ran 23 tests in 0.005s

OK
[exit 0]

$ python -m unittest discover -s 02_Compliance_Auditor -p test_*.py
..................................
REMEDIATION REGISTER SYNCHRONISATION
====================================
Existing findings matched: 1
New failures added: 0
Review items recorded: 0
Existing manual tracking fields preserved.
No findings were automatically closed.
.........
REMEDIATION REGISTER SYNCHRONISATION
====================================
Existing findings matched: 0
New failures added: 1
Review items recorded: 0
Existing manual tracking fields preserved.
No findings were automatically closed.

REMEDIATION REGISTER SYNCHRONISATION
====================================
Existing findings matched: 1
New failures added: 0
Review items recorded: 0
Existing manual tracking fields preserved.
No findings were automatically closed.
..
REMEDIATION REGISTER SYNCHRONISATION
====================================
Existing findings matched: 0
New failures added: 0
Review items recorded: 0
Existing manual tracking fields preserved.
No findings were automatically closed.
..
REMEDIATION REGISTER SYNCHRONISATION
====================================
Existing findings matched: 0
New failures added: 0
Review items recorded: 1
Existing manual tracking fields preserved.
No findings were automatically closed.
....
----------------------------------------------------------------------
Ran 51 tests in 0.012s

OK
[exit 0]

$ python -m unittest discover -s 03_AI_Governance -p test_*.py
...........
----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
[exit 0]

$ opa fmt --fail --list 06_Policy_as_Code/policy
[exit 0]

$ opa check --strict 06_Policy_as_Code/policy
[exit 0]

$ opa test 06_Policy_as_Code/policy -v
06_Policy_as_Code/policy/data_protection_test.rego:42:
data.grc.data_protection_test.test_empty_record_never_passes: PASS (1.298721ms)

06_Policy_as_Code/policy/backup_test.rego:21:
data.grc.backup_test.test_one_storage_type_fails: PASS (3.477814ms)
06_Policy_as_Code/policy/backup_test.rego:15:
data.grc.backup_test.test_compliant_asset_has_no_failures: PASS (3.238212ms)
06_Policy_as_Code/policy/backup_test.rego:17:
data.grc.backup_test.test_two_copies_fail: PASS (929.091µs)
06_Policy_as_Code/policy/backup_test.rego:25:
data.grc.backup_test.test_no_immutable_copy_fails: PASS (1.017569ms)
06_Policy_as_Code/policy/backup_test.rego:29:
data.grc.backup_test.test_rpo_over_target_fails: PASS (1.003162ms)
06_Policy_as_Code/policy/backup_test.rego:33:
data.grc.backup_test.test_boolean_copy_count_is_invalid: PASS (991.446µs)
06_Policy_as_Code/policy/backup_test.rego:37:
data.grc.backup_test.test_unknown_asset_needs_review: PASS (1.187554ms)

06_Policy_as_Code/policy/data_protection_test.rego:17:
data.grc.data_protection_test.test_unencrypted_at_rest_fails: PASS (1.078947ms)
06_Policy_as_Code/policy/data_protection_test.rego:21:
data.grc.data_protection_test.test_string_true_is_not_true: PASS (673.906µs)
06_Policy_as_Code/policy/data_protection_test.rego:25:
data.grc.data_protection_test.test_missing_safeguards_fail: PASS (808.017µs)
06_Policy_as_Code/policy/data_protection_test.rego:29:
data.grc.data_protection_test.test_empty_adequacy_list_needs_review: PASS (2.169881ms)
06_Policy_as_Code/policy/data_protection_test.rego:38:
data.grc.data_protection_test.test_processing_in_nigeria_raises_nothing: PASS (1.498855ms)
06_Policy_as_Code/policy/data_protection_test.rego:33:
data.grc.data_protection_test.test_approved_destination_passes: PASS (1.733324ms)
--------------------------------------------------------------------------------
PASS: 14/14
[exit 0]

$ python 06_Policy_as_Code/parity_check.py
Suite                                             Cases  Exact  Format  Differ
Project backup manifest                               8      0       8       0
Project data protection CSV + vendor profiles         9      9       0       0
Edge grid: backup                                  9000   9000       0       0
Edge grid: data protection (no approved list)     60480  60480       0       0
Edge grid: data protection (US approved)          60480  60480       0       0

Format = same finding; only '15.0 minutes' (Python) vs '15 minutes' (Rego).

Known differences, probed separately:

* Whole-number float 3.0 as a copy count
  Python rejects a float by type; JSON/Rego numbers have no int/float type. The CSV path converts counts to int first, so the manifest is unaffected.
    python only: FAIL: Backup copies must be a valid non-negative integer.
    rego only  : PASS: At least 3 backup copies maintained.

* Origin country prefixed by control character U+001F
  Python str.strip() removes U+001F; OPA trim_space does not, so Rego does not recognise the origin as Nigeria. Validate or clean text before evaluation.
    python only: FAIL: Nigerian PII/SPD is processed outside Nigeria without documented transfer safeguards.
    python only: FAIL: Nigerian PII/SPD is processed outside Nigeria without encryption in transit.
    python only: REVIEW: Approved adequacy jurisdictions are not configured.

PARITY PASSED
[exit 0]

$ python 05_Controls_Mapping/generate_traceability.py --check
20 checks validated, 78 mappings
ISO/IEC 27001:2022 Annex A: 76 of 93 items have no check
NDPA 2023: 12 of 21 items have no check
NIST AI RMF 1.0: 8 of 19 items have no check
[exit 0]

$ python 07_Quantified_Risk/simulate.py --output $SCRATCH/simcheck
ASSUMED-INPUT MODEL | seed=42 iterations=100000 | NGN millions
Risk        P(loss)     Mean      P95      P99
R1            26.9%    34.89   210.16   323.89
R2            24.1%     5.09    32.68    58.02
R3            25.2%     6.44    34.70    56.57
R4            14.7%     5.52    40.72    84.88
R5             5.4%     0.19     1.14     5.09
PORTFOLIO     66.5%    52.12   229.91   346.77
[exit 0]

$ cmp $SCRATCH/simcheck/risk_summary.csv 07_Quantified_Risk/results/risk_summary.csv
[exit 0]

$ cmp $SCRATCH/simcheck/loss_exceedance_curve.csv 07_Quantified_Risk/results/loss_exceedance_curve.csv
[exit 0]

$ python 08_Evidence_Integrity/evidence_manifest.py verify
EVIDENCE VERIFIED: 40 files unchanged
Manifest SHA-256: 9c8a020cb5ffba59d9173a12315cd7a1f24d774f49509b99d7403e5ca9c28fc5
[exit 0]

$ sha256sum --quiet -c 08_Evidence_Integrity/evidence_manifest.sha256
[exit 0]

$ python -m unittest discover -s tests -v
test_catalogue_sizes (test_controls_map.TestControlsMap.test_catalogue_sizes) ... ok
test_committed_outputs_are_current (test_controls_map.TestControlsMap.test_committed_outputs_are_current) ... ok
test_every_item_is_either_covered_or_a_gap (test_controls_map.TestControlsMap.test_every_item_is_either_covered_or_a_gap) ... ok
test_map_is_valid_against_code_and_catalogue (test_controls_map.TestControlsMap.test_map_is_valid_against_code_and_catalogue) ... ok
test_matrix_csv_includes_every_check (test_controls_map.TestControlsMap.test_matrix_csv_includes_every_check) ... ok
test_removed_code_marker_is_detected (test_controls_map.TestControlsMap.test_removed_code_marker_is_detected) ... ok
test_unknown_framework_item_is_rejected (test_controls_map.TestControlsMap.test_unknown_framework_item_is_rejected) ... ok
test_added_file_is_detected (test_evidence_manifest.TestEvidenceManifest.test_added_file_is_detected) ... ok
test_altered_file_is_detected (test_evidence_manifest.TestEvidenceManifest.test_altered_file_is_detected) ... ok
test_committed_manifest_matches_repository (test_evidence_manifest.TestEvidenceManifest.test_committed_manifest_matches_repository) ... ok
test_deleted_file_is_detected (test_evidence_manifest.TestEvidenceManifest.test_deleted_file_is_detected) ... ok
test_malformed_manifest_is_rejected (test_evidence_manifest.TestEvidenceManifest.test_malformed_manifest_is_rejected) ... ok
test_untouched_evidence_verifies (test_evidence_manifest.TestEvidenceManifest.test_untouched_evidence_verifies) ... ok
test_backup_edge_grid_is_exact (test_rego_parity.TestRegoParity.test_backup_edge_grid_is_exact) ... ok
test_data_edge_sample_is_exact (test_rego_parity.TestRegoParity.test_data_edge_sample_is_exact) ... ok
test_known_differences_still_reproduce (test_rego_parity.TestRegoParity.test_known_differences_still_reproduce) ... ok
test_project_backup_manifest (test_rego_parity.TestRegoParity.test_project_backup_manifest) ... ok
test_project_data_records (test_rego_parity.TestRegoParity.test_project_data_records) ... ok
test_committed_csv_files_are_reproduced (test_simulation.TestSimulation.test_committed_csv_files_are_reproduced) ... ok
test_different_seed_changes_results (test_simulation.TestSimulation.test_different_seed_changes_results) ... ok
test_exceedance_curve_never_rises (test_simulation.TestSimulation.test_exceedance_curve_never_rises) ... ok
test_invalid_range_is_rejected (test_simulation.TestSimulation.test_invalid_range_is_rejected) ... ok
test_means_agree_with_analytic_expectation (test_simulation.TestSimulation.test_means_agree_with_analytic_expectation) ... ok
test_seed_42_is_deterministic (test_simulation.TestSimulation.test_seed_42_is_deterministic) ... ok

----------------------------------------------------------------------
Ran 24 tests in 1.528s

OK
[exit 0]

# Tamper demonstration (on this throwaway clone only)
$ echo tampered >> 04_Validation_Evidence/Data_Protection_Audit_Evidence.csv

$ python 08_Evidence_Integrity/evidence_manifest.py verify
CHANGED: 04_Validation_Evidence/Data_Protection_Audit_Evidence.csv
EVIDENCE VERIFICATION FAILED
[exit 1]

$ git status --short
[exit 0]
```

## Sources

- [Nigeria Data Protection Act 2023](https://ncc.gov.ng/media/801/view): section headings and section 48 amounts
- [NIST AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/): function categories
- ISO/IEC 27001:2022 Annex A control numbers and short titles are from my own knowledge, not checked against a purchased copy of the standard.
