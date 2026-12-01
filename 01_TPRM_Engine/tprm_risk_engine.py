
"""
Continuous Compliance-as-Code
Third-Party Risk Management (TPRM) Engine

Project: Enterprise GRC Governance
"""

import json
import csv
import argparse
from datetime import datetime
from pathlib import Path

# ==========================================
# 1. TPRM ASSESSMENT CATEGORY WEIGHTS
# ==========================================

CATEGORY_WEIGHTS = {
    "soc2_assurance": 15,
    "encryption": 15,
    "data_handling_privacy": 20,
    "incident_response": 15,
    "identity_access_management": 10,
    "business_continuity": 10,
    "subcontractor_management": 5,
    "legal_regulatory_compliance": 10
}

# ==========================================
# 2. RISK CLASSIFICATION THRESHOLDS
# ==========================================

# Risk thresholds are defined in Section 2.5 of the
# Enterprise GRC Governance Report.
# Section 2.3 defines the 0-5 rating scale and control weights.
# Section 2.4 defines the weighted scoring formula.
# Section 2.5 also defines the critical-risk override.

LOW_RISK_MINIMUM = 80
MEDIUM_RISK_MINIMUM = 60

# ==========================================
# 2A. ORGANISATION-APPROVED ADEQUACY JURISDICTIONS
# ==========================================

# Keep this list under organisational Legal/Privacy control.
# Add a country only after its transfer status has been
# formally reviewed and approved.

APPROVED_ADEQUACY_JURISDICTIONS = []

# ==========================================
# 3. OUTPUT FILE LOCATIONS
# ==========================================

OUTPUT_DIRECTORY = Path(__file__).parent

REGISTER_FILE = OUTPUT_DIRECTORY / "vendor_risk_register.csv"
AUDIT_FILE = OUTPUT_DIRECTORY / "audit_summary.md"




# ==========================================
# 4. WEIGHTED VENDOR RISK CALCULATION
# ==========================================

def calculate_weighted_score(assessment):
    """
    Calculate the vendor's weighted score.

    Each category is scored from 0 to 5.
    The final result is converted to a score out of 100.
    """

    total_score = 0

    for category, weight in CATEGORY_WEIGHTS.items():

        if category not in assessment:
            raise ValueError(
                f"Missing assessment category: {category}"
            )

        rating = assessment[category]

        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError(
                f"{category} must have a numeric score."
            )

        if not 0 <= rating <= 5:
            raise ValueError(
                f"{category} must be between 0 and 5."
            )

        weighted_points = (rating / 5) * weight
        total_score += weighted_points

    return round(total_score, 2)

def calculate_weighted_breakdown(assessment):
    """
    Calculate and return each category's weighted contribution.
    """

    breakdown = {}

    for category, weight in CATEGORY_WEIGHTS.items():

        if category not in assessment:
            raise ValueError(
                f"Missing assessment category: {category}"
            )

        rating = assessment[category]

        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError(
                f"{category} must have a numeric score."
            )

        if not 0 <= rating <= 5:
            raise ValueError(
                f"{category} must be between 0 and 5."
            )

        weighted_points = (rating / 5) * weight

        breakdown[category] = {
            "rating": rating,
            "weight": weight,
            "weighted_points": round(weighted_points, 2)
        }

    return breakdown


# ==========================================
# 5. CRITICAL-RISK OVERRIDE
# ==========================================



