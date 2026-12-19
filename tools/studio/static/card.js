"use strict";
/* The Card panel: status, backup, push (dry run, then typed confirm) and the local project copies. */
(() => {
const $ = (id) => document.getElementById(`card-${id}`);
let dryId = "";

async function refresh() {
  const { ok, data } = await Studio.get("/api/card/status");
  if (!ok) return Studio.status($("state"), "Could not look for the card.", "error", data.problems);
  if (data.found) {
    const how = data.via === "tonverk" ? "Tonverk in disk mode" : "card reader";
    const free = data.free ? `, ${(data.free / 1e9).toFixed(1)} GB free` : data.mountpoint ? "" : ", not mounted yet";
    Studio.status($("state"), `Card found: ${how}, ${data.device}${free}.`, "ok");
  } else {
    Studio.status($("state"), data.count > 1 ? "More than one card candidate: unplug one." : "No card found. Turn on disk mode, then press Check Again.");
  }
}

function table() {
  const t = $("projects");
  t.innerHTML = "";
  const head = t.createTHead().insertRow();
  for (const h of ["Project", "Newest copy in", "Saved"]) head.append(Studio.el("th", { scope: "col" }, h));
  const body = t.createTBody();
  // one row per project name (its newest copy); older copies are in the Project menu
  const seen = new Set();
  for (const p of Studio.ctx.projects.filter((x) => !seen.has(x.name) && seen.add(x.name))) {
    const r = body.insertRow();
    r.append(Studio.el("th", { scope: "row" }, p.name));
    r.insertCell().textContent = p.folder;
    r.insertCell().textContent = new Date(p.saved * 1000).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" });
  }
}

/* A changed choice invalidates the dry run. */
function reset() {
  dryId = "";
  $("copy").disabled = true;
  $("dateRow").hidden = $("what").value === "keep";
  Studio.status($("pushStatus"), "");
}

const choice = () => ($("what").value === "keep" ? { keep: true } : { date: $("date").value });

async function dryRun(e) {
  e.preventDefault();
  reset();
  const button = $("dry");
  button.disabled = true;
  try {
    const { ok, data } = await Studio.post("/api/card/push/dry", choice());
    if (!ok) return Studio.status($("pushStatus"), "No dry run.", "error", data.problems);
    const final = await Studio.job($("pushJob"), data);
    if (final?.status !== "done") return Studio.status($("pushStatus"), "The dry run failed. See the log.", "error");
    dryId = final.id;
    $("copy").disabled = false;
    Studio.status($("pushStatus"), "Dry run done. Read the paths, then Copy to Card.", "ok");
  } finally {
    button.disabled = false;
  }
}

async function copy() {
  const word = $("what").value === "keep" ? "keep" : $("date").value;
  const detail = $("pushJob").querySelector("pre.log")?.textContent || "";
  const yes = await Studio.confirm({ title: "Copy these files to the card?", verb: "Copy to Card", typed: word, detail,
    message: "New files only; nothing on the card is replaced. The card stays mounted afterwards." });
  if (!yes) return;
  $("copy").disabled = true;
  const { ok, data } = await Studio.post("/api/card/push/run", { dry_id: dryId, confirm: word });
  dryId = "";
  if (!ok) return Studio.status($("pushStatus"), "Nothing was copied.", "error", data.problems);
  const final = await Studio.job($("pushJob"), data);
  if (final?.status === "done") Studio.status($("pushStatus"), "Copied. Eject the card yourself, then press [NO] on the Tonverk.", "ok");
  else Studio.status($("pushStatus"), "The copy did not finish. Read the log before you try again.", "error");
}

function mount() {
  const d = new Date();
  $("date").value = new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  $("refresh").addEventListener("click", refresh);
  $("backup").addEventListener("click", async (e) => {
    const b = e.currentTarget;
    b.disabled = true; b.textContent = "Backing Up…";
    try {
      const { ok, data } = await Studio.post("/api/card/backup");
      if (!ok) return Studio.status($("state"), "No backup.", "error", data.problems);
      await Studio.job($("backupJob"), data);
      await Studio.loadProjects();
      table();
    } finally {
      b.disabled = false; b.textContent = "Back Up Projects";
    }
  });
  $("push").addEventListener("submit", dryRun);
  $("copy").addEventListener("click", copy);
  $("what").addEventListener("change", reset);
  $("date").addEventListener("change", reset);
}

Studio.panel("card", { title: "Card", picker: false, mount, show: async () => { table(); await refresh(); } });
})();
