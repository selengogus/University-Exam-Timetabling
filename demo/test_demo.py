"""Vérifie que l'interface affiche les mêmes résultats que le code du groupe.

Lancer depuis la racine du dépôt :  python -m unittest demo.test_demo -v
"""

import unittest

from demo import engine
from src.annealing import simulated_annealing
from src.backtracking import backtracking_timetable
from src.timetabling import greedy_timetable, timetable_penalty


def load(name, **options):
    return engine.make_problem(engine.instance(name, **options))


class DemoTests(unittest.TestCase):
    def test_reference_example_from_integration_notes(self):
        result = engine.analyze(load("ref4"), engine.REFERENCE_TIMETABLE)
        self.assertTrue(result["valid"])
        self.assertEqual(result["penalty"], 2.0)
        self.assertEqual([(e["a"], e["b"], e["weight"]) for e in result["edges"]],
                         [("A", "B", 2), ("B", "C", 1), ("C", "D", 1)])

    def test_gap_table_adds_up_to_the_shared_penalty(self):
        problem = load("synthetic")
        timetable = backtracking_timetable(problem).timetable
        result = engine.analyze(problem, timetable)
        total = sum(row["count"] * row["cost"] for row in result["gaps"])
        self.assertAlmostEqual(total, timetable_penalty(problem, timetable))

    def test_partial_timetable_reports_clashes_and_no_penalty(self):
        result = engine.analyze(load("ref4"), {"A": 1, "B": 1})
        self.assertFalse(result["valid"])
        self.assertIsNone(result["penalty"])
        self.assertEqual(result["clashes"], [{"a": "A", "b": "B", "weight": 2, "slot": 1}])

    def test_backtracking_steps_follow_the_solver(self):
        problem = load("dead7")
        solver = backtracking_timetable(problem)
        steps = engine.backtracking_steps(problem)["steps"]
        self.assertEqual(steps[-1]["timetable"], solver.timetable)
        self.assertEqual((steps[-1]["nodes"], steps[-1]["backtracks"]), (13, 6))
        self.assertIn("wipeout", [step["kind"] for step in steps])

    def test_annealing_steps_match_the_solver(self):
        problem = load("synthetic")
        start = backtracking_timetable(problem).timetable
        for seed in (0, 3):
            reference = simulated_annealing(problem, start, seed=seed)
            trace = engine.annealing_steps(problem, seed)
            self.assertEqual([move["current"] for move in trace["moves"]], reference.history[1:])
            self.assertEqual(trace["best"], reference.best_timetable)

    def test_greedy_steps_match_the_solver(self):
        cases = [("ref4", {}), ("dead7", {})] + [("synthetic", {"seed": seed}) for seed in range(6)]
        for minimize_penalty in (False, True):
            for name, options in cases:
                problem = load(name, **options)
                trace = engine.greedy_steps(problem, minimize_penalty)  # lève une erreur si le code diverge
                expected = greedy_timetable(problem, minimize_penalty=minimize_penalty)
                with self.subTest(name=name, options=options, penalty=minimize_penalty):
                    if expected is None:
                        self.assertEqual(trace["status"], "dead_end")
                        self.assertIn("wipeout", [step["kind"] for step in trace["steps"]])
                    else:
                        self.assertEqual(trace["status"], "solved")
                        self.assertEqual(trace["steps"][-1]["timetable"], expected)
                        self.assertEqual(trace["steps"][-1]["penalty"], timetable_penalty(problem, expected))

    def test_greedy_worked_example_scores_4_then_2(self):
        problem = load("ref4")
        self.assertEqual(engine.greedy_steps(problem, False)["steps"][-1]["penalty"], 4)
        self.assertEqual(engine.greedy_steps(problem, True)["steps"][-1]["penalty"], 2)

    def test_greedy_gets_stuck_where_backtracking_succeeds(self):
        problem = load("dead7")
        for minimize_penalty in (False, True):
            self.assertEqual(engine.greedy_steps(problem, minimize_penalty)["status"], "dead_end")
        self.assertEqual(engine.backtracking_steps(problem)["status"], "solved")

    def test_too_few_slots(self):
        data = engine.instance("dead7")
        data["slot_count"] = 2
        problem = engine.make_problem(data)
        self.assertEqual(engine.backtracking_steps(problem)["status"], "infeasible")
        with self.assertRaises(ValueError):
            engine.annealing_steps(problem)


if __name__ == "__main__":
    unittest.main()
