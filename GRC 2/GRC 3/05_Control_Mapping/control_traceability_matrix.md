# Control Traceability Matrix

**Project:** GRC Compliance Automation - Task 3
**Mapping version:** 1.0

## Scope and interpretation

This matrix maps identified project controls to relevant framework references. It is not a certification, compliance opinion, or complete catalogue of every framework requirement.

| ID | Domain | Project control | ISO/IEC 27001:2022 | NDPA 2023 | NIST AI RMF | Automation |
|---|---|---|---|---|---|---|
| TPRM-01 | Third-Party Risk Management | Weighted vendor risk assessment and classification | A.5.19; A.5.21; A.5.22 | 29; 39 |  | automated |
| TPRM-02 | Third-Party Risk Management | Critical vendor overrides for encryption, DPA and transfer safeguards | A.5.20; A.5.23; A.5.31; A.5.34; A.8.24 | 29; 30; 39; 41; 42; 43 |  | automated |
| DP-01 | Data Protection | Sensitive personal data encryption | A.5.34; A.8.24 | 39 |  | automated |
| DP-02 | Data Protection | Cross-border personal data transfer safeguards and approval | A.5.31; A.5.34 | 41; 42; 43 |  | automated |
| DP-03 | Data Protection | Nigerian PII and sensitive personal data transfer assessment | A.5.31; A.5.34; A.8.24 | 24; 30; 39; 41; 42; 43 |  | partially_automated |
| BCDR-01 | Business Continuity and Disaster Recovery | Backup copies, storage diversity, offline or immutable backup and RPO compliance | A.5.29; A.5.30; A.8.13; A.8.14 | 39 |  | automated |
| AI-01 | AI Governance | AI governance risk assessment and accountability | A.5.1; A.5.2; A.5.4; A.5.36 | 24; 25; 28; 29 | GOVERN; MAP; MANAGE | partially_automated |
| AI-02 | AI Data Privacy | AI data privacy and personal data protection assessment | A.5.34; A.8.11; A.8.12; A.8.24 | 24; 28; 30; 37; 39; 41; 42; 43 | MAP; MEASURE; MANAGE | partially_automated |
| AI-03 | AI Training Data | AI training data integrity and governance assessment | A.5.12; A.8.25; A.8.26 | 24; 30; 39 | MAP; MEASURE | partially_automated |
| AI-04 | AI Cybersecurity | AI system cybersecurity and secure development assessment | A.8.2; A.8.3; A.8.15; A.8.16; A.8.24; A.8.25; A.8.28 | 39 | MAP; MEASURE; MANAGE | partially_automated |
| AI-05 | AI Fairness and Human Oversight | AI fairness, accuracy and human oversight assessment | A.5.2; A.5.4; A.5.34 | 24; 28; 37 | MAP; MEASURE; MANAGE | partially_automated |
| AI-06 | AI Third-Party Risk | AI third-party and vendor risk assessment | A.5.19; A.5.20; A.5.21; A.5.22; A.5.23 | 29; 39; 41; 42; 43 | GOVERN; MAP; MANAGE | partially_automated |
| AI-07 | AI Governance and Operational Assurance | AI inventory approval, human oversight, incident monitoring and autonomous agent security | A.5.9; A.5.15; A.5.18; A.5.24; A.5.25; A.5.26; A.5.28; A.8.2; A.8.3; A.8.15; A.8.16 | 29; 37; 39; 40 | GOVERN; MAP; MEASURE; MANAGE | policy_only |

## Mapping notes

- Framework mappings indicate relevance, not certification or proof of compliance.
- NIST AI RMF mappings apply directly to AI-related activities. For general TPRM, BCDR or data protection controls, NIST applicability is conditional on the control supporting an AI system or service.
- AI questionnaire automation validates responses, completeness, evidence presence and scoring. It does not independently verify the truth or quality of submitted evidence.
- NDPA Sections 41 to 43 must be read together. Adequacy is not the only statutory basis for a cross-border transfer.
- No approved adequacy jurisdiction is configured in the current compliance auditor.
- AI-03: ISO/IEC 27001:2022 Annex A has no dedicated AI training-data control. The remaining references are supporting information-security and secure-development controls, not direct equivalents.

## Control coverage details

### TPRM-01 — Weighted vendor risk assessment and classification

- **Source files:** 01_TPRM_Engine/tprm_risk_engine.py
- **Automated checks:** calculate_weighted_score; calculate_weighted_breakdown; classify_vendor
- **Automation status:** automated
- **Coverage note:** Automates weighted assessment and vendor classification. It does not independently validate supplier evidence.

