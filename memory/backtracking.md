# Backtracking with MRV and forward checking

Implementation: [`src/backtracking.py`](../src/backtracking.py) · Tests: [`tests/test_backtracking.py`](../tests/test_backtracking.py) · Experiment: [`experiments/backtracking_experiment.py`](../experiments/backtracking_experiment.py)

## Model

The search uses the same problem model as the greedy constructor (see [project notes](project.md)).

- **State:** a partial timetable (exam → slot) plus, for every unassigned exam, its *domain*: the slots still legal for it.
- **Initial state:** empty timetable; every domain is `{1, …, k}`.
- **Action:** assign a slot from the selected exam's domain.
- **Goal test:** every exam is assigned. Forward checking guarantees that assigned exams never clash, and the shared validator `is_valid_timetable` checks the returned timetable again.

The conflict graph comes from the shared `conflict_matrix`: two exams are neighbors when at least one student takes both.

## Algorithm

```
search():
    if every exam is assigned: return success
    exam ← MRV choice among unassigned exams
    for slot in domain(exam), ascending:
        assign exam → slot
        forward checking: remove slot from the domains of unassigned neighbors
        if no domain became empty and search() succeeds: return success
        undo: restore the removed slots, unassign exam      (one backtrack)
    return failure
```

- **MRV (minimum remaining values):** choose the unassigned exam with the smallest domain. Ties go to the exam with the most unassigned neighbors (degree heuristic), then to the smallest exam ID. This is the same priority as the greedy constructor, so the two methods differ only in what happens after a bad choice.
- **Forward checking:** after `exam → slot`, `slot` is removed from each unassigned neighbor's domain. If a domain becomes empty (*wipeout*), this branch cannot lead to a solution, so the search stops exploring it immediately.
- **Restoration:** each assignment records the exact `(neighbor, slot)` pairs it removed. Undoing the assignment adds exactly those pairs back, so sibling branches see the domains as they were before.
- **Slot order:** ascending. Backtracking only looks for feasibility; it does not minimize the penalty.

## Outcomes

`backtracking_timetable(problem, max_nodes=None, time_limit=None, record_trace=False)` returns a `SearchResult`:

| Field | Meaning |
|---|---|
| `status` | `solved`, `infeasible` or `limit_reached` (labels from the [shared proposal](integration.md)) |
| `timetable` | the timetable when `solved`, otherwise `None` |
| `nodes` | number of slot assignments tried |
| `backtracks` | number of assignments undone |
| `elapsed_ms` | wall-clock time of the search |
| `trace` | list of search events when `record_trace=True` |

`infeasible` is returned only when the whole tree was explored without a budget stopping it, so it is a proof that no valid timetable exists. `limit_reached` means the node or time budget ran out first; feasibility is unknown.

Trace events (JSON-friendly, usable by the visualization):

- `{"event": "select", "exam", "domain"}`: the exam chosen by MRV and its remaining slots
- `{"event": "assign", "exam", "slot", "pruned": [{"exam", "slot"}, …]}`: the assignment and what forward checking removed
- `{"event": "wipeout", "exam"}`: a neighbor's domain became empty
- `{"event": "undo", "exam", "slot"}`: a backtrack
- `{"event": "end", "status"}`

## Worked trace

Seven exams, three slots, conflicts AC, AE, AF, BC, BD, BG, CD, EF, EG, FG. This is the regression instance where both greedy variants get stuck.

| # | Event | Detail |
|---:|---|---|
| 1 | select A | domain {1,2,3}: all domains have 3 slots and A, B, C, E, F, G all have 3 neighbors, so the exam ID decides |
| 2 | assign A → 1 | prune 1 from C, E, F |
| 3 | select C | domain {2,3} |
| 4 | assign C → 2 | prune 2 from B, D |
| 5 | select B → assign B → 1 | prune 1 from D, G; D now has {3} |
| 6 | assign D → 3 | |
| 7 | assign E → 2 | prune 2 from F, G |
| 8 | assign F → 3 | prune 3 from G → **G's domain is empty (wipeout)** |
| 9 | undo F → 3, undo E → 2 | |
| 10 | assign E → 3, then F → 2 | prune 2 from G → **wipeout again** |
| 11 | undo F, E, D, then **undo B → 1** | the real mistake was B → 1, three levels up |
| 12 | assign B → 3 | prune 3 from D, G |
| 13 | D → 1, E → 2, F → 3, G → 1 | solved |

Result: `A=1, B=3, C=2, D=1, E=2, F=3, G=1`, valid, 13 nodes, 6 backtracks. Step 8 shows forward checking detecting the dead end at F, before G is even selected. Step 11 shows why greedy fails here: the bad decision (B → 1) is only revealed several assignments later, and only a search that can undo it recovers.

## Tests

Run `python3 -B -m unittest discover -s tests -v` from the repository root. All 14 tests pass (6 greedy, 8 backtracking).

