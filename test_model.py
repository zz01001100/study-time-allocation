import unittest
from datetime import date, datetime
from main import allocate, daily_hours, load, study_plan, write_calendar, timetable, current_activity, current_table
from pathlib import Path
from tempfile import TemporaryDirectory


class TestModel(unittest.TestCase):
    def setUp(self):
        self.courses = [{"name": "A", "exam": "2026-12-17", "difficulty": .8, "ects": 4},
                        {"name": "B", "exam": "2027-01-28", "difficulty": 1, "ects": 6}]
        self.schedule = dict(zip(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], [6, 8, 4, 8, 6, 4, 0]))
        self.schedule["study_days"] = 6

    def test_budget(self):
        self.assertEqual(sum(allocate(self.courses, 6, date(2026, 11, 27)).values()), 375)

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

    def test_timetable(self):
        day = date(2026, 11, 27)
        allocation = {'A': 70, 'B': 20}
        rows = timetable(allocation, self.schedule, day)
        study = [(a,b,n) for a,b,n in rows if n in allocation]
        self.assertEqual(study[0][0], 495)
        self.assertEqual(study[-1][1], 630)
        for name, minutes in {"A": 75, "B": 30}.items():
            self.assertEqual(sum(b-a for a,b,n in rows if n == name), minutes)
        self.assertEqual(len([r for r in timetable({}, self.schedule, day) if r[2] != 'TBD']), 4)

    def test_minimum_units(self):
        rows = timetable({'A': 1, 'B': 16, 'C': 31}, self.schedule, date(2026, 11, 27))
        for name, expected in [('A', 15), ('B', 30), ('C', 45)]:
            self.assertEqual(sum(b-a for a,b,n in rows if n == name), expected)
        self.assertTrue(all(b-a in (15,30,45) for a,b,n in rows if n in ('A','B','C')))

    def test_current_activity(self):
        rows = [(420,495,'Breakfast'), (495,540,'A')]
        self.assertEqual(current_activity(rows, datetime(2026,11,27,8,15)), (495,540,'A'))
        self.assertEqual(current_activity(rows, datetime(2026,11,27,9,0))[2], 'No scheduled activity')
        self.assertIn('Breakfast', current_table(rows, datetime(2026,11,27,7,30)))

    def test_meals(self):
        self.schedule['windows'] = {'Friday': {'start': '11:00'}}
        rows = timetable({'A': 180}, self.schedule, date(2026, 11, 27))
        self.assertEqual([a for a,b,n in rows if n == 'A'], [675,795,855,915])
        self.assertTrue(all(b <= c for (a,b,n),(c,d,m) in zip(rows,rows[1:])))

    def test_custom_meal(self):
        self.schedule['meals'] = {'Lunch': {'start': '08:30', 'duration': 60}}
        rows = timetable({'A': 50}, self.schedule, date(2026, 11, 27))
        self.assertEqual([a for a,b,n in rows if n == 'A'], [615,675])

    def test_no_upper_limit(self):
        self.schedule['windows'] = {'Friday': {'start': '19:00', 'end': '19:01'}}
        rows = timetable({'A': 90}, self.schedule, date(2026, 11, 27))
        self.assertEqual(max(b for a,b,n in rows if n == 'A'), 1260)

    def test_activities(self):
        day = date(2026, 11, 27)
        self.schedule['activities'] = {'Friday': [{'name': 'Commute', 'start': '08:15', 'duration': 45}],
                                       str(day): [{'name': 'Lecture', 'start': '09:00', 'duration': 60}]}
        rows = timetable({'A': 45}, self.schedule, day)
        self.assertIn((615, 660, 'A'), rows)
        self.assertIn((360, 420, 'Grooming'), rows)
        self.assertIn((420, 495, 'Breakfast'), rows)
        self.assertEqual(rows[-1][1], 1380)
        self.assertTrue(all(b == c for (a,b,n),(c,d,m) in zip(rows,rows[1:])))

    def test_activity_overlap(self):
        self.schedule['activities'] = {'Friday': [{'name': 'Lecture', 'start': '07:30', 'duration': 60}]}
        with self.assertRaises(ValueError):
            timetable({}, self.schedule, date(2026, 11, 27))

    def test_recurrence(self):
        self.schedule['activities'] = {'Monday': [
            {'name': 'Weekly', 'start': '09:00', 'duration': 30},
            {'name': 'Monthly', 'start': '10:00', 'duration': 30,
             'repeat': 'month', 'occurrence': 2}]}
        for day, expected in [(date(2026, 12, 7), False),
                              (date(2026, 12, 14), True),
                              (date(2027, 1, 11), True),
                              (date(2026, 12, 15), False)]:
            names = [n for a,b,n in timetable({}, self.schedule, day)]
            self.assertEqual('Monthly' in names, expected)
            self.assertEqual('Weekly' in names, day.weekday() == 0)

    def test_display_defaults(self):
        rows = timetable({}, self.schedule, date(2026, 11, 27))
        self.assertEqual(rows[0], (360, 420, 'Grooming'))
        for name in ('Breakfast', 'Lunch', 'Dinner'):
            self.assertEqual(next(b-a for a,b,n in rows if n == name), 75)

    def test_calendar(self):
        plan = study_plan(self.courses, self.schedule, date(2026, 11, 27))
        self.assertEqual(sum(plan[date(2026, 11, 29)].values()), 0)
        self.assertNotIn('A', plan[date(2026, 12, 17)])
        self.assertEqual(max(plan), date(2027, 1, 28))
        for day, allocation in plan.items():
            if allocation:
                self.assertGreaterEqual(sum(allocation.values()), daily_hours(self.schedule, day) * 60)
                self.assertTrue(all(m % 15 == 0 for m in allocation.values()))
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'calendar.html'
            write_calendar(self.courses, self.schedule, date(2026, 11, 27), path, datetime(2026, 11, 27, 7, 30))
            html = path.read_text()
            self.assertIn('Exam: A', html)
            self.assertIn('Current activity', html)
            self.assertIn('class="tbd"', html)
            self.assertIn('color: red', html)
            self.assertIn('Rest day', html)
            self.assertIn('January 2027', html)


if __name__ == '__main__':
    unittest.main()
