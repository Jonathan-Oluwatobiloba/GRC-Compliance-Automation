# CONTINUOUS COMPLIANCE-AS-CODE & AI REGULATORY GOVERNANCE

## Project Report

**Project:** GRC Automation and AI Regulatory Governance  
**Prepared:** 19 November 2026  
**Project Folder:** GRC_Compliance_Automation

---

## 1. EXECUTIVE SUMMARY

This project demonstrates the practical implementation of Continuous Compliance-as-Code and AI Regulatory Governance by transforming selected Governance, Risk and Compliance (GRC) activities into repeatable, automated and evidence-based processes.

The solution combines five major components:

1. **Automated Third-Party Risk Management:** A Python-based vendor assessment engine that applies weighted risk scoring across eight security and governance domains, with critical-risk overrides for serious encryption, privacy and contractual failures.
2. **Compliance-as-Code:** Automated Python rules that assess data protection, encryption, cross-border data transfers, backup resilience and Recovery Point Objective (RPO) requirements.
3. **Enterprise AI Governance:** Three governance documents establishing AI oversight, risk assessment, privacy safeguards and acceptable-use requirements for generative AI and autonomous agents.
4. **Remediation Tracking:** A consolidated register that records audit findings, corrective actions, priorities, ownership and target dates.
5. **Empirical Validation:** Demonstration tests using three vendor profiles and structured compliance datasets to verify the implemented controls.

The vendor risk engine assessed three demonstration vendors. SecureCloud Demonstration Ltd scored 88/100 and was approved. DataBridge Demonstration Ltd scored 84/100 but was rejected because of critical control failures, including unencrypted sensitive data at rest and a missing signed Data Processing Agreement. QuickServe Demonstration Ltd scored 68/100 and received conditional approval.

The compliance auditor assessed eight assets and generated 32 backup findings: 29 PASS and 3 FAIL. Its data protection assessment generated 11 findings: 6 PASS, 4 FAIL and 1 REVIEW. The remediation register tracks eight findings, including outstanding and overdue corrective actions.

These results demonstrate the system's ability to identify control weaknesses, enforce critical-risk decisions and support prioritised remediation. The project establishes a practical foundation for continuous compliance monitoring, automated risk assessment and responsible AI governance.

The results are based on demonstration datasets. They are not evidence of independent certification or complete regulatory compliance. Organisational adoption would require validation against actual business systems, and appropriate management, legal, privacy and security review.

## 2. PROJECT OBJECTIVES

The objectives were to:

- Operationalise a weighted third-party risk assessment methodology.
- Enforce critical security and privacy requirements through automated rules.
- Test backup resilience against 3-2-1, Recovery Point Objective (RPO) and Recovery Time Objective (RTO) requirements.
- Identify encryption and cross-border data protection gaps.
- Establish governance requirements for generative AI, large language models and autonomous AI agents.
- Generate audit evidence and track corrective actions.

## 3. SYSTEM ARCHITECTURE

The project is organised into four functional directories.

### 3.1 Third-Party Risk Management Engine

Directory: `01_TPRM_Engine`

Main components:

- `tprm_risk_engine.py` â€” vendor scoring and decision engine.
- `vendor_profiles/vendor_a.json` â€” compliant demonstration vendor.
- `vendor_profiles/vendor_b.json` â€” critical-risk override demonstration.
- `vendor_profiles/vendor_c.json` â€” medium-risk demonstration.
- `vendor_risk_register.csv` â€” generated vendor assessment register.
- `audit_summary.md` â€” generated assessment summary.

### 3.2 Compliance-as-Code Auditor

Directory: `02_Compliance_Auditor`

Main components:

- `compliance_auditor.py` â€” automated compliance rules and audit execution.
- `backup_manifest_test.csv` â€” backup configuration test data.
- `data_protection_test.csv` â€” data protection test data.

The auditor evaluates backup resilience, RPO requirements, encryption, cross-border transfers and remediation status.

### 3.3 AI Governance

Directory: `03_AI_Governance`

Policy documents:

- `01_Enterprise_AI_Governance_Policy.md`
- `02_AI_Risk_Assessment_Questionnaire.md`
- `03_AI_Privacy_and_Acceptable_Use_Controls.md`

These documents establish governance, risk assessment, privacy safeguards, acceptable-use requirements, autonomous-agent restrictions, monitoring and policy review.

### 3.4 Validation Evidence

Directory: `04_Validation_Evidence`

This directory contains generated audit exports, vendor assessment evidence, screenshots, remediation records and validation summaries.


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

Five systems were assessed, producing eleven findings.

| Result | Count |
|---|---:|
| PASS | 6 |
| FAIL | 4 |
| REVIEW | 1 |
| **Total** | **11** |

Identified issues included:

