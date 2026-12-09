# CONTINUOUS COMPLIANCE-AS-CODE & AI REGULATORY GOVERNANCE

## Project Report

**Project:** GRC Automation and AI Regulatory Governance  
**Prepared:** 19 November 2026
**Task 3 Update:** 9 December 2026
**Project Folder:** GRC_Compliance_Automation

---

## 1. EXECUTIVE SUMMARY

This report documents the implementation and validation of the GRC Automation and AI Regulatory Governance project. The project combines third-party risk management, compliance-as-code, enterprise AI governance, remediation tracking and evidence-based validation.

The original GRC capabilities have been extended through Task 3 with regulatory control mapping, OPA/Rego policy implementation, Python–OPA parity testing, FAIR-style risk quantification, SHA-256 evidence integrity and expanded automated testing.

### Key operational results

**Third-Party Risk Management**
- SecureCloud: 88/100 — Approved.
- DataBridge: 84/100 — Rejected due to critical control issues, including missing encryption at rest and missing signed DPA evidence.
- QuickServe: 68/100 — Conditional.

**Data Protection**
- 22 findings recorded: 6 PASS, 12 FAIL and 4 REVIEW.
- Findings cover encryption, cross-border transfer safeguards, approvals and relevant personal-data processing controls.

**Business Continuity and Disaster Recovery**
- 8 assets assessed across 32 audit records.
- 29 PASS and 3 FAIL.
- Outstanding failures concern Customer Database RPO, offline/immutable backup for Security Monitoring and Logging, and the Public Website backup-copy requirement.

**Remediation**
- 14 findings are recorded: 7 Open and 7 Under Review.
- Six Open findings are Critical or High priority.
- Seven Open findings are overdue as at 9 December 2026.

### Task 3 implementation results

- 13 regulatory control mappings produced across ISO/IEC 27001:2022 Annex A, NDPA 2023 and NIST AI RMF 1.0.
- OPA/Rego policy tests: 41/41 passed.
- Python–OPA parity checks: 36/36 matched, with zero mismatches.
- FAIR-style Monte Carlo simulation: 10,000 iterations, fixed seed 42 and five selected risk scenarios.
- Evidence integrity: all 15 manifest-listed evidence files verified successfully.
- Python regression testing: 102/102 tests passed across the five test areas.
- GitHub Actions workflow extended locally to include the additional Python, OPA and parity validations.

The FAIR outputs are model-based estimates derived from documented illustrative assumptions. They are not confirmed financial losses or historical incident probabilities. The project uses demonstration and assessment evidence; results should not be interpreted as proof of organisation-wide regulatory compliance.

The updated GitHub Actions workflow has not yet been pushed to the remote repository or executed by GitHub Actions. Local validation results are therefore distinguished from remote CI results.

## 2. PROJECT OBJECTIVES

The objectives were to:

- Operationalise a weighted third-party risk assessment methodology.
- Enforce critical security and privacy requirements through automated rules.
- Test backup resilience against 3-2-1, Recovery Point Objective (RPO) and Recovery Time Objective (RTO) requirements.
- Identify encryption and cross-border data protection gaps.
- Establish governance requirements for generative AI, large language models and autonomous AI agents.
- Generate audit evidence and track corrective actions.

## 3. SYSTEM ARCHITECTURE

The project is organised into functional components covering risk assessment, compliance auditing, AI governance, evidence, control mapping, policy evaluation, risk quantification and evidence integrity.

### 3.1 Third-Party Risk Management Engine

`01_TPRM_Engine` contains the vendor risk engine, vendor profiles, vendor risk register and related validation artefacts. It applies weighted assessment criteria and critical-risk overrides to support vendor decisions.

### 3.2 Compliance-as-Code Auditor

`02_Compliance_Auditor` contains the Python compliance auditor and its tests. It evaluates relevant data-protection and business-continuity controls, records findings and supports remediation tracking.

### 3.3 AI Governance

`03_AI_Governance` contains the enterprise AI governance policy, AI risk assessment questionnaire and AI privacy and acceptable-use controls, together with the AI risk-scoring implementation.

### 3.4 Validation Evidence

`04_Validation_Evidence` contains audit exports, vendor evidence, backup and data-protection results, remediation records, summaries and supporting validation artefacts.

### 3.5 Regulatory Control Mapping

`05_Control_Mapping` contains:
- `controls_map.yaml` — structured control mapping.
- `control_gap_report.md` — mapping gaps and automation limitations.
- `control_traceability_matrix.csv` and `control_traceability_matrix.md` — control traceability outputs.
- `generate_control_matrix.py` — matrix-generation utility.

The mapping covers 13 project controls across ISO/IEC 27001:2022 Annex A, NDPA 2023 and NIST AI RMF 1.0.

### 3.6 OPA/Rego Policy Layer

`06_OPA_Rego` contains the Rego policy implementation, policy tests and `parity_check.py`. This layer provides policy evaluation alongside the Python compliance logic and supports comparison of corresponding results.

### 3.7 FAIR Risk Quantification

`07_FAIR_Risk_Quantification` contains the Monte Carlo simulation, documented model assumptions, risk summary results, loss-exceedance data, chart and automated tests.

