# Project Control Automation Gap Report

## Scope limitation

This report identifies automation gaps within the project controls listed in controls_map.yaml. It does not claim to identify every unmapped ISO/IEC 27001 Annex A control, NDPA provision, or NIST AI RMF outcome. A complete framework-wide gap assessment requires a separately defined framework control catalogue and applicability assessment.

- **Mapped project controls:** 13
- **Policy-only controls:** 1
- **Controls without executable checks:** 1
- **Partially automated controls:** 7

## Policy-only controls

### AI-07 — AI inventory approval, human oversight, incident monitoring and autonomous agent security

- **Source:** 03_AI_Governance/01_Enterprise_AI_Governance_Policy.md; 03_AI_Governance/03_AI_Privacy_and_Acceptable_Use_Controls.md
- **Coverage:** Requirements are documented in policy sections, but no corresponding executable check was identified in the inspected AI scoring implementation.

## Controls with no executable checks

- **AI-07 — AI inventory approval, human oversight, incident monitoring and autonomous agent security** (status: policy_only)

## Partially automated controls

### DP-03 — Nigerian PII and sensitive personal data transfer assessment

- **Automated checks:** check_nigerian_pii_spd_transfer
- **Remaining limitation:** Checks origin, data categories, processing country, safeguards and transit encryption. Approved adequacy jurisdiction configuration is currently empty and requires legal confirmation.

### AI-01 — AI governance risk assessment and accountability

- **Automated checks:** assess_ai_risk; classify_score
- **Remaining limitation:** Automates questionnaire completeness, response validation, weighted risk scoring and critical findings. AI inventory approval and governance accountability are not independently verified by this scoring function.

### AI-02 — AI data privacy and personal data protection assessment

- **Automated checks:** assess_ai_risk
- **Remaining limitation:** Questionnaire scoring checks responses and evidence presence. It does not independently inspect AI datasets, privacy notices or transfer mechanisms.

### AI-03 — AI training data integrity and governance assessment

- **Automated checks:** assess_ai_risk
- **Remaining limitation:** Questionnaire responses contribute to risk scoring. Dataset provenance, quality and integrity are not independently tested by the scoring function.

### AI-04 — AI system cybersecurity and secure development assessment

- **Automated checks:** assess_ai_risk
- **Remaining limitation:** Questionnaire scoring records cybersecurity responses. It does not perform technical penetration testing or independently verify security configurations.

### AI-05 — AI fairness, accuracy and human oversight assessment

- **Automated checks:** assess_ai_risk
- **Remaining limitation:** Questionnaire scoring captures declared fairness and oversight responses. Independent bias testing and operational human oversight are not automated by this function.

### AI-06 — AI third-party and vendor risk assessment

- **Automated checks:** assess_ai_risk; check_critical_overrides; classify_vendor
- **Remaining limitation:** AI third-party questionnaire scoring and general vendor risk checks exist. AI-specific supplier evidence and lifecycle monitoring are not fully automated.

## Interpretation

A policy-only or partially automated status is not, by itself, proof of non-compliance. It identifies where documented controls lack full executable validation.
