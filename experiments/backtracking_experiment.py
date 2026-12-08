"""Run backtracking on the same synthetic instances as the greedy comparison."""

import sys
from pathlib import Path
from statistics import mean, median

if not __package__:
    # direct execution starts with experiments/ on the import path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.greedy_comparison import make_instance
from src.backtracking import backtracking_timetable
from src.timetabling import Problem, greedy_timetable, is_valid_timetable, timetable_penalty

MAX_NODES = 200_000
TIME_LIMIT = 10.0  # seconds per instance


def main():
    print(f"Budget per instance: {MAX_NODES} nodes or {TIME_LIMIT:.0f} s")
    print("Generator slots = slots given to the generator (a valid timetable exists with that many).")
    print("Used slots = slots given to the solver. With one slot fewer, feasibility is unknown.")
    print()
    print("Exams | Generator slots | Used slots | Solved | Infeasible | Limit | Greedy (earliest) solved | Median nodes | Max nodes | Median backtracks | Max backtracks | Median ms | Max ms | Mean penalty")
    print("---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:")
    configs = (
        (20, 4, 4), (50, 6, 6), (100, 8, 8),  # same instances as the greedy comparison
        (20, 4, 3), (50, 6, 5), (100, 8, 7),  # one slot fewer
    )
    for exam_count, slot_count, used_slots in configs:
        results = []
        greedy_solved = 0
        for seed in range(20):
            generated = make_instance(exam_count, slot_count, seed)
            problem = Problem(generated.exams, generated.registrations, used_slots)
            result = backtracking_timetable(problem, max_nodes=MAX_NODES, time_limit=TIME_LIMIT)
            if result.status == "solved":
                assert is_valid_timetable(problem, result.timetable)
                result.penalty = timetable_penalty(problem, result.timetable)
            results.append(result)
            if greedy_timetable(problem, minimize_penalty=False) is not None:
                greedy_solved += 1

        def count(status):
            return sum(r.status == status for r in results)

        nodes = [r.nodes for r in results]
        backtracks = [r.backtracks for r in results]
        times = [r.elapsed_ms for r in results]
        penalties = [r.penalty for r in results if r.status == "solved"]
        mean_penalty = f"{mean(penalties):.2f}" if penalties else "—"
        print(
            f"{exam_count} | {slot_count} | {used_slots} | {count('solved')}/20 | {count('infeasible')}/20 | "
            f"{count('limit_reached')}/20 | {greedy_solved}/20 | "
            f"{median(nodes):.0f} | {max(nodes)} | {median(backtracks):.0f} | {max(backtracks)} | "
            f"{median(times):.2f} | {max(times):.2f} | {mean_penalty}"
        )


if __name__ == "__main__":
    main()
