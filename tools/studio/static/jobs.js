"use strict";
/* The Jobs panel: the job list (newest first, refreshed while a job is queued or running), the selected job's
 * command and live log (Studio.job), and its result WAV files (GET /api/jobs/files, GET /api/jobs/audio).
 * Rows are updated in place, never rebuilt, so keyboard focus and the selection survive a refresh. */
(() => {
const $ = (id) => document.getElementById(`jobs-${id}`);
const WORDS = { queued: "Queued", running: "Running", done: "Done", failed: "Failed", cancelled: "Cancelled", lost: "Lost" };
const ACTIVE = (j) => j.status === "queued" || j.status === "running";
const REFRESH_MS = 2000;

let panelRoot = null;
let timer = null;
let seq = 0;
let selectedId = "";
let filesKey = "";
let filesJson = "";
const rows = new Map();   // job id -> <tr>, kept for the life of the page
const byId = new Map();   // job id -> latest job info

const pad = (n) => String(n).padStart(2, "0");

function duration(j, now) {
  if (!j.started) return "";
  const s = Math.max(0, Math.round((j.ended || now) - j.started));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return h ? `${h}:${pad(m)}:${pad(sec)}` : `${m}:${pad(sec)}`;
}

function started(j) {
  return j.started ? new Date(j.started * 1000).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" }) : "Not started";
}

function makeRow(id) {
  const tr = document.createElement("tr");
  const first = document.createElement("th");
  first.scope = "row";
  const pick = Studio.el("button", { class: "btn jobs-pick", type: "button" });
  pick.addEventListener("click", () => select(id));
  first.append(pick);
  tr.append(first);
  for (let i = 0; i < 5; i++) tr.insertCell();
  return tr;
}

function fillRow(tr, j, now) {
  const pick = tr.querySelector("button.jobs-pick");
  if (pick.textContent !== j.cmd) pick.textContent = j.cmd;
  pick.setAttribute("aria-pressed", j.id === selectedId ? "true" : "false");
  const args = j.args.length ? j.args.join(" ") : "None";
  const cells = tr.cells;
  cells[1].textContent = args;
  cells[1].title = args;
  cells[2].textContent = WORDS[j.status] || j.status;
  cells[3].textContent = started(j);
  cells[4].textContent = duration(j, now);
  cells[5].textContent = j.gpu ? "Yes" : "No";
}

function render(list) {
  const body = $("rows");
  const now = Date.now() / 1000;
  $("empty").hidden = list.length > 0;
  $("listWrap").hidden = list.length === 0;
  byId.clear();
  for (const j of list) byId.set(j.id, j);
  for (const [id, tr] of rows) {
    if (!byId.has(id)) { tr.remove(); rows.delete(id); }
  }
  let ref = body.firstElementChild;
  for (const j of list) {
    let tr = rows.get(j.id);
    if (!tr) { tr = makeRow(j.id); rows.set(j.id, tr); }
    fillRow(tr, j, now);
    if (tr === ref) ref = ref.nextElementSibling;   // already in place: do not move it, so focus stays
    else body.insertBefore(tr, ref);
  }
}

function markSelected() {
  for (const [id, tr] of rows) {
    const pick = tr.querySelector("button.jobs-pick");
    pick.setAttribute("aria-pressed", id === selectedId ? "true" : "false");
  }
}

async function loadFiles(id) {
  const { ok, data } = await Studio.get(`/api/jobs/files?id=${encodeURIComponent(id)}`);
  if (id !== selectedId) return;
  if (!ok) {
    $("filesNone").hidden = false;
    $("filesNone").textContent = "The result files could not be read.";
    return;
  }
  const json = JSON.stringify(data.files);
  if (json === filesJson) return;          // unchanged: keep the players, and any focus in them
  filesJson = json;
  const list = $("files");
  list.replaceChildren(...data.files.map((f) => {
    const src = `/api/jobs/audio?id=${encodeURIComponent(id)}&n=${f.n}`;
    const kb = f.bytes >= 1e6 ? `${(f.bytes / 1e6).toFixed(1)} MB` : `${Math.max(1, Math.round(f.bytes / 1e3))} kB`;
    return Studio.el("li", {},
      Studio.el("p", { class: "jobs-file-name", title: f.name }, `${f.name} (${kb})`),
      Studio.el("audio", { controls: true, preload: "none", src, "aria-label": `Audio: ${f.name}` }));
  }));
  $("filesH").hidden = false;
  $("filesNone").hidden = data.files.length > 0;
  $("filesNone").textContent = "No WAV files in this job's log yet.";
}

function select(id) {
  selectedId = id;
  filesKey = "";
  filesJson = "";
  markSelected();
  const info = byId.get(id);
  if (!info) return;
  $("none").hidden = true;
  $("filesH").hidden = false;
  Studio.job($("box"), info);             // command, live log and Cancel; resolves when the job ends
  $("files").replaceChildren();
  filesKey = `${id}:${info.lines}:${info.status}`;
  loadFiles(id);
}

async function refresh() {
  const mine = ++seq;
  const { ok, data } = await Studio.get("/api/jobs");
  if (mine !== seq) return;
  if (!ok) { Studio.status($("status"), "The job list could not be read.", "error", data.problems); return; }
  Studio.status($("status"), "");
  render(data);
  if (selectedId && byId.has(selectedId)) {
    const info = byId.get(selectedId);
    const key = `${info.id}:${info.lines}:${info.status}`;
    if (key !== filesKey) { filesKey = key; loadFiles(selectedId); }
  }
  return data;
}

async function tick() {
  timer = null;
  if (!panelRoot || panelRoot.hidden) return;   // the panel is hidden: stop
  const list = await refresh();
  if (!panelRoot.hidden && list && list.some(ACTIVE)) timer = setTimeout(tick, REFRESH_MS);
}

async function show(root) {
  panelRoot = root;
  clearTimeout(timer);
  timer = null;
  const list = await refresh();
  if (!root.hidden && list && list.some(ACTIVE)) timer = setTimeout(tick, REFRESH_MS);
}

Studio.panel("jobs", {
  title: "Jobs",
  picker: false,
  mount(root) { panelRoot = root; },
  show,
});
})();
