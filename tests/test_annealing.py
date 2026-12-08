import unittest

from src.annealing import legal_moves, simulated_annealing, swap_slots
from src.timetabling import Problem, conflict_matrix, is_valid_timetable, timetable_penalty


def neighbors_of(problem):
    neighbors = {}
    for exam, row in conflict_matrix(problem).items():
        neighbors[exam] = {other for other, weight in row.items() if weight > 0}
    return neighbors


class AnnealingTests(unittest.TestCase):
    def test_worked_example_keeps_optimal_penalty(self):
        problem = Problem(tuple("ABCD"), (("A", "B"), ("A", "B"), ("B", "C"), ("C", "D")), 3)
        start = {"A": 3, "B": 1, "C": 3, "D": 1}
        result = simulated_annealing(problem, start, seed=0)
        self.assertEqual(result.start_penalty, 2)
        self.assertEqual(result.best_penalty, 2)
        self.assertTrue(is_valid_timetable(problem, result.best_timetable))

    def test_improves_a_bad_start(self):
        # One student with three exams in five slots: 1, 2, 3 costs 2, while 1, 3, 5 costs 1 (the best possible).
        problem = Problem(tuple("ABC"), (("A", "B", "C"),), 5)
        result = simulated_annealing(problem, {"A": 1, "B": 2, "C": 3}, seed=0)
        self.assertEqual(result.start_penalty, 2)
        self.assertEqual(result.best_penalty, 1)
        self.assertEqual(timetable_penalty(problem, result.best_timetable), 1)

    def test_invalid_start_is_rejected(self):
        problem = Problem(tuple("AB"), (("A", "B"),), 2)
        with self.assertRaises(ValueError):
            simulated_annealing(problem, {"A": 1, "B": 1})

    def test_same_seed_gives_same_result(self):
        problem = Problem(tuple("ABCDE"), (("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("A", "E")), 5)
        start = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5}
        first = simulated_annealing(problem, start, seed=7)
        second = simulated_annealing(problem, start, seed=7)
        self.assertEqual(first.best_timetable, second.best_timetable)
        self.assertEqual(first.history, second.history)

    def test_legal_moves_avoid_conflicts_and_current_slot(self):
        problem = Problem(tuple("ABC"), (("A", "B"), ("A", "C")), 4)
        timetable = {"A": 1, "B": 2, "C": 3}
        self.assertEqual(legal_moves(problem, timetable, neighbors_of(problem), "A"), [4])

    def test_swapping_two_slots_keeps_timetable_valid(self):
        registrations = tuple(
            tuple(pair) for pair in ("AC", "AE", "AF", "BC", "BD", "BG", "CD", "EF", "EG", "FG")
        )
        problem = Problem(tuple("ABCDEFG"), registrations, 3)
        timetable = {"A": 1, "B": 2, "C": 3, "D": 1, "E": 2, "F": 3, "G": 1}
        swapped = swap_slots(timetable, 1, 3)
        self.assertEqual(swapped["A"], 3)
        self.assertEqual(swapped["C"], 1)
        self.assertEqual(swapped["B"], 2)
        self.assertTrue(is_valid_timetable(problem, swapped))
        
    def test_history_starts_at_start_penalty(self):
        problem = Problem(tuple("ABC"), (("A", "B", "C"),), 5)
        result = simulated_annealing(problem, {"A": 1, "B": 2, "C": 3}, seed=1)
        self.assertEqual(result.history[0], result.start_penalty)
        self.assertEqual(len(result.history), result.iterations + 1)
        self.assertLessEqual(result.best_penalty, min(result.history))


if __name__ == "__main__":
    unittest.main()