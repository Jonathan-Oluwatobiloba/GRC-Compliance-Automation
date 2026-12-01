# AI RISK ASSESSMENT QUESTIONNAIRE

**Document Classification:** Internal â€” Governance and Compliance
**Document Owner:** Lead GRC \& Compliance Analyst
**Version:** 1.0
**Status:** Draft for Review
**Assessment Frequency:** Before deployment and periodically thereafter
---

## 1. ASSESSMENT DETAILS

|Field|Information|
|-|-|
|AI System Name||
|Business Department||
|Business Purpose||
|AI Vendor / Developer||
|System Owner||
|Assessment Date||
|Assessor||
|Proposed Deployment Date||
|Assessment Status|Pending Review|

## 2. AI SYSTEM PURPOSE AND GOVERNANCE

|No.|Assessment Question|Response|
|-|-|-|
|1|Is the intended business purpose of the AI system documented?|Yes / No / N/A|
|2|Has a responsible business owner been assigned?|Yes / No / N/A|
|3|Is the AI system recorded in the organisational AI inventory?|Yes / No / N/A|
|4|Have permitted and prohibited use cases been defined?|Yes / No / N/A|
|5|Has management approval been obtained where required?|Yes / No / N/A|

## 3. DATA PRIVACY AND PROTECTION

|No.|Assessment Question|Response|
|-|-|-|
|6|Does the system process personal or sensitive personal data?|Yes / No / N/A|
|7|Has the organisation identified the lawful basis for personal-data processing where required?|Yes / No / N/A|
|8|Is data collection limited to what is necessary for the intended purpose?|Yes / No / N/A|
|9|Are appropriate encryption and access controls implemented?|Yes / No / N/A|
|10|Are data retention and secure deletion requirements documented?|Yes / No / N/A|
|11|Has a Data Protection Impact Assessment been considered or completed where required?|Yes / No / N/A|
|12|Have international data transfers been assessed where applicable?|Yes / No / N/A|
|13|Is the destination country for any international data transfer identified and documented?|Yes / No / N/A|
|14|Where Nigerian personal data or sensitive personal data is transferred internationally, have applicable NDPA transfer requirements and safeguards been verified?|Yes / No / N/A|
|15|Is personal data protected in transit using appropriate encryption, such as TLS, where applicable?|Yes / No / N/A|

## 4. TRAINING DATA AND MODEL INTEGRITY

|No.|Assessment Question|Response|
|-|-|-|
|16|Is the source and provenance of training data documented?|Yes / No / N/A|
|17|Has the quality and accuracy of training data been assessed?|Yes / No / N/A|
|18|Have data-poisoning and model-manipulation risks been considered?|Yes / No / N/A|
|19|Are data licensing and usage rights understood?|Yes / No / N/A|
|20|Are model updates and changes subject to review?|Yes / No / N/A|

## 5. CYBERSECURITY AND PROMPT-INJECTION DEFENCES

|No.|Assessment Question|Response|
|-|-|-|
|21|Has the system been assessed for prompt-injection vulnerabilities?|Yes / No / N/A|
|22|Are user inputs validated and potentially malicious instructions handled safely?|Yes / No / N/A|
|23|Are AI outputs checked before being used in critical business processes?|Yes / No / N/A|
|24|Are access permissions restricted according to user roles?|Yes / No / N/A|
|25|Are AI interactions and significant administrative activities logged appropriately?|Yes / No / N/A|
|26|Is there a process for reporting and responding to AI-related security incidents?|Yes / No / N/A|

## 6. FAIRNESS, ACCURACY AND HUMAN OVERSIGHT

|No.|Assessment Question|Response|
|-|-|-|
|27|Has the AI system been evaluated for bias and discriminatory outcomes?|Yes / No / N/A|
|28|Is the accuracy and reliability of AI outputs tested?|Yes / No / N/A|
|29|Can users identify when AI-generated content is being presented?|Yes / No / N/A|
|30|Is human review available for consequential decisions?|Yes / No / N/A|
|31|Can affected individuals challenge or seek review of relevant decisions where applicable?|Yes / No / N/A|

## 7. THIRD-PARTY AND VENDOR RISK

|No.|Assessment Question|Response|
|-|-|-|
|32|Has the AI vendor undergone security and privacy due diligence?|Yes / No / N/A|
|33|Are appropriate contractual and data-processing safeguards in place?|Yes / No / N/A|
|34|Does the vendor disclose whether customer data is used to train its models?|Yes / No / N/A|
|35|Are subcontractors and fourth-party risks assessed?|Yes / No / N/A|
|36|Are incident notification and data deletion obligations documented?|Yes / No / N/A|


## 8. RISK EVALUATION AND CLASSIFICATION



The assessor must evaluate all responses in Sections 2–7, record supporting evidence and use the AI risk-scoring engine located at:



`03_AI_Governance/ai_risk_scoring.py`



### 8.1 Assessment Response Rules



| Response | Evaluation |

|---|---|

