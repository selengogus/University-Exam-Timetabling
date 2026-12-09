"""Pont entre l'interface et le code du groupe (src/). Aucun algorithme n'est réécrit ici,
sauf la boucle du recuit, rejouée pour enregistrer chaque pas puis comparée à l'original."""

import inspect
import math
from collections import Counter
from random import Random
from time import perf_counter

from experiments.greedy_comparison import make_instance
from src.annealing import legal_moves, simulated_annealing, swap_slots
from src.backtracking import backtracking_timetable
from src.timetabling import (
    Problem,
    _registration_penalty,  # privée : c'est le calcul de coût partiel qu'utilise le glouton
    conflict_matrix,
    greedy_timetable,
    is_valid_timetable,
    timetable_penalty,
)

MAX_EXAMS = 30
MAX_SLOTS = 8
TRACE_MAX_NODES = 2000

# Planning de référence de memory/integration.md (pénalité attendue : 2).
REFERENCE_TIMETABLE = {"A": 3, "B": 1, "C": 3, "D": 1}


def instance(name, exams=12, groups=6, seed=15):
    """Return one of the demo instances as plain JSON data."""
    reference = None
    if name == "ref4":
        ids = list("ABCD")
        registrations = [["A", "B"], ["A", "B"], ["B", "C"], ["C", "D"]]
        slot_count = 3
        reference = REFERENCE_TIMETABLE
    elif name == "dead7":
        ids = list("ABCDEFG")
        pairs = "AC AE AF BC BD BG CD EF EG FG".split()
        registrations = [list(pair) for pair in pairs]
        slot_count = 3
    elif name == "synthetic":
        groups = min(max(groups, 4), MAX_SLOTS)  # le générateur exige au moins 4 groupes
        exams = min(max(exams, groups), MAX_EXAMS)
        problem = make_instance(exams, groups, seed)
        ids = list(problem.exams)
        registrations = [list(row) for row in problem.registrations]
        slot_count = groups
    else:
        raise ValueError("Instance inconnue.")
    return {
        "exams": ids,
        "registrations": registrations,
        "slot_count": slot_count,
        "reference": reference,
    }


def make_problem(data):
    """Build the shared Problem object from the JSON sent by the page."""
    problem = Problem(
        tuple(data["exams"]),
        tuple(tuple(row) for row in data["registrations"]),
        int(data["slot_count"]),
    )
    if len(problem.exams) > MAX_EXAMS or problem.slot_count > MAX_SLOTS:
        raise ValueError(f"La démo est limitée à {MAX_EXAMS} examens et {MAX_SLOTS} créneaux.")
    return problem


def analyze(problem, timetable):
    """Conflicts, clashes, validity and penalty of a possibly partial timetable."""
    placed = {
        exam: slot
        for exam, slot in timetable.items()
        if exam in problem.exams and 1 <= slot <= problem.slot_count
    }
    matrix = conflict_matrix(problem)
    edges = [
        {"a": first, "b": second, "weight": matrix[first][second]}
        for index, first in enumerate(problem.exams)
        for second in problem.exams[index + 1:]
        if matrix[first][second] > 0
    ]
    clashes = [
        {**edge, "slot": placed[edge["a"]]}
        for edge in edges
        if edge["a"] in placed and placed.get(edge["b"]) == placed[edge["a"]]
    ]
    valid = is_valid_timetable(problem, placed)

    penalty = None
    gaps = []
    if valid:
        penalty = timetable_penalty(problem, placed)
        counts = Counter()
        for registration in problem.registrations:
            slots = sorted(placed[exam] for exam in set(registration))
            counts.update(later - earlier - 1 for earlier, later in zip(slots, slots[1:]))
        gaps = [{"gap": gap, "count": counts[gap], "cost": 2.0 ** -gap} for gap in sorted(counts)]

    return {
        "edges": edges,
        "clashes": clashes,
        "complete": len(placed) == len(problem.exams),
        "valid": valid,
        "penalty": penalty,
        "gaps": gaps,
    }


