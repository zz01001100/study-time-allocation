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

For positive aggregate weight, $\sum_{i\in A(t)}h_i(t)=H_{d(t)}$. On rest days all allocations are zero. Each positive course allocation is rounded upward to a multiple of 15 minutes: $m_i=15\lceil 60h_i/15\rceil$. Zero allocations remain zero. The scheduled total can exceed the nominal daily budget by less than 15 minutes per active course.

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

Set the earliest start $L_d$ for each weekday under `windows` in `schedule.json`. There is no configurable upper bound. Study sessions start at minute 15 of each hour, with 45 minutes of study followed by 15 minutes of break. The last session may be 15 or 30 minutes. Subject changes within sessions occur only at 15-minute boundaries and preserve rounded allocations.

Candidate start times in minutes after midnight are $s_k=15+60k$, with $s_k\ge L_d$. For fixed activity $j$, let $a_j$ be its start and $m_j$ its duration. A study session of duration $b$ is feasible if

$$[s_k,s_k+b)\cap[a_j,a_j+m_j)=\varnothing$$

for every fixed activity. Infeasible slots are skipped. Fixed activities replace overlapping breaks. The scheduler stops when the allocated study minutes are exhausted; it raises an error if the budget cannot fit before midnight, rather than moving study into another calendar day. Meals appear even on rest days.

Configure meal starts and durations (minutes) under `meals`. Defaults are breakfast 07:00, lunch 12:00, dinner 18:00, each 75 minutes. Zero duration disables a meal. Meal settings apply to every weekday.

```sh
python main.py --daily
python main.py --calendar
```

## Fixed activities

Grooming defaults to 06:00 for 60 minutes; configure it under `routine`. Meals remain under `meals`. Zero duration disables a routine or meal. Add commitments under `activities`, keyed by `daily`, weekday name, or ISO date. All matching commitments are combined. Overlapping fixed activities raise an error. For example:

```json
"activities": {
  "Monday": [
    {"name": "Commute", "start": "08:15", "duration": 45},
    {"name": "Lecture", "start": "09:00", "duration": 120}
  ],
  "2026-12-01": [
    {"name": "Appointment", "start": "14:00", "duration": 30}
  ]
}
```

Unoccupied intervals from 06:00 until 23:00 are labelled TBD in red in the HTML calendar. Explicit activities before 06:00 remain visible. The 23:00 boundary applies only to TBD; study may continue until midnight. Greedy subject selection is unchanged; it uses rounded allocations. Fixed commitments do not reduce the effective study budget. If the budget cannot fit, an error is raised.

Weekday activities repeat weekly by default (`"repeat": "week"`). For monthly recurrence use `"repeat": "month"` and optionally `"occurrence": 1` through `5` (default 1). This selects the nth occurrence of the specified weekday in each calendar month; a missing fifth weekday is skipped. For example, the second Monday of each month:

```json
{"name": "Meeting", "start": "10:00", "duration": 60, "repeat": "month", "occurrence": 2}
```

ISO-date activities remain one-off; `daily` activities remain daily.

## Current activity

The terminal output and HTML calendar include a table showing the activity at the local time the script was launched, using today’s timetable even when a different calendar start date is selected. The table is a snapshot; rerun the script to refresh it. Intervals include their start but exclude their end. Outside displayed intervals, the table reports no scheduled activity.
