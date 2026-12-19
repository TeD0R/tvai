"use strict";
/* The Library panel: the table of library.csv with filters, tags for the selected rows, a player with a waveform,
 * the library scan and file preparation. Tag choices come from tvai.py (GET /api/library/terms). Every value from the
 * library is put on the page with textContent or Studio.el, never with innerHTML. */
(() => {
const $ = (id) => document.getElementById(`library-${id}`);
const el = Studio.el;
const PAGE = 200;
const MAX_WAVE_BYTES = 60e6;              // larger files play but are not drawn
const COLUMNS = ["Select", "Listen", "Id", "File", "Kind", "Role", "Style", "BPM", "Key", "Energy", "Status", "Note"];
const state = { rows: [], limit: PAGE, selected: new Set(), playing: "", url: "", token: 0, busy: false };
let noteEdited = false;
let audioCtx = null;

/** Rows that pass the filters, newest order as in the file. */
function filtered() {
  const q = $("search").value.trim().toLowerCase();
  const kind = $("kind").value, role = $("role").value, style = $("style").value, status = $("status").value;
  return state.rows.filter((r) =>
    (!q || [r.id, r.file, r.note].join(" ").toLowerCase().includes(q)) &&
    (!kind || r.kind === kind) && (!role || r.role === role) && (!style || r.style === style) &&
    (!status || r.status === status));
}

/** Refill a select with [value, label] pairs, keeping the chosen value when it is still there. */
function fillSelect(sel, pairs, first) {
  const keep = sel.value;
  sel.replaceChildren(el("option", { value: "" }, first), ...pairs.map(([v, label]) => el("option", { value: v }, label)));
  sel.value = keep;
}

function cell(text, cls) {
  return el("td", { class: cls }, text === undefined || text === null || text === "" ? "-" : String(text));
}

function rowEl(r) {
  const picked = state.selected.has(r.id);
  const box = el("input", { type: "checkbox", "aria-label": `Select ${r.id}` });
  box.checked = picked;
  box.addEventListener("change", () => {
    if (box.checked) state.selected.add(r.id); else state.selected.delete(r.id);
    selectionChanged();
  });
  const listen = el("button", { class: "btn", type: "button", "aria-label": `Listen to ${r.id}`,
    "aria-pressed": String(r.id === state.playing), onclick: () => play(r.id) }, "Listen");
  const file = el("td", { class: "file", title: r.file || "" }, r.file || "-");
  return el("tr", { "aria-current": r.id === state.playing ? "true" : undefined },
    el("td", {}, box), el("td", {}, listen), el("th", { scope: "row" }, r.id), file,
    cell(r.kind), cell(r.role), cell(r.style), cell(r.bpm), cell(r.key), cell(r.energy), cell(r.status), cell(r.note));
}

function render() {
  const rows = filtered();
  const shown = rows.slice(0, state.limit);
  const head = el("tr", {}, COLUMNS.map((c) => el("th", { scope: "col" }, c)));
  const body = shown.length ? shown.map(rowEl) : [el("tr", {}, el("td", { class: "empty", colspan: COLUMNS.length },
    state.rows.length ? "No rows match the filters." : "The library is empty. Scan for New Files."))];
  $("table").replaceChildren(el("thead", {}, head), el("tbody", {}, body));
  $("count").textContent = `Showing ${shown.length} of ${rows.length} matching rows (${state.rows.length} in the library).`;
  $("more").hidden = rows.length <= state.limit;
}

function selectionChanged() {
  const n = state.selected.size;
  $("selection").textContent = n === 0 ? "No row selected. Tick one or more rows in the table."
    : `${n} row${n === 1 ? "" : "s"} selected: ${n <= 8 ? [...state.selected].sort().join(", ") : "more than eight, see the table"}.`;
  $("save").disabled = n === 0 || state.busy;
}

function fillKinds() {
  const kinds = [...new Set(state.rows.map((r) => r.kind).filter(Boolean))].sort();
  fillSelect($("kind"), kinds.map((k) => [k, k]), "All kinds");
}

async function load() {
  const { ok, data } = await Studio.get("/api/library");
  if (!ok) return Studio.status($("count"), "Could not read the library.", "error", data.problems);
  state.rows = data;
  state.selected = new Set([...state.selected].filter((id) => data.some((r) => r.id === id)));
  fillKinds();
  render();
  selectionChanged();
}

function resetAndRender() {
  state.limit = PAGE;
  render();
}

async function scan(e) {
  const b = e.currentTarget;
  b.disabled = true;
  state.busy = true;
  selectionChanged();
  Studio.status($("scanStatus"), "");
  try {
    const { ok, data } = await Studio.post("/api/library/scan");
    if (!ok) return Studio.status($("scanStatus"), "The scan did not start.", "error", data.problems);
    const final = await Studio.job($("scanJob"), data);
    await load();
    if (final?.status === "done") Studio.status($("scanStatus"), "Scan done. The table is up to date.", "ok");
    else Studio.status($("scanStatus"), "The scan did not finish. Read the log.", "error");
  } finally {
    state.busy = false;
    b.disabled = false;
    selectionChanged();
  }
}

async function saveTags(e) {
  e.preventDefault();
  const body = { ids: [...state.selected], role: $("role2").value, style: $("style2").value, key: $("key").value.trim(),
    energy: $("energy").value, status: $("status2").value };
  if (noteEdited) body.note = $("note").value;
  const b = $("save");
  b.disabled = true;
  b.textContent = "Saving…";
  try {
    const { ok, data } = await Studio.post("/api/library/tag", body);
    if (!ok) return Studio.status($("tagStatus"), "No tags were saved.", "error", data.problems);
    const n = body.ids.length;
    Studio.status($("tagStatus"), `Saved the tags of ${n} row${n === 1 ? "" : "s"}.`, "ok");
    for (const id of ["role2", "style2", "key", "energy", "status2", "note"]) $(id).value = "";
    noteEdited = false;
    await load();
  } finally {
    b.textContent = "Save Tags";
    selectionChanged();
  }
}

/** Load the file of one row into the player and draw its waveform. Only the latest choice is shown. */
async function play(id) {
  const token = ++state.token;
  state.playing = id;
  render();
  Studio.status($("playStatus"), "Loading the file…");
  const r = await fetch(`/api/library/audio?id=${encodeURIComponent(id)}`);
  if (token !== state.token) return;
  if (!r.ok) {
    state.playing = "";
    render();
    return Studio.status($("playStatus"), "Could not load this file.", "error");
  }
  const blob = await r.blob();
  if (token !== state.token) return;
  if (state.url) URL.revokeObjectURL(state.url);
  state.url = URL.createObjectURL(blob);
  const audio = $("audio");
  audio.src = state.url;
  audio.hidden = false;
  const row = state.rows.find((x) => x.id === id);
  $("playing").textContent = `Loaded ${id}: ${row ? row.file : ""}. Press play in the player.`;
  Studio.status($("playStatus"), "");
  await drawWave(blob, id, token);
}

async function drawWave(blob, id, token) {
  const canvas = $("wave");
  canvas.hidden = true;
  if (blob.size > MAX_WAVE_BYTES) {
    return Studio.status($("playStatus"), "This file is too large to draw. The player still works.", "warn");
  }
  try {
    audioCtx ||= new (window.AudioContext || window.webkitAudioContext)();
    const decoded = await audioCtx.decodeAudioData(await blob.arrayBuffer());
    if (token !== state.token) return;
    paint(canvas, decoded, id);
    canvas.hidden = false;
  } catch (e) {
    Studio.status($("playStatus"), "This browser cannot draw the waveform. The player still works.", "warn");
  }
}

/** One vertical bar per canvas pixel: the lowest and highest sample of the first channel in that slice. */
function paint(canvas, buf, id) {
  const ratio = window.devicePixelRatio || 1;
  const w = canvas.clientWidth || 600, h = canvas.clientHeight || 120;
  canvas.width = Math.round(w * ratio);
  canvas.height = Math.round(h * ratio);
  const g = canvas.getContext("2d");
  g.setTransform(ratio, 0, 0, ratio, 0, 0);
  g.clearRect(0, 0, w, h);
  g.fillStyle = getComputedStyle(canvas).getPropertyValue("--accent").trim() || "#0a66d6";
  const data = buf.getChannelData(0);
  const step = Math.max(1, Math.floor(data.length / w));
  for (let x = 0; x < w; x++) {
    let lo = 1, hi = -1;
    for (let i = x * step; i < (x + 1) * step && i < data.length; i++) {
      const v = data[i];
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    if (hi < lo) continue;
    const top = (1 - hi) * h / 2;
    g.fillRect(x, top, 1, Math.max(1, (1 - lo) * h / 2 - top));
  }
  canvas.setAttribute("aria-label", `Waveform of ${id}, ${buf.duration.toFixed(1)} seconds`);
}

function updateKind() {
  const kind = $("kindPrep").value;
  for (const label of document.querySelectorAll("#panel-library [data-kind]")) label.hidden = label.dataset.kind !== kind;
  $("bpmRow").hidden = kind === "oneshot";
  $("bpm").required = kind !== "oneshot";
}

async function prepare(e) {
  e.preventDefault();
  const body = {
    kind: $("kindPrep").value,
    files: $("files").value.split("\n").map((s) => s.trim()).filter(Boolean),
    bpm: $("bpm").value,
    bars: Number($("bars").value),
    key: $("key2").value.trim(),
    cut: Number($("cut").value),
    whole: $("whole").checked,
    scratch: $("scratch").checked,
  };
  const b = $("prepare");
  b.disabled = true;
  Studio.status($("prepStatus"), "");
  try {
    const { ok, data } = await Studio.post("/api/library/prep", body);
    if (!ok) return Studio.status($("prepStatus"), "Nothing was prepared.", "error", data.problems);
    const final = await Studio.job($("prepJob"), data);
    if (final?.status === "done") Studio.status($("prepStatus"), "Prepared. Scan for New Files to add the new WAVs to the library.", "ok");
    else Studio.status($("prepStatus"), "The job did not finish. Read the log.", "error");
  } finally {
    b.disabled = false;
  }
}

async function mount() {
  $("scan").addEventListener("click", scan);
  $("filters").addEventListener("input", resetAndRender);
  $("filters").addEventListener("change", resetAndRender);
  $("more").addEventListener("click", () => {
    const before = state.limit;
    state.limit += PAGE;
    render();
    // Keep the keyboard position: the first new row's select box.
    $("table").querySelectorAll("tbody tr")[before]?.querySelector("input")?.focus();
  });
  $("note").addEventListener("input", () => { noteEdited = true; });
  $("tags").addEventListener("submit", saveTags);
  $("prep").addEventListener("submit", prepare);
  $("kindPrep").addEventListener("change", updateKind);
  updateKind();

  const { ok, data } = await Studio.get("/api/library/terms");
  if (!ok) return Studio.status($("count"), "Could not read the tag choices.", "error", data.problems);
  const styles = data.styles.map((s) => [s.code, s.name]);
  fillSelect($("role"), data.roles.map((r) => [r, r]), "All roles");
  fillSelect($("style"), styles, "All styles");
  fillSelect($("status"), data.statuses.map((s) => [s, s]), "All statuses");
  fillSelect($("role2"), data.roles.map((r) => [r, r]), "No change");
  fillSelect($("style2"), styles, "No change");
  fillSelect($("status2"), data.statuses.map((s) => [s, s]), "No change");
}

Studio.panel("library", { title: "Library", picker: false, mount, show: load });
})();
