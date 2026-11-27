import json
import argparse
from datetime import date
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
    minutes = round(hours * 60)
    raw = {name: minutes * weight / total for name, weight in weights.items()}
    allocation = {name: int(value) for name, value in raw.items()}
    remaining = minutes - sum(allocation.values())
    ranked = sorted(raw, key=lambda name: raw[name] - allocation[name], reverse=True)
    for name in ranked[:remaining]:
        allocation[name] += 1
    return allocation


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--date', type=date.fromisoformat, default=date.today())
    parser.add_argument('--hours', type=float)
    args = parser.parse_args()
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


if __name__ == '__main__':
    main()