def solve(problem):
    """Run every solver of the group on the same instance."""
    results = []

    def add(name, status, timetable, elapsed_ms, detail=""):
        results.append({
            "name": name,
            "status": status,
            "timetable": timetable,
            "penalty": None if timetable is None else timetable_penalty(problem, timetable),
            "ms": elapsed_ms,
            "detail": detail,
        })

    for name, minimize in (("Glouton A (premier créneau)", False), ("Glouton B (pénalité)", True)):
        start = perf_counter()
        timetable = greedy_timetable(problem, minimize_penalty=minimize)
        elapsed = (perf_counter() - start) * 1000
        add(name, "solved" if timetable else "dead_end", timetable, elapsed)

    search = backtracking_timetable(problem, max_nodes=200_000, time_limit=5.0)
    add("Backtracking (MRV + FC)", search.status, search.timetable, search.elapsed_ms,
        f"{search.nodes} nœuds, {search.backtracks} retours")

    if search.status == "solved":
        annealing = simulated_annealing(problem, search.timetable, seed=0)
        add("Recuit simulé (graine 0)", "solved", annealing.best_timetable, annealing.elapsed_ms,
            f"{annealing.iterations} itérations")
    return results


def _fr(value):
    """Nombre au format français, sans zéros inutiles (0,5 ; 1 ; 1,125)."""
    return f"{value:g}".replace(".", ",")


def greedy_steps(problem, minimize_penalty=True):
    """Replay greedy_timetable choice by choice (le code du groupe ne garde pas de trace)."""
    neighbors = {
        exam: {other for other, weight in row.items() if weight > 0}
        for exam, row in conflict_matrix(problem).items()
    }
    students_by_exam = {exam: [] for exam in problem.exams}
    for row in problem.registrations:
        registration = set(row)
        for exam in registration:
            students_by_exam[exam].append(registration)

    slots = range(1, problem.slot_count + 1)
    timetable = {}
    steps = []

    def legal(exam):
        blocked = {timetable[other] for other in neighbors[exam] if other in timetable}
        return [slot for slot in slots if slot not in blocked]

    def unplaced(exam):
        return sum(1 for other in neighbors[exam] if other not in timetable)

    def snapshot(kind, message, exam=None, pruned=()):
        steps.append({
            "kind": kind,
            "message": message,
            "exam": exam,
            "pruned": list(pruned),
            "timetable": dict(timetable),
            # Un examen déjà placé n'a plus qu'un créneau ; les autres gardent leurs créneaux légaux.
            "domains": {name: [timetable[name]] if name in timetable else legal(name)
                        for name in problem.exams},
            "penalty": sum(_registration_penalty(set(row), timetable) for row in problem.registrations),
        })

    snapshot("start", "Départ : aucun examen placé, tous les créneaux sont possibles.")
    remaining = set(problem.exams)
    status = "solved"
    while remaining:
        options = {exam: legal(exam) for exam in remaining}
        stuck = sorted(exam for exam, choices in options.items() if not choices)
        if stuck:
            snapshot("wipeout", f"Impasse : {stuck[0]} n'a plus aucun créneau possible.", stuck[0])
            snapshot("end", "Le glouton ne revient jamais sur un choix : il s'arrête ici, "
                            "sans savoir si une solution existe.")
            status = "dead_end"
            break

        # Même priorité que greedy_timetable : moins de créneaux, plus de voisins non placés, identifiant.
        selected = min(remaining, key=lambda exam: (len(options[exam]), -unplaced(exam), exam))
        choices = options[selected]
        noun = "créneau possible" if len(choices) == 1 else "créneaux possibles"
        text = (f"MRV choisit {selected} : {len(choices)} {noun} "
                f"{{{', '.join(map(str, choices))}}} (l'examen qui a le moins de choix).")
        ties = sorted(exam for exam in remaining if exam != selected and len(options[exam]) == len(choices))
        if ties:
            names = ", ".join(ties[:4]) + (" …" if len(ties) > 4 else "")
            text += (f" Égalité avec {names} : départage par le nombre de voisins non placés, "
                     "puis par l'identifiant.")
        snapshot("select", text, selected)

        if minimize_penalty:
            students = students_by_exam[selected]
            before = sum(_registration_penalty(registration, timetable) for registration in students)
            totals = {
                slot: sum(_registration_penalty(registration, {**timetable, selected: slot})
                          for registration in students)
                for slot in choices
            }
            chosen, lowest = choices[0], float("inf")
            for slot in choices:  # même règle que le code du groupe : le moins coûteux, le plus tôt à égalité
                if totals[slot] < lowest:
                    chosen, lowest = slot, totals[slot]
            costs = " · ".join(f"créneau {slot} : +{_fr(totals[slot] - before)}" for slot in choices)
            text = (f"Variante B, coût ajouté pour les étudiants de {selected} : {costs}. "
                    f"On place {selected} au créneau {chosen} (le moins coûteux, le plus tôt à égalité).")
        else:
            chosen = choices[0]
            text = f"Variante A : on prend simplement le premier créneau possible : {selected} → créneau {chosen}."

        pruned = [{"exam": other, "slot": chosen} for other in sorted(neighbors[selected])
                  if other in remaining and chosen in options[other]]
        if pruned:
            names = ", ".join(item["exam"] for item in pruned[:6]) + (" …" if len(pruned) > 6 else "")
            text += f" Le créneau {chosen} est retiré à : {names}."
        timetable[selected] = chosen
        remaining.remove(selected)
        snapshot("assign", text, selected, pruned)

    if status == "solved":
        if not is_valid_timetable(problem, timetable):
            raise RuntimeError("Le glouton a renvoyé un planning refusé par le validateur.")
        snapshot("end", f"Planning complet, accepté par le validateur. "
                        f"Pénalité : {_fr(timetable_penalty(problem, timetable))}.")

    expected = greedy_timetable(problem, minimize_penalty=minimize_penalty)
    if expected != (timetable if status == "solved" else None):
        raise RuntimeError("La trace ne correspond plus à src/timetabling.py : "
                           "mettre à jour greedy_steps dans demo/engine.py.")
    return {"steps": steps, "status": status}


