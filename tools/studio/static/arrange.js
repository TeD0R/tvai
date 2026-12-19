"use strict";
/* The Arrange panel: the sections by tracks grid, and the song rows it writes. */
(() => {
const $ = (id) => document.getElementById(`arrange-${id}`);
const sessions = {};   // per project and pattern: server state, plan, undo, redo, dirty; switching loses nothing
let cur = null;        // the session on screen
let S = null;          // server state: pattern, references, project, plan_path
let plan = null;       // the plan being edited
let undo = [], redo = [];

const playing = () => S.pattern.tracks.filter((t) => t.trigs.length);
const voicesOf = (t) => (t.voices || []).filter((v) => v.trigs);
const trackName = (t) => `T${t.n} ${t.role && !["unknown", "none"].includes(t.role) ? t.role : (t.machine || "")}`;

function buttons() {
  $("undo").disabled = !undo.length;
  $("redo").disabled = !redo.length;
}
function snapshot() {
  undo.push(JSON.stringify(plan));
  if (undo.length > 100) undo.shift();
  redo.length = 0;
  markDirty();
  buttons();
}
function markDirty() { cur.dirty = true; }
function setStatus(text, kind = "", list = []) { Studio.status($("status"), text, kind, list); }

function renderPattern() {
  const p = S.pattern;
  $("patHint").textContent = `${p.bpm} BPM, ${p.steps} steps. The grid shows the first bar of each track (16 steps).`;
  const tbl = $("patTable");
  tbl.innerHTML = "";
  const head = tbl.createTHead().insertRow();
  for (const h of ["Track", "Sound", "Role", "Rhythm", "Length", "Steps 1 to 16"]) {
    const th = document.createElement("th"); th.scope = "col"; th.textContent = h; head.appendChild(th);
  }
  const body = tbl.createTBody();
  const steps = (list) => {
    const d = document.createElement("div"); d.className = "steps";
    const on = new Set(list.filter((s) => s <= 16));
    for (let i = 1; i <= 16; i++) {
      const c = document.createElement("span");
      if (on.has(i)) c.className = "on";
      d.appendChild(c);
    }
    d.setAttribute("role", "img");
    d.setAttribute("aria-label", on.size ? `trigs on steps ${[...on].sort((a, b) => a - b).join(", ")}` : "no trigs in the first bar");
    return d;
  };
  for (const t of p.tracks) {
    const r = body.insertRow();
    const th = document.createElement("th"); th.scope = "row"; th.textContent = `T${t.n}`; r.appendChild(th);
    const snd = r.insertCell(); snd.className = "sound";
    const sound = (t.sound || "").split("/").pop() || t.machine || "";
    snd.textContent = `${t.machine && t.machine !== "none" ? t.machine + ": " : ""}${sound}`;
    snd.title = t.sound || "";
    r.insertCell().textContent = t.role || "";
    r.insertCell().textContent = t.rhythm || "";
    r.insertCell().textContent = t.length ? `${t.length} steps` : "";
    r.insertCell().appendChild(steps(t.trigs.map((x) => x[0])));
    for (const v of voicesOf(t)) {
      const vr = body.insertRow(); vr.className = "voice";
      const vh = document.createElement("th"); vh.scope = "row"; vh.textContent = `note ${v.note}`; vr.appendChild(vh);
      const vs = vr.insertCell(); vs.className = "sound";
      vs.textContent = (v.sample || "").split("/").pop() || "sample not decoded"; vs.title = v.sample || "";
      vr.insertCell().textContent = v.role || "";
      vr.insertCell().textContent = v.rhythm || "";
      vr.insertCell().textContent = `${v.trigs} trigs`;
      vr.insertCell().appendChild(steps(t.trigs.filter((x) => x[1] === v.note).map((x) => x[0])));
    }
  }
}

function minutes(bars) {
  const s = Math.round(bars * 4 * 60 / S.pattern.bpm);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function renderArrangement() {
  const wrap = $("wrap");
  wrap.innerHTML = "";
  const secs = plan.sections;
  const bars = secs.reduce((a, s) => a + (Number(s.bars) || 0), 0);
  $("totals").textContent = `${secs.length} section${secs.length === 1 ? "" : "s"}, ${bars} bars, ${minutes(bars)} at ${S.pattern.bpm} BPM`;
  $("replace").checked = !!plan.replace;
  renderRows();
  if (!secs.length) {
    const d = document.createElement("div"); d.className = "empty";
    d.textContent = "No sections yet. Choose a reference and press Suggest, or press Add Section.";
    wrap.appendChild(d);
    return;
  }
  const tbl = document.createElement("table"); tbl.className = "arr";
  const cap = document.createElement("caption"); cap.className = "visually-hidden";
  cap.textContent = "Sections by tracks. Press a cell to turn a track on or off in that section.";
  tbl.appendChild(cap);
  const head = tbl.createTHead().insertRow();
  const corner = document.createElement("th"); corner.className = "track"; corner.scope = "col"; corner.textContent = "Track";
  head.appendChild(corner);
  secs.forEach((s, i) => {
    const th = document.createElement("th"); th.className = "sec"; th.scope = "col";
    th.style.minWidth = `${Math.min(260, 120 + (Number(s.bars) || 0) * 2)}px`;
    const box = document.createElement("div"); box.className = "sechead";
    const lab = document.createElement("input"); lab.type = "text"; lab.value = s.label || ""; lab.maxLength = 16;
    lab.setAttribute("aria-label", `Section ${i + 1} label`);
    lab.addEventListener("change", () => { snapshot(); s.label = lab.value.trim(); renderArrangement(); });
    const row = document.createElement("div"); row.className = "row";
    const barsIn = document.createElement("input"); barsIn.type = "number"; barsIn.min = 1; barsIn.step = 1;
    barsIn.inputMode = "numeric"; barsIn.value = s.bars;
    barsIn.setAttribute("aria-label", `Section ${i + 1} length in bars`);
    barsIn.addEventListener("change", () => { snapshot(); s.bars = parseInt(barsIn.value, 10) || 1; renderArrangement(); });
    const unit = document.createElement("span"); unit.textContent = "bars";
    const dup = iconButton("⧉", `Duplicate section ${i + 1} ${s.label || ""}`.trim(), () => {
      snapshot(); secs.splice(i + 1, 0, JSON.parse(JSON.stringify(s))); renderArrangement();
    });
    const del = iconButton("✕", `Remove section ${i + 1} ${s.label || ""}`.trim(), () => {
      snapshot(); secs.splice(i, 1); renderArrangement();
      setStatus(`Removed section ${i + 1}. Undo brings it back.`);
    });
    row.append(barsIn, unit, dup, del);
    box.append(lab, row);
    if (s.note) { const n = document.createElement("div"); n.className = "note"; n.textContent = s.note; box.appendChild(n); }
    th.appendChild(box);
    head.appendChild(th);
  });
  const body = tbl.createTBody();
  for (const t of playing()) {
    const r = body.insertRow();
    const th = document.createElement("th"); th.className = "track"; th.scope = "row"; th.textContent = trackName(t);
    th.title = t.sound || ""; r.appendChild(th);
    secs.forEach((s, i) => {
      const on = (s.play || []).includes(t.n);
      r.insertCell().appendChild(toggle(on, `${trackName(t)} in section ${i + 1} ${s.label || ""}`.trim(), false, () => {
        snapshot();
        s.play = on ? s.play.filter((n) => n !== t.n) : [...(s.play || []), t.n].sort((a, b) => a - b);
        renderArrangement();
      }));
    });
    for (const v of voicesOf(t)) {
      const vr = body.insertRow(); vr.className = "voice";
      const vh = document.createElement("th"); vh.className = "track"; vh.scope = "row";
      vh.textContent = `note ${v.note} ${v.role !== "unknown" ? v.role : v.rhythm}`;
      vh.title = `${vh.textContent}${v.sample ? ": " + v.sample : ""}`; vr.appendChild(vh);
      secs.forEach((s, i) => {
        const trackOn = (s.play || []).includes(t.n);
        const dropped = ((s.drop || {})[String(t.n)] || []).includes(v.note);
        vr.insertCell().appendChild(toggle(trackOn && !dropped, `T${t.n} note ${v.note} in section ${i + 1} ${s.label || ""}`.trim(), !trackOn, () => {
          snapshot();
          s.drop = s.drop || {};
          const k = String(t.n), cur = new Set(s.drop[k] || []);
          if (dropped) cur.delete(v.note); else cur.add(v.note);
          s.drop[k] = [...cur].sort((a, b) => a - b);
          if (!s.drop[k].length) delete s.drop[k];
          renderArrangement();
        }));
      });
    }
  }
  wrap.appendChild(tbl);
}

function iconButton(text, label, fn) {
  const b = document.createElement("button"); b.type = "button"; b.className = "iconbtn"; b.textContent = text;
  b.setAttribute("aria-label", label); b.title = label; b.addEventListener("click", fn);
  return b;
}
function toggle(on, label, disabled, fn) {
  const b = document.createElement("button"); b.type = "button"; b.className = "toggle";
  b.setAttribute("aria-pressed", String(on)); b.setAttribute("aria-label", label); b.disabled = disabled;
  b.textContent = on ? "✓ Plays" : "Off";
  b.addEventListener("click", fn);
  return b;
}

function collect() {
  return { ...plan, name: $("name").value.trim(), replace: $("replace").checked };
}
const request = (extra) => ({ project: Studio.ctx.project, pattern: Studio.ctx.pattern, ...extra });

function renderRows() {
  const tbl = $("rows");
  tbl.innerHTML = "";
  const head = tbl.createTHead().insertRow();
  for (const h of ["Row", "Label", "Pattern", "Length", "Play count", "Tempo", "Muted"]) {
    const th = document.createElement("th"); th.scope = "col"; th.textContent = h; head.appendChild(th);
  }
  const body = tbl.createTBody();
  if (!plan.sections.length) {
    const c = body.insertRow().insertCell(); c.colSpan = 7; c.textContent = "No rows yet. Add a section above.";
  }
  plan.sections.forEach((s, i) => {
    const r = body.insertRow();
    const th = document.createElement("th"); th.scope = "row"; th.textContent = i + 1; r.appendChild(th);
    const count = (Number(s.bars) || 0) * 16 / S.pattern.steps;
    const muted = playing().filter((t) => !(s.play || []).includes(t.n)).map((t) => `T${t.n}`);
    for (const [n, notes] of Object.entries(s.drop || {})) muted.push(`T${n} note ${notes.join(", ")}`);
    for (const v of [s.label || "(pattern name)", S.pattern.pattern, `${S.pattern.steps} steps`,
                     Number.isInteger(count) ? count : "does not divide", `${S.pattern.bpm} BPM`, muted.join("; ") || "none"]) {
      r.insertCell().textContent = v;
    }
  });
}

function renderStrip() {
  const strip = $("strip");
  strip.replaceChildren();
  const ref = S.references.find((r) => r.id === $("ref").value);
  if (!ref) return;
  for (const p of ref.parts) {
    const li = Studio.el("li", { class: `part ${p.label}` }, Studio.el("strong", {}, p.label), Studio.el("span", {}, `${p.bars} bars`));
    li.style.flexGrow = p.bars;
    strip.appendChild(li);
  }
}

async function save() {
  const { ok, data } = await Studio.post("/api/arrange/save", request({ plan: collect() }));
  if (ok) { cur.dirty = false; setStatus(`Saved ${data.saved}.`, "ok"); }
  else setStatus("The plan was not saved.", "error", data.problems);
  return ok;
}

async function build(button, legacy) {
  const was = button.textContent, mine = cur;
  button.disabled = true; button.textContent = "Building…";
  $("output").textContent = "";
  setStatus("Building the project and checking it…");
  try {
    const { ok, data } = await Studio.post("/api/arrange/build", request({ plan: collect(), legacy }));
    if (data.output) $("output").textContent = data.output;
    if (ok) {
      mine.dirty = false;
      const next = "Back up User/Projects, copy the folder to the card as a new project, then LOAD it.";
      if (data.warnings.length) setStatus(`Built ${data.folder}, but check this first. ${next}`, "warn", data.warnings);
      else setStatus(`Built ${data.folder}. ${next}`, "ok");
      Studio.loadProjects();
    } else setStatus("The project was not built.", "error", data.problems);
  } finally {
    button.disabled = false; button.textContent = was;
  }
}

async function suggest() {
  const ref = $("ref").value;
  if (!ref) { setStatus("Choose a reference track first.", "error"); return; }
  const { ok, data } = await Studio.post("/api/arrange/suggest", request({ reference: ref, name: $("name").value.trim() }));
  if (!ok) { setStatus("No suggestion.", "error", data.problems); return; }
  snapshot();
  plan = { ...data.plan, replace: plan.replace };
  renderArrangement();
  setStatus(`Filled from ${data.plan.reference}. Undo goes back to the plan before it.`, "", data.notes || []);
}

function render() {
  $("name").value = plan.name || "";
  const sel = $("ref");
  const none = Studio.el("option", { value: "" }, S.references.length ? "Choose a reference…" : "No references analysed yet");
  sel.replaceChildren(none, ...S.references.map((r) => Studio.el("option", { value: r.id, title: r.shape },
    `${r.name} (${Math.round(r.bpm)} BPM, ${r.bars} bars)${r.reliable ? "" : ", analysis unreliable"}`)));
  sel.value = plan.reference && S.references.some((r) => r.id === plan.reference) ? plan.reference : "";
  renderStrip();
  renderPattern();
  renderArrangement();
  buttons();
}

/* Keep the session's copy of the plan in step before leaving it. */
function stash() {
  if (!cur) return;
  cur.plan = collect(); cur.undo = undo; cur.redo = redo;
}

async function show(root) {
  const key = `${Studio.ctx.project} ${Studio.ctx.pattern}`;
  if (cur && cur.key === key) return;
  stash();
  if (!Studio.ctx.project) { root.hidden = true; return; }
  setStatus("Reading the pattern…");
  if (!sessions[key]) {
    const { ok, data } = await Studio.get(`/api/arrange/state?project=${encodeURIComponent(Studio.ctx.project)}&pattern=${encodeURIComponent(Studio.ctx.pattern)}`);
    if (!ok) { cur = null; setStatus("Could not load the pattern.", "error", data.problems); return; }
    data.plan.sections = data.plan.sections || [];
    sessions[key] = { key, state: data, plan: data.plan, undo: [], redo: [], dirty: false };
  }
  cur = sessions[key]; S = cur.state; plan = cur.plan; undo = cur.undo; redo = cur.redo;
  setStatus("");
  $("output").textContent = "";
  render();
}

function step(from, to, word) {
  if (!from.length) return;
  to.push(JSON.stringify(plan));
  plan = JSON.parse(from.pop()); markDirty(); renderArrangement(); buttons(); setStatus(word);
}

function mount(root) {
  $("suggest").addEventListener("click", suggest);
  $("ref").addEventListener("change", renderStrip);
  $("save").addEventListener("click", save);
  $("build").addEventListener("click", (e) => build(e.currentTarget, false));
  $("legacy").addEventListener("click", (e) => build(e.currentTarget, true));
  $("undo").addEventListener("click", () => step(undo, redo, "Undone."));
  $("redo").addEventListener("click", () => step(redo, undo, "Redone."));
  $("print").addEventListener("click", () => window.print());
  $("add").addEventListener("click", () => {
    snapshot();
    plan.sections.push({ label: "SECTION", bars: 16, play: playing().map((t) => t.n) });
    renderArrangement();
  });
  $("name").addEventListener("input", markDirty);
  $("replace").addEventListener("change", () => { snapshot(); plan.replace = $("replace").checked; });
  document.addEventListener("keydown", (e) => {
    if (root.hidden || !cur || !(e.metaKey || e.ctrlKey)) return;
    const typing = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName);
    if (e.key.toLowerCase() === "z" && !typing) { e.preventDefault(); $(e.shiftKey ? "redo" : "undo").click(); }
    if (e.key === "s") { e.preventDefault(); save(); }
  });
  window.addEventListener("beforeunload", (e) => {
    if (Object.values(sessions).some((x) => x.dirty)) { e.preventDefault(); e.returnValue = ""; }
  });
}

Studio.panel("arrange", { title: "Arrange", picker: true, mount, show });
})();
