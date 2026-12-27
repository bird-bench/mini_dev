import unittest

from evaluation_f1 import calculate_f1_score, calculate_row_match
from evaluation_utils import execute_sql


class SoftF1Test(unittest.TestCase):
    def test_repeated_projection_cannot_reuse_one_gold_cell(self):
        score = execute_sql(
            "SELECT 7, 7", "SELECT 7", ":memory:", "SQLite", calculate_f1_score
        )
        self.assertAlmostEqual(score, 2 / 3)

    def test_missing_copy_counts_against_recall(self):
        self.assertEqual(calculate_row_match((7,), (7, 7)), (0.5, 0, 0.5))
        self.assertAlmostEqual(calculate_f1_score([(7,)], [(7, 7)]), 2 / 3)

    def test_same_width_with_a_repeated_value(self):
        self.assertEqual(calculate_row_match((7, 7), (7, 9)), (0.5, 0.5, 0.5))
        self.assertEqual(calculate_f1_score([(7, 7)], [(7, 9)]), 0.5)

    def test_equal_multiplicities_allow_column_permutations(self):
        self.assertEqual(calculate_f1_score([(7, 9, 7)], [(9, 7, 7)]), 1)

    def test_duplicates_across_rows_still_count_once(self):
        self.assertEqual(calculate_f1_score([(7, 9), (7, 9)], [(9, 7)]), 1)
