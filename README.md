# Study Time Allocation Model

A deterministic model for allocating a fixed daily study time budget across courses, accounting for examination proximity, difficulty and academic workload.

## 1. The model

Consider a student enrolled in $n$ courses, indexed by $i=1,\ldots,n$. Time $t$ is measured in calendar days. Let $T_i$ denote the examination date of course $i$. The remaining time until the examination is given by

$$
R_i(t)=T_i-t. \tag{1}
$$

Let $D_i\in[0,1]$ denote the perceived difficulty of course $i$ and $E_i>0$ its ECTS credits. Both are assumed constant over time.

Let $\mathcal{I}_t$ denote the set of courses not marked as completed and for which $R_i(t)>0$. All subsequent sums are taken over this set.

### 1.1 The time constraint

The student has $H_t\geq 0$ hours available for studying on day $t$. Let $h_i(t)$ denote the time allocated to course $i$. Assuming at least one active course has positive difficulty, the allocation must satisfy

$$
\sum_{i\in\mathcal{I}_t}h_i(t)=H_t,\qquad h_i(t)\geq 0. \tag{2}
$$

### 1.2 Course weights

We assign each active course a weight

$$
w_i(t)=\frac{D_iE_i}{R_i(t)}. \tag{3}
$$

The weight is increasing in difficulty and ECTS credits and decreasing in the remaining time until the examination. In particular, for $D_i>0$,

$$
\frac{\partial w_i}{\partial R_i}=-\frac{D_iE_i}{R_i^2}<0. \tag{4}
$$

Thus, other things equal, a course receives greater priority as its examination approaches.

### 1.3 Time allocation

Assume that study time is proportional to course weights, such that

$$
h_i(t)=\lambda_t w_i(t). \tag{5}
$$

Substituting (5) into the time constraint (2) and solving for $\lambda_t$ yields

$$
\lambda_t=\frac{H_t}{\sum_{j\in\mathcal{I}_t}w_j(t)}. \tag{6}
$$

Substituting (3) and (6) into (5), we obtain the allocation rule

$$
\boxed{h_i(t)=H_t\frac{D_iE_i/R_i(t)}{\displaystyle\sum_{j\in\mathcal{I}_t}D_jE_j/R_j(t)}}. \tag{7}
$$

Equation (7) determines the daily allocation of study time. Courses with zero difficulty receive zero time. If all active weights are zero, no allocation is made.

## 2. Properties of the model

Define the share of total study time allocated to course $i$ as

$$
s_i(t)=\frac{w_i(t)}{\sum_{j\in\mathcal{I}_t}w_j(t)},\qquad \sum_{i\in\mathcal{I}_t}s_i(t)=1. \tag{8}
$$

For two active courses with positive weights and $H_t>0$, equation (7) implies

$$
\frac{h_i(t)}{h_j(t)}=\frac{D_i}{D_j}\frac{E_i}{E_j}\frac{R_j(t)}{R_i(t)}. \tag{9}
$$

Hence, for otherwise identical courses, a course with half the remaining time receives twice as much study time as the other.

Holding other courses' weights fixed, the elasticity of allocated time with respect to remaining time is

$$
\frac{\partial\ln h_i}{\partial\ln R_i}=-(1-s_i). \tag{10}
$$

The response of allocated time is therefore less than proportional in absolute terms whenever $0<s_i<1$, owing to the fixed time budget.

## 3. Numerical implementation

The model is evaluated each day using the current date. Courses are removed from the active set on their examination date or when marked as completed.

Let $M_t=\operatorname{round}(60H_t)$ denote the daily budget in minutes. The unrounded minute allocation is

$$
m_i^*(t)=M_ts_i(t). \tag{11}
$$

Each allocation is initially rounded down. The remaining minutes are assigned in descending order of fractional remainders. This ensures that the integer allocations $m_i(t)$ satisfy

$$
\sum_{i\in\mathcal{I}_t}m_i(t)=M_t. \tag{12}
$$

This equality applies whenever the sum of active weights is positive.

## 4. Usage

Requires Python 3.8 or later. No external dependencies.

```bash
python3 main.py
python3 main.py --hours 4.5
python3 main.py --hours 6 --date 2026-12-01
python3 -m unittest test_model
```

The default daily budget is six hours. Course parameters are specified in `courses.json`:

```json
{"name": "Data Handling", "exam": "2026-12-17", "difficulty": 0.8, "ects": 4}
```

Set `"completed": true` to exclude a course before its examination date.

## 5. Limitations

The model is a static allocation rule evaluated repeatedly over time. It does not track accumulated study time, learning progress, diminishing returns or minimum preparation requirements. Difficulty and ECTS serve as proxies for study needs. The allocation is feasible by construction but is not derived from an empirically estimated learning technology or an intertemporal optimization problem.