### 3.8 Evidence Integrity

`08_Evidence_Integrity` contains the SHA-256 evidence-integrity utility, evidence manifest, usage documentation and automated tests. It supports verification that selected evidence files match their recorded hashes.

### 3.9 Continuous Integration

`.github/workflows/grc-validation.yml` contains the GitHub Actions workflow. The locally updated workflow includes Python regression suites, OPA syntax and policy tests, and Python–OPA parity validation. Remote execution remains pending authorised publication of the changes.

## 4. AUTOMATED THIRD-PARTY RISK MANAGEMENT

### 4.1 Risk Assessment Methodology

The Third-Party Risk Management (TPRM) engine evaluates vendors across eight security and governance domains. The assessment uses a rating scale of 0–5, with higher ratings representing stronger control implementation and supporting evidence.

| Assessment domain | Weight |
|---|---:|
| SOC 2 | 15% |
| Encryption | 15% |
| Data Handling | 20% |
| Incident Response | 15% |
| Identity and Access | 10% |
| Business Continuity | 10% |
| Subcontractor Management | 5% |
| Legal and Regulatory | 10% |
| **Total** | **100%** |

The weighted contribution for each domain is calculated as:

**Weighted contribution = (Assessment rating ÷ 5) × Control weight**

The final vendor score is the sum of the weighted contributions, expressed as a score out of 100.

The risk thresholds are:
- **Low Risk:** 80–100
- **Medium Risk:** 60–79.99
- **High Risk:** Below 60

These thresholds, the rating scale and the scoring methodology are defined in Sections 2.3–2.5 of the Enterprise GRC Governance Report.

### 4.2 TPRM Engine Processing and Technical Logic

The engine, implemented in `01_TPRM_Engine/tprm_risk_engine.py`, processes vendor assessments through the following stages:

1. **Vendor data loading:** `load_vendor_assessment()` reads an individual vendor profile, while `load_all_vendor_assessments()` loads the available vendor profiles from the input directory.
2. **Weighted scoring:** `calculate_weighted_score()` validates the assessment ratings and calculates the overall score. `calculate_weighted_breakdown()` records each domain's rating, weight and weighted contribution.
3. **Critical-risk evaluation:** `check_critical_overrides()` checks mandatory critical-risk fields and evaluates encryption at rest, DPA status and cross-border transfer risks.
4. **Risk classification:** `classify_vendor()` applies the critical-risk override before considering the numerical score. Any critical override results in HIGH RISK and REJECTED, irrespective of the score.
5. **Remediation planning:** `generate_remediation_plan()` identifies corrective actions associated with vendor risks.
6. **Assessment processing and reporting:** `process_vendor()` coordinates the assessment, while `export_vendor_register()` and `generate_audit_summary()` produce the assessment outputs. The `main()` function coordinates execution.

Critical-risk fields must contain actual Boolean values. Missing fields or invalid values raise an error instead of silently bypassing the checks.

The engine also evaluates Nigerian PII and Sensitive Personal Data (SPD) processing outside the configured approved adequacy jurisdictions. Where applicable, it checks the destination country, data classification, documented transfer safeguards and encryption in transit. The approved-jurisdiction list remains subject to legal confirmation and is not assumed to contain approved foreign jurisdictions.

### 4.3 Critical-Risk Override Rules

The engine applies critical overrides when any of the following conditions is identified:

- Sensitive data is not encrypted at rest.
- A signed Data Processing Agreement (DPA) is missing.
- Nigerian PII/SPD is processed outside approved adequacy jurisdictions without the required documented transfer safeguards or encryption in transit.
- An explicitly unapproved cross-border transfer is detected.

A critical override takes precedence over the weighted score. This prevents a favourable numerical score from concealing serious privacy, security or contractual weaknesses.

### 4.4 Vendor Validation Results

| Vendor | Score | Risk classification | Decision |
|---|---:|---|---|
| SecureCloud Demonstration Ltd | 88/100 | Low | Approved |
| DataBridge Demonstration Ltd | 84/100 | High | Rejected |
| QuickServe Demonstration Ltd | 68/100 | Medium | Conditional Approval |

**Validation interpretation:**

- SecureCloud Demonstration Ltd achieved 88/100 and was approved without a critical override.
- DataBridge Demonstration Ltd achieved 84/100 but was rejected because critical controls failed, including encryption at rest and the signed DPA requirement.
- QuickServe Demonstration Ltd achieved 68/100 and received conditional approval with remediation requirements.

These demonstration results show that critical security and privacy failures take precedence over a favourable numerical score. The vendor register and audit summary provide the corresponding assessment outputs.

## 5. COMPLIANCE-AS-CODE POLICY GUARDRAILS

The compliance auditor implements Python-based rules to evaluate sample organisational control data.

### 5.1 Data Protection and Cross-Border Transfers

The data protection checks assess:

- Encryption at rest.
- Encryption in transit.
- Cross-border data transfers.
- Approval and documented safeguards for applicable transfers.
- Protection of Nigerian personal data and sensitive personal data.

The rules are intended to support the organisation's obligations under the Nigeria Data Protection Act (NDPA) 2023 and GDPR where applicable.

### 5.2 Data Protection Validation Results

