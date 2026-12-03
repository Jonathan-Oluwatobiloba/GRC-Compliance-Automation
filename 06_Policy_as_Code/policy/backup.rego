# Rego port of check_backup_compliance (3-2-1 rule and RPO targets).
package grc.backup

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

field(name) := object.get(input, name, null)

whole_non_negative(value) if {
	is_number(value)
	value >= 0
	floor(value) == value
}

# ---- 3: copies ----------------------------------------------------------

copies := field("backup_copies")

findings contains "REVIEW: Backup copy evidence is missing." if copies == null

findings contains "FAIL: Backup copies must be a valid non-negative integer." if {
	copies != null
	not whole_non_negative(copies)
}

findings contains "FAIL: Fewer than 3 backup copies are maintained." if {
	whole_non_negative(copies)
	copies < 3
}

findings contains "PASS: At least 3 backup copies maintained." if {
	whole_non_negative(copies)
	copies >= 3
}

# ---- 2: storage types ---------------------------------------------------

types := field("storage_types")

findings contains "REVIEW: Backup storage type evidence is missing." if types == null

findings contains "FAIL: Storage types must be a valid non-negative integer." if {
	types != null
	not whole_non_negative(types)
}

findings contains "FAIL: Backups are not maintained across 2 storage types." if {
	whole_non_negative(types)
	types < 2
}

findings contains "PASS: At least 2 storage types maintained." if {
	whole_non_negative(types)
	types >= 2
}

# ---- 1: offline or immutable --------------------------------------------

findings contains "FAIL: No offline or immutable backup is documented." if {
	field("offline_or_immutable_backup") != true
}

findings contains "PASS: Offline or immutable backup documented." if {
	field("offline_or_immutable_backup") == true
}

# ---- RPO ----------------------------------------------------------------

asset := field("asset_name")

actual := field("actual_rpo_minutes")

target := rpo_targets[asset]

findings contains "REVIEW: Asset is missing from the Section 4.3 RPO register." if {
	not rpo_targets[asset]
}

findings contains sprintf("REVIEW: Actual RPO evidence missing for %v.", [asset]) if {
	target
	actual == null
}

valid_rpo if {
	is_number(actual)
	actual >= 0
}

findings contains "FAIL: Actual RPO must be a valid non-negative number." if {
	target
	actual != null
	not valid_rpo
}

findings contains sprintf("PASS: Actual RPO of %v minutes meets the %v-minute target.", [actual, target]) if {
	valid_rpo
	actual <= target
}

findings contains sprintf("FAIL: Actual RPO of %v minutes exceeds the %v-minute target.", [actual, target]) if {
	valid_rpo
	actual > target
}
