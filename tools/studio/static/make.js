"use strict";
/* The Make panel: one form per generation command (tvai sfx, loop, kit, song, stems, vocal-chops).
 * The server builds the command line from the typed fields (tools/studio/make.py); this page shows one form at a
 * time, asks before a run when a prompt has warnings, and shows the job with Studio.job. Nothing here writes HTML
 * from data: values go in with textContent or Studio.el. */
(() => {
const $ = (id) => document.getElementById(`make-${id}`);
const FORMS = ["sfx", "loop", "kit", "song", "stems", "vocal-chops"];
const LABEL = { sfx: "Sound", loop: "Loop", kit: "Kit", song: "Song", stems: "Stems", "vocal-chops": "Vocal Chops" };
// the prompt check reads these kinds (see warnings_for in make.py); stems and vocal chops have no prompt
const KIND = { sfx: "sound", loop: "loop", kit: "sound", song: "song" };
let options = { songs: [] };

/** The values of one form by field name. Checkboxes are booleans; kit slots are a list in slot order. */
function collect(cmd) {
  const body = { cmd };
  for (const el of $(cmd).elements) {
    if (!el.name || el.type === "submit") continue;
    if (el.type === "checkbox") body[el.name] = el.checked;
    else if (el.name === "files") (body.files ||= []).push(el.value.trim());
    else body[el.name] = el.value;
  }
  return body;
}

/** Fill a select with [value, text] pairs, keeping the choice the user made if it is still offered. */
function fill(select, items, fallback) {
  const keep = select.value;
  select.replaceChildren(...items.map(([v, t]) => Studio.el("option", { value: v }, t)));
  const offered = (v) => items.some(([x]) => x === v);
  select.value = offered(keep) ? keep : offered(fallback) ? fallback : (items[0]?.[0] ?? "");
}

/** Fill a datalist with the offered paths, so the user can pick one or type another. */
function fillList(list, rows) {
  list.replaceChildren(...rows.map((r) => Studio.el("option", { value: r.id }, r.name)));
}

async function loadOptions() {
  const { ok, data } = await Studio.get("/api/make/options");
  if (!ok) return Studio.status($("status"), "Could not read the options.", "error", data.problems);
  options = data;
  fill($("song-preset"), data.presets.map((p) => [p, p]), data.default_preset);
  fill($("song-lyrics"), [["", "None"], ...data.lyrics.map((x) => [x, x])], "");
  fill($("stems-song"), data.songs.length ? data.songs.map((s) => [s.id, s.name]) : [["", "No songs yet: make one with Song first"]], "");
  fillList($("sounds"), data.sounds);
  fillList($("vocal-stems"), data.vocal_stems);
  for (const cmd of FORMS) busy($(cmd).querySelector('button[type="submit"]'), false, cmd);
}

/** The button is off while a job runs, and for Stems when there is no song to split. */
function busy(button, on, cmd) {
  button.disabled = on || (cmd === "stems" && !options.songs.length);
}

function showForm() {
  const cmd = document.querySelector('input[name="make-command"]:checked').value;
  for (const c of FORMS) $(c).hidden = c !== cmd;
  Studio.status($("status"), "");
}

/** Warnings for the prompt (never a block). Null when the server refuses the fields. */
async function promptWarnings(cmd, body) {
  if (cmd === "kit" && body.files?.some(Boolean)) return [];          // given files: no prompt to check
  const req = cmd === "song"
    ? { kind: "song", caption: body.caption, lyrics: body.lyrics || "", key: body.key || "" }
    : { kind: KIND[cmd], caption: cmd === "kit" ? (body.style || "dub techno") : body.prompt };
  const { ok, data } = await Studio.post("/api/make/check", req);
  if (!ok) {
    Studio.status($("status"), "Could not check the prompt.", "error", data.problems);
    return null;
  }
  return data.warnings;
}

async function run(cmd, event) {
  event.preventDefault();
  const form = $(cmd);
  if (!form.reportValidity()) return;
  const button = form.querySelector('button[type="submit"]');
  const body = collect(cmd);
  busy(button, true, cmd);
  form.setAttribute("aria-busy", "true");
  try {
    if (KIND[cmd]) {
      const warnings = await promptWarnings(cmd, body);
      if (warnings === null) return;
      if (warnings.length) {
        const yes = await Studio.confirm({
          title: "Generate with these warnings?", verb: "Generate Anyway", detail: warnings.join("\n"),
          message: "The warnings do not stop the run. Read them, then decide." });
        if (!yes) return Studio.status($("status"), "Nothing was started.");
      }
    }
    const { ok, data } = await Studio.post("/api/make", body);
    if (!ok) return Studio.status($("status"), "Nothing was started.", "error", data.problems);
    Studio.status($("status"), `${LABEL[cmd]} started. The log is below.`);
    const final = await Studio.job($("job"), data);
    if (final?.status === "done") Studio.status($("status"), `${LABEL[cmd]} done. The log shows the output paths.`, "ok");
    else Studio.status($("status"), `${LABEL[cmd]} did not finish. Read the log before you try again.`, "error");
  } finally {
    busy(button, false, cmd);
    form.removeAttribute("aria-busy");
  }
}

function mount(root) {
  root.querySelectorAll('input[name="make-command"]').forEach((r) => r.addEventListener("change", showForm));
  for (const cmd of FORMS) $(cmd).addEventListener("submit", (e) => run(cmd, e));
}

Studio.panel("make", {
  title: "Make",
  picker: false,
  mount,
  show: async () => { await loadOptions(); showForm(); },
});
})();
