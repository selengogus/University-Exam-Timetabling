
"""Simulated annealing that improves a valid fixed-slot exam timetable."""

import math
from dataclasses import dataclass, field
from random import Random
from time import perf_counter

from src.timetabling import Problem, conflict_matrix, is_valid_timetable, timetable_penalty


@dataclass
class AnnealingResult:
    """Outcome of one simulated annealing run."""

    start_penalty: float
    best_penalty: float
    best_timetable: dict[str, int]
    iterations: int
    accepted: int
    elapsed_ms: float
    seed: int
    history: list[float] = field(repr=False)


def legal_moves(problem: Problem, timetable: dict[str, int], neighbors, exam: str) -> list[int]:
    """Return the other slots where exam can move without a student clash."""
    blocked_slots = set()
    for neighbor in neighbors[exam]:
        blocked_slots.add(timetable[neighbor])

    slots = []
    for slot in range(1, problem.slot_count + 1):
        if slot != timetable[exam] and slot not in blocked_slots:
            slots.append(slot)
    return slots

def swap_slots(timetable: dict[str, int], first: int, second: int) -> dict[str, int]:
    """Exchange two whole slots. No student gains a clash, so the timetable stays valid."""
    swapped = {}
    for exam, slot in timetable.items():
        if slot == first:
            swapped[exam] = second
        elif slot == second:
            swapped[exam] = first
        else:
            swapped[exam] = slot
    return swapped

def simulated_annealing(
    problem: Problem,
    start: dict[str, int],
    *,
    seed: int = 0,
    initial_temperature: float = 2.0,
    cooling_rate: float = 0.999,
    min_temperature: float = 0.01,
    swap_probability: float = 0.5,
) -> AnnealingResult:
    """Improve a valid timetable by moving one exam at a time."""
    if not is_valid_timetable(problem, start):
        raise ValueError("Simulated annealing needs a valid starting timetable.")

    neighbors = {}
    for exam, row in conflict_matrix(problem).items():
        neighbors[exam] = set()
        for other, weight in row.items():
            if weight > 0:
                neighbors[exam].add(other)

    rng = Random(seed)
    current = dict(start)
    current_penalty = timetable_penalty(problem, current)
    best = dict(current)
    best_penalty = current_penalty
    history = [current_penalty]

    temperature = initial_temperature
    iterations = 0
    accepted = 0
    start_time = perf_counter()

    while temperature > min_temperature:
        iterations += 1
        candidate = None
        if rng.random() < swap_probability and problem.slot_count >= 2:
            first, second = rng.sample(range(1, problem.slot_count + 1), 2)
            candidate = swap_slots(current, first, second)
        else:
            exam = rng.choice(problem.exams)
            slots = legal_moves(problem, current, neighbors, exam)
            if slots:
                candidate = dict(current)
                candidate[exam] = rng.choice(slots)

        if candidate is not None:
            candidate_penalty = timetable_penalty(problem, candidate)

            # Minimisation: delta > 0 means the candidate is better.
            delta = current_penalty - candidate_penalty
            if delta >= 0 or rng.random() < math.exp(delta / temperature):
                current = candidate
                current_penalty = candidate_penalty
                accepted += 1
                if current_penalty < best_penalty:
                    best = dict(current)
                    best_penalty = current_penalty

        history.append(current_penalty)
        temperature *= cooling_rate

    if not is_valid_timetable(problem, best):
        raise RuntimeError("Simulated annealing returned an invalid timetable.")

    return AnnealingResult(
        start_penalty=history[0],
        best_penalty=best_penalty,
        best_timetable=best,
        iterations=iterations,
        accepted=accepted,
        elapsed_ms=(perf_counter() - start_time) * 1000,
        seed=seed,
        history=history,
    )