def check_critical_overrides(vendor):
    """
    Identify critical vendor risks.
    Critical fields must contain actual Boolean values.
    Missing or invalid values fail closed.
    """

    critical_fields = [
        "encryption_at_rest",
        "dpa_signed",
        "unapproved_cross_border_transfer"
    ]

    for field in critical_fields:
        if field not in vendor:
            raise ValueError(
                f"Missing critical-risk field: {field}"
            )

        if type(vendor[field]) is not bool:
            raise ValueError(
                f"{field} must be a Boolean true or false value."
            )

    overrides = []

    if vendor["encryption_at_rest"] is False:
        overrides.append(
            "Sensitive data is not encrypted at rest."
        )

    if vendor["dpa_signed"] is False:
        overrides.append(
            "A signed Data Processing Agreement is missing."
        )

    # Cross-border processing risk based on vendor data attributes.
    data_origin = vendor.get("data_origin_country")
    processing_country = vendor.get("processing_country")

    if data_origin == "Nigeria":
        data_categories = vendor.get("data_categories")

        if (
            not isinstance(data_categories, list)
            or not data_categories
            or not all(
                isinstance(category, str) and category.strip()
                for category in data_categories
            )
        ):
            raise ValueError(
                "data_categories must be a non-empty list of valid "
                "categories for Nigerian data."
            )
    else:
        data_categories = vendor.get("data_categories", [])
    safeguards_documented = vendor.get(
        "transfer_safeguards_documented"
    )
    encryption_in_transit = vendor.get("encryption_in_transit")

    if data_origin == "Nigeria" and any(
        category in ["PII", "SPD"] for category in data_categories
    ):
        if not processing_country:
            raise ValueError(
                "Processing country is required for Nigerian PII/SPD."
            )

        if type(safeguards_documented) is not bool:
            raise ValueError(
                "transfer_safeguards_documented must be a Boolean."
            )

        if type(encryption_in_transit) is not bool:
            raise ValueError(
                "encryption_in_transit must be a Boolean."
            )

        approved_jurisdictions = APPROVED_ADEQUACY_JURISDICTIONS

        outside_approved_jurisdictions = (
            processing_country not in approved_jurisdictions
        )

        missing_transfer_protection = (
            safeguards_documented is False
            or encryption_in_transit is False
        )

        if (
            processing_country != data_origin
            and outside_approved_jurisdictions
            and missing_transfer_protection
        ):
            overrides.append(
                "Nigerian PII/SPD is processed outside approved "
                "adequacy jurisdictions without documented transfer "
                "safeguards or encryption in transit."
            )

    if vendor["unapproved_cross_border_transfer"] is True:
        overrides.append(
            "Unapproved cross-border data transfer detected."
        )

    return overrides


# ==========================================
# 6. RISK CLASSIFICATION AND APPROVAL
# ==========================================

def classify_vendor(score, overrides):

    if overrides:
        return "HIGH RISK", "REJECTED"

    if score >= LOW_RISK_MINIMUM:
        return "LOW RISK", "APPROVED"

    if score >= MEDIUM_RISK_MINIMUM:
        return "MEDIUM RISK", "CONDITIONAL APPROVAL"

    return "HIGH RISK", "REJECTED"




# ==========================================
# 7. AUTOMATED REMEDIATION ACTION PLAN
# ==========================================

def generate_remediation_plan(vendor):

    actions = []

    if vendor.get("encryption_at_rest") is False:
        actions.append(
            "Implement AES-256 encryption at rest "
            "for all sensitive data."
        )

    if vendor.get("dpa_signed") is False:
        actions.append(
            "Execute and sign a Data Processing "
            "Agreement before processing personal data."
        )

       # Check Nigerian PII/SPD cross-border transfer risks.
    data_origin = vendor.get("data_origin_country")
    processing_country = vendor.get("processing_country")
    data_categories = vendor.get("data_categories", [])

    if (
        data_origin == "Nigeria"
        and any(
            category in ["PII", "SPD"]
            for category in data_categories
        )
        and processing_country != "Nigeria"
    ):
        if vendor.get("transfer_safeguards_documented") is False:
            actions.append(
                "Document and implement an appropriate lawful "
                "cross-border transfer mechanism and safeguards "
                "for Nigerian PII/SPD."
            )

        if vendor.get("encryption_in_transit") is False:
            actions.append(
                "Implement TLS encryption in transit for all "
                "Nigerian PII/SPD transfers."
            )

    if vendor.get("unapproved_cross_border_transfer") is True:
        actions.append(
            "Suspend the unapproved transfer and "
            "implement documented lawful safeguards."
        )

    if vendor.get("incident_response") is not None:
        if vendor["incident_response"] < 3:
            actions.append(
                "Improve incident response procedures "
                "and contractual notification timelines."
            )

    if vendor.get("business_continuity") is not None:
        if vendor["business_continuity"] < 3:
            actions.append(
                "Strengthen business continuity and "
                "disaster recovery arrangements."
            )

    if not actions:
        actions.append(
            "No automatic remediation actions identified. "
            "Continue routine vendor monitoring."
        )

    return actions




# ==========================================
# 8. LOAD VENDOR ASSESSMENTS FROM JSON
# ==========================================

