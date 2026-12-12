"use strict";

// Une couleur par créneau (le numéro est toujours écrit aussi).
const COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"];

const state = {
  tab: "play",
  problem: null,      // { exams, registrations, slot_count }
  reference: null,
  mine: {},           // planning du joueur
  analysis: null,     // réponse de /api/analyze
  selected: null,
  results: null,      // plannings de l'IA
  viewing: null,      // planning de l'IA affiché à la place du mien
  run: null,          // trace en cours (pas à pas)
  index: 0,
  timer: null,
};

const $ = (id) => document.getElementById(id);
const number = (value) => value.toLocaleString("fr-FR", { maximumFractionDigits: 2 });
const color = (slot) => COLORS[slot - 1] || "#999999";
const escape = (text) => String(text).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

async function api(path, body) {
  const options = body
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
    : {};
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function showError(error) {
  $("error").hidden = !error;
  $("error").textContent = error ? error.message || error : "";
}

// ---------- Chargement d'une instance ----------

async function loadInstance(keepSlots = false) {
  stop();
  showError(null);
  const name = $("instance").value;
  $("generator").hidden = name !== "synthetic";
  const query = new URLSearchParams({
    name, exams: $("gen-exams").value, groups: $("gen-groups").value, seed: $("gen-seed").value,
  });
  const data = await api(`/api/instance?${query}`);
  if (!keepSlots) $("slots").value = data.slot_count;
  state.problem = {
    exams: data.exams,
    registrations: data.registrations,
    slot_count: Number($("slots").value),
  };
  state.reference = data.reference;
  $("reference").hidden = !data.reference || state.problem.slot_count !== 3;
  Object.assign(state, { mine: {}, selected: null, results: null, viewing: null, run: null, index: 0 });
  await refresh();
}

async function refresh() {
  state.analysis = await api("/api/analyze", { problem: state.problem, timetable: state.mine });
  render();
}

// ---------- Mode jeu ----------

function neighbors(exam) {
  return state.analysis.edges
    .filter((edge) => edge.a === exam || edge.b === exam)
    .map((edge) => ({ exam: edge.a === exam ? edge.b : edge.a, weight: edge.weight }));
}

async function move(exam, slot) {
  if (state.tab !== "play" || state.viewing) return;
  if (slot === null) delete state.mine[exam];
  else state.mine[exam] = slot;
  state.selected = exam;
  try { await refresh(); } catch (error) { showError(error); }
}

function select(exam) {
  state.selected = state.selected === exam ? null : exam;
  render();
}

async function compare() {
  showError(null);
  try {
    state.results = await api("/api/solve", { problem: state.problem });
    render();
    $("comparison").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) { showError(error); }
}

// ---------- Affichage commun : calendrier + graphe ----------

function boardData() {
  if (state.tab === "play") {
    const timetable = state.viewing ? state.viewing.timetable : state.mine;
    const clashes = state.viewing ? [] : state.analysis.clashes;
    return { timetable, clashes, focus: state.selected, changed: [] };
  }
  const run = state.run;
  if (!run) return { timetable: {}, clashes: [], focus: state.selected, changed: [] };
  if (run.steps) {
    const step = run.steps[state.index];
    return { timetable: step.timetable, clashes: [], focus: state.selected, changed: step.exam ? [step.exam] : [] };
  }
  const timetable = annealingTimetable(state.index);
  const previous = annealingTimetable(Math.max(0, state.index - 1));
  const changed = state.problem.exams.filter((exam) => timetable[exam] !== previous[exam]);
  return { timetable, clashes: [], focus: state.selected, changed };
}

function chip(exam, data) {
  const element = document.createElement("button");
  const slot = data.timetable[exam];
  element.className = "chip";
  element.textContent = exam;
  if (slot) element.style.setProperty("--slot", color(slot));
  if (exam === state.selected) element.classList.add("selected");
  if (data.changed.includes(exam)) element.classList.add("changed");
  if (data.clashes.some((c) => c.a === exam || c.b === exam)) element.classList.add("clash");
  element.draggable = state.tab === "play" && !state.viewing;
  element.addEventListener("dragstart", (event) => event.dataTransfer.setData("text/plain", exam));
  element.addEventListener("click", (event) => { event.stopPropagation(); select(exam); });
  return element;
}

function dropZone(element, slot) {
  element.addEventListener("dragover", (event) => { event.preventDefault(); element.classList.add("over"); });
  element.addEventListener("dragleave", () => element.classList.remove("over"));
  element.addEventListener("drop", (event) => {
    event.preventDefault();
    element.classList.remove("over");
    const exam = event.dataTransfer.getData("text/plain");
    if (state.problem.exams.includes(exam)) move(exam, slot);
  });
  element.addEventListener("click", () => { if (state.selected) move(state.selected, slot); });
}

function renderCalendar(data) {
  const calendar = $("calendar");
  calendar.replaceChildren();
  const tray = document.createElement("div");
  tray.className = "tray";
  const unplaced = state.problem.exams.filter((exam) => !data.timetable[exam]);
  tray.append(...unplaced.map((exam) => chip(exam, data)));
  if (!unplaced.length) tray.innerHTML = '<span class="hint">Tous les examens sont placés.</span>';
  dropZone(tray, null);

  const grid = document.createElement("div");
  grid.className = "slots";
  const blocked = new Set(
    state.tab === "play" && state.selected && !state.viewing
      ? neighbors(state.selected).map((n) => data.timetable[n.exam]) : [],
  );
  for (let slot = 1; slot <= state.problem.slot_count; slot += 1) {
    const column = document.createElement("div");
    column.className = blocked.has(slot) ? "slot forbidden" : "slot";
    column.style.setProperty("--slot", color(slot));
    const inSlot = state.problem.exams.filter((e) => data.timetable[e] === slot);
    column.innerHTML = `<h3>Créneau ${slot} (${inSlot.length})</h3>`;
    column.append(...inSlot.map((e) => chip(e, data)));
    dropZone(column, slot);
    grid.append(column);
  }
  calendar.append(tray, grid);
}

function renderGraph(data) {
  const exams = state.problem.exams;
  const radius = exams.length > 14 ? 14 : 21;
  const position = Object.fromEntries(exams.map((exam, i) => {
    const angle = (2 * Math.PI * i) / exams.length - Math.PI / 2;
    return [exam, { x: 210 + 165 * Math.cos(angle), y: 195 + 165 * Math.sin(angle) }];
  }));
  const linked = data.focus ? new Set([data.focus, ...neighbors(data.focus).map((n) => n.exam)]) : null;
  const few = state.analysis.edges.length <= 12;
  const lines = [];
  const labels = [];

  state.analysis.edges.forEach((edge, i) => {
    const a = position[edge.a];
    const b = position[edge.b];
    const mine = !data.focus || edge.a === data.focus || edge.b === data.focus;
    const clash = data.clashes.some((c) => c.a === edge.a && c.b === edge.b);
    lines.push(`<line class="edge ${clash ? "clash" : ""} ${mine ? "" : "dim"}" x1="${a.x}" y1="${a.y}"
      x2="${b.x}" y2="${b.y}" stroke-width="${Math.min(1 + edge.weight, 8)}">
      <title>${escape(edge.a)} et ${escape(edge.b)} : ${edge.weight} étudiant(s)</title></line>`);
    if (mine && (few || data.focus)) {
      // Décalage le long de l'arête pour que les poids ne se superposent pas.
      const t = data.focus ? (edge.a === data.focus ? 0.68 : 0.32) : (i % 2 ? 0.62 : 0.38);
      labels.push(`<text class="weight" text-anchor="middle" x="${a.x + (b.x - a.x) * t}"
        y="${a.y + (b.y - a.y) * t}">${edge.weight}</text>`);
    }
  });

  const nodes = exams.map((exam) => {
    const { x, y } = position[exam];
    const slot = data.timetable[exam];
    const fill = slot ? color(slot) : "#ffffff";
    const dim = linked && !linked.has(exam) ? "dim" : "";
    const ring = data.changed.includes(exam) ? "#f2a600" : "#191919";
    const width = data.changed.includes(exam) || exam === data.focus ? 5 : 1.5;
    return `<g class="node ${dim}" data-exam="${escape(exam)}">
      <circle cx="${x}" cy="${y}" r="${radius}" fill="${fill}" stroke="${ring}" stroke-width="${width}"/>
      <text x="${x}" y="${y + 4}" text-anchor="middle" font-size="${radius > 14 ? 14 : 9}" font-weight="700"
        fill="#000" stroke="#fff" stroke-width="3" paint-order="stroke">${escape(exam)}</text>
      <text x="${x}" y="${y + radius + 12}" text-anchor="middle" font-size="11" fill="#444">${slot || "–"}</text>
    </g>`;
  });

  $("graph").innerHTML = lines.join("") + labels.join("") + nodes.join("");
  $("graph").querySelectorAll(".node").forEach((node) => {
    node.addEventListener("click", () => select(node.dataset.exam));
  });
}

// ---------- Panneaux du mode jeu ----------

function renderStatus() {
  const { clashes, complete, valid, penalty, gaps } = state.analysis;
  const placed = Object.keys(state.mine).length;
  let html = `<p>${placed} / ${state.problem.exams.length} examens placés · ${state.problem.registrations.length} étudiants</p>`;
  if (clashes.length) {
    html += `<p class="bad">⚠ ${clashes.length} conflit(s)</p><ul>${clashes.map((c) =>
      `<li>${escape(c.a)} et ${escape(c.b)} au créneau ${c.slot} : ${c.weight} étudiant(s)</li>`).join("")}</ul>`;
  } else if (!complete) {
    html += "<p>Aucun conflit pour l'instant. Place tous les examens pour obtenir la pénalité.</p>";
  }
  if (valid) {
    html += `<p class="good">✓ Planning valide</p><div class="big">Pénalité : ${number(penalty)}</div>
      <p class="hint">Plus les examens d'un étudiant sont rapprochés, plus ça coûte (objectif : le plus bas).</p>
      <table><tr><th>Créneaux libres entre 2 examens</th><th>Nombre de cas</th><th>Coût</th></tr>
      ${gaps.map((g) => `<tr><td>${g.gap}</td><td>${g.count}</td><td>${g.count} × ${number(g.cost)}</td></tr>`).join("")}</table>`;
  }
  $("status").innerHTML = html;
}

function renderDetails() {
  const exam = state.selected;
  if (!exam) {
    $("details").innerHTML = '<p class="hint">Clique sur un examen pour voir ses conflits.</p>';
    return;
  }
  const students = state.problem.registrations.filter((r) => r.includes(exam)).length;
  const list = neighbors(exam).sort((a, b) => b.weight - a.weight);
  const timetable = state.viewing ? state.viewing.timetable : state.mine;
  $("details").innerHTML = `<p><b>${escape(exam)}</b> : ${students} étudiant(s) inscrit(s), ${list.length} examen(s) en conflit</p>
    <table><tr><th>En conflit avec</th><th>Étudiants communs</th><th>Son créneau</th></tr>
    ${list.map((n) => `<tr><td>${escape(n.exam)}</td><td>${n.weight}</td><td>${timetable[n.exam] || "–"}</td></tr>`).join("")}</table>`;
}

function renderResults() {
  $("comparison").hidden = !state.results;
  if (!state.results) return;
  const labels = { solved: "résolu", dead_end: "bloqué", infeasible: "impossible (prouvé)", limit_reached: "limite atteinte" };
  const mine = state.analysis.valid ? number(state.analysis.penalty) : "—";
  $("results").innerHTML = `<table><tr><th>Qui</th><th>Résultat</th><th>Pénalité</th><th>Temps</th><th>Détail</th><th></th></tr>
    <tr><td><b>Toi</b></td><td>${state.analysis.valid ? "valide" : "pas encore valide"}</td><td><b>${mine}</b></td><td></td><td></td><td></td></tr>
    ${state.results.map((r, i) => `<tr><td>${r.name}</td><td>${labels[r.status]}</td>
      <td><b>${r.penalty === null ? "—" : number(r.penalty)}</b></td><td>${number(r.ms)} ms</td><td>${r.detail}</td>
      <td>${r.timetable ? `<button data-view="${i}">Voir</button>` : ""}</td></tr>`).join("")}</table>`;
  $("results").querySelectorAll("[data-view]").forEach((button) => {
    button.addEventListener("click", () => {
      state.viewing = state.results[Number(button.dataset.view)];
      render();
      $("viewing").scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  });
}

// ---------- Pas à pas ----------

function annealingTimetable(index) {
  let timetable = { ...state.run.start };
  for (let i = 0; i < index; i += 1) {
    const m = state.run.moves[i];
    if (!m.accepted) continue;
    if (m.type === "shift") timetable[m.exam] = m.target;
    else {
      timetable = Object.fromEntries(Object.entries(timetable).map(([exam, slot]) =>
        [exam, slot === m.first ? m.second : slot === m.second ? m.first : slot]));
    }
  }
  return timetable;
}

const lastIndex = () => (state.run.steps ? state.run.steps.length - 1 : state.run.moves.length);

function annealingMessage() {
  const i = state.index;
  if (i === 0) return `Départ : le planning du backtracking, pénalité ${number(state.run.start_penalty)}.`;
  const m = state.run.moves[i - 1];
  if (m.type === "none") return `Itération ${i} : ${m.exam} ne peut aller nulle part sans conflit, rien ne change.`;
  const what = m.type === "swap"
    ? `échanger les créneaux ${m.first} et ${m.second}`
    : `déplacer ${m.exam} du créneau ${m.source} au créneau ${m.target}`;
  const change = `pénalité ${number(m.before)} → ${number(m.candidate)}`;
  let verdict;
  if (m.candidate <= m.before) verdict = "pas moins bon, donc accepté";
  else {
    const percent = m.probability * 100;
    const chance = `probabilité ${percent < 0.01 ? "< 0,01" : number(percent)} %`;
    verdict = m.accepted ? `moins bon mais ACCEPTÉ (${chance})` : `moins bon et refusé (${chance})`;
  }
  const end = i === state.run.moves.length
    ? ` Fin : on garde le meilleur planning vu, pénalité ${number(state.run.best_penalty)}.` : "";
  return `Itération ${i} : ${what}, ${change} : ${verdict}.${end}`;
}

function renderSteps() {
  const run = state.run;
  $("player").hidden = !run;
  $("domains-card").hidden = !run || !run.steps;
  $("charts-card").hidden = !run || run.type !== "annealing";
  $("message").hidden = !run;
  $("counters").innerHTML = '<p class="hint">Choisis un algorithme puis clique sur « Lancer ».</p>';
  if (!run) return;

  $("slider").max = lastIndex();
  $("slider").value = state.index;
  $("position").textContent = `${state.index} / ${lastIndex()}`;
  $("sa-jumps").hidden = run.type !== "annealing";
  const stat = (label, value) => `<div>${label}<b>${value}</b></div>`;

  if (run.steps) {
    const step = run.steps[state.index];
    $("message").className = `message ${step.kind}`;
    $("message").textContent = step.message;
    const placed = stat("Examens placés", `${Object.keys(step.timetable).length} / ${state.problem.exams.length}`);
    $("counters").innerHTML = run.type === "backtracking"
      ? stat("Nœuds explorés", step.nodes) + stat("Retours arrière", step.backtracks) + placed
      : placed + stat("Pénalité partielle", number(step.penalty));
    const slots = Array.from({ length: state.problem.slot_count }, (_, i) => i + 1);
    $("domains").innerHTML = `<table>${state.problem.exams.map((exam) => {
      const cells = slots.map((slot) => {
        let kind = step.domains[exam].includes(slot) ? "" : "off";
        if (step.pruned.some((p) => p.exam === exam && p.slot === slot)) kind = "pruned";
        if (step.timetable[exam] === slot) kind = "chosen";
        return `<span class="domain ${kind}">${slot}</span>`;
      }).join("");
      return `<tr><td>${exam === step.exam ? "▶ " : ""}<b>${escape(exam)}</b></td><td>${cells}</td></tr>`;
    }).join("")}</table>
      <p class="hint">Bleu : créneau affecté · Rouge : retiré à cette étape · Gris : déjà retiré.</p>`;
  } else {
    const m = state.index ? run.moves[state.index - 1] : null;
    $("message").className = "message";
    $("message").textContent = annealingMessage();
    $("counters").innerHTML = stat("Température", number(m ? m.temperature : run.initial_temperature))
      + stat("Pénalité courante", number(m ? m.current : run.start_penalty))
      + stat("Meilleure pénalité", number(m ? m.best : run.start_penalty))
      + stat("Pénalité de départ", number(run.start_penalty));
    renderCharts();
  }
}

function drawChart(svg, series, height) {
  const left = 46;
  const width = 900 - left - 8;
  const top = 8;
  const bottom = height - 20;
  const count = series[0].values.length;
  const all = series.flatMap((s) => s.values);
  let min = Math.min(...all);
  let max = Math.max(...all);
  if (max === min) { max += 1; min -= 1; }
  const x = (i) => left + (width * i) / (count - 1);
  const y = (v) => bottom - ((v - min) / (max - min)) * (bottom - top);
  const grid = [min, (min + max) / 2, max].map((v) =>
    `<line x1="${left}" x2="${left + width}" y1="${y(v)}" y2="${y(v)}" stroke="#e5e5e5"/>
     <text x="${left - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="#666">${number(v)}</text>`).join("");
  const paths = series.map((s) => `<path fill="none" stroke="${s.color}" stroke-width="2" d="${
    s.values.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join("")}"/>`).join("");
  svg.innerHTML = `${grid}${paths}
    <line x1="${x(state.index)}" x2="${x(state.index)}" y1="${top}" y2="${bottom}" stroke="#191919"/>
    <text x="${left}" y="${height - 4}" font-size="11" fill="#666">0</text>
    <text x="${left + width}" y="${height - 4}" font-size="11" fill="#666" text-anchor="end">${count - 1} itérations</text>`;

  const indexAt = (event) => {
    const box = svg.getBoundingClientRect();
    const position = ((event.clientX - box.left) / box.width) * 900;
    return Math.max(0, Math.min(count - 1, Math.round(((position - left) / width) * (count - 1))));
  };
  svg.onmousemove = (event) => {
    const i = indexAt(event);
    $("tooltip").textContent = `Itération ${i} : ${series.map((s) => `${s.name} ${number(s.values[i])}`).join(" · ")}`;
  };
  svg.onclick = (event) => { stop(); goTo(indexAt(event)); };
}

function renderCharts() {
  const { moves, start_penalty: start, initial_temperature: hot } = state.run;
  drawChart($("penalty-chart"), [
    { name: "courante", color: "#257de0", values: [start, ...moves.map((m) => m.current)] },
    { name: "meilleure", color: "#f47230", values: [start, ...moves.map((m) => m.best)] },
  ], 220);
  drawChart($("temperature-chart"), [
    { name: "température", color: "#6a4ce2", values: [hot, ...moves.map((m) => m.temperature)] },
  ], 120);
}

async function run() {
  stop();
  showError(null);
  const type = $("algorithm").value;
  state.run = null;
  state.index = 0;
  try {
    const endpoint = type.startsWith("greedy") ? "greedy" : type;
    const data = await api(`/api/${endpoint}`, {
      problem: state.problem, seed: Number($("sa-seed").value), penalty: type === "greedy_b",
    });
    state.run = { type, ...data };
  } catch (error) { showError(error); }
  render();
}

function goTo(index) {
  if (!state.run) return;
  state.index = Math.max(0, Math.min(lastIndex(), index));
  render();
}

function stop() {
  clearInterval(state.timer);
  state.timer = null;
  $("play").textContent = "▶ Lecture";
}

function togglePlay() {
  if (state.timer) { stop(); return; }
  if (state.index === lastIndex()) state.index = 0;
  $("play").textContent = "⏸ Pause";
  state.timer = setInterval(() => {
    goTo(state.index + 1);
    if (state.index === lastIndex()) stop();
  }, Number($("speed").value));
}

function nextWorse() {
  stop();
  const found = state.run.moves.findIndex((m, i) => i >= state.index && m.accepted && m.candidate > m.before);
  if (found >= 0) goTo(found + 1);
}

// ---------- Rendu général ----------

function render() {
  const play = state.tab === "play";
  $("tab-play").classList.toggle("active", play);
  $("tab-steps").classList.toggle("active", !play);
  $("toolbar-play").hidden = !play;
  $("panel-play").hidden = !play;
  $("toolbar-steps").hidden = play;
  $("panel-steps").hidden = play;

  const viewing = play && state.viewing;
  $("viewing").hidden = !viewing;
  if (viewing) {
    $("viewing").innerHTML = `Planning affiché : <b>${state.viewing.name}</b> (pénalité ${number(state.viewing.penalty)}).
      <button id="back">Revenir au mien</button>`;
    $("back").addEventListener("click", () => { state.viewing = null; render(); });
  }

  const data = boardData();
  renderCalendar(data);
  renderGraph(data);
  if (play) {
    $("message").hidden = true;
    renderStatus();
    renderDetails();
    renderResults();
  } else renderSteps();
}

const reload = (keepSlots) => loadInstance(keepSlots).catch(showError);
$("instance").addEventListener("change", () => reload(false));
["gen-exams", "gen-groups", "gen-seed"].forEach((id) => $(id).addEventListener("change", () => reload(false)));
$("slots").addEventListener("change", () => {
  $("slots").value = Math.max(1, Math.min(8, Math.round(Number($("slots").value)) || 1));
  reload(true);
});
$("tab-play").addEventListener("click", () => { stop(); state.tab = "play"; render(); });
$("tab-steps").addEventListener("click", () => { state.tab = "steps"; state.viewing = null; render(); });
$("reset").addEventListener("click", () => { state.mine = {}; state.viewing = null; state.selected = null; refresh().catch(showError); });
$("reference").addEventListener("click", () => { state.mine = { ...state.reference }; state.viewing = null; refresh().catch(showError); });
$("compare").addEventListener("click", compare);
$("algorithm").addEventListener("change", () => {
  stop();
  state.run = null;
  $("seed-label").hidden = $("algorithm").value !== "annealing";
  render();
});
$("run").addEventListener("click", run);
$("first").addEventListener("click", () => { stop(); goTo(0); });
$("previous").addEventListener("click", () => { stop(); goTo(state.index - 1); });
$("next").addEventListener("click", () => { stop(); goTo(state.index + 1); });
$("last").addEventListener("click", () => { stop(); goTo(lastIndex()); });
$("jump100").addEventListener("click", () => { stop(); goTo(state.index + 100); });
$("next-worse").addEventListener("click", nextWorse);
$("play").addEventListener("click", togglePlay);
$("speed").addEventListener("change", () => { if (state.timer) { stop(); togglePlay(); } });
$("slider").addEventListener("input", () => { stop(); goTo(Number($("slider").value)); });

reload(false);