The current `Data_Protection_Audit_Evidence.csv` export contains 22 findings:

| Result | Count |
|---|---:|
| PASS | 6 |
| FAIL | 12 |
| REVIEW | 4 |
| **Total** | **22** |

The findings cover data-protection control areas including encryption at rest, encryption in transit, cross-border transfer safeguards, transfer approvals and the handling of Nigerian personal data and sensitive personal data where applicable.

The results indicate that several controls require remediation or further assessment. REVIEW findings should not be treated as passed controls, and unresolved findings should remain visible in the remediation process.

DataBridge-related findings are represented in the remediation register as pending assessment or under review where the available evidence does not support a final closure decision.

### 5.3 BCDR 3-2-1 and RPO Validation

The backup compliance rule evaluates:

- At least three backup copies.
- At least two different storage types.
- At least one offline or immutable backup.
- Whether actual RPO values meet the applicable system targets.

The demonstration uses a 15-minute RPO target for relevant critical systems, including Identity and Financial databases.

The audit assessed eight assets and generated 32 findings.

| Result | Count |
|---|---:|
| PASS | 29 |
| FAIL | 3 |
| **Total** | **32** |

Three identified failures were:

1. Customer Database: actual RPO of 20 minutes against a 15-minute target.
2. Security Monitoring and Logging: no offline or immutable backup documented.
3. Public Website: fewer than three backup copies documented.

The latest recorded BCDR export is `BCDR_Backup_Audit_20261201_065632.csv`.

### 5.4 Remediation Tracking

The remediation register `04_Validation_Evidence/GRC_Remediation_Register.csv` contains 14 findings.

**Current status**

| Status | Count |
|---|---:|
| Open | 7 |
| Under Review | 7 |
| **Total** | **14** |

**Priority classification**

| Priority | Count |
|---|---:|
| Critical | 1 |
| High | 5 |
| Medium | 1 |
| Review | 1 |
| Pending Assessment | 6 |
| **Total** | **14** |

There are six Open Critical/High findings. As at 9 December 2026, all seven Open findings have passed their recorded target dates:

- BCDR-001 — Customer Database RPO.
- BCDR-002 — Security Monitoring and Logging offline/immutable backup.
- BCDR-003 — Public Website backup-copy requirement.
- DP-001 — Payment Processing encryption in transit.
- DP-002 — Employee Records encryption at rest.
- DP-003 and DP-004 — Cloud Analytics transfer safeguards and approval.

The six Pending Assessment items relate to DataBridge demonstration-system findings and remain subject to evidence review. Under Review does not mean remediated or approved.

Target dates are tracking dates in the project register and should not be interpreted as confirmed organisational commitments. Findings should only be closed when appropriate corrective-action evidence has been reviewed.

## 6. ENTERPRISE AI GOVERNANCE

Three governance documents were prepared to establish responsible AI use and risk management.

### 6.1 Enterprise AI Governance Policy

The policy establishes:

- AI governance responsibilities and accountability.
- AI system inventory and approval.
- AI risk assessment and classification.
- NIST AI Risk Management Framework (AI RMF 1.0) alignment.
- Govern, Map, Measure and Manage control mapping.
- Privacy and security requirements.
- Human oversight and output validation.
- Third-party AI governance.
- Monitoring, incident management and policy review.

### 6.2 AI Risk Assessment Questionnaire

The questionnaire supports structured evaluation of AI systems.

Its assessment areas include:

- System purpose and governance.
- Data privacy.
- Training data provenance and model integrity.
- Cybersecurity and prompt injection.
- Fairness, accuracy and human oversight.
- Third-party AI provider risk.
- Risk classification, evidence and remediation.

It also addresses prompt injection defences, output logging, human review and approval.

### 6.3 AI Privacy and Acceptable-Use Controls

The acceptable-use controls establish restrictions on the disclosure of personal, sensitive and confidential information to AI services.

Key safeguards include:

- No unauthorised submission of customer PII or sensitive personal data to external AI services.
- Appropriate vendor assessment and contractual privacy safeguards.
- Data minimisation and anonymisation where appropriate.
- Verification of AI-generated information.
- Human approval for consequential decisions.
- Least-privilege access for autonomous agents.
- Restrictions on high-impact or irreversible agent actions.
- Activity logging, monitoring and the ability to suspend unsafe agents.

The policies support alignment with NDPA requirements and NIST AI RMF 1.0.

## 7. VALIDATION AND TESTING APPROACH

Validation was performed locally using the project Python environment and OPA 1.23.0. The following results represent the latest recorded local validation.

### 7.1 Python Regression Tests

| Test area | Tests | Result |
|---|---:|---|
| TPRM Engine | 23 | PASS |
| Compliance Auditor and Remediation Sync | 51 | PASS |
| AI Governance | 11 | PASS |
| FAIR Risk Quantification | 8 | PASS |
| Evidence Integrity | 9 | PASS |
| **Total** | **102** | **ALL PASS** |

The 17 additional tests comprise eight FAIR tests and nine evidence-integrity tests.

### 7.2 OPA/Rego Validation

