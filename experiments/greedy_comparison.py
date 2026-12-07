"""Compare greedy slot selection on reproducible, feasible synthetic instances."""

import sys
from pathlib import Path
from random import Random
from statistics import mean, median
from time import perf_counter

if not __package__:
    # Direct execution starts with experiments/ on the import path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.timetabling import Problem, greedy_timetable, is_valid_timetable, timetable_penalty


def make_instance(exam_count, slot_count, seed):
    rng = Random(seed)
    exams = tuple(f"E{index:03d}" for index in range(exam_count))
    groups = [exams[index::slot_count] for index in range(slot_count)]
    # Each student takes at most one exam from each group, so assigning
    # each group to its own slot gives a known valid timetable.
    registrations = tuple(
        tuple(rng.choice(group) for group in rng.sample(groups, rng.randint(2, 4)))
        for _ in range(2 * exam_count)
    )
    problem = Problem(exams, registrations, slot_count)
    witness = {exam: slot for slot, group in enumerate(groups, 1) for exam in group}
    if not is_valid_timetable(problem, witness):
        raise ValueError("The generated instance must have a valid timetable.")
    return problem


def measure(problem, minimize_penalty):
    start = perf_counter()
    timetable = greedy_timetable(problem, minimize_penalty=minimize_penalty)
    elapsed = perf_counter() - start
    penalty = None if timetable is None else timetable_penalty(problem, timetable)
    return penalty, elapsed * 1000


def main():
    print("Exams | Slots | Earliest valid | Penalty-aware valid | Paired | Earliest mean penalty | Penalty-aware mean penalty | Earliest median ms | Penalty-aware median ms")
    print("---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:")
    for exam_count, slot_count in ((20, 4), (50, 6), (100, 8)):
        results = []
        for seed in range(20):
            problem = make_instance(exam_count, slot_count, seed)
            results.append((measure(problem, False), measure(problem, True)))
        earliest, penalty_aware = zip(*results)
        paired = [(base[0], aware[0]) for base, aware in results
                  if base[0] is not None and aware[0] is not None]
        paired_means = [f"{mean(scores):.2f}" for scores in zip(*paired)]
        if not paired:
            paired_means = ["—", "—"]
        print(
            f"{exam_count} | {slot_count} | "
            f"{sum(score is not None for score, _ in earliest)}/20 | "
            f"{sum(score is not None for score, _ in penalty_aware)}/20 | "
            f"{len(paired)} | {' | '.join(paired_means)} | "
            f"{median(time for _, time in earliest):.2f} | "
            f"{median(time for _, time in penalty_aware):.2f}"
        )


if __name__ == "__main__":
    main()
