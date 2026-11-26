# Study Time Allocation

A deterministic model for allocating daily study time based on exam proximity, difficulty and ECTS.

## Model

$$h_i = H\frac{D_i E_i/R_i}{\sum_j D_j E_j/R_j}$$

- H: available study hours (default: 6)
- D: difficulty between 0 and 1
- E: ECTS credits
- R: calendar days until the exam

Only courses with future exams are included. Set `"completed": true` to exclude a course early. Exam day itself is excluded to avoid division by zero. Previous study deficits are ignored. Allocations are rounded to whole minutes using the largest remainder method, preserving the daily budget whenever positive weights exist.

## Usage

Requires Python 3. No external dependencies.

```sh
python3 main.py
python3 main.py --hours 4.5
python3 main.py --hours 6 --date 2026-11-26
python3 -m unittest
```

Edit `courses.json` to change courses, exam dates, difficulty or ECTS. The initial dates are derived from the remaining days on 2026-11-26.
