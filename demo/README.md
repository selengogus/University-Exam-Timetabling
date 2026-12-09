# Démo interactive

Interface web locale branchée sur le code de `src/`. Aucune installation en plus de Python 3.10 ou plus récent.

## Lancer

Depuis la racine du dépôt :

```bash
python demo/server.py
```

La page s'ouvre dans le navigateur (sinon : http://127.0.0.1:8000). `Ctrl+C` pour arrêter.
Elle marche sans connexion internet.

Vérifier que l'interface et les algorithmes sont d'accord :

```bash
python -m unittest demo.test_demo -v
```

## Comment ça marche (à savoir expliquer)

| Fichier | Rôle |
|---|---|
| `server.py` | Petit serveur HTTP local : envoie la page et répond aux demandes de la page |
| `engine.py` | Appelle les fonctions du groupe et met le résultat en JSON |
| `static/index.html`, `style.css` | Structure et apparence de la page |
| `static/app.js` | Calendrier, graphe (SVG), glisser-déposer, lecture pas à pas, courbes |
| `test_demo.py` | Compare ce que l'interface affiche avec les résultats du code du groupe |

- La validité et la pénalité viennent de `is_valid_timetable` et `timetable_penalty` : l'interface ne les recalcule pas elle-même.
- Le pas à pas du backtracking utilise la trace de `backtracking_timetable(record_trace=True)`.
- `greedy_timetable` ne garde pas de trace : `engine.greedy_steps` rejoue ses choix (examen choisi par MRV, puis créneau) et vérifie à la fin que le résultat est identique à celui de `greedy_timetable` (même planning, ou même impasse). La variante B affiche le coût ajouté par chaque créneau possible.
- `simulated_annealing` n'enregistre que la pénalité à chaque itération. `engine.annealing_steps` rejoue donc la même boucle avec la même graine pour noter chaque mouvement, puis vérifie que l'historique et le meilleur planning sont identiques à l'original. Si `src/annealing.py` change, un message d'erreur le signale.

Limites : 30 examens et 8 créneaux au maximum ; le graphe devient chargé au-delà d'une quinzaine d'examens ; la trace du backtracking s'arrête à 2 000 nœuds ; pas de salles ni de capacité, comme dans le modèle.

## Déroulé de démonstration (environ 3 minutes)

1. **Le problème** (instance 4 examens) : montrer le graphe. Mettre A et B dans le créneau 1 : conflit, 2 étudiants. Cliquer sur « Charger le planning de référence » : pénalité 2.
2. **Le glouton** (instance 4 examens, onglet pas à pas) : « Glouton B », « Lancer », avancer avec « Suivant » : à chaque pas on voit l'examen choisi par MRV et le coût ajouté par chaque créneau. Fin : pénalité 2 ; avec « Glouton A » (premier créneau possible), 4.
3. **Là où le glouton se bloque** (instance 7 examens) : « Glouton B », « Lancer », aller jusqu'à l'étape 13 : G n'a plus de créneau, et le glouton s'arrête sans pouvoir revenir en arrière. « Comparer avec l'IA » dans l'onglet 1 montre que les deux variantes sont bloquées.
4. **Pourquoi le backtracking** (même instance) : « Backtracking », « Lancer », avancer jusqu'à l'étape 13 (G n'a plus de créneau), puis montrer le retour jusqu'à B. Fin : 13 nœuds, 6 retours arrière.
5. **Pourquoi le recuit** (instance générée : 12 examens, 6 groupes, graine 15) : choisir « Recuit simulé », « Lancer », « Prochain moins bon accepté », puis montrer les deux courbes. La pénalité passe de 35,5 à environ 18,1.
6. **Question à la salle** (si le temps le permet) : faire placer quelques examens et comparer avec l'IA.

## Proposition de texte pour le rapport (section « Visualisation et interaction »)

À relire, corriger et reformuler avec tes mots.

> Une interface web locale, qui utilise le validateur et le score communs, permet de manipuler et d'observer le problème. L'utilisateur place les examens par glisser-déposer ; les créneaux interdits à l'examen sélectionné sont hachurés, les conflits apparaissent sur le calendrier et sur le graphe, et la pénalité est détaillée par intervalle. Il peut ensuite comparer son résultat à ceux des méthodes du projet. Un mode pas à pas montre, pour le glouton, le choix MRV, le coût ajouté par chaque créneau et l'éventuelle impasse ; pour le retour arrière, le choix MRV, les domaines réduits et les retours ; pour le recuit simulé, chaque mouvement, sa probabilité d'acceptation, la température et l'évolution de la pénalité.

## Outils d'IA

L'énoncé (§5) demande de les déclarer. Cette démo a été écrite par Claude (Anthropic), après un cadrage avec ChatGPT. Ajoute toi-même ta ligne dans `memory/ai-usage.md`, avec ce que tu as vérifié ou corrigé.
