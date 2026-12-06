# Team responsibilities

The project assigns exams to a fixed set of ordered time slots. Each exam uses one slot, and exams with shared students must use different slots. We evaluate valid timetables using the successive-gap penalty defined in the [project notes](project.md).

## 1. Muhammed Ali Karslı — Problem model and greedy construction

- Define the simplified problem, its assumptions, its inputs and outputs, and the distinction between hard constraints and the spacing preference.
- Describe the search state, initial state, legal actions, transition, and goal test. Document how student registrations produce the weighted conflict matrix.
- Provide the timetable validator and the successive-gap scorer so the other workstreams can evaluate a schedule consistently.
- Implement greedy construction. Select the exam with the fewest legal slots and compare penalty-based slot selection with the earliest legal slot baseline.
- Test the matrix, validator, scorer, and constructor on small examples. Record the results and explain when greedy construction can get stuck.

**Handoff:** The problem model, Python implementation in [timetabling.py](../timetabling.py), worked examples, and test results.

## 2. Ayşe Selen Göğüş — Backtracking with MRV and forward checking

- Model backtracking as a sequence of partial exam assignments. Start with all slots available for each exam, then use MRV to choose an unassigned exam with the fewest remaining legal slots.
- After assigning an exam, use forward checking to remove its slot from the domains of conflicting unassigned exams. Backtrack when a domain becomes empty and restore the domain changes made on that branch.
- Return a complete timetable when found. Distinguish an exhausted search from a stopped search if a time or node limit is used.
- Use the shared validator to check returned timetables. Test a feasible instance and an infeasible instance, and record runtime and the number of explored nodes or backtracks.

**Handoff:** A solver that takes a problem instance and returns a timetable or a search outcome, with a worked search trace and tests.

## 3. Resul Sanberk Kalko — Simulated annealing

- Take a valid starting timetable and generate neighboring timetables using a move such as shifting one exam to another legal slot. Document the neighborhood and check that moves preserve feasibility.
- Use the shared successive-gap scorer to compute the change in penalty. Explain how temperature controls whether a move that worsens the score is accepted.
- Define the cooling and stopping rules. Keep the best valid timetable seen during the run and record the seed when randomness is used.
- Validate the result and compare its penalty with the starting penalty. Repeat runs with different seeds and report how the final quality varies.

**Handoff:** An optimizer that takes a problem instance and a valid timetable, plus the best timetable, score history, and experiment results.

## 4. Kylian Gousselot — Interactive visualization

- Build an interface that presents a small instance, its time slots, and the exams assigned to each slot.
- Let the user inspect an exam's conflicts and see whether the current timetable is valid. Display the spacing penalty when a complete valid timetable is available.
- Provide a way to step through at least one algorithm on a small example. Show what changes at each step, such as which exam was chosen, which slots were available, and which assignment was made.
- Agree on the fields needed for the visualization with the relevant solver owner. Verify that the demo can be reproduced with a known example and prepare the demonstration flow for the presentation.

**Handoff:** A runnable interactive demo and a worked example for the final presentation.

## Integration

The current reference implementation uses exam IDs, per-student lists of exam IDs, and a slot count. A complete timetable maps each exam ID to a slot numbered from 1 to the slot count. Confirm this format as a team before coupling the components. Use the same validator and scorer when comparing outputs. Agree on trace fields only for the algorithm shown in the demo.
