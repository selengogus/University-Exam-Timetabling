"""Improve backtracking timetables with simulated annealing on the shared synthetic instances."""

import sys
from pathlib import Path
from statistics import mean, median, stdev

if not __package__:
    # Direct execution starts with experiments/ on the import path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.greedy_comparison import make_instance
from src.annealing import simulated_annealing
from src.backtracking import backtracking_timetable
from src.timetabling import greedy_timetable, is_valid_timetable, timetable_penalty

CONFIGS = ((20, 4), (50, 6), (100, 8))
SA_SEEDS = range(5)


def main():
    print("Table 1: start = backtracking timetable, 20 instances per row, one annealing run (seed 0) each.")
    print("Greedy B = penalty-aware greedy, on the instances where it succeeds.")
    print()
    print("Exams | Slots | Start mean | Annealing mean | Improvement | Greedy B mean (solved) | Median ms")
    print("---: | ---: | ---: | ---: | ---: | ---: | ---:")
    for exam_count, slot_count in CONFIGS:
        starts, bests, greedy_scores, times = [], [], [], []
        for seed in range(20):
            problem = make_instance(exam_count, slot_count, seed)
            start = backtracking_timetable(problem).timetable
            result = simulated_annealing(problem, start, seed=0)
            assert is_valid_timetable(problem, result.best_timetable)
            starts.append(result.start_penalty)
            bests.append(result.best_penalty)
            times.append(result.elapsed_ms)
            greedy = greedy_timetable(problem)
            if greedy is not None:
                greedy_scores.append(timetable_penalty(problem, greedy))
        improvement = 100 * (mean(starts) - mean(bests)) / mean(starts)
        greedy_text = f"{mean(greedy_scores):.2f} ({len(greedy_scores)}/20)" if greedy_scores else "—"
        print(
            f"{exam_count} | {slot_count} | {mean(starts):.2f} | {mean(bests):.2f} | "
            f"{improvement:.1f}% | {greedy_text} | {median(times):.0f}"
        )

    print()
    print("Table 2: one instance per size (instance seed 0), same start, annealing seeds 0-4.")
    print()
    print("Exams | Slots | Start | Best min | Best mean | Best max | Std dev")
    print("---: | ---: | ---: | ---: | ---: | ---: | ---:")
    for exam_count, slot_count in CONFIGS:
        problem = make_instance(exam_count, slot_count, 0)
        start = backtracking_timetable(problem).timetable
        bests = [simulated_annealing(problem, start, seed=s).best_penalty for s in SA_SEEDS]
        print(
            f"{exam_count} | {slot_count} | {timetable_penalty(problem, start):.2f} | "
            f"{min(bests):.2f} | {mean(bests):.2f} | {max(bests):.2f} | {stdev(bests):.2f}"
        )


if __name__ == "__main__":
    main()