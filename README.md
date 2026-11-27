# Study Time Allocation

## Weekly schedule

Let $t$ denote the current date and $d(t)$ its weekday. Define the weekly study schedule as

$$\mathbf H=(H_1,\ldots,H_7).$$

The number of study days and weekly budget are

$$N=\sum_{d=1}^7\mathbf 1_{\{H_d>0\}},\qquad H^{week}=\sum_{d=1}^7H_d.$$

## Allocation

For course $i$, let $T_i$ be its exam date, $D_i$ its difficulty and $E_i$ its ECTS credits. Remaining time is

$$R_i(t)=T_i-t.$$

For active courses $A(t)=\{i:R_i(t)>0\}$, define the priority weight

$$w_i(t)=\frac{D_iE_i}{R_i(t)}.$$

The proportional allocation rule is

$$h_i(t)=H_{d(t)}\frac{w_i(t)}{\sum_{j\in A(t)}w_j(t)}.$$

For positive aggregate weight, $\sum_{i\in A(t)}h_i(t)=H_{d(t)}$. On rest days all allocations are zero. Allocations are rounded to whole minutes using largest remainders to preserve the budget.

## Usage

Keep the existing `courses.json` (a list of objects with `name`, `exam`, `difficulty`, `ects`). Edit `schedule.json` to set weekday hours and the number of positive-hour days. The supplied schedule is illustrative.

```sh
python main.py
python main.py --date 2026-11-30
python main.py --hours 8
python -m unittest
```

Python standard library only.

## Study calendar

For start date $t_0$ and final examination $T_{max}$, evaluate the same allocation rule for every calendar date $t\in[t_0,T_{max}]$. Each date uses its own remaining exam distances and weekday budget. Examination dates are marked, but the examined course receives no allocation on or after its exam date.

```sh
python main.py --calendar
python main.py --calendar --date 2026-12-01
```

This generates `study_calendar.html` and opens it in the default browser. Rerun after changing courses or schedule. Click a date to view its daily timetable. Activities are scheduled by subject, not individual subtopics. No external calendar service or dependency is required.

## Daily timetable

Set the earliest start $L_d$ for each weekday under `windows` in `schedule.json`. There is no configurable upper bound. Study sessions start at minute 15 of each hour, with 45 minutes of study followed by 15 minutes of break. The last session may be shorter to preserve the exact budget. Subject changes within sessions preserve exact allocations.

Candidate start times in minutes after midnight are $s_k=15+60k$, with $s_k\ge L_d$. For meal $j$, let $a_j$ be its start and $m_j$ its duration. A study session of duration $b$ is feasible if

$$[s_k,s_k+b)\cap[a_j,a_j+m_j)=\varnothing$$

for every meal. Infeasible slots are skipped. Meals replace overlapping breaks. The scheduler stops when the allocated study minutes are exhausted; it raises an error if the budget cannot fit before midnight, rather than moving study into another calendar day. Meals appear even on rest days.

Configure meal starts and durations (minutes) under `meals`. Defaults are breakfast 06:00, lunch 12:00, dinner 18:00, each 60 minutes. Zero duration disables a meal. Meal settings apply to every weekday.

```sh
python main.py --daily
python main.py --calendar
```
