import argparse
import json
from datetime import date
from pathlib import Path
from math import isfinite


def allocate(courses, hours=6, today=None):
    today = today or date.today()
    if not isfinite(hours) or hours < 0:
        raise ValueError("Hours must be finite and non-negative.")
    weights = []
    for course in courses:
        remaining = (date.fromisoformat(course["exam"]) - today).days
        difficulty, ects = course["difficulty"], course["ects"]
        if not 0 <= difficulty <= 1 or not isfinite(ects) or ects <= 0:
            raise ValueError("Difficulty must be in [0, 1] and ECTS positive.")
        if remaining > 0 and not course.get("completed", False):
            weights.append((course["name"], remaining, difficulty * ects / remaining))
    total = sum(w for _, _, w in weights)
    if not total:
        return []
    minutes = round(hours * 60)
    raw = [minutes * w / total for _, _, w in weights]
    rounded = [int(x) for x in raw]
    order = sorted(range(len(raw)), key=lambda i: raw[i] - rounded[i], reverse=True)
    for i in order[:minutes - sum(rounded)]:
        rounded[i] += 1
    return [(name, remaining, m) for (name, remaining, _), m in zip(weights, rounded)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hours", type=float, default=6)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    courses = json.loads(Path(__file__).with_name("courses.json").read_text())
    result = allocate(courses, args.hours, args.date)
    for name, days, minutes in result:
        print(f"{name}: {minutes // 60}h {minutes % 60:02d}m ({days} days remaining)")
    print(f"Total: {sum(m for _, _, m in result)} min" if result else "No active courses with positive weight.")
