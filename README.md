# University Exam Timetabling

INF444 – Intelligence Artificielle · Galatasaray University

Assign exams to fixed time slots without student clashes and reduce short gaps between each student's exams.

Muhammed Ali Karslı · Kylian Gousselot · Ayşe Selen Göğüş · Resul Sanberk Kalko

[Project notes](memory/project.md) · [Team responsibilities](memory/team-responsibilities.md) · [Progress](memory/progress.md) · [To-do](memory/todo.md) · [Shared data proposal](memory/integration.md) · [AI usage record](memory/ai-usage.md)

## Run tests

From the repository root, run:

```bash
python3 -B -m unittest discover -s tests -v
```

## Run the greedy comparison

From the repository root, run:

```bash
python experiments/greedy_comparison.py
```

## Run the backtracking experiment

From the repository root, run:

```bash
python experiments/backtracking_experiment.py
```
## Run the simulated annealing experiment

From the repository root, run:

```bash
python experiments/annealing_experiment.py
```

[LaTeX report template](report/report.tex)
