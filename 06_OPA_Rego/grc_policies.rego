package grc.policies

import rego.v1

# Proposed planning RPO targets from the Python auditor.
# These remain subject to Business Impact Analysis validation.
rpo_targets := {
    "Identity and Authentication Services": 15,
    "Customer Database": 15,
    "Core Business Applications": 60,
    "Email and Communication Systems": 240,
    "Financial and Payment Systems": 15,
    "File Storage and Document Systems": 240,
    "Security Monitoring and Logging": 60,
    "Public Website": 240,
}

# --------------------------------------------------
# POLICY 1A: ENCRYPTION
# --------------------------------------------------

encryption_findings contains "REVIEW: Sensitive-data classification is missing or invalid." if {
    sensitive := object.get(input, "handles_sensitive_data", null)
    not is_boolean(sensitive)
}

encryption_findings contains "FAIL: Sensitive data is not encrypted at rest." if {
    input.handles_sensitive_data == true
    object.get(input, "encryption_at_rest", null) != true
}

encryption_findings contains "PASS: System is classified as non-sensitive; at-rest encryption is not applicable." if {
    input.handles_sensitive_data == false
}

encryption_findings contains "FAIL: System is not encrypted in transit." if {
    object.get(input, "encryption_in_transit", null) != true
}

encryption_findings contains "PASS: Sensitive data is encrypted in transit." if {
    input.handles_sensitive_data == true
    object.get(input, "encryption_in_transit", null) == true
}

# --------------------------------------------------
# POLICY 1B: CROSS-BORDER TRANSFER
# --------------------------------------------------

transfer_findings contains "REVIEW: Cross-border transfer status is missing or invalid." if {
    cross_border := object.get(input, "cross_border_transfer", null)
    not is_boolean(cross_border)
}

transfer_findings contains "PASS: No cross-border data transfer reported." if {
    input.cross_border_transfer == false
}

transfer_findings contains "FAIL: Cross-border transfer lacks documented safeguards." if {
    input.cross_border_transfer == true
    object.get(input, "transfer_safeguards_documented", null) != true
}

transfer_findings contains "FAIL: Cross-border transfer lacks documented approval." if {
    input.cross_border_transfer == true
    object.get(input, "transfer_approved", null) != true
}

transfer_findings contains "PASS: Cross-border transfer has documented safeguards and approval." if {
    input.cross_border_transfer == true
    object.get(input, "transfer_safeguards_documented", null) == true
    object.get(input, "transfer_approved", null) == true
}

# --------------------------------------------------
# POLICY 2: 3-2-1 BACKUP AND RPO
# --------------------------------------------------

backup_findings contains "REVIEW: Backup copy evidence is missing." if {
    object.get(input, "backup_copies", null) == null
}

backup_findings contains "FAIL: Backup copies must be a valid non-negative integer." if {
    copies := object.get(input, "backup_copies", null)
    copies != null
    not is_number(copies)
}

backup_findings contains "FAIL: Backup copies must be a valid non-negative integer." if {
    copies := object.get(input, "backup_copies", null)
    is_number(copies)
    copies % 1 != 0
}

backup_findings contains "FAIL: Backup copies must be a valid non-negative integer." if {
    copies := object.get(input, "backup_copies", null)
    is_number(copies)
    copies < 0
}

backup_findings contains "FAIL: Fewer than 3 backup copies are maintained." if {
    copies := object.get(input, "backup_copies", null)
    is_number(copies)
    copies % 1 == 0
    copies >= 0
    copies < 3
}

backup_findings contains "PASS: At least 3 backup copies maintained." if {
    copies := object.get(input, "backup_copies", null)
    is_number(copies)
    copies % 1 == 0
    copies >= 3
}

backup_findings contains "REVIEW: Backup storage type evidence is missing." if {
    object.get(input, "storage_types", null) == null
}

backup_findings contains "FAIL: Storage types must be a valid non-negative integer." if {
    storage := object.get(input, "storage_types", null)
    storage != null
    not is_number(storage)
}

backup_findings contains "FAIL: Storage types must be a valid non-negative integer." if {
    storage := object.get(input, "storage_types", null)
    is_number(storage)
    storage % 1 != 0
}

backup_findings contains "FAIL: Storage types must be a valid non-negative integer." if {
    storage := object.get(input, "storage_types", null)
    is_number(storage)
    storage < 0
}

backup_findings contains "FAIL: Backups are not maintained across 2 storage types." if {
    storage := object.get(input, "storage_types", null)
    is_number(storage)
    storage % 1 == 0
    storage >= 0
    storage < 2
}

backup_findings contains "PASS: At least 2 storage types maintained." if {
    storage := object.get(input, "storage_types", null)
    is_number(storage)
    storage % 1 == 0
    storage >= 2
}

backup_findings contains "FAIL: No offline or immutable backup is documented." if {
    object.get(input, "offline_or_immutable_backup", null) != true
}

backup_findings contains "PASS: Offline or immutable backup documented." if {
    object.get(input, "offline_or_immutable_backup", null) == true
}

backup_findings contains "REVIEW: Asset is missing from the Section 4.3 RPO register." if {
    asset := object.get(input, "asset_name", null)
    not is_string(asset)
}

backup_findings contains "REVIEW: Asset is missing from the Section 4.3 RPO register." if {
    asset := input.asset_name
    not rpo_targets[asset]
}

backup_findings contains sprintf("REVIEW: Actual RPO evidence missing for %s.", [asset]) if {
    asset := input.asset_name
    rpo_targets[asset]
    object.get(input, "actual_rpo_minutes", null) == null
}

