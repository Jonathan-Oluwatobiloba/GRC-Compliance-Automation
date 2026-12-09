# THIRD-PARTY RISK MANAGEMENT AUDIT SUMMARY

Assessment Date: 2026-12-01 08:21:46

## Executive Summary

- Total vendors assessed: 3
- Approved vendors: 1
- Conditional approvals: 1
- Rejected vendors: 1

## Vendor Assessment Results

### SecureCloud Demonstration Ltd

- Risk Score: 88.0/100
- Risk Level: LOW RISK
- Decision: APPROVED
- Critical Overrides: None

#### Remediation Actions

- No automatic remediation actions identified. Continue routine vendor monitoring.

### DataBridge Demonstration Ltd

- Risk Score: 84.0/100
- Risk Level: HIGH RISK
- Decision: REJECTED
- Critical Overrides: Sensitive data is not encrypted at rest.; A signed Data Processing Agreement is missing.; Nigerian PII/SPD is processed outside approved adequacy jurisdictions without documented transfer safeguards or encryption in transit.

#### Remediation Actions

- Implement AES-256 encryption at rest for all sensitive data.; Execute and sign a Data Processing Agreement before processing personal data.; Document and implement an appropriate lawful cross-border transfer mechanism and safeguards for Nigerian PII/SPD.; Implement TLS encryption in transit for all Nigerian PII/SPD transfers.

### QuickServe Demonstration Ltd

- Risk Score: 68.0/100
- Risk Level: MEDIUM RISK
- Decision: CONDITIONAL APPROVAL
- Critical Overrides: None

#### Remediation Actions

- Improve incident response procedures and contractual notification timelines.

## Weighted Scoring Methodology

Each vendor is assessed across eight risk categories.
Each category receives a rating from 0 to 5.
The category rating is divided by 5 and multiplied by its assigned weight to calculate weighted points.
The final risk score is the sum of all category weighted points, out of 100.

### Category Weights

- soc2_assurance: 15%
- encryption: 15%
- data_handling_privacy: 20%
- incident_response: 15%
- identity_access_management: 10%
- business_continuity: 10%
- subcontractor_management: 5%
- legal_regulatory_compliance: 10%

## Vendor Category-Level Scoring Breakdown

### SecureCloud Demonstration Ltd

| Category | Rating (0-5) | Weight (%) | Weighted Points |
|---|---:|---:|---:|
| soc2_assurance | 4 | 15 | 12.0 |
| encryption | 4 | 15 | 12.0 |
| data_handling_privacy | 5 | 20 | 20.0 |
| incident_response | 4 | 15 | 12.0 |
| identity_access_management | 4 | 10 | 8.0 |
| business_continuity | 5 | 10 | 10.0 |
| subcontractor_management | 4 | 5 | 4.0 |
| legal_regulatory_compliance | 5 | 10 | 10.0 |

**Total Weighted Score: 88.0/100**

### DataBridge Demonstration Ltd

| Category | Rating (0-5) | Weight (%) | Weighted Points |
|---|---:|---:|---:|
| soc2_assurance | 4 | 15 | 12.0 |
| encryption | 4 | 15 | 12.0 |
| data_handling_privacy | 5 | 20 | 20.0 |
| incident_response | 4 | 15 | 12.0 |
| identity_access_management | 4 | 10 | 8.0 |
| business_continuity | 4 | 10 | 8.0 |
| subcontractor_management | 4 | 5 | 4.0 |
| legal_regulatory_compliance | 4 | 10 | 8.0 |

**Total Weighted Score: 84.0/100**

### QuickServe Demonstration Ltd

| Category | Rating (0-5) | Weight (%) | Weighted Points |
|---|---:|---:|---:|
| soc2_assurance | 4 | 15 | 12.0 |
| encryption | 3 | 15 | 9.0 |
| data_handling_privacy | 5 | 20 | 20.0 |
| incident_response | 2 | 15 | 6.0 |
| identity_access_management | 3 | 10 | 6.0 |
| business_continuity | 3 | 10 | 6.0 |
| subcontractor_management | 3 | 5 | 3.0 |
| legal_regulatory_compliance | 3 | 10 | 6.0 |

**Total Weighted Score: 68.0/100**

## Cross-Border Data Protection Assessment

The assessment evaluates Nigerian PII and Sensitive Personal Data (SPD) using the declared data origin, processing country, documented transfer safeguards and encryption in transit.

The organisation-approved adequacy jurisdiction list is currently empty pending formal Legal and Privacy review. No destination country is automatically treated as approved by this demonstration engine.

A critical override is triggered where Nigerian PII/SPD is processed outside an approved adequacy jurisdiction and required transfer safeguards or encryption in transit are missing.

Legal transfer safeguards and technical encryption are separate requirements. TLS protects data in transit but does not, by itself, establish a lawful international data transfer mechanism.

## Critical-Risk Override Explanation

Critical-risk overrides take precedence over numerical risk scores. DataBridge Demonstration Ltd scored 84/100 but was rejected because its critical findings included missing encryption at rest, a missing signed Data Processing Agreement and an unprotected cross-border processing scenario involving Nigerian PII/SPD.

## Assessment Limitations

The vendor profiles in this project are demonstration scenarios. Their values are not independently verified third-party audit evidence or confirmed vendor claims.

The approved-jurisdiction list and transfer safeguards must be reviewed by authorised Legal and Privacy personnel before operational use.

All decisions require appropriate GRC review, supporting evidence and management approval.

---
Generated automatically by the TPRM Risk Engine.