### TPRM-02 — Critical vendor overrides for encryption, DPA and transfer safeguards

- **Source files:** 01_TPRM_Engine/tprm_risk_engine.py
- **Automated checks:** check_critical_overrides; classify_vendor
- **Automation status:** automated
- **Coverage note:** Critical override logic blocks vendor approval when configured critical conditions are detected.

### DP-01 — Sensitive personal data encryption

- **Source files:** 02_Compliance_Auditor/compliance_auditor.py
- **Automated checks:** check_data_encryption
- **Automation status:** automated
- **Coverage note:** Checks sensitive-data classification and encryption at rest and in transit.

### DP-02 — Cross-border personal data transfer safeguards and approval

- **Source files:** 02_Compliance_Auditor/compliance_auditor.py
- **Automated checks:** check_cross_border_transfer
- **Automation status:** automated
- **Coverage note:** Checks transfer safeguards and approval flags. Legal transfer-basis review remains necessary.

### DP-03 — Nigerian PII and sensitive personal data transfer assessment

- **Source files:** 02_Compliance_Auditor/compliance_auditor.py
- **Automated checks:** check_nigerian_pii_spd_transfer
- **Automation status:** partially_automated
- **Coverage note:** Checks origin, data categories, processing country, safeguards and transit encryption. Approved adequacy jurisdiction configuration is currently empty and requires legal confirmation.

### BCDR-01 — Backup copies, storage diversity, offline or immutable backup and RPO compliance

- **Source files:** 02_Compliance_Auditor/compliance_auditor.py
- **Automated checks:** check_backup_compliance; audit_backup_manifest
- **Automation status:** automated
- **Coverage note:** Checks at least three backup copies, two storage types, offline or immutable backup and asset-specific RPO targets.

### AI-01 — AI governance risk assessment and accountability

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/01_Enterprise_AI_Governance_Policy.md; 03_AI_Governance/02_AI_Risk_Assessment_Questionnaire.md
- **Automated checks:** assess_ai_risk; classify_score
- **Automation status:** partially_automated
- **Coverage note:** Automates questionnaire completeness, response validation, weighted risk scoring and critical findings. AI inventory approval and governance accountability are not independently verified by this scoring function.

### AI-02 — AI data privacy and personal data protection assessment

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/03_AI_Privacy_and_Acceptable_Use_Controls.md
- **Automated checks:** assess_ai_risk
- **Automation status:** partially_automated
- **Coverage note:** Questionnaire scoring checks responses and evidence presence. It does not independently inspect AI datasets, privacy notices or transfer mechanisms.

### AI-03 — AI training data integrity and governance assessment

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/02_AI_Risk_Assessment_Questionnaire.md
- **Automated checks:** assess_ai_risk
- **Automation status:** partially_automated
- **Coverage note:** Questionnaire responses contribute to risk scoring. Dataset provenance, quality and integrity are not independently tested by the scoring function.

### AI-04 — AI system cybersecurity and secure development assessment

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/02_AI_Risk_Assessment_Questionnaire.md
- **Automated checks:** assess_ai_risk
- **Automation status:** partially_automated
- **Coverage note:** Questionnaire scoring records cybersecurity responses. It does not perform technical penetration testing or independently verify security configurations.

### AI-05 — AI fairness, accuracy and human oversight assessment

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/02_AI_Risk_Assessment_Questionnaire.md
- **Automated checks:** assess_ai_risk
- **Automation status:** partially_automated
- **Coverage note:** Questionnaire scoring captures declared fairness and oversight responses. Independent bias testing and operational human oversight are not automated by this function.

### AI-06 — AI third-party and vendor risk assessment

- **Source files:** 03_AI_Governance/ai_risk_scoring.py; 03_AI_Governance/02_AI_Risk_Assessment_Questionnaire.md; 01_TPRM_Engine/tprm_risk_engine.py
- **Automated checks:** assess_ai_risk; check_critical_overrides; classify_vendor
- **Automation status:** partially_automated
- **Coverage note:** AI third-party questionnaire scoring and general vendor risk checks exist. AI-specific supplier evidence and lifecycle monitoring are not fully automated.

### AI-07 — AI inventory approval, human oversight, incident monitoring and autonomous agent security

- **Source files:** 03_AI_Governance/01_Enterprise_AI_Governance_Policy.md; 03_AI_Governance/03_AI_Privacy_and_Acceptable_Use_Controls.md
- **Automated checks:** None
- **Automation status:** policy_only
- **Coverage note:** Requirements are documented in policy sections, but no corresponding executable check was identified in the inspected AI scoring implementation.