- OPA policy syntax check: `opa check 06_OPA_Rego/grc_policies.rego` — passed.
- OPA policy tests: `opa test 06_OPA_Rego -v` — 41/41 passed.
- Python–OPA parity: 36/36 checks matched, with zero mismatches.

### 7.3 FAIR Simulation Validation

The FAIR-style Monte Carlo implementation was executed with 10,000 iterations, fixed random seed 42 and five selected risk scenarios. The implementation generated the risk summary results, loss-exceedance CSV and PNG chart. The assumptions are documented separately and are illustrative rather than verified historical loss data.

### 7.4 Evidence Integrity Validation

The SHA-256 verification process checked 15 manifest-listed evidence files. The recorded validation result was 15 PASS and 0 FAIL. A controlled tamper test using a temporary copy confirmed that a modified file produces a hash mismatch; the original evidence files were not modified.

### 7.5 GitHub Actions Integration Status

The workflow at `.github/workflows/grc-validation.yml` has been updated locally to run the five Python test areas, OPA syntax validation, OPA policy tests and Python–OPA parity checks.

The local workflow structure and required paths were inspected, and `git diff --check` reported no whitespace errors. An independent YAML parser was not available during the local review. The updated workflow has not been pushed to GitHub and has not yet been executed remotely. Therefore, successful local validation must not be represented as a successful GitHub Actions run.

## 8. EVIDENCE AND PROJECT OUTPUTS

The repository contains the following principal evidence and Task 3 deliverables.

### 8.1 Existing GRC Evidence

- `01_TPRM_Engine/vendor_risk_register.csv` — vendor assessment register.
- `04_Validation_Evidence/BCDR_Backup_Audit_20261201_065632.csv` — current BCDR validation export.
- `04_Validation_Evidence/Data_Protection_Audit_Evidence.csv` — data-protection validation findings.
- `04_Validation_Evidence/GRC_Remediation_Register.csv` — remediation register.
- `04_Validation_Evidence/Remediation_Tracking_Summary.txt` — remediation summary.
- Supporting vendor profiles, audit summaries, evidence exports and validation artefacts.

### 8.2 Regulatory Control Mapping

- `05_Control_Mapping/controls_map.yaml`
- `05_Control_Mapping/control_gap_report.md`
- `05_Control_Mapping/control_traceability_matrix.csv`
- `05_Control_Mapping/control_traceability_matrix.md`
- `05_Control_Mapping/generate_control_matrix.py`

### 8.3 OPA/Rego and Parity

- `06_OPA_Rego/grc_policies.rego`
- `06_OPA_Rego/grc_policies_test.rego`
- `06_OPA_Rego/parity_check.py`

### 8.4 FAIR Risk Quantification

- `07_FAIR_Risk_Quantification/fair_monte_carlo.py`
- `07_FAIR_Risk_Quantification/risk_model_assumptions.md`
- `07_FAIR_Risk_Quantification/risk_simulation_results.csv`
- `07_FAIR_Risk_Quantification/loss_exceedance.csv`
- `07_FAIR_Risk_Quantification/loss_exceedance.png`
- `07_FAIR_Risk_Quantification/test_fair_monte_carlo.py`

### 8.5 Evidence Integrity

- `08_Evidence_Integrity/evidence_integrity.py`
- `08_Evidence_Integrity/evidence_integrity_manifest.json`
- `08_Evidence_Integrity/README.md`
- `08_Evidence_Integrity/test_evidence_integrity.py`

The evidence-integrity manifest records SHA-256 hashes for 15 selected evidence files. The manifest itself is excluded from its own hash list to avoid circular verification. It must be protected separately because a party able to alter both an evidence file and its manifest entry could otherwise replace the recorded hash.

## 9. LIMITATIONS AND FURTHER IMPROVEMENTS

1. **Demonstration evidence:** Vendor and audit datasets are project demonstration or assessment evidence. They do not establish that every organisational system has been assessed.

2. **Regulatory mapping:** The 13 mapped controls provide traceability for the selected project controls. They are not a complete certification or framework-wide legal compliance assessment.

3. **Legal confirmation of transfer jurisdictions:** The approved adequacy-jurisdiction list remains empty pending formal legal confirmation. Transfer decisions must not assume a jurisdiction is approved without that confirmation and the required safeguards.

4. **RTO and BIA:** RTO enforcement remains pending Business Impact Analysis approval. Existing RPO checks do not establish that RTO requirements have been approved or met.

5. **FAIR assumptions:** The Monte Carlo model uses documented illustrative assumptions for event frequency, vulnerability and loss magnitude. Outputs are scenario estimates, not confirmed financial exposure, actuarial forecasts or historical incident probabilities.

6. **Evidence integrity:** SHA-256 checks detect changes relative to the recorded manifest. They do not independently establish evidence authenticity or protect a manifest that can be altered by an unauthorised party. The manifest should be stored and access-controlled separately.

7. **Policy implementation:** OPA/Rego policies have been implemented and tested, with 41 policy tests passing and 36 Python–OPA parity checks matching. Legal and business owners must still confirm policy assumptions and control applicability.

8. **Continuous integration:** The GitHub Actions workflow has been extended and checked locally. Remote GitHub Actions execution remains pending authorised publication of the workflow and Task 3 files.

