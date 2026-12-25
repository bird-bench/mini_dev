import json
import tempfile
import unittest
from pathlib import Path

from evaluation_utils import package_sqls


class PredictionOrderTests(unittest.TestCase):
    def load_predictions(self, predictions):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.json"
            path.write_text(json.dumps(predictions))
            queries, _ = package_sqls(path, "", mode="pred")
            return queries

    def test_lexicographically_sorted_keys_keep_numeric_query_order(self):
        expected = [f"SELECT {i}" for i in range(12)]
        predictions = {
            str(i): f"{sql}\t----- bird -----\texample"
            for i, sql in enumerate(expected)
        }
        sorted_predictions = json.loads(json.dumps(predictions, sort_keys=True))
        self.assertEqual(self.load_predictions(sorted_predictions), expected)

    def test_nonpositional_ids_keep_file_order(self):
        predictions = {"17": "SELECT 1", "3": "SELECT 2"}
        self.assertEqual(self.load_predictions(predictions), ["SELECT 1", "SELECT 2"])