backup_findings contains "FAIL: Actual RPO must be a valid non-negative number." if {
    actual := object.get(input, "actual_rpo_minutes", null)
    actual != null
    not is_number(actual)
}

backup_findings contains "FAIL: Actual RPO must be a valid non-negative number." if {
    actual := object.get(input, "actual_rpo_minutes", null)
    is_number(actual)
    actual < 0
}

backup_findings contains sprintf("PASS: Actual RPO of %v minutes meets the %v-minute target.", [actual, target]) if {
    asset := input.asset_name
    target := rpo_targets[asset]
    actual := input.actual_rpo_minutes
    is_number(actual)
    actual >= 0
    actual <= target
}

backup_findings contains sprintf("FAIL: Actual RPO of %v minutes exceeds the %v-minute target.", [actual, target]) if {
    asset := input.asset_name
    target := rpo_targets[asset]
    actual := input.actual_rpo_minutes
    is_number(actual)
    actual > target
}

# --------------------------------------------------
# POLICY 3: NIGERIAN PII/SPD CROSS-BORDER PROCESSING
# --------------------------------------------------

# No adequacy jurisdictions have been approved yet.
# Keep this list empty until legal confirmation is obtained.
approved_adequacy_jurisdictions := []

# Validate sensitive-data classification.
nigerian_sensitive_classification_valid if {
    sensitive := object.get(input, "handles_sensitive_data", null)
    is_boolean(sensitive)
}

# Identify Nigerian-origin data.
nigerian_origin_is_nigeria if {
    input.handles_sensitive_data == true
    origin := object.get(input, "data_origin_country", null)
    is_string(origin)
    lower(trim_space(origin)) == "nigeria"
}

# Validate the data-category list before assessing its contents.
nigerian_categories_valid if {
    categories := object.get(input, "data_categories", null)
    is_array(categories)
    count(categories) > 0
    every category in categories {
        is_string(category)
        trim_space(category) != ""
    }
}

# Determine whether the categories include PII or SPD.
nigerian_has_pii_spd if {
    nigerian_origin_is_nigeria
    nigerian_categories_valid
    categories := input.data_categories
    some category in categories
    upper(trim_space(category)) in {"PII", "SPD"}
}

# Identify Nigerian PII/SPD processed outside Nigeria.
nigerian_external_processing if {
    nigerian_has_pii_spd
    country := object.get(input, "processing_country", null)
    is_string(country)
    trim_space(country) != ""
    lower(trim_space(country)) != "nigeria"
}

# REVIEW: Sensitive-data classification is missing or invalid.
nigerian_pii_spd_findings contains "REVIEW: Sensitive-data classification is missing or invalid." if {
    not nigerian_sensitive_classification_valid
}

# REVIEW: Nigerian data origin is missing or invalid.
nigerian_pii_spd_findings contains "REVIEW: Data origin is missing or invalid." if {
    input.handles_sensitive_data == true
    origin := object.get(input, "data_origin_country", null)
    not is_string(origin)
}

nigerian_pii_spd_findings contains "REVIEW: Data origin is missing or invalid." if {
    input.handles_sensitive_data == true
    origin := input.data_origin_country
    is_string(origin)
    trim_space(origin) == ""
}

# REVIEW: Data categories are missing or invalid.
nigerian_pii_spd_findings contains "REVIEW: Data categories are missing or invalid." if {
    nigerian_origin_is_nigeria
    categories := object.get(input, "data_categories", null)
    categories == null
}

nigerian_pii_spd_findings contains "REVIEW: Data categories are missing or invalid." if {
    nigerian_origin_is_nigeria
    categories := object.get(input, "data_categories", null)
    not is_array(categories)
}

nigerian_pii_spd_findings contains "REVIEW: Data categories are missing or invalid." if {
    nigerian_origin_is_nigeria
    categories := input.data_categories
    is_array(categories)
    count(categories) == 0
}
# REVIEW: Data categories contain invalid values.
nigerian_pii_spd_findings contains "REVIEW: Data categories contain invalid values." if {
    nigerian_origin_is_nigeria
    categories := object.get(input, "data_categories", [])
    is_array(categories)
    count(categories) > 0
    some category in categories
    not is_string(category)
}

nigerian_pii_spd_findings contains "REVIEW: Data categories contain invalid values." if {
    nigerian_origin_is_nigeria
    categories := object.get(input, "data_categories", [])
    is_array(categories)
    count(categories) > 0
    some category in categories
    is_string(category)
    trim_space(category) == ""
}

# REVIEW: Processing country is missing or invalid.
nigerian_pii_spd_findings contains "REVIEW: Processing country is missing or invalid." if {
    nigerian_has_pii_spd
    country := object.get(input, "processing_country", null)
    not is_string(country)
}

nigerian_pii_spd_findings contains "REVIEW: Processing country is missing or invalid." if {
    nigerian_has_pii_spd
    country := input.processing_country
    is_string(country)
    trim_space(country) == ""
}

# REVIEW: Adequacy jurisdictions are not configured.
nigerian_pii_spd_findings contains "REVIEW: Approved adequacy jurisdictions are not configured." if {
    nigerian_external_processing
    count(approved_adequacy_jurisdictions) == 0
}

# FAIL: Transfer safeguards are not documented.
nigerian_pii_spd_findings contains "FAIL: Nigerian PII/SPD is processed outside Nigeria without documented transfer safeguards." if {
    nigerian_external_processing
    object.get(input, "transfer_safeguards_documented", null) != true
}

# FAIL: Encryption in transit is not enabled.
nigerian_pii_spd_findings contains "FAIL: Nigerian PII/SPD is processed outside Nigeria without encryption in transit." if {
    nigerian_external_processing
    object.get(input, "encryption_in_transit", null) != true
}