9. **Operational deployment:** Production adoption requires ownership, access control, approved operating procedures, monitoring, evidence retention and formal acceptance by the relevant business, security, privacy and legal stakeholders.

## 10. CONCLUSION

The GRC Automation and AI Regulatory Governance project has established an integrated foundation for vendor risk assessment, compliance validation, AI governance, remediation tracking and evidence-based control monitoring.

Task 3 extends this foundation through 13 regulatory control mappings, OPA/Rego policy evaluation, Python–OPA parity validation, FAIR-style Monte Carlo risk quantification, SHA-256 evidence integrity and 17 additional automated tests.

The latest local validation recorded 102/102 Python tests passing, 41/41 OPA tests passing, 36/36 Python–OPA parity checks matching and 15/15 evidence-integrity manifest entries passing.

The project also retains visibility of unresolved data-protection, BCDR and vendor findings rather than treating review or pending-assessment items as closed. Legal confirmation of transfer jurisdictions, BIA approval for RTO enforcement, protection of the evidence manifest and review of illustrative FAIR assumptions remain important limitations.

The updated CI workflow is prepared locally, but remote GitHub publication and execution remain outstanding. Final completion therefore depends on report and repository quality assurance, followed by authorised publication and verification of the remote workflow.

---

**End of Project Report**

---

# APPENDIX A: COMPLETE ENTERPRISE AI GOVERNANCE POLICY

# ENTERPRISE AI GOVERNANCE POLICY



**Document Classification:** Internal — Governance and Compliance

**Policy Owner:** Lead GRC \& Compliance Analyst

**Version:** 1.0

**Status:** Draft for Management Review

**Review Frequency:** Annually or following significant regulatory or technological changes



\---



## 1\. PURPOSE



This policy establishes an enterprise-wide framework for the responsible, secure, transparent and lawful adoption and use of Artificial Intelligence (AI).



It defines governance responsibilities, risk management requirements, privacy safeguards, human oversight obligations and monitoring controls for AI systems used in organisational operations.



The objective is to ensure that AI technologies support business objectives without introducing unacceptable legal, ethical, operational, privacy or cybersecurity risks.



## 2\. SCOPE



This policy applies to:



\- Employees, contractors, consultants and approved third-party service providers.

\- AI applications developed internally or acquired from external vendors.

\- Generative AI tools, large language models (LLMs), machine-learning systems, autonomous AI agents and automated decision-making tools.

\- AI systems that process organisational information, customer information, employee information or other personal data.



## 3\. GOVERNANCE PRINCIPLES



All organisational AI systems must follow these principles:



1\. **Accountability:** Every AI system must have an assigned business owner.

2\. **Transparency:** AI use and significant automated decisions must be appropriately disclosed.

3\. **Fairness:** AI systems must be assessed for bias and discriminatory outcomes.

4\. **Privacy:** Personal information must be collected and processed lawfully.

5\. **Security:** AI systems must be protected against cyber threats and unauthorised access.

6\. **Human Oversight:** High-impact decisions must have appropriate human review.

7\. **Reliability:** AI outputs must be tested, monitored and validated before operational reliance.



## 4\. AI SYSTEM APPROVAL AND INVENTORY



Before deployment, every AI system must undergo a documented approval process.



The organisation must maintain an AI inventory containing:



\- AI system name and business purpose.

\- System owner and responsible department.

\- AI vendor or developer.

\- Categories of data processed.

\- Intended users and affected individuals.

\- Risk classification.

\- Security and privacy assessment results.

\- Approval status and review date.



Unapproved AI systems must not be used to process confidential organisational information or personal data.



## 5. AI RISK ASSESSMENT

AI systems must undergo documented risk assessment before deployment, periodically thereafter and whenever material changes occur to their purpose, data, functionality, vendor, operating environment or risk profile.

Assessments must consider:

- Data privacy and protection risks.
- Cybersecurity vulnerabilities.
- Algorithmic bias and discrimination.
- Inaccurate or misleading AI outputs.
- Prompt injection and malicious input manipulation.
- Training-data quality and provenance.
- Unauthorised access and data leakage.
- Vendor dependency and third-party risks.
- Inadequate human oversight.

### 5.1 Assessment Method

Assessors must use the approved AI Risk Assessment Questionnaire and the project scoring engine at `03_AI_Governance/ai_risk_scoring.py`.

The numerical assessment uses six weighted domains:

| Risk Domain | Weight |
|---|---:|
| AI System Purpose and Governance | 10% |
| Data Privacy and Protection | 25% |
| Training Data and Model Integrity | 10% |
| Cybersecurity and Prompt-Injection Defences | 20% |
| Fairness, Accuracy and Human Oversight | 15% |
| Third-Party and Vendor Risk | 20% |
| **Total** | **100%** |

Question 6 of the questionnaire establishes processing context and is excluded from numerical scoring.

Yes responses require supporting evidence. No responses contribute risk points. N/A responses require documented justification and are excluded from the applicable-question denominator. Missing responses or required evidence make the assessment incomplete.

### 5.2 Risk Classification and Required Action

