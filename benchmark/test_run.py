"""Deterministic checks for the benchmark's review scorecard contract."""

import copy
import unittest

from run import REVIEW_DIMENSIONS, validate_scorecard


RESUME = "artifacts/resumes/targeted_resume_v001.md"
LETTER = "artifacts/cover_letters/cover_letter_v002.md"


def scorecard():
    return {
        "resume_source": RESUME,
        "cover_letter_source": LETTER,
        "resume_verdict": "PASS",
        "dimensions": dict(zip(REVIEW_DIMENSIONS, (4, 4, 5, 5, 4, 4))),
        "total": 26,
        "blocking_or_high_truth_issue": False,
        "package_verdict": "PASS",
    }


class ReviewScorecardTests(unittest.TestCase):
    def test_valid_review(self):
        self.assertEqual(validate_scorecard(scorecard(), RESUME, LETTER), [])

    def test_missing_scorecard(self):
        self.assertTrue(validate_scorecard(None, RESUME, LETTER))

    def test_review_must_match_current_sources(self):
        self.assertTrue(validate_scorecard(scorecard(), RESUME, "artifacts/cover_letters/cover_letter_v003.md"))

    def test_invalid_total(self):
        review = scorecard()
        review["total"] = 30
        self.assertTrue(validate_scorecard(review, RESUME, LETTER))

    def test_low_dimension_cannot_pass(self):
        review = scorecard()
        review["dimensions"]["immediate_target_fit"] = 2
        review["total"] = 24
        self.assertTrue(validate_scorecard(review, RESUME, LETTER))
        review["resume_verdict"] = "REDRAFT_REQUIRED"
        self.assertEqual(validate_scorecard(review, RESUME, LETTER), [])

    def test_total_below_threshold_cannot_pass(self):
        review = scorecard()
        review["dimensions"] = dict.fromkeys(REVIEW_DIMENSIONS, 3)
        review["total"] = 18
        self.assertTrue(validate_scorecard(review, RESUME, LETTER))

    def test_truth_issue_cannot_pass(self):
        review = scorecard()
        review["blocking_or_high_truth_issue"] = True
        self.assertTrue(validate_scorecard(review, RESUME, LETTER))

    def test_missing_or_invalid_dimension(self):
        for value in (None, True, 0, 6, 4.5):
            with self.subTest(value=value):
                review = copy.deepcopy(scorecard())
                review["dimensions"]["scan_clarity"] = value
                self.assertTrue(validate_scorecard(review, RESUME, LETTER))

    def test_missing_package_verdict(self):
        review = scorecard()
        del review["package_verdict"]
        self.assertTrue(validate_scorecard(review, RESUME, LETTER))


if __name__ == "__main__":
    unittest.main()