- Payment Processing System: encryption in transit failure.
- Employee Records: encryption at rest failure.
- Cloud Analytics Platform: cross-border transfer safeguards and approval failures.
- Public Website: review required because sensitive-data applicability was not established.

These results are recorded in `Data_Protection_Audit_Evidence.csv`.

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

The latest recorded BCDR export is `BCDR_Backup_Audit_20261119_091455.csv`.

### 5.4 Remediation Tracking

The remediation register combines the BCDR and data-protection findings.

The latest recorded tracking summary reports:

- Total findings: 8.
- Open: 7.
- Under Review: 1.
- Critical: 1.
- High: 5.
- Medium: 1.
- Review: 1.
- Outstanding findings: 8.
- Outstanding Critical/High findings: 6.
- Overdue findings: 1.

The overdue demonstration item is BCDR-002, relating to Security Monitoring and Logging.

The register and tracking summary are:

- `GRC_Remediation_Register.csv`
- `Remediation_Tracking_Summary.txt`

The dates in the demonstration remediation register are test tracking dates, not confirmed organisational commitments.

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

The project used sample vendor JSON profiles and CSV-based compliance datasets to test the implemented controls.

### 7.1 Vendor Risk Engine

Execution from the `02_Compliance_Auditor` directory:

`py ..\01_TPRM_Engine\tprm_risk_engine.py`

Expected validation scenarios:

- A compliant vendor is approved.
- A high-scoring vendor with critical control failures is rejected.
- A medium-risk vendor receives conditional approval.

### 7.2 Compliance Auditor

Execution from the `02_Compliance_Auditor` directory:

`py .\compliance_auditor.py`

The auditor executes the backup, data-protection and remediation checks against the configured test datasets and evidence register.

### 7.3 Code Validation

The Python auditor was syntax-checked using:

`py -m py_compile .\compliance_auditor.py`

No syntax errors were reported during the recorded validation.

## 8. EVIDENCE AND PROJECT OUTPUTS

The following evidence is retained in `04_Validation_Evidence`:

| Evidence | Purpose |
|---|---|
| `01_TPRM_Engine_Validation.png.png` | Vendor engine validation screenshot |
| `02_TPRM_Audit_Summary.png.png` | TPRM audit summary screenshot |
| `03_Vendor_Risk_Register.csv` | Vendor risk register export |
| `04_TPRM_Vendor_Register_Output.png` | Vendor register output screenshot |
| `BCDR_Validation_Summary.txt` | Backup compliance validation |
| `BCDR_Backup_Audit_20261119_091455.csv` | Latest recorded BCDR audit export |
| `Data_Protection_Audit_Evidence.csv` | Data-protection audit results |
| `GRC_Remediation_Register.csv` | Consolidated remediation register |
| `Remediation_Tracking_Summary.txt` | Remediation status summary |

Earlier audit exports and screenshots are retained as historical evidence.

## 9. LIMITATIONS AND FURTHER IMPROVEMENTS

The current implementation is a working demonstration, with the following limitations and recommended next steps:

1. **Input formats:** The vendor engine currently uses JSON profiles. YAML ingestion remains a future enhancement.
2. **Export naming:** The generated audit files contain audit timestamps, but the current output filenames are fixed. Timestamped filenames should be added to support retaining multiple independent runs.
3. **Policy engine:** Compliance guardrails are implemented in Python rather than OPA/Rego. Rego integration could be considered for a future policy-as-code deployment.
4. **Test data:** The results are based on demonstration datasets and should be replaced with verified organisational records before operational use.
5. **Regulatory review:** The policies and rules should be reviewed by qualified legal, privacy and compliance personnel before formal adoption.
6. **Operational deployment:** Production use would require access controls, protected audit storage, change management, scheduled execution and monitoring.

## 10. CONCLUSION

The project demonstrates a practical implementation of Continuous Compliance-as-Code and AI Regulatory Governance.

The vendor risk engine automates weighted assessments and critical-risk overrides. The compliance auditor evaluates backup resilience, encryption, cross-border transfer safeguards and remediation status. The AI governance documents establish a structured framework for responsible use of generative AI and autonomous agents.

The validation results demonstrate both successful control checks and meaningful control failures. The remediation register provides a basis for prioritising and tracking corrective actions.

The implementation provides a foundation for extending GRC activities towards continuous, measurable and evidence-based compliance.

---

**End of Project Report**

---

# APPENDIX A: COMPLETE ENTERPRISE AI GOVERNANCE POLICY

# ENTERPRISE AI GOVERNANCE POLICY



**Document Classification:** Internal â€” Governance and Compliance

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



- Establish and document an appropriate lawful basis for each personal data processing activity, in accordance with Sections 24â€“26 of the NDPA.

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


