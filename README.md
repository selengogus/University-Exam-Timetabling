# University Exam Timetabling

Muhammed Ali Karslı · Kylian Gousselot · Ayşe Selen Göğüş · Resul Sanberk Kalko

---

## Étude du problème et état de l'art

### 1.1 Définition du problème

Le problème d'emploi du temps des examens (*Examination Timetabling Problem*) consiste à affecter chaque examen d'une session à un **créneau** (et éventuellement à une **salle**) en respectant un ensemble de contraintes :

- **Contraintes dures** : une solution qui en viole une est *infaisable*.
  - Un étudiant ne peut pas passer deux examens sur le même créneau.
  - La capacité d'accueil ne doit pas être dépassée.
- **Contraintes molles** : leur violation est pénalisée et l'on cherche à minimiser la pénalité totale.
  - Espacer au maximum les examens d'un même étudiant.

### 1.2 Lien avec la coloration de graphe

Le cœur du problème se ramène à une **coloration de graphe** :

| Coloration de graphe | Emploi du temps des examens |
|---|---|
| Sommet | Examen |
| Arête entre deux sommets | Au moins un étudiant commun aux deux examens |
| Couleur | Créneau |
| Coloration valide | Aucun étudiant n'a deux examens simultanés |

La coloration de graphe avec un nombre de couleurs fixé étant **NP-complète**, le problème des examens est **NP-difficile**. Une énumération exhaustive est donc impossible sur des instances réelles, ce qui justifie l'emploi de techniques d'IA : heuristiques, recherche avec contraintes et recherche locale.

### 1.3 Panorama des approches

La revue de référence (Qu et al., 2009) classe les méthodes en plusieurs familles :
 
| Famille | Principe |
|---|---|
| Heuristiques séquentielles de graphe | Ordonner les examens selon leur « difficulté » (*Largest Degree*, *Saturation Degree*…) puis les placer un par un |
| Approches par contraintes | Modéliser en CSP , backtracking avec heuristiques MRV, forward checking |
| Recherche locale | Partir d'une solution et l'améliorer par voisinage (*hill climbing*, recuit simulé, tabou) |
| Algorithmes à population | Algorithmes génétiques, colonies de fourmis… |
| Hyper-heuristiques, multi-critères, décomposition | Méthodes de plus haut niveau |

Les trois premiers algorithmes sont ceux avec qui on évalue le problème:

| # | Algorithme | Famille | Ce qu'il apporte | Limite attendue |
|---|---|---|---|---|
| 1 | **Heuristique gloutonne *Saturation Degree*** | Heuristique séquentielle de graphe | Place à chaque étape l'examen ayant le moins de créneaux encore possibles ; produit très vite une solution, souvent faisable | Aucun retour en arrière : peut échouer, et ne minimise pas la pénalité |
| 2 | **Backtracking + MRV + forward checking** | Approche par contraintes (CSP) | Exploration systématique : garantit une solution faisable si elle existe | Coût exponentiel : devrait ralentir fortement sur les grandes instances |
| 3 | **Recuit simulé** | Recherche locale | Part d'une solution faisable (issue de 1 ou 2) et réduit la pénalité de Carter ; accepte parfois une solution moins bonne pour sortir des optima locaux | Aucune garantie d'optimalité ; dépend du réglage des paramètres (température, refroidissement) |
 
Les deux premiers algorithmes visent la **faisabilité** (contraintes dures) ; le troisième vise la **qualité** (contraintes molles). Leur comparaison sur les instances Toronto constitue la base des expérimentations.

### 1.4 Jeux de données de référence

- **Toronto (Carter, Laporte & Lee, 1996)** : 13 instances réelles (lycées et universités). Formulation *non capacitée* : pas de salles, seulement un nombre de créneaux. Jeu de données le plus utilisé pour comparer les méthodes.
  - Format : un fichier `.crs` (examen, nombre d'inscrits) et un fichier `.stu` (une ligne par étudiant : la liste de ses examens).
  - Plusieurs versions circulent sous le même nom ; Qu et al. (2009) proposent un renommage pour lever l'ambiguïté. **Il faudra indiquer précisément la version utilisée.**
- **ITC 2007 — Examination Track (McCollum et al.)** : formulation plus réaliste -> salles avec capacités, durées, nombreuses contraintes molles. Plus lourde à implémenter.

### 1.5 Fonction objectif de Carter

Pour les instances Toronto, la qualité d'une solution faisable se mesure par la pénalité de proximité :

```
                1
pénalité = ─────── × Σ   w(|t_i − t_j|) × s_ij
                S     i<j
```

- `S` : nombre total d'étudiants
- `s_ij` : nombre d'étudiants inscrits à la fois aux examens `i` et `j`
- `t_i` : créneau de l'examen `i`
- `w(d)` : poids selon l'écart `d` → `w(1)=16, w(2)=8, w(3)=4, w(4)=2, w(5)=1`, et `0` au-delà

Plus la pénalité est faible, plus les examens de chaque étudiant sont espacés. Cette mesure permet de comparer nos résultats à ceux publiés.

---

## Décisions prises

| Question | Décision |
|---|---|
| Jeu de données | **Toronto**, complété par de petites instances jouets créées par l'équipe pour la démo et les tests |
| Algorithmes comparés | 1. Heuristique gloutonne (*Saturation Degree*) · 2. Backtracking + MRV + forward checking · 3. Recuit simulé |
| Salles | Ajoutées **si cela ne complique pas trop** — option envisagée : une capacité globale par créneau (somme des inscrits d'un créneau ≤ C), variante « capacitée » déjà utilisée dans la littérature avec les instances Toronto |

## Prochaine étape

**Étape 2 — Formalisation** : définir formellement variables, domaines, contraintes dures et molles, et la version simplifiée retenue.

---

## Références

1. Carter, M. W., Laporte, G., & Lee, S. Y. (1996). *Examination timetabling: Algorithmic strategies and applications.* Journal of the Operational Research Society, 47(3), 373–383.
2. Qu, R., Burke, E. K., McCollum, B., Merlot, L. T. G., & Lee, S. Y. (2009). *A survey of search methodologies and automated system development for examination timetabling.* Journal of Scheduling, 12(1), 55–89. https://doi.org/10.1007/s10951-008-0077-5
3. McCollum, B., McMullan, P., et al. (2007). *The Second International Timetabling Competition: Examination Timetabling Track.* Technical Report, Queen's University Belfast.
4. Ceschia, S., Di Gaspero, L., & Schaerf, A. (2022). *Educational Timetabling: Problems, Benchmarks, and State-of-the-Art Results.* arXiv:2201.07525.
5. Données Toronto : https://www.cs.nott.ac.uk/~pszrq/data.htm