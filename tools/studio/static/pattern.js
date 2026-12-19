"use strict";
/* The Pattern panel: one pattern's tracks, a review of it (tvai review) and the copy of one track's sound to other
 * patterns (tvai sync-track, into a new local folder). Routes: tools/studio/pattern.py. Text is set with textContent
 * and DOM nodes only; the review is rendered from its Markdown without a library. */
(() => {
const $ = (id) => document.getElementById(`pattern-${id}`);

// The parts of a track (tvproj_sync.PARTS_AUDIO) and of a bus (PARTS_BUS: fx1, fx2, mix).
const PARTS = [
  { id: "src", label: "Source (machine and sample)", bus: false },
  { id: "fx1", label: "Insert FX 1", bus: true },
  { id: "fx2", label: "Insert FX 2", bus: true },
  { id: "lfo", label: "LFO 1 and 2", bus: false },
  { id: "mix", label: "Mix (LEV, ROUT and sends)", bus: true },
];

let names = [];          // pattern names of the project on screen
let reviewedKey = "";    // project and pattern of the review on screen; a change clears it

const key = () => `${Studio.ctx.project}|${Studio.ctx.pattern}`;
const basename = (path) => (path || "").split("/").pop();

/* ---------- Tracks ---------- */

function renderTracks(p) {
  $("hint").textContent = `${p.bpm} BPM, ${p.steps} steps, CHANGE ${p.change}. Voices on Subtracks are listed under their track.`;
  const table = $("tracks");
  const head = table.createTHead().insertRow();
  for (const h of ["Track", "Machine", "Sound or sample", "Role", "Rhythm", "Length", "Trigs"]) {
    head.append(Studio.el("th", { scope: "col" }, h));
  }
  const body = table.createTBody();
  const shown = p.tracks.filter((t) => t.trigs.length || (t.machine && t.machine !== "none"));
  if (!shown.length) {
    body.insertRow().append(Studio.el("td", { colspan: 7, class: "hint" }, "No track has a machine or trigs in this pattern."));
    return;
  }
  for (const t of shown) {
    const r = body.insertRow();
    r.append(Studio.el("th", { scope: "row" }, `T${t.n}`));
    r.append(Studio.el("td", {}, t.machine && t.machine !== "none" ? t.machine : ""));
    r.append(Studio.el("td", { class: "sound", title: t.sound || "" }, basename(t.sound)));
    r.append(Studio.el("td", {}, t.role || ""));
    r.append(Studio.el("td", {}, t.rhythm || ""));
    r.append(Studio.el("td", {}, t.length ? `${t.length} steps` : ""));
    r.append(Studio.el("td", {}, String(t.trigs.length)));
    for (const v of (t.voices || []).filter((x) => x.trigs)) {
      const vr = body.insertRow();
      vr.className = "voice";
      vr.append(Studio.el("th", { scope: "row" }, `note ${v.note}`));
      vr.append(Studio.el("td", {}, "Subtracks voice"));
      vr.append(Studio.el("td", { class: "sound", title: v.sample || "" },
        v.empty_zone ? "no sample in this zone" : basename(v.sample)));
      vr.append(Studio.el("td", {}, v.role || ""));
      vr.append(Studio.el("td", {}, v.rhythm || ""));
      vr.append(Studio.el("td", {}, ""));
      vr.append(Studio.el("td", {}, String(v.trigs)));
    }
  }
}

async function loadTracks() {
  const { ok, data } = await Studio.get(`/api/pattern/summary?project=${encodeURIComponent(Studio.ctx.project)}&pattern=${encodeURIComponent(Studio.ctx.pattern)}`);
  $("tracks").replaceChildren();
  if (!ok) {
    $("hint").textContent = "";
    return Studio.status($("status"), "Could not read the pattern.", "error", data.problems);
  }
  Studio.status($("status"), "");
  renderTracks(data.pattern);
}

/* ---------- Review ---------- */

/* Inline text: `code` spans become <code>; everything else is a text node. */
function inline(parent, text) {
  text.split("`").forEach((part, i) => {
    if (i % 2) parent.append(Studio.el("code", {}, part));
    else if (part) parent.append(part);
  });
  return parent;
}

/* The Markdown of tools/pattern_review.py: headings, a table, bullet lists and paragraphs. */
function renderMarkdown(md) {
  const out = [];
  const lines = md.split("\n");
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }
    if (line.startsWith("## ")) { out.push(inline(Studio.el("h4"), line.slice(3))); i++; continue; }
    if (line.startsWith("# ")) { out.push(inline(Studio.el("h3"), line.slice(2))); i++; continue; }
    if (line.startsWith("|")) {
      const rows = [];
      while (i < lines.length && lines[i].startsWith("|")) {
        if (!/^\|[\s:-]+(\|[\s:-]*)+\|?$/.test(lines[i])) rows.push(lines[i].replace(/^\||\|$/g, "").split("|").map((c) => c.trim()));
        i++;
      }
      const table = Studio.el("table");
      const [head, ...body] = rows;
      if (head) {
        const tr = table.createTHead().insertRow();
        for (const c of head) tr.append(inline(Studio.el("th", { scope: "col" }), c));
      }
      const tb = table.createTBody();
      for (const row of body) {
        const tr = tb.insertRow();
        for (const c of row) tr.append(inline(Studio.el("td"), c));
      }
      out.push(Studio.el("div", { class: "scroll", tabindex: "0", role: "region", "aria-label": "Review table" }, table));
      continue;
    }
    if (line.startsWith("- ")) {
      const items = [];
      while (i < lines.length && lines[i].startsWith("- ")) { items.push(inline(Studio.el("li"), lines[i].slice(2))); i++; }
      out.push(Studio.el("ul", {}, items));
      continue;
    }
    out.push(inline(Studio.el("p"), line));
    i++;
  }
  return out;
}

