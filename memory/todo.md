# Project checklist

Use this checklist to track deliverables. The [team responsibilities](team-responsibilities.md) describe what each workstream hands off.

## 1. Muhammed Ali Karslı — Problem model and greedy construction

- [x] Define the fixed-slot problem, assumptions, inputs, outputs, and hard and soft constraints.
- [x] Describe the partial assignment state, initial state, legal actions, transition, and goal test.
- [x] Build the weighted conflict matrix from student registrations.
- [x] Implement timetable validation and the successive-gap scorer.
- [x] Implement greedy exam selection, penalty-based slot selection, and the earliest-slot baseline.
- [x] Test conflict counts, invalid schedules, successive-gap scoring, and the worked four-exam example.
- [x] Add a feasible instance where greedy gets stuck and verify a complete timetable for it.
- [x] Compare both greedy variants on the same larger instances. Record completion rate, penalty for valid schedules, and runtime.
- [x] Document the results, time and memory costs, and the limitations of the greedy approach.

## 2. Ayşe Selen Göğüş — Backtracking with MRV and forward checking

- [x] Represent partial assignments and the legal slots remaining for each unassigned exam.
- [x] Implement MRV selection, forward checking after each assignment, and domain restoration on backtracking.
- [x] Return a complete timetable or a clear search outcome. Distinguish exhausted search from budget expiry if a limit is used.
- [x] Validate returned timetables with the shared validator. Test a feasible instance, an infeasible instance, and a case that requires undoing a branch.
- [x] Prepare a short search trace showing MRV, domain pruning, and a backtrack.
- [x] Measure runtime and explored nodes or backtracks on agreed instances. Document the results and explain the search limits.

## 3. Resul Sanberk Kalko — Simulated annealing

- [X] Accept a valid starting timetable and define a neighborhood that preserves feasibility.
- [X] Use the shared scorer to evaluate moves. Implement and explain the temperature-dependent acceptance rule.
- [X] Set the cooling schedule and stopping rule. Record the random seed and retain the best valid timetable seen.
- [X] Verify that candidate moves preserve constraints and that the returned best timetable passes validation.
- [X] Run multiple seeds from the same starting timetable. Record starting and best penalties, runtime, and score history.
- [X] Document the chosen settings, observed variability, and limitations of the neighborhood.

## 4. Kylian Gousselot — Interactive visualization

- [X] Build a timetable view that shows a selected instance, its slots, and assigned exams.
- [X] Let the user inspect an exam's conflicts. Show timetable validity and display the penalty for complete, valid schedules.
- [X] Agree on trace data with the relevant solver owner and let users step through at least one algorithm on a small example.
- [X] Show what each step changes, including the selected exam, eligible slots, and chosen assignment for a construction trace.
- [X] Verify the demo against a worked example and document how to run it.
- [ ] Prepare a short demonstration sequence for the French presentation.

## Whole team — Integration and submission

- [x] Draft a shared integration example using the existing greedy implementation.

- [ ] Review and approve the [shared data proposal](integration.md) for instance input, timetable output, and solver outcomes. Use the same validator and scorer across workstreams.
- [ ] Agree on the experiment instances, budgets, and metrics. Document the source and version of any external data.
- [ ] Run the components together on a common example and verify that solver results, scores, and the demo agree.
- [ ] Each team member completes their own entries in the [human-only AI usage record](ai-usage.md).
- [ ] Consolidate the results and limitations in the final report of at most five pages, using the two-column IEEE conference format. Include the required AI usage disclosure based on the completed record.
- [ ] Rehearse the French presentation and interactive demo at least once within the strict 10-minute limit. Every member should be able to explain the full project.
