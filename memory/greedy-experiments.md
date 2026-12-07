# Greedy comparison

Run from the repository root.

```bash
python experiments/greedy_comparison.py
```

Both variants use the same exam selection rule. The baseline chooses the earliest legal slot. The penalty-aware variant chooses the legal slot with the smallest increase in the partial timetable penalty.

Each configuration has 20 synthetic instances generated with seeds 0–19. Each instance has twice as many students as exams, with two to four exams per student. The generator partitions exams into slot groups and gives each student at most one exam per group. Assigning each group to its own slot gives a valid witness. The experiment validates the witness and every returned complete timetable.

| Exams | Slots | Earliest slot valid | Penalty-aware valid | Both valid | Earliest slot mean penalty | Penalty-aware mean penalty | Earliest slot median ms | Penalty-aware median ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 4 | 19/20 | 19/20 | 19 | 75.14 | 74.75 | 0.58 | 1.03 |
| 50 | 6 | 11/20 | 7/20 | 5 | 142.21 | 130.30 | 3.13 | 3.99 |
| 100 | 8 | 20/20 | 20/20 | 20 | 290.26 | 196.69 | 13.53 | 18.87 |

Mean penalties use only instances where both variants succeeded. Median times include all construction attempts, successful or otherwise, and exclude instance generation and final validation. Times are from the original local run before the readability refactor. A later run reproduced the same completion counts and penalties.

The penalty-aware rule reduced the mean penalty on the paired valid schedules in all three configurations. At 50 exams it completed fewer instances than the baseline, and the paired comparison covers five schedules. Slot counts and registration counts change with exam counts, so this experiment does not isolate exam count as a cause of completion or runtime differences. The instances are synthetic, and the results describe this generator rather than a real university dataset.

## Interpretation for the report

Both variants use the same heuristic to choose the next exam. Their only difference is how they choose that exam's slot. On instances completed by both variants, penalty-aware selection reduced mean penalty by approximately 0.5%, 8.4%, and 32.2% in the 20-, 50-, and 100-exam configurations, respectively. Its median construction time was higher in all three configurations. The 50-exam group illustrates the trade-off: the paired schedules improved in quality, while the penalty-aware variant returned fewer valid schedules overall. Only five instances contributed to that quality comparison because both variants had to succeed on the same instance.

Every generated instance has a verified valid timetable, so a failed attempt in this experiment is a greedy dead end. Neither variant revisits earlier assignments or certifies optimality. Scoring the current partial timetable can favor a placement that leaves too few options for later exams. The seven-exam regression test demonstrates this directly: both variants stop at a dead end even though the test includes a valid schedule. The experiments provide evidence for this synthetic input distribution and use one local timing run. They do not establish a general ordering of the variants or an isolated effect of increasing the exam count.

## Time and memory costs

Let n be the number of exams, k the number of slots, and e the number of conflicting exam pairs. For each student s, let r_s be their number of distinct exams. Let R be the total size of the registration input, including one entry per student and each recorded enrollment. The bounds below describe the current [Python implementation](../src/timetabling.py) under average-case constant-time dictionary and set operations.

- **Conflict matrix and preprocessing.** Initializing the dense matrix takes O(n²) time and space. Deduplicating registrations and enumerating shared-exam pairs takes O(R + Σ_s r_s²) time. Scanning the matrix to build neighbor sets takes O(n²) time.
- **Earliest-slot construction.** In each of at most n rounds, the implementation recomputes legal slots by scanning up to k slots per unassigned exam and visiting its conflict neighbors. The degree tie-break also inspects neighbor sets. This gives O(n²k + ne) construction time after preprocessing. The ne term can reach O(n³) on a dense conflict graph.
- **Penalty-aware construction.** In addition, it evaluates up to k candidate slots for each selected exam. Each candidate copies a partial timetable of size up to n. For each affected student, it scans the registration and sorts the placed slots in O(r_s log(r_s + 1)) time. Student s is considered at most r_s times in the construction. The extra work is therefore bounded by O(kn² + k Σ_s r_s² log(r_s + 1)).
- **Peak auxiliary memory.** Both variants use O(n² + k + R). The main allocations are the dense matrix during preprocessing, neighbor sets and student indexes, and the legal-slot lists for the current and best exam in a round. The penalty-aware method evaluates candidates one at a time.

The analysis follows the time and space criteria in *Formalisation des Problèmes & Recherche Non-Informée* (`03-Problemes-de-Recherche.pdf`, pp. 34–35). Runtime was measured in the experiment. Memory was analyzed from the implementation and was not measured.
