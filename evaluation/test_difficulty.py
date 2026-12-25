import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from evaluation_ex import compute_acc_by_diff
from evaluation_f1 import compute_f1_by_diff
from evaluation_utils import print_data
from evaluation_ves import compute_ves_by_diff


class DifficultySummaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "questions.jsonl"

    def write_questions(self, *questions):
        self.path.write_text("".join(json.dumps(q) + "\n" for q in questions))

    def test_subset_distinguishes_zero_from_empty(self):
        self.write_questions({"difficulty": "simple"}, {"difficulty": "simple"})
        results = [{"res": 0, "reward": 0}, {"res": 0, "reward": 0}]
        for compute in (compute_acc_by_diff, compute_f1_by_diff, compute_ves_by_diff):
            with self.subTest(compute=compute.__name__):
                self.assertEqual(
                    compute(results, self.path), (0, None, None, 0, [2, 0, 0, 2])
                )

    def test_missing_and_unknown_labels_still_count_towards_total(self):
        self.write_questions({}, {"difficulty": "n/a"})
        results = [{"res": 1, "reward": 0.25}, {"res": 0, "reward": 0}]
        for compute, total in (
            (compute_acc_by_diff, 50),
            (compute_f1_by_diff, 50),
            (compute_ves_by_diff, 25),
        ):
            with self.subTest(compute=compute.__name__):
                self.assertEqual(
                    compute(results, self.path), (None, None, None, total, [0, 0, 0, 2])
                )

    def test_complete_split_keeps_column_order_and_percentages(self):
        self.write_questions(
            {"difficulty": "moderate"},
            {"difficulty": "simple"},
            {"difficulty": "challenging"},
            {"difficulty": "simple"},
        )
        results = [{"res": score} for score in (1, 0, 0, 1)]
        self.assertEqual(
            compute_acc_by_diff(results, self.path), (50, 100, 0, 50, [2, 1, 1, 4])
        )

    def test_print_and_log_unavailable_scores(self):
        output = io.StringIO()
        log = self.path.with_suffix(".log")
        with redirect_stdout(output):
            print_data([None, 0, None, 12.5], [0, 1, 0, 8], "EX", log)
        for report in (output.getvalue(), log.read_text()):
            row = next(line for line in report.splitlines() if line.startswith("EX "))
            self.assertEqual(row.split(), ["EX", "n/a", "0.00", "n/a", "12.50"])
