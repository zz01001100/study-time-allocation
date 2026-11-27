import unittest
from datetime import date
from main import allocate, daily_hours, load


class TestModel(unittest.TestCase):
    def setUp(self):
        self.courses = load('courses.json')
        self.schedule = load('schedule.json')

    def test_budget(self):
        self.assertEqual(sum(allocate(self.courses, 6, date(2026, 11, 27)).values()), 360)

    def test_rest_day(self):
        self.assertEqual(daily_hours(self.schedule, date(2026, 11, 29)), 0)

    def test_weekday_hours(self):
        self.assertEqual(daily_hours(self.schedule, date(2026, 11, 30)), 6)

    def test_zero_allocation(self):
        self.assertEqual(sum(allocate(self.courses, 0, date(2026, 11, 27)).values()), 0)

    def test_expired_courses(self):
        self.assertEqual(allocate(self.courses, 6, date(2027, 2, 1)), {})

    def test_invalid_schedule(self):
        schedule = self.schedule.copy()
        schedule['study_days'] = 7
        with self.assertRaises(ValueError):
            daily_hours(schedule, date(2026, 11, 27))


if __name__ == '__main__':
    unittest.main()
