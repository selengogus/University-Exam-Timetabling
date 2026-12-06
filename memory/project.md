# Project notes

## Scope and formulation

University examination timetabling can include exam periods, rooms, capacities, durations, and institutional rules. Our simplified model uses a fixed ordered set of slots numbered 1 through k. Every exam lasts one slot and can initially use any slot. Room allocation, capacity, and calendar rules are outside the model.

- **Input** is the exam identifiers, each student's exam registrations, and k. A proposed shared representation is an exam ID list, a collection of per-student exam ID lists, and the slot count. This is a proposal for team review.
- **Output** is a mapping from exam ID to slot. Every exam must appear exactly once in a complete timetable.
- **Conflict matrix** entry c(i,j) counts students enrolled in both distinct exams. Count each unordered pair once per student, mirror the counts, and set the diagonal to zero. Keep the original registrations for scoring.
- **Hard constraints** (*contraintes dures*) require every exam to use a valid slot and every pair with c(i,j) > 0 to use different slots.
- **Soft preference** (*contrainte souple*) favors more space between a student's successive exams.

The *état* is a partial mapping from exams to slots. The *état initial* is empty. An *action* assigns an unplaced exam to a slot unused by its assigned conflict neighbors. The *transition* adds that assignment. The *test de but* checks that the mapping is complete and clash-free. The conflict matrix is fixed input.

Feasibility corresponds to k-coloring the conflict graph. Exams are vertices, positive conflict entries are edges, and slots are colors. The decision problem is NP-complete for fixed k ≥ 3. An assignment tree has depth at most the number of exams and at most k slot choices per level. The greedy constructor follows one branch.

## Objective and greedy construction

For each student, sort their placed exams by slot. For each pair of successive exams, let g be the slot difference minus one. Add 2⁻ᵍ to the score. A student with fewer than two placed exams contributes zero. Minimize the total. A gap of zero costs 1, a gap of one costs 0.5, and a gap of two costs 0.25. Feasibility is checked separately. This objective is specific to this project. One zero gap costs the same as two one-slot gaps.

1. Start with an empty assignment.
2. Compute legal slots for every unplaced exam. If any has none, report that the greedy construction got stuck.
3. Select the exam with the fewest legal slots. Break ties by the largest number of unplaced conflict neighbors, then ascending exam ID.
4. For each legal slot, evaluate the change in the partial score. Inserting an exam between two placed exams replaces the old gap with two new gaps. Choose the slot with the smallest increase, breaking ties by earliest slot.
5. Record the placement and repeat until the complete timetable can be validated.

A greedy failure is inconclusive about instance feasibility. For a baseline, keep the same exam ordering rule and use the earliest legal slot at each step.

## Correctness checks and experiments

| Case | Expected result |
|---|---|
| Three slots and registrations AB, AB, BC, CD | Conflict weights AB=2, BC=1, CD=1. Greedy places B→1, C→3, A→3, D→1 and scores 2. The baseline scores 4. |
| One student with one exam | The registration contributes zero penalty. |
| One student with exams in slots 1, 3, and 5 | The two successive gaps contribute a total of 1. |
| One student with three exams and only two slots | No valid timetable exists. The constructor reports that it got stuck. |
| A feasible instance where greedy gets stuck | A verified complete timetable demonstrates the limit of the greedy choices. A concrete fixture remains to be selected. |

Compare both greedy variants on the same instances. Record validity, completion rate, score for valid timetables, and runtime. For score comparisons, report instances where both methods finish and record failures separately.

## Research references

- INF444 *Formalisation des Problèmes & Recherche Non-Informée*, `03-Problemes-de-Recherche.pdf`, pp. 7–8 and 15, for states, actions, goals, and abstraction.
- INF444 *Recherche Informée*, `04-Recherche-Informee.pdf`, pp. 10–15, for heuristic guidance. Russell and Norvig, *Artificial Intelligence: A Modern Approach*, §6.3.1, for the minimum-remaining-values and degree heuristics. The degree tie-break also relates to graph-coloring heuristics.
- INF444 *Recherche Locale*, `05-Recherche-Locale.pdf`, pp. 9–16, for objective functions and optimization. The successive-gap score is the project's design.
- [Qu et al. (2009), exam timetabling survey](https://doi.org/10.1007/s10951-008-0077-5) covers graph-based construction, constraint methods, local search, population methods, and hyper-heuristics. The earlier README listed DSATUR, backtracking with MRV and forward checking, and simulated annealing as candidates. This note specifies the individual greedy contribution.
- [Carter, Laporte and Lee (1996)](https://doi.org/10.1057/jors.1996.37) and the [Toronto archive](https://people.cs.nott.ac.uk/pszrq/data.htm) document 13 instances and variant data releases. Toronto remains a possible source of larger instances. Record the version, slot count, and registration format if used. The historical Carter score uses shared-student weights for all exam pairs at distances 1 through 5, with weights 16, 8, 4, 2, and 1, normalized by student count. Published Carter scores use a different objective from ours.
- [ITC 2007 examination track, §2.1](https://www.eeecs.qub.ac.uk/itc2007/examtrack/report/Exam_Track_TechReportv4.0.pdf#page=4) illustrates the fuller model with rooms and durations. [Ceschia, Di Gaspero and Schaerf (2022)](https://arxiv.org/abs/2201.07525) surveys educational timetabling models and benchmarks.

## Implementation and next milestone

The in-memory implementation is in `timetabling.py`. Run the correctness checks with `python3 -B -m unittest -v`. The four-exam example scores 2 with penalty-based slot selection and 4 with the earliest-slot baseline. The next milestone is to add a feasible instance where greedy gets stuck and run the paired comparison on larger instances.

## AI usage

ChatGPT compared scope options, explained the search formulation and edge cases, helped specify the successive-gap objective and greedy tie-breaks, worked through the four-exam example, and consolidated the README and these notes. ChatGPT implemented the Python conflict matrix, timetable validator, scorer, greedy constructor, earliest-slot baseline, and unit tests.