async function review() {
  const button = $("review");
  const reviewing = key();
  button.disabled = true;
  button.textContent = "Reviewing…";
  Studio.status($("reviewStatus"), "Reviewing the pattern. This can take a minute.");
  $("reviewOut").replaceChildren();
  try {
    const { ok, data } = await Studio.post("/api/pattern/review", { project: Studio.ctx.project, pattern: Studio.ctx.pattern });
    $("reviewCli").replaceChildren(data.cli ? Studio.cli(data.cli[0], data.cli.slice(1)) : "");
    if (!ok) return Studio.status($("reviewStatus"), "No review.", "error", data.problems);
    $("reviewOut").replaceChildren(...renderMarkdown(data.markdown));
    reviewedKey = reviewing;
    Studio.status($("reviewStatus"), "Review done. It changes nothing in the project.", "ok");
  } finally {
    button.disabled = false;
    button.textContent = "Review Pattern";
  }
}

/* ---------- Copy a track's sound ---------- */

function checked(root) {
  return [...root.querySelectorAll("input:checked")].map((x) => x.value);
}

/* Target boxes: every pattern except the source. Ticks survive a change of source. */
function renderTargets() {
  const from = $("from").value;
  const before = new Set(checked($("targets")));
  $("targets").replaceChildren(...names.filter((n) => n !== from).map((n) => Studio.el("label", { class: "check" },
    Studio.el("input", { type: "checkbox", value: n, checked: before.has(n) }), n)));
}

/* Part boxes; on a bus (tracks 9 to 12) the audio parts do not exist, so they are off and unticked. */
function renderParts() {
  const bus = Number($("track").value) > 8;
  for (const box of $("parts").querySelectorAll("input")) {
    const part = PARTS.find((x) => x.id === box.value);
    box.disabled = bus && !part.bus;
    if (box.disabled) box.checked = false;
    box.closest("label").hidden = bus && !part.bus;
  }
}

async function loadPatterns() {
  const { ok, data } = await Studio.get(`/api/patterns?project=${encodeURIComponent(Studio.ctx.project)}`);
  names = ok ? data : [];
  const from = $("from");
  from.replaceChildren(...names.map((n) => Studio.el("option", { value: n }, n)));
  if (names.includes(Studio.ctx.pattern)) from.value = Studio.ctx.pattern;
  if (!ok) Studio.status($("syncStatus"), "Could not read the patterns of this project.", "error", data.problems);
  renderTargets();
}

async function copy(e) {
  e.preventDefault();
  const button = $("copy");
  button.disabled = true;
  button.textContent = "Copying…";
  Studio.status($("syncStatus"), "Copying the track's sound to a new folder.");
  $("syncCli").replaceChildren();
  $("syncOut").textContent = "";
  try {
    const body = {
      project: Studio.ctx.project,
      track: Number($("track").value),
      from: $("from").value,
      to: checked($("targets")),
      parts: checked($("parts")),
      with_lev: $("lev").checked,
    };
    const { ok, data } = await Studio.post("/api/pattern/sync", body);
    if (data.cli) $("syncCli").replaceChildren(Studio.cli(data.cli[0], data.cli.slice(1)));
    $("syncOut").textContent = data.output || "";
    if (!ok) return Studio.status($("syncStatus"), "Nothing was copied.", "error", data.problems);
    Studio.status($("syncStatus"), `Copied to ${data.folder}. Copy that folder to User/Projects on the card as a new folder; never SAVE over the old project.`, "ok");
    await Studio.loadProjects();
  } finally {
    button.disabled = false;
    button.textContent = "Copy Sound";
  }
}

/* ---------- Panel ---------- */

function mount() {
  const track = $("track");
  track.replaceChildren(...Array.from({ length: 12 }, (_, k) => Studio.el("option", { value: k + 1 }, `Track ${k + 1}`)));
  $("parts").replaceChildren(...PARTS.map((p) => Studio.el("label", { class: "check" },
    Studio.el("input", { type: "checkbox", value: p.id }), p.label)));
  track.addEventListener("change", renderParts);
  $("from").addEventListener("change", renderTargets);
  $("review").addEventListener("click", review);
  $("sync").addEventListener("submit", copy);
  renderParts();
}

async function show() {
  await loadPatterns();
  if (reviewedKey && reviewedKey !== key()) {
    $("reviewOut").replaceChildren();
    $("reviewCli").replaceChildren();
    reviewedKey = "";
    Studio.status($("reviewStatus"), "The review was for another pattern. Review this one again.", "warn");
  }
  await loadTracks();
}

Studio.panel("pattern", { title: "Pattern", picker: true, mount, show });
})();
