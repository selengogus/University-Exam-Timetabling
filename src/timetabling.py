"""Construct and evaluate fixed-slot exam timetables."""

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Problem:
    exams: tuple[str, ...]
    registrations: tuple[tuple[str, ...], ...]
    slot_count: int

    def __post_init__(self):
        """Check the problem inputs."""
        exam_ids = set(self.exams)
        if self.slot_count < 1:
            raise ValueError("At least one slot is required.")
        if len(exam_ids) != len(self.exams):
            raise ValueError("Exam identifiers must be unique.")
        for registration in self.registrations:
            for exam in registration:
                if exam not in exam_ids:
                    raise ValueError("Registration contains an unknown exam.")


def conflict_matrix(problem: Problem) -> dict[str, dict[str, int]]:
    """Count the students shared by each exam pair."""
    matrix = {}
    for exam in problem.exams:
        matrix[exam] = dict.fromkeys(problem.exams, 0)

    for registration in problem.registrations:
        unique_exams = set(registration)
        for first, second in combinations(unique_exams, 2):
            matrix[first][second] += 1
            matrix[second][first] += 1
    return matrix


def is_valid_timetable(problem: Problem, timetable: dict[str, int]) -> bool:
    """Check that all exams are placed without student clashes."""
    if set(timetable) != set(problem.exams):
        return False

    for slot in timetable.values():
        if type(slot) is not int or not 1 <= slot <= problem.slot_count:
            return False

    for registration in problem.registrations:
        occupied_slots = set()
        for exam in set(registration):
            slot = timetable[exam]
            if slot in occupied_slots:
                return False
            occupied_slots.add(slot)
    return True


def _registration_penalty(registration, timetable):
    """Score the gaps between one student's placed exams."""
    slots = []
    for exam in registration:
        if exam in timetable:
            slots.append(timetable[exam])
    slots.sort()

    penalty = 0.0
    for index in range(1, len(slots)):
        gap = slots[index] - slots[index - 1] - 1
        penalty += 2.0 ** (-gap)
    return penalty


def timetable_penalty(problem: Problem, timetable: dict[str, int]) -> float:
    """Score a complete, valid timetable."""
    if not is_valid_timetable(problem, timetable):
        raise ValueError("A complete, clash-free timetable is required.")

    penalty = 0.0
    for registration in problem.registrations:
        penalty += _registration_penalty(set(registration), timetable)
    return penalty


def greedy_timetable(
    problem: Problem, *, minimize_penalty: bool = True
) -> dict[str, int] | None:
    """Place exams one at a time, or return None at a dead end."""
    neighbors = {}
    for exam, row in conflict_matrix(problem).items():
        neighbors[exam] = set()
        for other, weight in row.items():
            if weight > 0:
                neighbors[exam].add(other)

    students_by_exam = {}
    for exam in problem.exams:
        students_by_exam[exam] = []
    for row in problem.registrations:
        registration = set(row)
        for exam in registration:
            students_by_exam[exam].append(registration)

    timetable = {}
    remaining = set(problem.exams)
    slots = range(1, problem.slot_count + 1)
    while remaining:
        selected_exam = None
        selected_priority = None
        selected_slots = []
        for exam in remaining:
            blocked_slots = set()
            unplaced_neighbors = 0
            for neighbor in neighbors[exam]:
                if neighbor in timetable:
                    blocked_slots.add(timetable[neighbor])
                else:
                    unplaced_neighbors += 1

            legal_slots = []
            for slot in slots:
                if slot not in blocked_slots:
                    legal_slots.append(slot)
            if not legal_slots:
                return None

            # Prefer fewer legal slots, more unplaced neighbors, then lower exam ID.
            priority = (len(legal_slots), -unplaced_neighbors, exam)
            if selected_priority is None or priority < selected_priority:
                selected_exam = exam
                selected_priority = priority
                selected_slots = legal_slots

        selected_slot = selected_slots[0]
        if minimize_penalty:
            lowest_penalty = float("inf")
            for slot in selected_slots:
                candidate = timetable.copy()
                candidate[selected_exam] = slot

                # Only the students taking this exam can change the score.
                penalty = 0.0
                for registration in students_by_exam[selected_exam]:
                    penalty += _registration_penalty(registration, candidate)
                if penalty < lowest_penalty:
                    lowest_penalty = penalty
                    selected_slot = slot

        timetable[selected_exam] = selected_slot
        remaining.remove(selected_exam)

    return timetable