| Risk Level | Score | Required Action |
|---|---:|---|
| Low | 0–19.99 | Eligible for approval subject to required reviews and routine monitoring. |
| Medium | 20–39.99 | Conditional approval may be considered with documented remediation, accountable owners and target dates. |
| High | 40–69.99 | Escalate to management. Remediate identified risks before deployment. |
| Critical | 70–100 | Reject deployment until identified risks are resolved and the assessment is repeated. |

These thresholds are internal project assessment criteria and must not be represented as statutory or regulatory thresholds.

### 5.3 Critical Privacy and Security Override

A critical privacy or security finding must override the numerical risk score. Where an authorised assessor identifies and records an unresolved critical finding, deployment approval must be blocked regardless of the calculated score.

Critical findings must include supporting evidence, an accountable remediation owner and a reassessment requirement. A low numerical score must never be used to approve an AI system with an unresolved critical finding.

### 5.4 Incomplete Assessments and Approval

An incomplete assessment must remain pending. No final risk classification, deployment approval or conditional approval may be issued until all mandatory responses and supporting evidence have been supplied and validated.

High and Critical risks must be escalated to the appropriate management and GRC representatives. Conditional approvals must document corrective actions, accountable owners, target dates and monitoring requirements.

The assessment outcome supports, but does not replace, legal review, information security review, data protection review and authorised management approval.

### 5.5 Monitoring and Reassessment

Approved AI systems must be monitored throughout their lifecycle. Risk assessments must be reviewed periodically and following significant incidents, control failures, material system changes, changes in data processing or changes in third-party arrangements.
## 6\. NIST AI RISK MANAGEMENT FRAMEWORK ALIGNMENT



The organisation adopts the four functions of the NIST AI Risk Management Framework (AI RMF 1.0):



### 6.1 GOVERN



\- Establish AI governance roles and accountability.

\- Maintain an approved AI inventory.

\- Define acceptable-use requirements.

\- Assign responsibility for AI risk decisions.

\- Establish policies for third-party AI providers.

\- Provide relevant AI security and privacy awareness training.



### 6.2 MAP



\- Document the purpose and intended use of each AI system.

\- Identify affected individuals and business processes.

\- Identify data categories and processing locations.

\- Assess potential harm, misuse and operational impact.

\- Identify dependencies on external AI vendors and services.



### 6.3 MEASURE



\- Test AI systems for accuracy, reliability and security.

\- Evaluate bias and discriminatory outcomes.

\- Test prompt injection and data leakage protections.

\- Review training-data provenance and quality.

\- Maintain assessment records, test results and output logs where appropriate.



### 6.4 MANAGE



\- Apply controls to reduce identified AI risks.

\- Restrict or suspend systems presenting unacceptable risks.

\- Assign remediation actions and responsible owners.

\- Monitor deployed AI systems for performance and security changes.

\- Review incidents and update risk assessments.



## 7. DATA PRIVACY AND NDPA COMPLIANCE



All AI systems that process personal data must comply with the Nigeria Data Protection Act (NDPA) 2023 and other applicable data protection requirements.



The organisation must:



- Establish and document an appropriate lawful basis for each personal data processing activity, in accordance with Sections 24–26 of the NDPA.

- Apply data minimisation, purpose limitation, transparency, accuracy and storage limitation.

- Conduct a Data Protection Impact Assessment (DPIA) where processing is likely to result in high risks to the rights and freedoms of data subjects, as required by Section 28.

- Ensure that third-party processors are subject to appropriate contractual and security obligations under Section 29.

- Process Sensitive Personal Data only where a condition permitted by Section 30 is satisfied and appropriate safeguards are implemented.

- Apply appropriate technical and organisational security measures, including access controls, encryption and pseudonymisation, in accordance with Section 39.

- Maintain documented retention periods and secure deletion procedures.



### 7.1 Data Subject Rights



The organisation must maintain procedures to recognise, receive and respond to applicable data subject requests under Part VI of the NDPA.



These include:



- The right to obtain information about personal data processing and access relevant personal data.

- The right to request rectification of inaccurate or incomplete personal data.

- The right to request erasure where the applicable legal conditions are satisfied.

- The right to withdraw consent where consent is the lawful basis for processing.

- The right to object to personal data processing, subject to applicable legal conditions.

- The right to lodge a complaint with the Nigeria Data Protection Commission.



AI system owners must cooperate with the responsible privacy function to ensure that these rights can be exercised in practice.



### 7.2 Automated Decision-Making



In accordance with Section 37 of the NDPA, individuals must not be subjected to decisions based solely on automated processing, including profiling, where those decisions produce legal or similarly significant effects, except where a permitted statutory condition applies.



Where such processing is permitted, suitable safeguards must be implemented. These must include, as applicable:



- The ability to obtain meaningful human intervention.

- An opportunity for the individual to express their point of view.

- A means to contest the decision.



High-impact AI decisions must have documented human oversight and an appropriate review and escalation process.



### 7.3 International Data Transfers



Personal data transferred from Nigeria to another country must comply with Sections 41–43 of the NDPA.



Before an AI system or external AI provider processes personal data outside Nigeria, the organisation must:



- Identify the country in which the data will be processed or accessed.

- Assess whether the recipient country or transfer arrangement provides an adequate level of protection under the NDPA.

- Where adequacy is not established, identify and document an applicable alternative transfer condition under Section 43.

