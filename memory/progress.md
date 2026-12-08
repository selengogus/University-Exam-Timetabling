# Progress

- Reviewed the INF444 project brief, lecture slides, and relevant textbook sections.
- Defined the fixed-slot problem, hard constraints, search state, and successive-gap penalty.
- Implemented conflict matrix construction, timetable validation, scoring, greedy construction, and the earliest-slot baseline.
- Verified six unit tests, including a feasible instance where both greedy variants get stuck. The four-exam example scores 2 with penalty-based slot selection and 4 with the baseline.
- Documented the model, references, proposed integration format, and [team responsibilities](team-responsibilities.md).
- Compared both greedy variants on 60 synthetic instances. See the [experiment results](greedy-experiments.md).
- Documented the greedy results, time and memory bounds, and experimental limitations.
- Drafted and verified a [shared integration example](integration.md) against the greedy implementation. Team approval of the shared data format is pending.
- Added a blank [AI usage record](ai-usage.md) for team members to fill in themselves.
- Implemented simulated annealing in `src/annealing.py`, starting from the backtracking timetable. Moves shift one exam to a legal slot or swap two whole slots, so every timetable stays valid. See the [annealing notes](annealing.md).
- Added seven annealing tests (21 tests in total). They cover the worked example, improvement of a bad start, rejection of an invalid start, seed reproducibility, legal moves and slot swaps.
- Ran annealing on the 60 shared synthetic instances. The mean penalty fell by 3.4%, 11.4% and 36.4% for 20, 50 and 100 exams, and five seeds on the same start differed by about one penalty point.
- Documented the cooling settings, time and memory costs, and the limits of the neighbourhood.
