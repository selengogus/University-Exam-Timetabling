# Integration example

This proposal uses the existing [Python problem model](../src/timetabling.py). Confirm the data and outcome formats with the team before wiring the components together.

## Shared input and timetable

Each registration row represents one student. Identical rows can belong to different students and must be retained. Slots are integers numbered from 1 through `slot_count`.

```json
{
  "exams": ["A", "B", "C", "D"],
  "registrations": [["A", "B"], ["A", "B"], ["B", "C"], ["C", "D"]],
  "slot_count": 3
}
```

A complete timetable maps every exam ID to its assigned slot. Here is the reference result from the existing penalty-aware greedy constructor.

```json
{"A": 3, "B": 1, "C": 3, "D": 1}
```

This timetable is valid and its penalty is **2.0**. All four students have one empty slot between their exams, contributing **0.5** each. The reference constructor places the exams in the order B, C, A, D. Another solver can return a different valid timetable.

## Proposed outcomes

| Status | Meaning |
|---|---|
| `solved` | A complete timetable passed the shared validator. |
| `dead_end` | The greedy constructor ran out of legal choices. Instance feasibility is unknown from this attempt. |
| `infeasible` | A complete search proved that no valid timetable exists. |
| `limit_reached` | The search stopped at its limit before finding a solution or proving infeasibility. |

If a common result object is needed, use `status` plus `timetable`, whose value is a mapping for `solved` and `null` for the other construction outcomes. The existing greedy function returns a mapping or `None`. An adapter could map these to `solved` and `dead_end`. Scores for complete timetables come from the shared scorer. An optimization budget can end while a valid incumbent is available, in which case the optimizer can return that timetable and record the stopping reason separately.

## Handoff checks

1. **Backtracking:** Run the solver on the example input. Pass its returned timetable to `is_valid_timetable`, then compute the penalty with `timetable_penalty`.
2. **Simulated annealing:** Use the reference timetable as the starting point. Verify a starting penalty of **2.0**, then validate the best timetable returned. Its penalty should be at most **2.0** if the starting timetable is kept as the initial best.
3. **Interactive demo:** Load the example and reference timetable. Verify the displayed assignments, valid status, and penalty of **2.0**. For a construction trace, agree on the selected exam, legal slots, chosen slot, and partial assignment after each step. Partial assignments can be displayed while the complete-timetable penalty remains unavailable.
