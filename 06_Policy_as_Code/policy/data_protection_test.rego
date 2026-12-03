package grc.data_protection_test

import data.grc.data_protection as dp

abroad := {
	"handles_sensitive_data": true,
	"encryption_at_rest": true,
	"encryption_in_transit": true,
	"cross_border_transfer": true,
	"transfer_safeguards_documented": true,
	"transfer_approved": true,
	"data_origin_country": "Nigeria",
	"processing_country": "United States",
	"data_categories": ["PII"],
}

test_unencrypted_at_rest_fails if {
	"FAIL: Sensitive data is not encrypted at rest." in dp.encryption with input as object.union(abroad, {"encryption_at_rest": false})
}

test_string_true_is_not_true if {
	"FAIL: System is not encrypted in transit." in dp.encryption with input as object.union(abroad, {"encryption_in_transit": "true"})
}

test_missing_safeguards_fail if {
	"FAIL: Cross-border transfer lacks documented safeguards." in dp.cross_border with input as object.union(abroad, {"transfer_safeguards_documented": false})
}

test_empty_adequacy_list_needs_review if {
	dp.nigerian_transfer == {"REVIEW: Approved adequacy jurisdictions are not configured."} with input as abroad
}

test_approved_destination_passes if {
	dp.nigerian_transfer == {"PASS: Nigerian PII/SPD transfer requirements are satisfied."} with input as abroad
		with data.config.approved_adequacy_jurisdictions as ["United States"]
}

test_processing_in_nigeria_raises_nothing if {
	count(dp.nigerian_transfer) == 0 with input as object.union(abroad, {"processing_country": " nigeria "})
}

test_empty_record_never_passes if {
	every group in dp.findings {
		every message in group {
			not startswith(message, "PASS")
		}
	} with input as {}
}