- Record the legal basis and supporting safeguards for the transfer.

- Assess the privacy and security risks associated with the recipient, processing activity and onward transfers.

- Obtain appropriate contractual commitments and implement technical and organisational safeguards.



A signed Data Processing Agreement, encryption or other technical controls do not, by themselves, establish that an international transfer is lawful.



The organisation must maintain an approved transfer assessment and obtain the required Legal, Privacy and management approvals before processing begins.



### 7.4 Personal Data Breach Management



AI-related personal data breaches must be escalated immediately through the organisation's incident response and privacy management processes.



In accordance with Section 40 of the NDPA:



- A data processor must notify the relevant engaging controller or processor when it becomes aware of a personal data breach, as required by law.

- The organisation must assess the nature, scope, sensitivity and likely consequences of the breach.

- Where the breach is likely to result in a risk to the rights and freedoms of individuals, the required notification must be made to the Nigeria Data Protection Commission within 72 hours of becoming aware of the breach.

- Where the breach is likely to result in a high risk to the rights and freedoms of individuals, affected data subjects must also be informed without undue delay, subject to applicable statutory conditions.

- The organisation must document the breach, its effects, containment measures and corrective actions.
- Maintain a record of every personal data breach, including its facts, effects and remedial actions, in accordance with Section 40(8).



The responsible privacy function must determine the applicable notification obligations and coordinate regulatory and individual communications. This policy does not replace the statutory requirements or the organisation's incident response procedure.

## 8. GENERATIVE AI AND LLM ACCEPTABLE USE



Employees, contractors and approved third parties must use only AI services authorised by the organisation for business activities.



The following activities are prohibited unless a documented exception has been reviewed and approved by the appropriate management, Information Security and Privacy functions:



- Submitting customer Personally Identifiable Information (PII) or Sensitive Personal Data (SPD) to unapproved external LLM APIs.

- Uploading confidential vendor records, credentials, internal documents or restricted business information to unapproved AI services.

- Using AI-generated outputs as the sole basis for high-impact business decisions.

- Attempting to bypass AI security controls or organisational access restrictions.

- Using AI systems to generate malicious code, phishing content or unauthorised access instructions.

- Connecting autonomous AI agents to business systems without documented approval, security assessment and access restrictions.



### 8.1 External AI Provider Requirements



Before an external AI provider is permitted to process organisational or personal data, the organisation must:



- Complete an appropriate third-party security and privacy assessment.

- Establish a signed Data Processing Agreement (DPA) where required by applicable law.

- Confirm the provider's data retention, deletion and secondary-use practices.

- Determine whether submitted information may be used for model training or service improvement and prohibit unauthorised use.

- Assess data storage, processing and remote access locations.

- Complete the applicable international transfer assessment where personal data may be processed outside Nigeria.

- Apply appropriate access restrictions, encryption and monitoring controls.



### 8.2 Customer PII and Sensitive Personal Data



Customer PII and SPD must not be submitted to external LLM APIs unless all the following conditions have been satisfied:



- The AI service and business use case have been formally approved.

- A lawful basis and permitted processing condition have been established.

- A documented privacy and security assessment has been completed.

- A signed DPA has been established where required.

- Data has been minimised and anonymised or pseudonymised wherever practicable.

- Appropriate security, confidentiality and access controls are in place.

- International transfer requirements have been satisfied where applicable.

- The responsible Privacy, Information Security and business owners have documented their approval.



If these requirements cannot be met, the data must not be submitted.



### 8.3 Exceptions and Accountability



Any proposed exception must be submitted in writing, stating the business justification, data categories, intended AI provider, processing locations, identified risks and proposed safeguards.



Exceptions require documented approval from the appropriate management, Privacy and Information Security functions before processing begins.



Approval must be limited to the specific use case, data categories and period assessed. It must not be treated as general permission to upload other confidential or personal information.



All approved exceptions must be recorded in the AI governance register and reviewed periodically.



Users remain responsible for verifying AI-generated outputs and complying with organisational confidentiality, privacy, security and acceptable-use requirements.

## 9\. AUTONOMOUS AI AGENT SECURITY



Autonomous AI agents must undergo additional security assessment before deployment.



Required safeguards include:



\- Least-privilege access to systems and data.

\- Human approval for sensitive or high-impact actions.

\- Restricted access to financial, identity and administrative functions.

\- Logging of agent actions and relevant decisions.

\- Monitoring of tool calls and external connections.

\- Protection against prompt injection and unauthorised instructions.

\- Ability to suspend or revoke agent access.

\- Testing in a controlled environment before production deployment.



Agents must not independently approve their own access permissions or override organisational security controls.



## 10. HUMAN OVERSIGHT AND OUTPUT VALIDATION



AI outputs must be reviewed and validated before they are relied upon for important business decisions.



Human review is mandatory for decisions involving:



- Customer eligibility or access to essential services.

- Employment, recruitment and personnel decisions.

- Financial approvals and transactions.

- Legal, regulatory or compliance determinations.

- Decisions that could significantly affect an individual's rights, opportunities or access to services.



In accordance with Section 37 of the NDPA, decisions based solely on automated processing that produce legal or similarly significant effects must be subject to the applicable statutory conditions and safeguards.



