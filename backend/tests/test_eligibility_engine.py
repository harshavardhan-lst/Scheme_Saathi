import unittest

from app.ai.eligibility_engine import evaluate_scheme


class EligibilityEngineTests(unittest.TestCase):
    def setUp(self):
        self.rules = {
            "min_age": 18,
            "max_income": 100000,
            "occupation": ["Farmer"],
            "states": ["Telangana"],
            "districts": ["Nalgonda"],
            "category": ["OBC"],
            "disability_required": False,
            "min_family_size": 3,
            "min_dependents": 1,
        }

    def evaluate(self, profile):
        return evaluate_scheme(
            profile,
            "scheme-id",
            "Sample scheme",
            self.rules,
            None,
            "Telangana",
            "Sample benefit",
        )

    def test_missing_criteria_are_possibly_eligible(self):
        result = self.evaluate({"age": 30, "income": 50000, "occupation": "Farmer"})

        self.assertEqual(result.status, "possibly_eligible")
        self.assertIn("district", result.missing_fields)
        self.assertIn("social category", result.missing_fields)
        self.assertFalse(result.eligible)

    def test_known_failure_is_not_eligible_even_if_other_fields_are_missing(self):
        result = self.evaluate({"age": 17})

        self.assertEqual(result.status, "not_eligible")
        self.assertTrue(any("Age is outside" in reason for reason in result.reasons))

    def test_all_known_rules_match(self):
        result = self.evaluate({
            "age": 30,
            "income": 50000,
            "occupation": "Farmer",
            "state": "Telangana",
            "district": "Nalgonda",
            "category": "OBC",
            "disability": False,
            "family_size": 4,
            "dependents_count": 2,
        })

        self.assertEqual(result.status, "eligible")
        self.assertTrue(result.eligible)
        self.assertEqual(result.missing_fields, [])

    def test_empty_rules_are_not_presented_as_proven_eligibility(self):
        result = evaluate_scheme({}, "scheme-id", "No rules", {}, None, "Central", "Benefit")

        self.assertEqual(result.status, "possibly_eligible")
        self.assertIn("scheme eligibility conditions", result.missing_fields)

    def test_empty_rule_lists_are_not_presented_as_proven_eligibility(self):
        result = evaluate_scheme(
            {}, "scheme-id", "No constraints", {"states": [], "occupation": []},
            None, "Central", "Benefit",
        )

        self.assertEqual(result.status, "possibly_eligible")
        self.assertIn("scheme eligibility conditions", result.missing_fields)

    def test_zero_age_limit_is_not_treated_as_missing(self):
        result = evaluate_scheme(
            {"age": 1}, "scheme-id", "Age limit", {"max_age": 0},
            None, "Central", "Benefit",
        )

        self.assertEqual(result.status, "not_eligible")
        self.assertIn("0–0 years", result.reasons[0])


if __name__ == "__main__":
    unittest.main()
