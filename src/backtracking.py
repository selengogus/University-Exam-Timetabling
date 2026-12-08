"""Backtracking search with MRV and forward checking for fixed-slot exam timetables."""

from dataclasses import dataclass, field
from time import perf_counter

from src.timetabling import Problem, conflict_matrix, is_valid_timetable


@dataclass
class SearchResult:
    """Outcome of one backtracking run -> either: 
        solved, infeasible (no valid timetable), or limit_reached (node/time ran out, feasibility unknown)
    """

    status: str
    timetable: dict[str, int] | None
    nodes: int
    backtracks: int
    elapsed_ms: float
    trace: list[dict] | None = field(default=None, repr=False)


class _LimitReached(Exception):
    """Raised inside the search when the node or time budget is spent."""


def backtracking_timetable( problem: Problem, *, max_nodes: int | None = None, 
                           time_limit: float | None = None, record_trace: bool = False,) -> SearchResult:
    """Search for a clash-free timetable."""
    neighbors = {}
    for exam, row in conflict_matrix(problem).items():
        neighbors[exam] = set()
        for other, weight in row.items():
            if weight > 0:
                neighbors[exam].add(other)

    # Every exam starts with every slot available
    domains = {exam: set(range(1, problem.slot_count + 1)) for exam in problem.exams}
    timetable = {}
    trace = [] if record_trace else None
    counters = {"nodes": 0, "backtracks": 0}
    start = perf_counter()

    def log(event, **details):
        if trace is not None:
            trace.append({"event": event, **details})

    def select_exam():
        """MRV from our design"""
        best_exam = None
        best_priority = None
        for exam in problem.exams:
            if exam in timetable:
                continue
            unassigned_neighbors = 0
            for neighbor in neighbors[exam]:
                if neighbor not in timetable:
                    unassigned_neighbors += 1
            priority = (len(domains[exam]), -unassigned_neighbors, exam)
            if best_priority is None or priority < best_priority:
                best_exam = exam
                best_priority = priority
        return best_exam

    def forward_check(exam, slot):
        """Remove slot from the domains of unassigned conflicting exams. Returns (removed, emptied) 
        where emptied is the first exam with no remaining slots"""
        removed = []
        for neighbor in sorted(neighbors[exam]):
            if neighbor in timetable or slot not in domains[neighbor]:
                continue
            domains[neighbor].remove(slot)
            removed.append((neighbor, slot))
            if not domains[neighbor]:
                return removed, neighbor
        return removed, None

    def restore(removed):
        for neighbor, slot in removed:
            domains[neighbor].add(slot)

    def search():
        if len(timetable) == len(problem.exams):
            return True

        exam = select_exam()
        log("select", exam=exam, domain=sorted(domains[exam]))

        for slot in sorted(domains[exam]):
            if max_nodes is not None and counters["nodes"] >= max_nodes:
                raise _LimitReached
            if time_limit is not None and perf_counter() - start > time_limit:
                raise _LimitReached
            counters["nodes"] += 1

            timetable[exam] = slot
            removed, emptied = forward_check(exam, slot)
            log("assign", exam=exam, slot=slot,
                pruned=[{"exam": n, "slot": s} for n, s in removed])

            if emptied is not None:
                log("wipeout", exam=emptied)
            elif search():
                return True

            # This slot failed
            restore(removed)
            del timetable[exam]
            counters["backtracks"] += 1
            log("undo", exam=exam, slot=slot)

        return False

    try:
        found = search()
        status = "solved" if found else "infeasible"
    except _LimitReached:
        status = "limit_reached"
        found = False

    result_timetable = dict(timetable) if found else None
    if found and not is_valid_timetable(problem, result_timetable):
        raise RuntimeError("Backtracking returned a timetable rejected by the validator.")

    log("end", status=status)
    return SearchResult(
        status=status,
        timetable=result_timetable,
        nodes=counters["nodes"],
        backtracks=counters["backtracks"],
        elapsed_ms=(perf_counter() - start) * 1000,
        trace=trace,
    )
