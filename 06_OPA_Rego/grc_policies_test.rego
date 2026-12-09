
package grc.policies

import rego.v1

# --------------------------------------------------
# AUTOMATED TESTS: NIGERIAN PII/SPD TRANSFER POLICY
# --------------------------------------------------

# 1. Non-sensitive systems are outside this policy.
test_non_sensitive_system_has_no_findings if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": false,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
    }
    count(findings) == 0
}

# 2. Data originating outside Nigeria is outside this policy.
test_non_nigerian_origin_has_no_findings if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Ghana",
        "data_categories": ["PII"],
        "processing_country": "United Kingdom",
    }
    count(findings) == 0
}

# 3. Missing sensitive-data classification produces REVIEW.
test_missing_sensitive_classification if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
    }
    count(findings) == 1
    "REVIEW: Sensitive-data classification is missing or invalid." in findings
}

# 4. Invalid sensitive-data classification produces REVIEW.
test_invalid_sensitive_classification if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": "yes",
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
    }
    count(findings) == 1
    "REVIEW: Sensitive-data classification is missing or invalid." in findings
}

# 5. Missing data origin produces REVIEW.
test_missing_data_origin if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_categories": ["PII"],
        "processing_country": "United Kingdom",
    }
    count(findings) == 1
    "REVIEW: Data origin is missing or invalid." in findings
}

# 6. Invalid data origin produces REVIEW.
test_invalid_data_origin if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": 45,
        "data_categories": ["PII"],
        "processing_country": "United Kingdom",
    }
    count(findings) == 1
    "REVIEW: Data origin is missing or invalid." in findings
}

# 7. Missing data categories produces REVIEW.
test_missing_data_categories if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
    }
    count(findings) == 1
    "REVIEW: Data categories are missing or invalid." in findings
}

# 8. Empty data categories produces REVIEW.
test_empty_data_categories if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": [],
    }
    count(findings) == 1
    "REVIEW: Data categories are missing or invalid." in findings
}

# 9. Invalid category entry produces one REVIEW.
test_invalid_data_category_value if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII", 7],
    }
    count(findings) == 1
    "REVIEW: Data categories contain invalid values." in findings
}

# 10. Blank category entry produces one REVIEW.
test_blank_data_category_value if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII", "  "],
    }
    count(findings) == 1
    "REVIEW: Data categories contain invalid values." in findings
}

# 11. Categories outside PII/SPD do not trigger this policy.
test_non_pii_spd_category_has_no_findings if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PUBLIC"],
        "processing_country": "United Kingdom",
    }
    count(findings) == 0
}

# 12. Missing processing country produces REVIEW.
test_missing_processing_country if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
    }
    count(findings) == 1
    "REVIEW: Processing country is missing or invalid." in findings
}

# 13. Invalid processing country produces REVIEW.
test_invalid_processing_country if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
        "processing_country": 45,
    }
    count(findings) == 1
    "REVIEW: Processing country is missing or invalid." in findings
}

# 14. Nigerian PII processed within Nigeria produces no transfer findings.
test_domestic_nigerian_processing if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
        "processing_country": "Nigeria",
        "transfer_safeguards_documented": true,
        "encryption_in_transit": true,
    }
    count(findings) == 0
}

# 15. Foreign processing without safeguards or encryption produces two FAILs
# and one REVIEW because adequacy jurisdictions are not configured.
test_foreign_processing_without_controls if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["PII"],
        "processing_country": "United Kingdom",
        "transfer_safeguards_documented": false,
        "encryption_in_transit": false,
    }
    count(findings) == 3
    "REVIEW: Approved adequacy jurisdictions are not configured." in findings
    "FAIL: Nigerian PII/SPD is processed outside Nigeria without documented transfer safeguards." in findings
    "FAIL: Nigerian PII/SPD is processed outside Nigeria without encryption in transit." in findings
}

