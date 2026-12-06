"""Construct and evaluate fixed-slot exam timetables."""

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Problem:
    exams: tuple[str, ...]
    registrations: tuple[tuple[str, ...], ...]
    slot_count: int

    def __post_init__(self):
        exam_ids = set(self.exams)
        if self.slot_count < 1:
            raise ValueError("At least one slot is required.")
        if len(exam_ids) != len(self.exams):
            raise ValueError("Exam identifiers must be unique.")
        for registration in self.registrations:
            if not set(registration) <= exam_ids:
                raise ValueError("Registration contains an unknown exam.")


def conflict_matrix(problem: Problem) -> dict[str, dict[str, int]]:
    matrix = {exam: dict.fromkeys(problem.exams, 0) for exam in problem.exams}
    for registration in problem.registrations:
        for first, second in combinations(set(registration), 2):
            matrix[first][second] += 1
            matrix[second][first] += 1
    return matrix


def is_valid_timetable(problem: Problem, timetable: dict[str, int]) -> bool:
    if timetable.keys() != set(problem.exams):
        return False
    if any(type(slot) is not int or not 1 <= slot <= problem.slot_count
           for slot in timetable.values()):
        return False
    return all(
        len({timetable[exam] for exam in registration}) == len(set(registration))
        for registration in problem.registrations
    )


def _registration_penalty(registration, timetable):
    slots = sorted(timetable[exam] for exam in registration if exam in timetable)
    return sum(2.0 ** (first - second + 1)
               for first, second in zip(slots, slots[1:]))


def timetable_penalty(problem: Problem, timetable: dict[str, int]) -> float:
    if not is_valid_timetable(problem, timetable):
        raise ValueError("A complete, clash-free timetable is required.")
    return sum((_registration_penalty(set(row), timetable)
                for row in problem.registrations), 0.0)


def greedy_timetable(
    problem: Problem, *, minimize_penalty: bool = True
) -> dict[str, int] | None:
    """Return a complete timetable, or None if the greedy choices reach a dead end."""
    neighbors = {
        exam: {other for other, weight in row.items() if weight}
        for exam, row in conflict_matrix(problem).items()
    }
    students_by_exam = {exam: [] for exam in problem.exams}
    for row in problem.registrations:
        registration = set(row)
        for exam in registration:
            students_by_exam[exam].append(registration)

    timetable = {}
    remaining = set(problem.exams)
    slots = range(1, problem.slot_count + 1)
    while remaining:
        legal = {}
        for exam in remaining:
            blocked = {timetable[other] for other in neighbors[exam] if other in timetable}
            legal[exam] = [slot for slot in slots if slot not in blocked]
            if not legal[exam]:
                return None

        exam = min(remaining, key=lambda exam: (
            len(legal[exam]), -len(neighbors[exam] & remaining), exam
        ))
        slot = legal[exam][0]
        if minimize_penalty:
            # The old penalty is constant across candidate slots.
            def candidate_penalty(candidate_slot: int) -> float:
                candidate = {**timetable, exam: candidate_slot}
                return sum(
                    _registration_penalty(row, candidate)
                    for row in students_by_exam[exam]
                )

            slot = min(legal[exam], key=candidate_penalty)
        timetable[exam] = slot
        remaining.remove(exam)

    return timetable