def backtracking_steps(problem):
    """Turn the solver's own trace into one snapshot per event."""
    result = backtracking_timetable(problem, record_trace=True, max_nodes=TRACE_MAX_NODES)
    domains = {exam: set(range(1, problem.slot_count + 1)) for exam in problem.exams}
    timetable = {}
    removed_stack = []
    nodes = backtracks = 0
    steps = []

    def snapshot(kind, message, exam=None, pruned=()):
        steps.append({
            "kind": kind,
            "message": message,
            "exam": exam,
            "pruned": list(pruned),
            "timetable": dict(timetable),
            "domains": {name: sorted(slots) for name, slots in domains.items()},
            "nodes": nodes,
            "backtracks": backtracks,
        })

    snapshot("start", "Départ : aucun examen placé, tous les créneaux sont possibles.")
    for event in result.trace:
        kind = event["event"]
        if kind == "select":
            slots = ", ".join(map(str, event["domain"]))
            snapshot(kind, f"MRV choisit {event['exam']} : créneaux encore possibles {{{slots}}} "
                           "(l'examen qui a le moins de choix).", event["exam"])
        elif kind == "assign":
            nodes += 1
            exam, slot, pruned = event["exam"], event["slot"], event["pruned"]
            timetable[exam] = slot
            for item in pruned:
                domains[item["exam"]].discard(item["slot"])
            removed_stack.append(pruned)
            names = ", ".join(item["exam"] for item in pruned)
            effect = (f"Forward checking retire le créneau {slot} à : {names}."
                      if pruned else "Aucun domaine voisin à réduire.")
            snapshot(kind, f"Affectation : {exam} → créneau {slot}. {effect}", exam, pruned)
        elif kind == "wipeout":
            snapshot(kind, f"Impasse : {event['exam']} n'a plus aucun créneau possible.", event["exam"])
        elif kind == "undo":
            backtracks += 1
            for item in removed_stack.pop():
                domains[item["exam"]].add(item["slot"])
            del timetable[event["exam"]]
            snapshot(kind, f"Retour arrière : on annule {event['exam']} → créneau {event['slot']} "
                           "et on rend les créneaux retirés.", event["exam"])
        elif kind == "end":
            message = {
                "solved": "Solution trouvée : planning complet, accepté par le validateur.",
                "infeasible": "Tout l'arbre est exploré : aucun planning valide n'existe "
                              f"avec {problem.slot_count} créneaux.",
                "limit_reached": f"Limite de {TRACE_MAX_NODES} nœuds atteinte : "
                                 "on ne sait pas si une solution existe.",
            }[event["status"]]
            snapshot(kind, message)
    return {"steps": steps, "status": result.status}


