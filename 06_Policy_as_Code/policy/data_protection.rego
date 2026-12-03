# Rego port of check_data_encryption, check_cross_border_transfer and
# check_nigerian_pii_spd_transfer from 02_Compliance_Auditor/compliance_auditor.py.
# One set per Python function, so a message raised by two functions is kept twice.
package grc.data_protection

# Approved adequacy list; empty by default, pending legal confirmation.
default approved := []

approved := data.config.approved_adequacy_jurisdictions

field(name) := object.get(input, name, null)

sensitive := field("handles_sensitive_data")

# ---- Encryption ---------------------------------------------------------

encryption contains "REVIEW: Sensitive-data classification is missing or invalid." if {
	not is_boolean(sensitive)
}

encryption contains "FAIL: Sensitive data is not encrypted at rest." if {
	sensitive == true
	field("encryption_at_rest") != true
}

encryption contains "PASS: System is classified as non-sensitive; at-rest encryption is not applicable." if {
	sensitive == false
}

encryption contains "FAIL: System is not encrypted in transit." if {
	field("encryption_in_transit") != true
}

encryption contains "PASS: Sensitive data is encrypted in transit." if {
	field("encryption_in_transit") == true
	sensitive == true
}

# ---- Cross-border safeguards and approval -------------------------------

cross_border contains "REVIEW: Cross-border transfer status is missing or invalid." if {
	not is_boolean(field("cross_border_transfer"))
}

cross_border contains "PASS: No cross-border data transfer reported." if {
	field("cross_border_transfer") == false
}

cross_border contains "FAIL: Cross-border transfer lacks documented safeguards." if {
	field("cross_border_transfer") == true
	field("transfer_safeguards_documented") != true
}

cross_border contains "FAIL: Cross-border transfer lacks documented approval." if {
	field("cross_border_transfer") == true
	field("transfer_approved") != true
}

cross_border contains "PASS: Cross-border transfer has documented safeguards and approval." if {
	field("cross_border_transfer") == true
	field("transfer_safeguards_documented") == true
	field("transfer_approved") == true
}

# ---- Nigerian PII/SPD processed outside Nigeria -------------------------

non_blank(value) if {
	is_string(value)
	trim_space(value) != ""
}

valid_origin if non_blank(field("data_origin_country"))

from_nigeria if lower(trim_space(field("data_origin_country"))) == "nigeria"

valid_categories if {
	categories := field("data_categories")
	is_array(categories)
	count(categories) > 0
	every category in categories {
		non_blank(category)
	}
}

personal if {
	some category in field("data_categories")
	upper(trim_space(category)) in {"PII", "SPD"}
}

valid_processing if non_blank(field("processing_country"))

in_nigeria if lower(trim_space(field("processing_country"))) == "nigeria"

# Records that reach the Python function's data-origin check.
assessable if sensitive == true

nigerian_personal if {
	assessable
	valid_origin
	from_nigeria
	valid_categories
	personal
}

abroad if {
	nigerian_personal
	valid_processing
	not in_nigeria
}

nigerian_transfer contains "REVIEW: Sensitive-data classification is missing or invalid." if {
	not is_boolean(sensitive)
}

nigerian_transfer contains "REVIEW: Data origin is missing or invalid." if {
	assessable
	not valid_origin
}

nigerian_transfer contains "REVIEW: Data categories are missing or invalid." if {
	assessable
	valid_origin
	from_nigeria
	not non_empty_array(field("data_categories"))
}

non_empty_array(value) if {
	is_array(value)
	count(value) > 0
}

nigerian_transfer contains "REVIEW: Data categories contain invalid values." if {
	assessable
	valid_origin
	from_nigeria
	non_empty_array(field("data_categories"))
	not valid_categories
}

nigerian_transfer contains "REVIEW: Processing country is missing or invalid." if {
	nigerian_personal
	not valid_processing
}

nigerian_transfer contains "REVIEW: Approved adequacy jurisdictions are not configured." if {
	abroad
	count(approved) == 0
}

nigerian_transfer contains "REVIEW: Processing country is not on the configured approved adequacy jurisdictions list." if {
	abroad
	count(approved) > 0
	not trim_space(field("processing_country")) in approved
}

nigerian_transfer contains "FAIL: Nigerian PII/SPD is processed outside Nigeria without documented transfer safeguards." if {
	abroad
	field("transfer_safeguards_documented") != true
}

nigerian_transfer contains "FAIL: Nigerian PII/SPD is processed outside Nigeria without encryption in transit." if {
	abroad
	field("encryption_in_transit") != true
}

nigerian_transfer contains "PASS: Nigerian PII/SPD transfer requirements are satisfied." if {
	abroad
	count(approved) > 0
	trim_space(field("processing_country")) in approved
	field("transfer_safeguards_documented") == true
	field("encryption_in_transit") == true
}

findings := {
	"encryption": encryption,
	"cross_border": cross_border,
	"nigerian_transfer": nigerian_transfer,
}
