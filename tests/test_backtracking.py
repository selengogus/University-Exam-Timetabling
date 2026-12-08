import unittest

from src.backtracking import backtracking_timetable
from src.timetabling import Problem, greedy_timetable, is_valid_timetable


def greedy_dead_end_problem():
    registrations = tuple(
        tuple(pair) for pair in ("AC", "AE", "AF", "BC", "BD", "BG", "CD", "EF", "EG", "FG")
    )
    return Problem(tuple("ABCDEFG"), registrations, 3)


class BacktrackingTests(unittest.TestCase):
    def test_worked_example_is_solved(self):
        problem = Problem(tuple("ABCD"), (("A", "B"), ("A", "B"), ("B", "C"), ("C", "D")), 3)
        result = backtracking_timetable(problem)
        self.assertEqual(result.status, "solved")
        self.assertTrue(is_valid_timetable(problem, result.timetable))
        self.assertEqual(result.backtracks, 0)

    def test_infeasible_triangle_is_proved_infeasible(self):
        problem = Problem(tuple("ABC"), (("A", "B", "C"),), 2)
        result = backtracking_timetable(problem)
        self.assertEqual(result.status, "infeasible")
        self.assertIsNone(result.timetable)
        self.assertGreater(result.backtracks, 0)

    def test_complete_graph_needs_as_many_slots_as_exams(self):
        exams = tuple("ABCD")
        registrations = (exams,)
        self.assertEqual(backtracking_timetable(Problem(exams, registrations, 3)).status, "infeasible")
        self.assertEqual(backtracking_timetable(Problem(exams, registrations, 4)).status, "solved")

    def test_solves_instance_where_greedy_gets_stuck(self):
        problem = greedy_dead_end_problem()
        self.assertIsNone(greedy_timetable(problem))
        result = backtracking_timetable(problem)
        self.assertEqual(result.status, "solved")
        self.assertTrue(is_valid_timetable(problem, result.timetable))
        self.assertGreater(result.backtracks, 0)

    def test_domains_are_restored_after_backtracking(self):
        problem = greedy_dead_end_problem()
        result = backtracking_timetable(problem, record_trace=True)
        events = [step["event"] for step in result.trace]
        self.assertIn("wipeout", events)
        self.assertIn("undo", events)
        self.assertEqual(result.status, "solved")

    def test_trace_shows_mrv_and_forward_checking(self):
        problem = greedy_dead_end_problem()
        trace = backtracking_timetable(problem, record_trace=True).trace
        self.assertEqual(trace[0], {"event": "select", "exam": "A", "domain": [1, 2, 3]})
        self.assertEqual(trace[1]["event"], "assign")
        self.assertEqual(
            trace[1]["pruned"],
            [{"exam": "C", "slot": 1}, {"exam": "E", "slot": 1}, {"exam": "F", "slot": 1}],
        )
        self.assertEqual(trace[2], {"event": "select", "exam": "C", "domain": [2, 3]})
        self.assertEqual(trace[-1], {"event": "end", "status": "solved"})

    def test_node_limit_is_not_reported_as_infeasible(self):
        problem = greedy_dead_end_problem()
        result = backtracking_timetable(problem, max_nodes=3)
        self.assertEqual(result.status, "limit_reached")
        self.assertIsNone(result.timetable)
        self.assertEqual(result.nodes, 3)

    def test_trace_is_off_by_default(self):
        problem = Problem(tuple("AB"), (("A", "B"),), 2)
        self.assertIsNone(backtracking_timetable(problem).trace)


if __name__ == "__main__":
    unittest.main()
