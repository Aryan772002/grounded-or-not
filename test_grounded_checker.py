import unittest

from examples import CASES
from grounded_checker import check_answer


class GroundedCheckerTests(unittest.TestCase):
    def test_three_examples(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                result = check_answer(case["reference"], case["answer"])
                self.assertEqual(result["claims"][0]["verdict"], case["expected"])

    def test_flags_missing_required_fact(self):
        result = check_answer(
            "Refunds are issued to the original payment method within 5 business days.",
            "Refunds are issued within 5 business days.",
            required_facts=["original payment method"],
        )
        self.assertEqual(result["omissions"], ["original payment method"])

    def test_detects_simple_negation_conflict(self):
        result = check_answer("Guests may bring pets.", "Guests may not bring pets.")
        self.assertEqual(result["claims"][0]["verdict"], "contradicts")


if __name__ == "__main__":
    unittest.main()
