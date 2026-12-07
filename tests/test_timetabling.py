import unittest

from src.timetabling import Problem, conflict_matrix, greedy_timetable, is_valid_timetable
from src.timetabling import timetable_penalty


class TimetablingTests(unittest.TestCase):
    def test_worked_example_and_baseline(self):
        problem = Problem(tuple("ABCD"), (("A", "B"), ("A", "B"), ("B", "C"), ("C", "D")), 3)
        matrix = conflict_matrix(problem)
        self.assertEqual(matrix["B"], {"A": 2, "B": 0, "C": 1, "D": 0})
        self.assertEqual(matrix["D"]["C"], 1)
        greedy = greedy_timetable(problem)
        baseline = greedy_timetable(problem, minimize_penalty=False)
        self.assertEqual(greedy, {"B": 1, "C": 3, "A": 3, "D": 1})
        self.assertEqual(timetable_penalty(problem, greedy), 2)
        self.assertEqual(timetable_penalty(problem, baseline), 4)

    def test_only_successive_gaps_are_scored(self):
        problem = Problem(tuple("ABC"), (("A", "B", "C"), ("B",)), 5)
        self.assertEqual(timetable_penalty(problem, {"A": 1, "B": 3, "C": 5}), 1)

    def test_duplicate_registrations_count_once(self):
        problem = Problem(tuple("AB"), (("A", "A", "B"),), 2)
        self.assertEqual(conflict_matrix(problem)["A"]["B"], 1)
        self.assertEqual(timetable_penalty(problem, {"A": 1, "B": 2}), 1)

    def test_invalid_timetables(self):
        problem = Problem(tuple("AB"), (("A", "B"),), 2)
        for timetable in ({"A": 1}, {"A": 1, "B": 1}, {"A": 0, "B": 2}):
            with self.subTest(timetable=timetable):
                self.assertFalse(is_valid_timetable(problem, timetable))
                with self.assertRaises(ValueError):
                    timetable_penalty(problem, timetable)

    def test_infeasible_triangle(self):
        problem = Problem(tuple("ABC"), (("A", "B", "C"),), 2)
        self.assertIsNone(greedy_timetable(problem))

    def test_greedy_dead_end_on_feasible_instance(self):
        registrations = tuple(
            tuple(pair) for pair in ("AC", "AE", "AF", "BC", "BD", "BG", "CD", "EF", "EG", "FG")
        )
        problem = Problem(tuple("ABCDEFG"), registrations, 3)
        known_timetable = {"A": 1, "B": 2, "C": 3, "D": 1, "E": 2, "F": 3, "G": 1}

        self.assertTrue(is_valid_timetable(problem, known_timetable))
        for minimize_penalty in (False, True):
            with self.subTest(minimize_penalty=minimize_penalty):
                self.assertIsNone(greedy_timetable(problem, minimize_penalty=minimize_penalty))


if __name__ == "__main__":
    unittest.main()
