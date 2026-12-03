package grc.backup_test

import data.grc.backup

good := {
	"asset_name": "Customer Database",
	"backup_copies": 3,
	"storage_types": 2,
	"offline_or_immutable_backup": true,
	"actual_rpo_minutes": 15,
}

fails(record) := {m | some m in backup.findings with input as record; startswith(m, "FAIL")}

test_compliant_asset_has_no_failures if count(fails(good)) == 0

test_two_copies_fail if {
	"FAIL: Fewer than 3 backup copies are maintained." in fails(object.union(good, {"backup_copies": 2}))
}

test_one_storage_type_fails if {
	"FAIL: Backups are not maintained across 2 storage types." in fails(object.union(good, {"storage_types": 1}))
}

test_no_immutable_copy_fails if {
	"FAIL: No offline or immutable backup is documented." in fails(object.union(good, {"offline_or_immutable_backup": false}))
}

test_rpo_over_target_fails if {
	"FAIL: Actual RPO of 20 minutes exceeds the 15-minute target." in fails(object.union(good, {"actual_rpo_minutes": 20}))
}

test_boolean_copy_count_is_invalid if {
	"FAIL: Backup copies must be a valid non-negative integer." in fails(object.union(good, {"backup_copies": true}))
}

test_unknown_asset_needs_review if {
	"REVIEW: Asset is missing from the Section 4.3 RPO register." in backup.findings with input as object.union(good, {"asset_name": "Other"})
}
