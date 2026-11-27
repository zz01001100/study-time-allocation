import json
import argparse
import calendar
from html import escape
import webbrowser
from datetime import date, timedelta, datetime
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def load(filename):
    return json.loads((ROOT / filename).read_text())


def daily_hours(schedule, today):
    hours = [schedule[day] for day in WEEKDAYS]
    if any(not 0 <= h <= 24 for h in hours):
        raise ValueError('Invalid daily study hours.')
    if sum(h > 0 for h in hours) != schedule['study_days']:
        raise ValueError('Study days do not match schedule.')
    return hours[today.weekday()]


def allocate(courses, hours, today):
    if not 0 <= hours <= 24:
        raise ValueError('Invalid study hours.')
    weights = {}
    for course in courses:
        R = (date.fromisoformat(course['exam']) - today).days
        if R > 0:
            weights[course['name']] = course['difficulty'] * course['ects'] / R
    total = sum(weights.values())
    if not total:
        return {}
    return {name: 15 * ceil(hours * 60 * weight / total / 15)
            for name, weight in weights.items()}


def study_plan(courses, schedule, start):
    end = max((date.fromisoformat(c['exam']) for c in courses), default=start)
    return {day: allocate(courses, daily_hours(schedule, day), day)
            for i in range(max(0, (end - start).days + 1))
            for day in [start + timedelta(days=i)]}


def clock_minutes(value):
    h, m = map(int, value.split(':'))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError('Invalid clock time.')
    return 60 * h + m


def clock(value):
    return f'{value // 60:02d}:{value % 60:02d}'


DEFAULT_MEALS = {
    'Breakfast': {'start': '07:00', 'duration': 75},
    'Lunch': {'start': '12:00', 'duration': 75},
    'Dinner': {'start': '18:00', 'duration': 75},
}


