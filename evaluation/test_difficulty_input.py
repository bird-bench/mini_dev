import json
import tempfile
import unittest
from pathlib import Path

from evaluation_utils import load_difficulties


class DifficultyInputTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "labels.json"
        self.rows = [{"difficulty": d} for d in ("simple", "moderate", "challenging")]

    def test_json_array_and_json_lines_agree(self):
        for text in (json.dumps(self.rows, indent=2), "\n".join(map(json.dumps, self.rows))):
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                self.assertEqual(load_difficulties(self.path, 3), self.rows)

    def test_invalid_record_identifies_its_position(self):
        for bad in (None, {}, {"difficulty": "unknown"}):
            self.path.write_text(json.dumps([self.rows[0], bad]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record 2"):
                load_difficulties(self.path, 2)

    def test_count_must_match_queries(self):
        self.path.write_text(json.dumps(self.rows), encoding="utf-8")
        for count in (2, 4):
            with self.assertRaisesRegex(ValueError, "3 difficulty"):
                load_difficulties(self.path, count)

    def test_missing_input_is_not_an_output_path(self):
        with self.assertRaises(FileNotFoundError):
            load_difficulties(self.path, 3)
