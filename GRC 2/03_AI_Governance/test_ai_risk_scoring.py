
import unittest

from ai_risk_scoring import (
    assess_ai_risk,
    classify_score,
    AssessmentError,
    EXPECTED_QUESTIONS,
)


def complete_responses(default="Yes"):
    return {
        question: default
        for question in EXPECTED_QUESTIONS
    }


def evidence_for_yes(responses):
    return {
        question: "Test evidence record"
        for question, response in responses.items()
        if response == "Yes"
    }


class TestAIRiskScoring(unittest.TestCase):

    def test_all_controls_pass(self):
        responses = complete_responses("Yes")
        result = assess_ai_risk(
            responses,
            evidence_for_yes(responses),
        )

        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["score"], 0.0)
        self.assertEqual(result["risk_level"], "Low")
        self.assertFalse(result["critical_override"])

    def test_all_controls_fail(self):
        responses = complete_responses("No")
        result = assess_ai_risk(responses, {})

        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["risk_level"], "Critical")
        self.assertEqual(
            result["decision"],
            "Rejected - critical risk level",
        )

    def test_critical_finding_overrides_low_score(self):
        responses = complete_responses("Yes")
        result = assess_ai_risk(
            responses,
            evidence_for_yes(responses),
            critical_findings=[
                "Uncontrolled exposure of sensitive personal data"
            ],
        )

        self.assertEqual(result["score"], 0.0)
        self.assertTrue(result["critical_override"])
        self.assertIn("Rejected", result["decision"])

    def test_missing_question_makes_assessment_incomplete(self):
        responses = complete_responses("Yes")
        responses.pop(1)

        result = assess_ai_risk(
            responses,
            evidence_for_yes(responses),
        )

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertIn(1, result["missing_questions"])
        self.assertIsNone(result["score"])

    def test_yes_without_evidence_is_incomplete(self):
        responses = complete_responses("Yes")
        evidence = evidence_for_yes(responses)
        evidence.pop(1)

        result = assess_ai_risk(responses, evidence)

        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual(result["missing_evidence"], [1])
        self.assertIsNone(result["score"])

    def test_na_without_justification_is_rejected(self):
        responses = complete_responses("Yes")
        responses[14] = "N/A"

        with self.assertRaises(AssessmentError):
            assess_ai_risk(
                responses,
                evidence_for_yes(responses),
            )

    def test_na_with_justification_is_excluded(self):
        responses = complete_responses("Yes")
        responses[14] = "N/A"

        result = assess_ai_risk(
            responses,
            evidence_for_yes(responses),
            na_justifications={
                14: "No international transfer takes place."
            },
        )

        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(
            result["domains"]["data_privacy"]["applicable"],
            8,
        )

    def test_context_question_six_does_not_add_risk_points(self):
        responses = complete_responses("Yes")
        responses[6] = "No"

        result = assess_ai_risk(
            responses,
            evidence_for_yes(responses),
        )

        self.assertEqual(result["score"], 0.0)

    def test_invalid_response_is_rejected(self):
        responses = complete_responses("Yes")
        responses[1] = "Maybe"

        with self.assertRaises(AssessmentError):
            assess_ai_risk(
                responses,
                evidence_for_yes(responses),
            )

    def test_score_classification_boundaries(self):
        self.assertEqual(classify_score(0), "Low")
        self.assertEqual(classify_score(19.99), "Low")
        self.assertEqual(classify_score(20), "Medium")
        self.assertEqual(classify_score(39.99), "Medium")
        self.assertEqual(classify_score(40), "High")
        self.assertEqual(classify_score(69.99), "High")
        self.assertEqual(classify_score(70), "Critical")
        self.assertEqual(classify_score(100), "Critical")

    def test_unknown_question_is_rejected(self):
        responses = complete_responses("Yes")
        responses[99] = "Yes"

        with self.assertRaises(AssessmentError):
            assess_ai_risk(
                responses,
                evidence_for_yes(responses),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