# 16. Foreign processing with safeguards and encryption still requires
# adequacy-jurisdiction review until the approved list is configured.
test_foreign_processing_with_controls_requires_adequacy_review if {
    findings := data.grc.policies.nigerian_pii_spd_findings with input as {
        "handles_sensitive_data": true,
        "data_origin_country": "Nigeria",
        "data_categories": ["SPD"],
        "processing_country": "United Kingdom",
        "transfer_safeguards_documented": true,
        "encryption_in_transit": true,
    }
    count(findings) == 1
    "REVIEW: Approved adequacy jurisdictions are not configured." in findings
}

# --------------------------------------------------
# AUTOMATED TESTS: 3-2-1 BACKUP AND RPO POLICY
# --------------------------------------------------

# 17. Three or more backup copies pass.
test_backup_three_copies_pass if {
    findings := data.grc.policies.backup_findings with input as {
        "backup_copies": 3
    }
    "PASS: At least 3 backup copies maintained." in findings
}

# 18. Fewer than three backup copies fail.
test_backup_insufficient_copies_fail if {
    findings := data.grc.policies.backup_findings with input as {
        "backup_copies": 2
    }
    "FAIL: Fewer than 3 backup copies are maintained." in findings
}

# 19. Missing backup copy evidence requires review.
test_backup_missing_copies_review if {
    findings := data.grc.policies.backup_findings with input as {}
    "REVIEW: Backup copy evidence is missing." in findings
}

# 20. Invalid backup copy type fails.
test_backup_invalid_copies_fail if {
    findings := data.grc.policies.backup_findings with input as {
        "backup_copies": "three"
    }
    "FAIL: Backup copies must be a valid non-negative integer." in findings
}

# 21. Two or more storage types pass.
test_backup_two_storage_types_pass if {
    findings := data.grc.policies.backup_findings with input as {
        "storage_types": 2
    }
    "PASS: At least 2 storage types maintained." in findings
}

# 22. One storage type fails.
test_backup_one_storage_type_fail if {
    findings := data.grc.policies.backup_findings with input as {
        "storage_types": 1
    }
    "FAIL: Backups are not maintained across 2 storage types." in findings
}

# 23. Missing storage type evidence requires review.
test_backup_missing_storage_review if {
    findings := data.grc.policies.backup_findings with input as {}
    "REVIEW: Backup storage type evidence is missing." in findings
}

# 24. Offline or immutable backup documented passes.
test_backup_offline_immutable_pass if {
    findings := data.grc.policies.backup_findings with input as {
        "offline_or_immutable_backup": true
    }
    "PASS: Offline or immutable backup documented." in findings
}

# 25. Missing offline or immutable backup fails.
test_backup_offline_immutable_missing_fails if {
    findings := data.grc.policies.backup_findings with input as {
        "offline_or_immutable_backup": false
    }
    "FAIL: No offline or immutable backup is documented." in findings
}

# 26. Customer Database RPO at target passes.
test_customer_database_rpo_at_target_pass if {
    findings := data.grc.policies.backup_findings with input as {
        "asset_name": "Customer Database",
        "actual_rpo_minutes": 15
    }
    "PASS: Actual RPO of 15 minutes meets the 15-minute target." in findings
}

# 27. Customer Database RPO above target fails.
test_customer_database_rpo_above_target_fails if {
    findings := data.grc.policies.backup_findings with input as {
        "asset_name": "Customer Database",
        "actual_rpo_minutes": 20
    }
    "FAIL: Actual RPO of 20 minutes exceeds the 15-minute target." in findings
}

# 28. Missing actual RPO evidence requires review.
test_missing_actual_rpo_review if {
    findings := data.grc.policies.backup_findings with input as {
        "asset_name": "Customer Database"
    }
    "REVIEW: Actual RPO evidence missing for Customer Database." in findings
}

# 29. Unknown asset requires review.
test_unknown_rpo_asset_review if {
    findings := data.grc.policies.backup_findings with input as {
        "asset_name": "Unregistered System",
        "actual_rpo_minutes": 10
    }
    "REVIEW: Asset is missing from the Section 4.3 RPO register." in findings
}

# 30. Negative actual RPO fails.
test_negative_actual_rpo_fails if {
    findings := data.grc.policies.backup_findings with input as {
        "asset_name": "Customer Database",
        "actual_rpo_minutes": -1
    }
    "FAIL: Actual RPO must be a valid non-negative number." in findings
}