| Yes | Control is implemented. Supporting evidence is mandatory. |

| No | Control is missing, ineffective or not adequately demonstrated. It contributes risk points. |

| N/A | Control is not applicable. A written justification is mandatory. |



A Yes response without supporting evidence must not be accepted as a completed control.



An unanswered question or missing supporting evidence makes the assessment incomplete. An incomplete assessment must not receive a final score or deployment approval.



Question 6 establishes whether personal or sensitive personal data is processed. It is a contextual question and is excluded from numerical risk scoring.



### 8.2 Weighted Risk Domains



The assessment uses the following project-defined domain weights:



| Risk Domain | Questionnaire Questions | Weight |

|---|---|---:|

| AI System Purpose and Governance | 1–5 | 10% |

| Data Privacy and Protection | 7–15 | 25% |

| Training Data and Model Integrity | 16–20 | 10% |

| Cybersecurity and Prompt-Injection Defences | 21–26 | 20% |

| Fairness, Accuracy and Human Oversight | 27–31 | 15% |

| Third-Party and Vendor Risk | 32–36 | 20% |

| **Total** | | **100%** |



Question 6 is excluded because it establishes processing context rather than testing a safeguard.



### 8.3 Scoring Method



The scoring engine applies these rules:



- Yes = 0 risk points, provided supporting evidence is recorded.

- No = 1 risk point.

- N/A = excluded from the applicable-question denominator, provided a written justification is recorded.

- Unanswered questions or unsupported Yes responses = incomplete assessment.



For each applicable domain:



**Domain Risk Percentage = (Number of No Responses Ã· Number of Applicable Control Questions) Ã— 100**



The overall weighted risk score is calculated by multiplying each applicable domain's risk percentage by its assigned weight and dividing the sum by the total weight of the applicable domains.



Where an entire domain is legitimately not applicable, its weight is excluded and the remaining domain weights are normalised.



The final score is expressed as a percentage from 0 to 100. A higher score indicates greater control weakness and risk.



### 8.4 Project-Defined Risk Classification



| Risk Level | Score | Required Action |

|---|---:|---|

| Low | 0–19.99 | Eligible for approval subject to required reviews and routine monitoring. |

| Medium | 20–39.99 | Conditional approval may be considered with documented remediation, accountable owners and target dates. |

| High | 40–69.99 | Escalation to management and remediation before deployment. |

| Critical | 70–100 | Reject deployment until the identified risks are resolved and the assessment is repeated. |



These numerical thresholds are internal project assessment criteria. They are not statutory or regulatory thresholds.



### 8.5 Critical Privacy and Security Override



A critical privacy or security finding must override the numerical score.



Where the authorised assessor records a critical finding, the assessment decision must be blocked regardless of the calculated score.



Examples of matters that may require critical escalation include:



- Unauthorised exposure of personal or sensitive personal data.

- Uncontrolled access to sensitive information or privileged AI capabilities.

- Uncontrolled AI actions capable of causing severe harm.

- Unresolved severe privacy or security weaknesses that make deployment unacceptable.



Critical findings must be documented with supporting evidence, an accountable remediation owner and a reassessment requirement.



A low numerical score must never be used to approve an AI system with an unresolved critical finding.



### 8.6 Assessment Decision



The scoring engine produces:



- Assessment completion status.

- Overall weighted risk score.

- Risk classification.

- Domain-level risk percentages.

- Critical override status.

- Assessment decision and required follow-up.



The numerical result supports, but does not replace, professional GRC assessment, legal review, information security review, data protection review or management approval.



An assessment marked incomplete must remain pending. No final approval may be issued until all required responses and evidence have been supplied.

## 9. REQUIRED EVIDENCE

The following evidence should be collected where applicable:

* AI system inventory and business approval.
* Data-flow diagrams and data classification records.
* Privacy assessments and lawful-basis documentation.
* Data Processing Agreements and vendor security assessments.
* Training-data provenance and licensing documentation.
* Prompt-injection and security testing results.
* Human oversight procedures.
* AI interaction and output logging configuration.
* Incident response and business continuity procedures.
* Remediation plans for identified weaknesses.

## 10. ASSESSMENT OUTCOME AND REMEDIATION PLAN

**Overall Risk Classification:** ______________________________

**Assessment Decision:** Approved / Conditional Approval / Rejected

**Key Findings:**

____________________________________________________________________

____________________________________________________________________

**Required Corrective Actions:**

| Finding | Corrective Action | Responsible Owner | Priority | Target Date | Status |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

**Governance Requirements:**

- High- and critical-priority findings must be escalated to the appropriate management and GRC representatives.
- Conditional approvals must include documented remediation actions, accountable owners, and target dates.
## 11. REVIEW AND APPROVAL

**Assessor Name:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Assessment Date:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**GRC Reviewer:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Information Security Reviewer:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Data Protection Reviewer:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Management Approval:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Final Decision:** Approved / Conditional Approval / Rejected
**Next Review Date:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
---

*End of AI Risk Assessment Questionnaire.*
