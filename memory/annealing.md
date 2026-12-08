# Simulated annealing

Implementation: [`src/annealing.py`](../src/annealing.py) · Tests: [`tests/test_annealing.py`](../tests/test_annealing.py) · Experiment: [`experiments/annealing_experiment.py`](../experiments/annealing_experiment.py)

## Model

Simulated annealing is a local search (`05-Recherche-Locale.pdf`, pp. 25–31). Unlike greedy construction and backtracking, it does not build a timetable step by step. It starts from a complete, valid timetable and improves it.

- **State:** a complete, valid timetable (exam → slot).
- **Initial state:** the timetable returned by backtracking, which always exists on our instances and is not optimised for the penalty.
- **Successors (neighbourhood):** two kinds of moves, chosen with probability 1/2 each:
  - **Shift:** move one random exam to a random slot where none of its conflict neighbours sits.
  - **Swap:** exchange two whole slots (every exam in slot a goes to b and vice versa).
- **Objective function E:** the shared successive-gap penalty `timetable_penalty`, to be **minimised**.

Both moves preserve feasibility. A shift only uses slots returned by `legal_moves`, which excludes the slots of conflicting exams. A swap keeps exams that were in different slots in different slots, so no student gains a clash. The shared scorer also rejects any invalid timetable, and the returned best timetable is checked by `is_valid_timetable`.

The swap move was added after testing. On the 20-exam / 4-slot instances, the median number of exams with at least one legal shift is 0.5 out of 20, so with shifts alone annealing accepted 0 moves out of 5,296 on instance seed 0.

## Algorithm
```
current ← start, best ← start, T ← T0
while T > T_min:
    next ← random successor of current (swap or shift)
    ΔE ← E(current) − E(next)
    if ΔE ≥ 0: current ← next
    else: current ← next with probability e^(ΔE / T)
    if E(current) < E(best): best ← current
    T ← α · T
return best
```

Settings: T0 = 2, α = 0.999, T_min = 0.01, swap probability 0.5. This gives 5,296 iterations per run, whatever the instance size.

- **Why T0 = 2:** a typical worsening move costs about 0.5 to 1. At the start, a move that is worse by 1 is accepted with probability e^(−1/2) ≈ 0.61. At T = 0.1 the probability is e^(−10) ≈ 0.00005, and at the end it is practically zero. The search therefore explores at first and behaves like hill-climbing at the end.
- **Equal moves (ΔE = 0):** always accepted. These are the sideways moves from the hill-climbing slides.
- **Best timetable:** the course pseudo-code returns `current`. We keep the best timetable seen, so the result is never worse than the start.
- **Reproducibility:** randomness comes from `Random(seed)`. The seed is stored in the result, and the same seed gives the same run.

The result object records the start and best penalties, the best timetable, the iteration and accepted-move counts, the runtime, the seed, and the penalty history after every iteration.

## Tests

Seven tests in `tests/test_annealing.py` check that:

- on the four-exam example, the start (penalty 2, already optimal) is kept and the result is valid;
- one student with exams in slots 1, 2, 3 (penalty 2) is improved to the minimum penalty 1 (e.g. slots 1, 3, 5);
- an invalid starting timetable raises `ValueError`;
- the same seed gives the same best timetable and the same history;
- `legal_moves` excludes the current slot and the slots of conflict neighbours;
- swapping two slots keeps the seven-exam timetable valid;
- the history starts at the start penalty, has one entry per iteration, and the best penalty is never above it.

## Experiment

Run from the repository root:

```bash
python experiments/annealing_experiment.py
```

The instances are the 60 shared synthetic instances (`make_instance`, instance seeds 0–19). The start is the backtracking timetable. Every returned timetable is validated.

**Table 1:** one annealing run (seed 0) per instance. Greedy B is the penalty-aware greedy on the instances where it succeeds.

| Exams | Slots | Start mean | Annealing mean | Improvement | Greedy B mean (solved) | Median ms |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 4 | 74.67 | 72.15 | 3.4% | 74.75 (19/20) | 148 |
| 50 | 6 | 148.89 | 131.84 | 11.4% | 132.41 (7/20) | 444 |
| 100 | 8 | 290.26 | 184.68 | 36.4% | 196.69 (20/20) | 1231 |

**Table 2:** one instance per size (instance seed 0), same start, annealing seeds 0–4.

| Exams | Slots | Start | Best min | Best mean | Best max | Std dev |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 4 | 78.25 | 74.25 | 74.25 | 74.25 | 0.00 |
| 50 | 6 | 138.31 | 117.25 | 118.36 | 119.69 | 1.01 |
| 100 | 8 | 283.44 | 181.86 | 183.74 | 184.77 | 1.15 |

Times are from one local run.

### Interpretation

- **Improvement grows with size.** Annealing improved the backtracking start at every size, and the improvement grows with the number of free slots: 3.4%, then 11.4%, then 36.4%. With more slots, more exams can move, so the neighbourhood is larger.
- **Comparison with greedy.** The mean annealing penalty is lower than greedy B's at every size. The greedy means only cover the instances greedy B solved (7/20 at 50 exams), so this is not a paired comparison. Annealing works on all 60 instances because it starts from backtracking.
- **Seed variability is small:** about 1 penalty point of standard deviation for 50 and 100 exams. On the tight 20-exam instance, almost no shift is possible, so annealing can mainly reorder the 4 slots (4! = 24 orders). Every seed reaches the same penalty, 74.25.
- **The price is time:** about 0.15 to 1.2 s per run, against under 20 ms (median) for greedy or backtracking.

## Time and memory costs

Let n be the number of exams, k the number of slots, R the total registration size, and I the number of iterations. I = ⌈ln(T_min/T0) / ln α⌉ = 5,296 is fixed by the cooling schedule and does not depend on n.

- **Per iteration:**
  - a shift costs O(deg + k) to find the legal slots;
  - a swap costs O(n);
  - copying the candidate costs O(n);
  - recomputing the full penalty with `timetable_penalty` (validation plus scoring) costs O(n + R + Σ_s r_s log r_s), and this dominates.
- **Total time:** O(n² + I · (n + R + Σ_s r_s log r_s)), including the shared conflict matrix.
- **Memory:** O(n²) for the shared conflict matrix, O(n) for the current, candidate and best timetables, and O(I) for the history. Local search does not store visited states (course, slide 8).

## Limits

- **No guarantee:** like all local search, annealing gives no guarantee of optimality. We do not know how far the results are from the best possible penalty.
- **Fixed number of iterations:** the iteration count does not grow with the instance. At 100 exams there are only about 53 iterations per exam, so longer runs could improve the result further.
- **Full penalty recomputation:** every iteration recomputes the whole penalty. Recomputing only the students of the moved exams, as the greedy constructor does, would be faster.
- **Weak neighbourhood on tight instances:** when slots are tight, shifts are almost impossible and swaps only reorder whole slots. Annealing cannot regroup exams there.
- **Data and timing:** the instances are synthetic, so the results describe this generator, not a real university. Times come from one run.