def load_vendor_assessment(file_path):
    """
    Read one vendor assessment from a JSON file.
    """

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            vendor = json.load(file)

        required_fields = [
            "vendor_name",
            "soc2_assurance",
            "encryption",
            "data_handling_privacy",
            "incident_response",
            "identity_access_management",
            "business_continuity",
            "subcontractor_management",
            "legal_regulatory_compliance",
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]

        for field in required_fields:
            if field not in vendor:
                raise ValueError(
                    f"Missing required field: {field}"
                )


        critical_fields = [
            "encryption_at_rest",
            "dpa_signed",
            "unapproved_cross_border_transfer"
        ]

        for field in critical_fields:
            if type(vendor[field]) is not bool:
                raise ValueError(
                    f"{field} must contain a Boolean true or false value."
                )

        # Validate cross-border assessment information.
        country_fields = [
            "data_origin_country",
            "processing_country"
        ]

        for field in country_fields:
            if (
                not isinstance(vendor[field], str)
                or not vendor[field].strip()
            ):
                raise ValueError(
                    f"{field} must contain a valid country name."
                )

        if (
            not isinstance(vendor["data_categories"], list)
            or not vendor["data_categories"]
            or not all(
                isinstance(category, str) and category.strip()
                for category in vendor["data_categories"]
            )
        ):
            raise ValueError(
                "data_categories must be a non-empty list of valid categories."
            )

        transfer_boolean_fields = [
            "transfer_safeguards_documented",
            "encryption_in_transit"
        ]

        for field in transfer_boolean_fields:
            if type(vendor[field]) is not bool:
                raise ValueError(
                    f"{field} must contain a Boolean true or false value."
                )

        return vendor

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in {file_path}: {error}"
        )


def load_all_vendor_assessments(input_directory):
    """
    Read every JSON vendor assessment in a folder.
    """

    input_directory = Path(input_directory)

    vendor_files = sorted(input_directory.glob("*.json"))

    if not vendor_files:
        raise FileNotFoundError(
            f"No JSON vendor profiles found in {input_directory}"
        )

    vendors = []

    for file_path in vendor_files:
        vendor = load_vendor_assessment(file_path)
        vendors.append(vendor)

    return vendors


# ==========================================
# 9. PROCESS EACH VENDOR
# ==========================================

def process_vendor(vendor):

    score = calculate_weighted_score(vendor)

    scoring_breakdown = calculate_weighted_breakdown(vendor)

    overrides = check_critical_overrides(vendor)

    risk_level, decision = classify_vendor(
        score, overrides
    )

    remediation = generate_remediation_plan(vendor)

    return {
        "vendor_name": vendor["vendor_name"],
        "risk_score": score,
        "scoring_breakdown": scoring_breakdown,
        "risk_level": risk_level,
        "decision": decision,
        "critical_overrides": "; ".join(overrides) if overrides else "None",
        "remediation_actions": "; ".join(remediation)
    }



# ==========================================
# 10. EXPORT VENDOR RISK REGISTER TO CSV
# ==========================================

