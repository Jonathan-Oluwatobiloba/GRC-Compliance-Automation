
from typing import Any


# Project-defined domain weights. Total = 100%.
DOMAIN_WEIGHTS = {
    "governance": 10,
    "data_privacy": 25,
    "training_data": 10,
    "cybersecurity": 20,
    "fairness_oversight": 15,
    "third_party": 20,
}

# Questionnaire question numbers.
# Q6 is contextual: it establishes data-processing applicability.
CONTEXT_QUESTIONS = {6}

QUESTION_DOMAINS = {
    1: "governance", 2: "governance", 3: "governance",
    4: "governance", 5: "governance",

    7: "data_privacy", 8: "data_privacy", 9: "data_privacy",
    10: "data_privacy", 11: "data_privacy", 12: "data_privacy",
    13: "data_privacy", 14: "data_privacy", 15: "data_privacy",

    16: "training_data", 17: "training_data",
    18: "training_data", 19: "training_data",
    20: "training_data",

    21: "cybersecurity", 22: "cybersecurity",
    23: "cybersecurity", 24: "cybersecurity",
    25: "cybersecurity", 26: "cybersecurity",

    27: "fairness_oversight", 28: "fairness_oversight",
    29: "fairness_oversight", 30: "fairness_oversight",
    31: "fairness_oversight",

    32: "third_party", 33: "third_party",
    34: "third_party", 35: "third_party",
    36: "third_party",
}

EXPECTED_QUESTIONS = set(QUESTION_DOMAINS) | CONTEXT_QUESTIONS


class AssessmentError(ValueError):
    """Raised when assessment responses are invalid."""


def classify_score(score: float) -> str:
    """Classify a project-defined AI risk percentage."""
    if score < 20:
        return "Low"
    if score < 40:
        return "Medium"
    if score < 70:
        return "High"
    return "Critical"


def assess_ai_risk(
    responses: dict[int, Any],
    evidence: dict[int, str],
    na_justifications: dict[int, str] | None = None,
    critical_findings: list[str] | None = None,
) -> dict[str, Any]:
    """
    Calculate weighted AI governance risk.

    Response format:
        {1: "Yes", 2: "No", ...}

    Evidence format:
        {1: "Approved AI inventory record", ...}

    N/A justifications:
        {question_number: "Reason not applicable"}

    Critical findings:
        Explicit findings recorded by the authorised assessor.
        Any listed finding blocks approval regardless of score.
    """

    if not isinstance(responses, dict):
        raise AssessmentError("Responses must be supplied as a dictionary.")

    if not isinstance(evidence, dict):
        raise AssessmentError("Evidence must be supplied as a dictionary.")

    na_justifications = na_justifications or {}
    critical_findings = critical_findings or []

    if not isinstance(na_justifications, dict):
        raise AssessmentError("N/A justifications must be a dictionary.")

    if not isinstance(critical_findings, list):
        raise AssessmentError("Critical findings must be a list.")

    if any(
        not isinstance(item, str) or not item.strip()
        for item in critical_findings
    ):
        raise AssessmentError("Critical findings must contain non-empty text.")

    unknown_questions = set(responses) - EXPECTED_QUESTIONS
    if unknown_questions:
        raise AssessmentError(
            f"Unknown question numbers: {sorted(unknown_questions)}"
        )

    missing_questions = EXPECTED_QUESTIONS - set(responses)
    if missing_questions:
        return {
            "status": "INCOMPLETE",
            "missing_questions": sorted(missing_questions),
            "message": "All questionnaire questions require a response.",
            "score": None,
            "risk_level": None,
            "decision": "Pending assessment",
        }

    domain_results = {
        domain: {
            "weight": weight,
            "applicable": 0,
            "risk_points": 0,
            "risk_percentage": None,
        }
        for domain, weight in DOMAIN_WEIGHTS.items()
    }

    for question, response in responses.items():
        if not isinstance(question, int) or isinstance(question, bool):
            raise AssessmentError("Question numbers must be integers.")

        if not isinstance(response, str):
            raise AssessmentError(
                f"Question {question}: response must be Yes, No or N/A."
            )

        response = response.strip()

        if response not in {"Yes", "No", "N/A"}:
            raise AssessmentError(
                f"Question {question}: invalid response '{response}'."
            )

        if question in CONTEXT_QUESTIONS:
            if response == "N/A":
                if not str(
                    na_justifications.get(question, "")
                ).strip():
                    raise AssessmentError(
                        f"Question {question}: N/A requires justification."
                    )
            continue

        if response == "N/A":
            if not str(
                na_justifications.get(question, "")
            ).strip():
                raise AssessmentError(
                    f"Question {question}: N/A requires justification."
                )
            continue

        if response == "Yes":
            proof = evidence.get(question, "")
            if not isinstance(proof, str) or not proof.strip():
                return {
                    "status": "INCOMPLETE",
                    "missing_evidence": [question],
                    "message": (
                        f"Question {question}: Yes requires supporting evidence."
                    ),
                    "score": None,
                    "risk_level": None,
                    "decision": "Pending evidence",
                }

        domain = QUESTION_DOMAINS[question]
        domain_results[domain]["applicable"] += 1

        if response == "No":
            domain_results[domain]["risk_points"] += 1

    weighted_score = 0.0
    active_weight = 0

    for result in domain_results.values():
        applicable = result["applicable"]

        if applicable == 0:
            continue

        percentage = (
            result["risk_points"] / applicable
        ) * 100

        result["risk_percentage"] = round(percentage, 2)
        weighted_score += percentage * result["weight"]
        active_weight += result["weight"]

    if active_weight == 0:
        raise AssessmentError(
            "No applicable control questions were available for scoring."
        )

    final_score = round(weighted_score / active_weight, 2)
    risk_level = classify_score(final_score)

    critical_block = bool(critical_findings)

    if critical_block:
        decision = "Rejected - critical finding requires resolution"
    elif risk_level == "Critical":
        decision = "Rejected - critical risk level"
    elif risk_level == "High":
        decision = "Management escalation and remediation before deployment"
    elif risk_level == "Medium":
        decision = "Conditional approval subject to remediation"
    else:
        decision = "Eligible for approval subject to required reviews"

    return {
        "status": "COMPLETE",
        "score": final_score,
        "risk_level": risk_level,
        "decision": decision,
        "critical_override": critical_block,
        "critical_findings": critical_findings,
        "active_domain_weight": active_weight,
        "domains": domain_results,
    }
