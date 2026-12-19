"use strict";
/* The Build panel: the spec editor (specs/*.toml) and the three build stages (tvai project, tvai arrange).
 * Output goes to a new folder under out-projects/. Nothing here copies to the card: the manual steps are shown instead. */
(() => {
const $ = (id) => document.getElementById(`build-${id}`);
const SUFFIX = { sound: " SOUND", song: "", arrange: " ARR" };
const VERBS = { sound: "Build Sound Sheet", song: "Build Whole Song", arrange: "Build Arrangement" };
const FOLDER_MAX = 24;
const FOLDER_BAD = /[/\\:*?"<>|]/;
let saved = { name: "", text: "" };      // the spec as it is on disk
let busy = false;

const stage = () => document.querySelector('#panel-build input[name="build-stage"]:checked').value;
const dirty = () => $("text").value !== saved.text || $("name").value.trim() !== saved.name;

/* The folder the stage will create, with its length against the limit. Server checks the same rules. */
function folderPreview() {
  const name = $("out").value.trim();
  const folder = name + SUFFIX[stage()];
  if (!name) return Studio.status($("folder"), "Type a folder name.");
  if (FOLDER_BAD.test(name)) return Studio.status($("folder"), "The name cannot contain / \\ : * ? \" < > |", "error");
  if (folder.length > FOLDER_MAX) {
    return Studio.status($("folder"), `${folder} is ${folder.length} characters; the limit is ${FOLDER_MAX}. Shorten the name by ${folder.length - FOLDER_MAX}.`, "error");
  }
  Studio.status($("folder"), `Creates out-projects/${folder} (${folder.length} of ${FOLDER_MAX} characters).`);
}

/* Why a build cannot start yet; empty when it can. */
function blocked() {
  if (!saved.name) return "Save a spec first, or choose one in the list.";
  if (dirty()) return "Save the spec first: the build reads the saved file, not the text in the box.";
  if (stage() === "arrange" && !Studio.ctx.project) return "Choose the sound sheet in the toolbar (Project) first.";
  return "";
}

function updateRun() {
  const why = blocked();
  $("blocked").textContent = why;
  $("run").disabled = !!why || busy;
}

function stageUI() {
  const st = stage();
  $("run").textContent = busy ? "Building…" : VERBS[st];
  $("trigsRow").hidden = st !== "arrange";
  const p = Studio.ctx.project;
  $("source").textContent = st !== "arrange" ? "" : p
    ? `Sound sheet: ${p}. Save it on the Tonverk and back it up on the Card panel first.`
    : "Arrange needs a sound sheet: choose one in the toolbar (Project).";
  folderPreview();
  updateRun();
}

async function listSpecs() {
  const { ok, data } = await Studio.get("/api/build/specs");
  if (!ok) { Studio.status($("specStatus"), "Could not list the specs.", "error", data.problems); return []; }
  $("spec").replaceChildren(...data.map((n) => Studio.el("option", { value: n }, `${n}.toml`)));
  return data;
}

async function openSpec(name) {
  const { ok, data } = await Studio.get(`/api/build/spec?name=${encodeURIComponent(name)}`);
  if (!ok) return Studio.status($("specStatus"), `Could not open ${name}.toml.`, "error", data.problems);
  saved = { name: data.name, text: data.text };
  $("text").value = data.text;
  $("name").value = data.name;
  $("spec").value = data.name;
  if (!$("out").value.trim()) $("out").value = data.name;
  Studio.status($("specStatus"), `Opened specs/${data.name}.toml.`);
  stageUI();
}

async function check() {
  const { ok, data } = await Studio.post("/api/build/check", { text: $("text").value });
  if (!ok) return Studio.status($("specStatus"), "Could not check the spec.", "error", data.problems);
  if (data.valid) Studio.status($("specStatus"), "The spec is valid. Save Spec writes it to specs/.", "ok");
  else Studio.status($("specStatus"), "The spec has a problem. Fix it, then check again.", "error", data.problems);
}

async function save() {
  const name = $("name").value.trim();
  const text = $("text").value;
  let r = await Studio.post("/api/build/save", { name, text });
  if (r.status === 409) {
    const yes = await Studio.confirm({ title: "Replace this spec?", verb: "Replace Spec",
      message: `specs/${name}.toml already exists. Replacing it overwrites the file on disk, and the old text is lost.` });
    if (!yes) return;
    r = await Studio.post("/api/build/save", { name, text, overwrite: true });
  }
  if (!r.ok) return Studio.status($("specStatus"), "The spec was not saved.", "error", r.data.problems);
  const written = text.endsWith("\n") ? text : text + "\n";
  saved = { name, text: written };
  $("text").value = written;
  await listSpecs();
  $("spec").value = name;
  Studio.status($("specStatus"), `Saved specs/${name}.toml.`, "ok");
  stageUI();
}

async function checkLine(id) {
  if (!id) return "";
  const { ok, data } = await Studio.get(`/api/job?id=${encodeURIComponent(id)}`);
  if (!ok) return "";
  return (data.log || []).filter((l) => l.startsWith("tvproj_check:")).pop() || "";
}

function manualSteps(info) {
  const steps = [
    "On the Card panel, press Back Up Projects. This copies User/Projects to a new, byte-checked folder.",
    `Copy ${info.dest} into User/Projects on the card as a NEW folder named ${info.folder}. Never replace a project the Tonverk has open.`,
    "Eject the card yourself, then press [NO] on the Tonverk (manual p. 75).",
    "On the Tonverk, LOAD the new project. Do not SAVE over the project you are working in.",
  ];
  $("after").replaceChildren(
    Studio.el("h3", {}, "Next, by hand"),
    Studio.el("ol", {}, steps.map((s) => Studio.el("li", {}, s))),
    Studio.el("p", { class: "hint" }, "Song form for one pattern you built on the device is in the Arrange panel."));
}

async function run() {
  const st = stage();
  const body = { stage: st, spec: saved.name, name: $("out").value.trim() };
  if (st === "arrange") Object.assign(body, { trigs: $("trigs").value, project: Studio.ctx.project });
  busy = true;
  $("run").disabled = true;
  $("run").textContent = "Building…";
  $("after").replaceChildren();
  try {
    const { ok, data } = await Studio.post("/api/build/run", body);
    if (!ok) return Studio.status($("runStatus"), "Nothing was built.", "error", data.problems);
    Studio.status($("runStatus"), "");
    const final = await Studio.job($("runJob"), data);
    await Studio.loadProjects();
    const line = await checkLine(final?.id);
    const lines = line ? [line] : [];
    if (final?.status === "done" && /PASS/.test(line) && !/FAIL/.test(line)) {
      Studio.status($("runStatus"), `Built ${data.folder}. The check passed.`, "ok", lines);
      manualSteps(data);
    } else if (final?.status === "done") {
      Studio.status($("runStatus"), "Built, but the check did not pass. Do not copy this folder to the card.", "error", lines);
    } else {
      Studio.status($("runStatus"), "The build did not finish. Read the log. Its folder may be partly written, so use another name next time.", "error", lines);
    }
  } finally {
    busy = false;
    $("run").textContent = VERBS[stage()];
    updateRun();
  }
}

async function mount() {
  $("check").addEventListener("click", check);
  $("save").addEventListener("click", save);
  $("run").addEventListener("click", run);
  $("text").addEventListener("input", updateRun);
  $("name").addEventListener("input", updateRun);
  $("out").addEventListener("input", () => { folderPreview(); });
  $("spec").addEventListener("change", async (e) => {
    const next = e.target.value;
    if (dirty()) {
      const yes = await Studio.confirm({ title: "Discard unsaved changes?", verb: "Discard Changes",
        message: `The edits to ${saved.name || "this spec"} are not saved. Opening ${next} loses them.` });
      if (!yes) { $("spec").value = saved.name; return; }
    }
    await openSpec(next);
  });
  document.querySelectorAll('#panel-build input[name="build-stage"]').forEach((r) => r.addEventListener("change", stageUI));
  window.addEventListener("beforeunload", (e) => { if (dirty()) { e.preventDefault(); e.returnValue = ""; } });
  const names = await listSpecs();
  if (names.length) await openSpec(names[0]);
  else stageUI();
}

Studio.panel("build", { title: "Build", picker: true, mount, show: () => stageUI() });
})();
