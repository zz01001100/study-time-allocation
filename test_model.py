import unittest
import json
from datetime import date
from pathlib import Path
from main import allocate


class TestAllocation(unittest.TestCase):
    def setUp(self):
        self.courses = json.loads(Path(__file__).with_name("courses.json").read_text())
        self.today = date(2026, 11, 26)

    def test_budget(self):
        self.assertEqual(sum(m for _, _, m in allocate(self.courses, 6, self.today)), 360)

    def test_expired(self):
        self.assertEqual(len(allocate(self.courses, 6, date(2026, 12, 17))), 3)

    def test_completed(self):
        self.courses[0]["completed"] = True
        self.assertEqual(len(allocate(self.courses, 6, self.today)), 3)

    def test_empty(self):
        self.assertEqual(allocate(self.courses, 6, date(2027, 2, 1)), [])

    def test_invalid_hours(self):
        with self.assertRaises(ValueError):
            allocate(self.courses, -1, self.today)

    def test_baseline(self):
        self.assertEqual([m for _, _, m in allocate(self.courses, 6, self.today)], [153, 108, 61, 38])


if __name__ == "__main__":
    unittest.main()