def timetable(allocation, schedule, day):
    window = schedule.get('windows', {}).get(WEEKDAYS[day.weekday()], {})
    start = clock_minutes(window.get('start', '08:00'))
    fixed = {'Grooming': {'start': '06:00', 'duration': 60}}
    fixed.update(schedule.get('routine', {}))
    fixed.update(schedule.get('meals', DEFAULT_MEALS))
    activities = list(fixed.items())
    for key in ('daily', WEEKDAYS[day.weekday()], day.isoformat()):
        for activity in schedule.get('activities', {}).get(key, []):
            recurrence = activity.get('repeat', 'week')
            if recurrence not in ('week', 'month'):
                raise ValueError('Invalid recurrence: use week or month.')
            if recurrence == 'month' and key in WEEKDAYS:
                occurrence = activity.get('occurrence', 1)
                if not isinstance(occurrence, int) or not 1 <= occurrence <= 5:
                    raise ValueError('Monthly occurrence must be 1–5.')
                if (day.day - 1) // 7 + 1 != occurrence:
                    continue
            elif recurrence == 'month':
                raise ValueError('Monthly recurrence requires a weekday key.')
            activities.append((activity['name'], activity))
    meals = []
    for name, meal in activities:
        a = clock_minutes(meal['start'])
        duration = meal['duration']
        if not isinstance(duration, int) or duration < 0 or a + duration > 1440:
            raise ValueError('Invalid activity duration.')
        if duration:
            meals.append((a, a + duration, name))
    meals.sort()
    if any(a[1] > b[0] for a, b in zip(meals, meals[1:])):
        raise ValueError(f'{day}: fixed activities overlap.')
    remaining = {name: 15 * ceil(minutes / 15)
                 for name, minutes in allocation.items()}
    rows = list(meals)
    cursor = 15 + 60 * max(0, (start - 15 + 59) // 60)
    while any(remaining.values()):
        duration = min(45, sum(remaining.values()))
        if cursor + duration > 1440:
            raise ValueError(f'{day}: study budget cannot fit within the calendar day.')
        if any(cursor < b and cursor + duration > a for a, b, _ in meals):
            cursor += 60
            continue
        end = cursor + duration
        while cursor < end:
            name = max(remaining, key=remaining.get)
            length = min(remaining[name], end - cursor)
            rows.append((cursor, cursor + length, name))
            remaining[name] -= length
            cursor += length
        if any(remaining.values()):
            # A meal replaces any overlapping portion of the ordinary break.
            for minute in range(end, end + 15):
                if not any(a <= minute < b for a, b, _ in meals):
                    if rows[-1][2] == 'Break' and rows[-1][1] == minute:
                        rows[-1] = (rows[-1][0], minute + 1, 'Break')
                    else:
                        rows.append((minute, minute + 1, 'Break'))
            cursor = end + 15
    result = []
    cursor = 360
    for a, b, name in sorted(rows):
        if cursor < min(a, 1380):
            result.append((cursor, min(a, 1380), 'TBD'))
        result.append((a, b, name))
        cursor = max(cursor, b)
    if cursor < 1380:
        result.append((cursor, 1380, 'TBD'))
    return result


def current_activity(rows, now):
    minute = now.hour * 60 + now.minute
    return next(((a, b, name) for a, b, name in rows if a <= minute < b),
                (None, None, 'No scheduled activity'))


def current_table(rows, now):
    a, b, name = current_activity(rows, now)
    return (f'<h2>Current activity — {now:%Y-%m-%d %H:%M}</h2>'
            '<table border="1" cellpadding="6"><tr><th>Start</th><th>End</th><th>Activity</th></tr>'
            f'<tr><td>{clock(a) if a is not None else "—"}</td>'
            f'<td>{clock(b) if b is not None else "—"}</td>'
            f'<td class="{"tbd" if name == "TBD" else ""}">{escape(name)}</td></tr></table>')


def write_calendar(courses, schedule, start, path, now=None):
    now = now or datetime.now()
    plan = study_plan(courses, schedule, start)
    exams = {}
    for course in courses:
        exams.setdefault(date.fromisoformat(course['exam']), []).append(course['name'])
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<title>Study calendar</title><style>.tbd { color: red; }</style><h1>Study calendar</h1>']
    today = now.date()
    parts.append(current_table(timetable(allocate(courses, daily_hours(schedule, today), today), schedule, today), now))
    for year, month in sorted({(d.year, d.month) for d in plan}):
        parts.append(f'<h2>{calendar.month_name[month]} {year}</h2><table border="1" cellpadding="6"><tr>')
        parts.extend(f'<th>{d}</th>' for d in WEEKDAYS)
        parts.append('</tr>')
        for week in calendar.Calendar().monthdatescalendar(year, month):
            parts.append('<tr>')
            for day in week:
                if day.month != month or day not in plan:
                    parts.append('<td></td>')
                    continue
                entries = [f'<b><a href="#day-{day}">{day.day}</a></b>']
                entries.extend(f'Exam: {escape(n)}' for n in exams.get(day, []))
                entries.extend(f'{escape(n)}: {m // 60}h {m % 60:02d}m' for n, m in plan[day].items() if m)
                total = sum(plan[day].values())
                entries.append(f'Total: {total // 60}h {total % 60:02d}m' if total else 'Rest day' if daily_hours(schedule, day) == 0 else 'No study allocated')
                parts.append('<td valign="top">' + '<br>'.join(entries) + '</td>')
            parts.append('</tr>')
        parts.append('</table>')
    parts.append('<h1>Daily timetables</h1>')
    for day, allocation in plan.items():
        rows = timetable(allocation, schedule, day)
        parts.append(f'<section id="day-{day}"><h2>{day:%A, %d %B %Y}</h2>')
        parts.extend(f'<p>Exam: {escape(n)}</p>' for n in exams.get(day, []))
        if rows:
            parts.append('<table border="1" cellpadding="6"><tr><th>Start</th><th>End</th><th>Activity</th></tr>')
            parts.extend(f'<tr><td>{clock(a)}</td><td>{clock(b)}</td><td class="{"tbd" if n == "TBD" else ""}">{escape(n)}</td></tr>' for a,b,n in rows)
            parts.append('</table>')
        else:
            parts.append('<p>No study allocated.</p>')
        parts.append('<p><a href="#">Back to calendar</a></p></section>')
    if not plan:
        parts.append('<p>No upcoming exams.</p>')
    path.write_text('\n'.join(parts) + '</html>', encoding='utf-8')


def main():
    now = datetime.now()
    parser = argparse.ArgumentParser()
    parser.add_argument('--date', type=date.fromisoformat, default=now.date())
    parser.add_argument('--hours', type=float)
    parser.add_argument("--calendar", action="store_true")
    parser.add_argument('--daily', action='store_true')
    args = parser.parse_args()
    if args.calendar:
        if args.hours is not None:
            parser.error("--hours is only for single-day allocation")
        path = ROOT / "study_calendar.html"
        write_calendar(load("courses.json"), load("schedule.json"), args.date, path, now)
        print(path)
        webbrowser.open(path.as_uri())
        return
    hours = daily_hours(load('schedule.json'), args.date)
    if args.hours is not None:
        hours = args.hours
    allocation = allocate(load('courses.json'), hours, args.date)
    print(args.date, WEEKDAYS[args.date.weekday()])
    print(f'Study budget: {hours:g} hours\n')
    for name, minutes in allocation.items():
        h, m = divmod(minutes, 60)
        print(f'{name}: {h}h {m:02d}m')
    print(f'\nTotal: {sum(allocation.values())} minutes')
    today = now.date()
    current = allocation if args.date == today else allocate(load('courses.json'), daily_hours(load('schedule.json'), today), today)
    a, b, name = current_activity(timetable(current, load('schedule.json'), today), now)
    print(f'\nCurrent activity ({now:%Y-%m-%d %H:%M})')
    print(f'{"Start":<8}{"End":<8}Activity')
    print(f'{clock(a) if a is not None else "—":<8}{clock(b) if b is not None else "—":<8}{name}')
    if args.daily:
        for a, b, name in timetable(allocation, load('schedule.json'), args.date):
            print(f'{clock(a)}–{clock(b)}  {name}')


if __name__ == '__main__':
    main()