def annealing_steps(problem, seed=0):
    """Replay simulated_annealing move by move, starting from the backtracking timetable."""
    search = backtracking_timetable(problem, max_nodes=200_000, time_limit=5.0)
    if search.status != "solved":
        raise ValueError("Le recuit a besoin d'un planning valide au départ, "
                         "et le backtracking n'en trouve pas avec ces créneaux.")
    start = search.timetable

    # Mêmes réglages que la signature de simulated_annealing : rien n'est recopié à la main.
    settings = {
        name: parameter.default
        for name, parameter in inspect.signature(simulated_annealing).parameters.items()
        if parameter.default is not inspect.Parameter.empty
    }
    neighbors = {
        exam: {other for other, weight in row.items() if weight > 0}
        for exam, row in conflict_matrix(problem).items()
    }
    rng = Random(seed)
    current = dict(start)
    current_penalty = best_penalty = timetable_penalty(problem, current)
    best = dict(current)
    history = [current_penalty]
    moves = []
    temperature = settings["initial_temperature"]

    while temperature > settings["min_temperature"]:
        candidate = None
        move = {"type": "none", "temperature": temperature}
        if rng.random() < settings["swap_probability"] and problem.slot_count >= 2:
            first, second = rng.sample(range(1, problem.slot_count + 1), 2)
            candidate = swap_slots(current, first, second)
            move.update(type="swap", first=first, second=second)
        else:
            exam = rng.choice(problem.exams)
            slots = legal_moves(problem, current, neighbors, exam)
            move["exam"] = exam
            if slots:
                candidate = dict(current)
                candidate[exam] = rng.choice(slots)
                move.update(type="shift", source=current[exam], target=candidate[exam])

        accepted = False
        if candidate is not None:
            candidate_penalty = timetable_penalty(problem, candidate)
            delta = current_penalty - candidate_penalty
            probability = 1.0 if delta >= 0 else math.exp(delta / temperature)
            accepted = delta >= 0 or rng.random() < probability
            move.update(before=current_penalty, candidate=candidate_penalty, probability=probability)
            if accepted:
                current, current_penalty = candidate, candidate_penalty
                if current_penalty < best_penalty:
                    best, best_penalty = dict(current), current_penalty

        move.update(accepted=accepted, current=current_penalty, best=best_penalty)
        moves.append(move)
        history.append(current_penalty)
        temperature *= settings["cooling_rate"]

    reference = simulated_annealing(problem, start, seed=seed)
    if history != reference.history or best != reference.best_timetable:
        raise RuntimeError("La trace ne correspond plus à src/annealing.py : "
                           "mettre à jour annealing_steps dans demo/engine.py.")
    return {
        "start": start,
        "start_penalty": history[0],
        "best": best,
        "best_penalty": best_penalty,
        "initial_temperature": settings["initial_temperature"],
        "moves": moves,
    }