| Test | Checks |
|---|---|
| worked example | the four-exam example is solved with 0 backtracks and passes the validator |
| infeasible triangle | 3 mutually conflicting exams, 2 slots → `infeasible` |
| complete graph | 4 mutually conflicting exams: `infeasible` with 3 slots, `solved` with 4 |
| greedy dead end | greedy returns `None`; backtracking returns a valid timetable and needs > 0 backtracks |
| domain restoration | the trace contains wipeouts and undos and the search still succeeds (it would wrongly report `infeasible` if pruned slots were not restored) |
| trace | the first steps match the worked trace above (MRV choice and pruned slots) |
| node limit | `max_nodes=3` gives `limit_reached`, not `infeasible` |
| trace off by default | `trace` is `None` unless requested |

## Experiment

Run `python experiments/backtracking_experiment.py`. Same 60 synthetic instances as the [greedy comparison](greedy-experiments.md) (seeds 0–19), plus the same instances with one slot fewer than the generator used. Budget: 200,000 nodes or 10 s per instance. Each returned timetable is checked with the shared validator.

| Exams | Generator slots | Used slots | Solved | Infeasible | Limit | Greedy (earliest) solved | Median nodes | Max nodes | Median backtracks | Max backtracks | Median ms | Max ms | Mean penalty |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 4 | 4 | 20/20 | 0/20 | 0/20 | 19/20 | 20 | 24 | 0 | 4 | 0.18 | 0.24 | 74.67 |
| 50 | 6 | 6 | 20/20 | 0/20 | 0/20 | 11/20 | 50 | 1271 | 0 | 1221 | 0.82 | 19.12 | 148.89 |
| 100 | 8 | 8 | 20/20 | 0/20 | 0/20 | 20/20 | 100 | 100 | 0 | 0 | 3.04 | 4.44 | 290.26 |
| 20 | 4 | 3 | 0/20 | 20/20 | 0/20 | 0/20 | 15 | 21 | 15 | 21 | 0.13 | 0.43 | — |
| 50 | 6 | 5 | 1/20 | 19/20 | 0/20 | 0/20 | 3085 | 16165 | 3085 | 16165 | 69.21 | 347.47 | 151.62 |
| 100 | 8 | 7 | 20/20 | 0/20 | 0/20 | 20/20 | 100 | 100 | 0 | 0 | 4.44 | 5.83 | 290.26 |

Times are from one local run. Mean penalty is over the instances backtracking solved, so it is not a paired comparison with the greedy table.

### Interpretation

- **Completeness.** Backtracking solved all 60 instances where a valid timetable is known to exist, including the 9 50-exam instances where the earliest-slot greedy got stuck. On those, it needed up to 1,221 backtracks; on most instances it needed none, because MRV and forward checking already lead straight to a solution.
- **Proving infeasibility costs more than finding a solution.** With one slot fewer, backtracking proved 39 instances infeasible. A greedy failure on these says nothing; backtracking gives a certificate. But a proof requires exploring the whole tree: at 50 exams and 5 slots the median rose from 50 to 3,085 nodes, and the maximum to 16,165. This is the exponential cost of complete search.
- **100 exams with 7 slots** were all solved without backtracking, so the generator's 8 slots were more than needed. The difficulty depends on how tight the slot count is, not only on the number of exams.
- **Quality.** With slots tried in ascending order and no backtracks, backtracking builds the same timetable as the earliest-slot greedy (same mean penalty 290.26 at 100 exams). It does not optimize the penalty; that is the role of simulated annealing, which can start from a backtracking timetable when greedy fails.

## Time and memory costs

Let n be the number of exams, k the number of slots and d the maximum number of conflict neighbors of an exam.

- **Worst-case time:** the search tree has depth n and branching factor at most k, so O(kⁿ) nodes. Graph coloring with k ≥ 3 is NP-complete, so no complete method avoids exponential worst cases in general.
- **Cost per node:** MRV scans the unassigned exams and their neighbors, O(n·d); forward checking visits the neighbors of the assigned exam, O(d).
- **Memory:** O(n²) for the dense conflict matrix built by the shared code, O(nk) for the domains, and O(n·d) for the removal records along the current branch (depth-first search keeps only one branch). With `record_trace=True`, the trace grows with the number of nodes.
- **Recursion depth:** one Python stack frame per assigned exam. Python's default limit (1,000) is enough for the instances used here.

## Limits

- Complete search is exponential in the worst case; the node and time limits keep runs bounded but then give no answer about feasibility.
- Forward checking only looks one step ahead (direct neighbors). Stronger propagation such as arc consistency (AC-3) could detect some dead ends earlier.
- The slot order is fixed (ascending). A least-constraining-value order could reduce backtracks.
- The synthetic instances come from one generator; results do not transfer directly to real university data.