# 31. All three backup requirements pass together.
test_complete_321_backup_requirements_pass if {
    findings := data.grc.policies.backup_findings with input as {
        "backup_copies": 3,
        "storage_types": 2,
        "offline_or_immutable_backup": true
    }
    "PASS: At least 3 backup copies maintained." in findings
    "PASS: At least 2 storage types maintained." in findings
    "PASS: Offline or immutable backup documented." in findings
}

# --------------------------------------------------
# AUTOMATED TESTS: ENCRYPTION POLICY
# --------------------------------------------------

# 32. Sensitive data encrypted at rest and in transit passes.
test_sensitive_data_encryption_pass if {
    findings := data.grc.policies.encryption_findings with input as {
        "handles_sensitive_data": true,
        "encryption_at_rest": true,
        "encryption_in_transit": true
    }
    "PASS: Sensitive data is encrypted in transit." in findings
}

# 33. Sensitive data without at-rest encryption fails.
test_sensitive_data_missing_at_rest_encryption_fails if {
    findings := data.grc.policies.encryption_findings with input as {
        "handles_sensitive_data": true,
        "encryption_at_rest": false,
        "encryption_in_transit": true
    }
    "FAIL: Sensitive data is not encrypted at rest." in findings
}

# 34. Missing sensitive-data classification requires review.
test_encryption_missing_sensitive_classification_review if {
    findings := data.grc.policies.encryption_findings with input as {
        "encryption_at_rest": true,
        "encryption_in_transit": true
    }
    "REVIEW: Sensitive-data classification is missing or invalid." in findings
}

# 35. Missing in-transit encryption fails.
test_encryption_missing_in_transit_fails if {
    findings := data.grc.policies.encryption_findings with input as {
        "handles_sensitive_data": true,
        "encryption_at_rest": true,
        "encryption_in_transit": false
    }
    "FAIL: System is not encrypted in transit." in findings
}

# 36. Non-sensitive systems receive the at-rest not-applicable result.
test_non_sensitive_encryption_not_applicable if {
    findings := data.grc.policies.encryption_findings with input as {
        "handles_sensitive_data": false,
        "encryption_in_transit": true
    }
    "PASS: System is classified as non-sensitive; at-rest encryption is not applicable." in findings
}

# --------------------------------------------------
# AUTOMATED TESTS: GENERAL CROSS-BORDER TRANSFER POLICY
# --------------------------------------------------

# 37. No cross-border transfer passes.
test_no_cross_border_transfer_pass if {
    findings := data.grc.policies.transfer_findings with input as {
        "cross_border_transfer": false
    }
    "PASS: No cross-border data transfer reported." in findings
}

# 38. Missing cross-border transfer status requires review.
test_missing_cross_border_status_review if {
    findings := data.grc.policies.transfer_findings with input as {}
    "REVIEW: Cross-border transfer status is missing or invalid." in findings
}

# 39. Cross-border transfer without safeguards fails.
test_cross_border_missing_safeguards_fails if {
    findings := data.grc.policies.transfer_findings with input as {
        "cross_border_transfer": true,
        "transfer_safeguards_documented": false,
        "transfer_approved": true
    }
    "FAIL: Cross-border transfer lacks documented safeguards." in findings
}

# 40. Cross-border transfer without approval fails.
test_cross_border_missing_approval_fails if {
    findings := data.grc.policies.transfer_findings with input as {
        "cross_border_transfer": true,
        "transfer_safeguards_documented": true,
        "transfer_approved": false
    }
    "FAIL: Cross-border transfer lacks documented approval." in findings
}

# 41. Cross-border transfer with safeguards and approval passes.
test_cross_border_controls_documented_pass if {
    findings := data.grc.policies.transfer_findings with input as {
        "cross_border_transfer": true,
        "transfer_safeguards_documented": true,
        "transfer_approved": true
    }
    "PASS: Cross-border transfer has documented safeguards and approval." in findings
}