def export_vendor_register(results):

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    fieldnames = [
        "vendor_name",
        "risk_score",
        "risk_level",
        "decision",
        "critical_overrides",
        "scoring_breakdown",
        "remediation_actions",
        "assessment_timestamp"
    ]

    with open(
        REGISTER_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for result in results:

            row = result.copy()

            row["scoring_breakdown"] = json.dumps(
                row["scoring_breakdown"]
            )

            row["assessment_timestamp"] = timestamp

            writer.writerow(row)

    print("\nVendor Risk Register exported:")
    print(REGISTER_FILE)



# ==========================================
# 11. GENERATE MARKDOWN AUDIT SUMMARY
# ==========================================


def generate_audit_summary(results):

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    total_vendors = len(results)

    approved = sum(
        1 for item in results
        if item["decision"] == "APPROVED"
    )

    conditional = sum(
        1 for item in results
        if item["decision"] == "CONDITIONAL APPROVAL"
    )

    rejected = sum(
        1 for item in results
        if item["decision"] == "REJECTED"
    )

    report = [
        "# THIRD-PARTY RISK MANAGEMENT AUDIT SUMMARY",
        "",
        f"Assessment Date: {timestamp}",
        "",
        "## Executive Summary",
        "",
        f"- Total vendors assessed: {total_vendors}",
        f"- Approved vendors: {approved}",
        f"- Conditional approvals: {conditional}",
        f"- Rejected vendors: {rejected}",
        "",
        "## Vendor Assessment Results",
        ""
    ]

    # Vendor decisions and remediation actions
    for item in results:

        report.extend([
            f"### {item['vendor_name']}",
            "",
            f"- Risk Score: {item['risk_score']}/100",
            f"- Risk Level: {item['risk_level']}",
            f"- Decision: {item['decision']}",
            f"- Critical Overrides: {item['critical_overrides']}",
            "",
            "#### Remediation Actions",
            "",
            f"- {item['remediation_actions']}",
            ""
        ])

    # Weighted scoring methodology
    report.extend([
        "## Weighted Scoring Methodology",
        "",
        "Each vendor is assessed across eight risk categories.",
        "Each category receives a rating from 0 to 5.",
        "The category rating is divided by 5 and multiplied "
        "by its assigned weight to calculate weighted points.",
        "The final risk score is the sum of all category "
        "weighted points, out of 100.",
        "",
        "### Category Weights",
        ""
    ])

    for category, weight in CATEGORY_WEIGHTS.items():
        report.append(
            f"- {category}: {weight}%"
        )

    # Individual vendor scoring breakdowns
    report.extend([
        "",
        "## Vendor Category-Level Scoring Breakdown",
        ""
    ])

    for item in results:

        report.extend([
            f"### {item['vendor_name']}",
            "",
            "| Category | Rating (0-5) | Weight (%) | Weighted Points |",
            "|---|---:|---:|---:|"
        ])

        for category, details in item["scoring_breakdown"].items():
            report.append(
                f"| {category} | {details['rating']} | "
                f"{details['weight']} | "
                f"{details['weighted_points']} |"
            )

        report.extend([
            "",
            f"**Total Weighted Score: {item['risk_score']}/100**",
            ""
        ])

    # Cross-border data protection assessment
    report.extend([
        "## Cross-Border Data Protection Assessment",
        "",
        "The assessment evaluates Nigerian PII and Sensitive "
        "Personal Data (SPD) using the declared data origin, "
        "processing country, documented transfer safeguards "
        "and encryption in transit.",
        "",
        "The organisation-approved adequacy jurisdiction list "
        "is currently empty pending formal Legal and Privacy "
        "review. No destination country is automatically "
        "treated as approved by this demonstration engine.",
        "",
        "A critical override is triggered where Nigerian "
        "PII/SPD is processed outside an approved adequacy "
        "jurisdiction and required transfer safeguards or "
        "encryption in transit are missing.",
        "",
        "Legal transfer safeguards and technical encryption "
        "are separate requirements. TLS protects data in "
        "transit but does not, by itself, establish a lawful "
        "international data transfer mechanism.",
        "",
        "## Critical-Risk Override Explanation",
        "",
        "Critical-risk overrides take precedence over numerical "
        "risk scores. DataBridge Demonstration Ltd scored "
        "84/100 but was rejected because its critical findings "
        "included missing encryption at rest, a missing signed "
        "Data Processing Agreement and an unprotected "
        "cross-border processing scenario involving Nigerian "
        "PII/SPD.",
        "",
        "## Assessment Limitations",
        "",
        "The vendor profiles in this project are demonstration "
        "scenarios. Their values are not independently verified "
        "third-party audit evidence or confirmed vendor claims.",
        "",
        "The approved-jurisdiction list and transfer safeguards "
        "must be reviewed by authorised Legal and Privacy "
        "personnel before operational use.",
        "",
        "All decisions require appropriate GRC review, "
        "supporting evidence and management approval.",
        "",
        "---",
        "Generated automatically by the TPRM Risk Engine."
    ])

    with open(
        AUDIT_FILE,
        "w",
        encoding="utf-8"
    ) as report_file:

        report_file.write("\n".join(report))

    print("\nAudit summary generated:")
    print(AUDIT_FILE)



# ==========================================
# 12. MAIN COMMAND-LINE INTERFACE
# ==========================================

def main():

    parser = argparse.ArgumentParser(
        description="Automated Third-Party Risk Management Engine"
    )

    parser.add_argument(
        "--input-dir",
        default=str(OUTPUT_DIRECTORY / "vendor_profiles"),
        help="Folder containing vendor JSON assessment files"
    )

    args = parser.parse_args()

    print("\n====================================")
    print("      TPRM RISK ENGINE")
    print("====================================")

    try:

        print("\nLoading vendor assessments...")

        vendors = load_all_vendor_assessments(
            args.input_dir
        )

        print(f"Loaded {len(vendors)} vendor profiles.")

        results = []

        for vendor in vendors:

            result = process_vendor(vendor)
            results.append(result)

            print("\nVendor:", result["vendor_name"])
            print("Score:", result["risk_score"], "/100")
            print("Risk:", result["risk_level"])
            print("Decision:", result["decision"])

        export_vendor_register(results)

        generate_audit_summary(results)

        rejected_vendors = [
            result["vendor_name"]
            for result in results
            if result["decision"] == "REJECTED"
        ]

        if rejected_vendors:
            print("\nCI VALIDATION FAILED")
            print("Rejected vendors:", ", ".join(rejected_vendors))
            raise SystemExit(1)

        print("\n====================================")
        print("TPRM ASSESSMENT COMPLETED")
        print("====================================")

    except (ValueError, FileNotFoundError, OSError) as error:

        print("\nERROR:", error)
        raise SystemExit(1)


# ==========================================
# 13. START THE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