Where permitted, safeguards must include meaningful human intervention, an opportunity for the individual to express their point of view and a means to contest the decision.



Human reviewers must have sufficient authority, relevant information and competence to assess AI recommendations independently rather than automatically accepting them.



AI-generated outputs must be checked for accuracy, relevance, completeness, bias and potential harmful consequences before operational use.



Users remain accountable for decisions made using AI-generated information. Responsibility must not be transferred to an AI system or its provider.



## 11. LOGGING, MONITORING AND INCIDENT MANAGEMENT



Approved AI systems must maintain appropriate records of:



- User access and administrative activities.

- Relevant prompts and AI outputs, subject to privacy, data minimisation and retention requirements.

- Autonomous agent actions and connected tools.

- Security events, suspicious activities and policy violations.

- Model changes, system updates and configuration changes.

- Risk assessments, approvals and exception decisions.

- Monitoring activities and corrective actions.



Logging must be proportionate to the risks associated with each AI system. Sensitive personal data and confidential information must not be collected unnecessarily in logs.



### 11.1 AI Incident Reporting and Escalation



AI-related incidents must be reported promptly through the organisation's incident response process.



Examples include:



- Personal data exposure or unauthorised disclosure.

- Prompt injection or malicious input exploitation.

- Unauthorised access to AI systems or connected business applications.

- Data leakage through prompts, outputs or external AI providers.

- Unauthorised autonomous agent actions.

- Compromised AI credentials or integrations.

- Materially harmful or discriminatory AI outputs.



The Information Security and Privacy functions must coordinate incident investigation, containment, evidence preservation and corrective action.



### 11.2 Personal Data Breach Notification



Where an AI-related incident involves personal data, the organisation must immediately assess whether it constitutes a personal data breach under the NDPA.



The assessment must determine:



- The categories and volume of personal data affected.

- The number and categories of affected individuals, where ascertainable.

- The likely consequences for affected individuals.

- Whether the statutory notification threshold has been met.

- Whether notification to the Nigeria Data Protection Commission or affected individuals is required.



Notifications must be handled in accordance with Section 40 of the NDPA, including the applicable 72-hour notification requirement to the Commission where a breach is likely to result in a risk to the rights and freedoms of individuals.



Where a breach is likely to result in a high risk to those rights and freedoms, affected individuals must also be informed without undue delay, subject to applicable statutory conditions.



The responsible Privacy function must coordinate the notification assessment and maintain records of decisions, communications and supporting evidence.



### 11.3 Continuous Monitoring and Improvement



AI system owners must periodically review system performance, security controls, access permissions, vendor changes and identified risks.



Findings must be recorded, assigned to responsible owners and tracked through remediation until closure or formally accepted risk.



Where unacceptable risks or serious control failures are identified, the organisation may restrict, suspend or withdraw the affected AI system pending investigation and remediation.



## 12\. THIRD-PARTY AI VENDOR GOVERNANCE



AI vendors must undergo third-party risk assessment before approval.



Assessment areas include:



\- Security certifications and independent assurance.

\- Data encryption and access controls.

\- Data processing and retention practices.

\- Training-data provenance and use of customer data.

\- Incident notification obligations.

\- Subcontractor management.

\- Business continuity and disaster recovery.

\- Privacy compliance and international data transfers.



Vendor agreements must include appropriate confidentiality, security, privacy, incident notification and data deletion obligations.



## 13\. POLICY VIOLATIONS AND ENFORCEMENT



Violations of this policy must be reported to the appropriate management, Information Security or GRC function.



The organisation may suspend access to AI systems where misuse, security weaknesses or unacceptable risks are identified.



Policy violations may result in corrective action in accordance with applicable organisational procedures and contractual obligations.



## 14. REVIEW AND CONTINUOUS IMPROVEMENT



This policy must be reviewed at least annually and whenever significant changes occur in:



- Applicable data protection or AI regulations.

- AI technologies and organisational use cases.

- Cybersecurity threats.

- Third-party AI services.

- Organisational risk appetite.



The Lead GRC \& Compliance Analyst is responsible for coordinating policy reviews and tracking approved changes.



### 14.1 ISO/IEC 42001 AI Management System Alignment



The organisation may use ISO/IEC 42001 as a reference for establishing, implementing, maintaining and continually improving its AI management system.



Relevant governance practices should include:



- Defining the organisational context, scope and objectives of AI governance.

- Assigning AI management responsibilities and accountability.

- Maintaining an AI system inventory and documented risk assessments.

- Establishing controls for AI development, acquisition, deployment and monitoring.

- Managing third-party AI providers and relevant supply-chain risks.

- Maintaining documented evidence of governance decisions and control effectiveness.

- Monitoring performance and implementing corrective actions.

- Reviewing the AI management system periodically to support continual improvement.



The organisation's adoption of this alignment does not constitute ISO/IEC 42001 certification or independent assurance of compliance.



## 15\. APPROVAL



**Policy Owner:** Lead GRC \& Compliance Analyst



**Management Approver:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_



**Approval Date:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_



**Next Review Date:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_



\---



*End of Enterprise AI Governance Policy.*


