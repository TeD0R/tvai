"use strict";
/* The shell: navigation, project picker, and the helpers every panel uses.
 *
 * A panel is three files of its own: static/<name>.html (a fragment, no <html> or <h1>), static/<name>.js and
 * tools/studio/<name>.py. The script registers it:
 *
 *   Studio.panel("card", {
 *     title: "Card",
 *     picker: false,            // true: the toolbar shows the Project and Pattern selects
 *     mount(root) {},           // once, after the fragment is inside root; bind events with root.querySelector
 *     show(root) {},            // every time the panel is shown, and when project or pattern changes
 *   });
 *
 * All element ids in a fragment start with "<name>-" so panels cannot collide.
 */
const Studio = (() => {
  const panels = {};
  const ctx = { project: "", pattern: "A01", projects: [] };
  let current = "";

  const $ = (id) => document.getElementById(id);

  /** el("button", {class: "btn", type: "button", onclick: fn}, "Text", child) */
  function el(tag, props = {}, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (v === undefined || v === null || v === false) continue;
      if (k.startsWith("on") && typeof v === "function") e.addEventListener(k.slice(2), v);
      else if (k === "class") e.className = v;
      else e.setAttribute(k, v === true ? "" : String(v));
    }
    for (const c of children.flat()) if (c !== undefined && c !== null && c !== false) e.append(c);
    return e;
  }

  async function answer(r) {
    let data = {};
    try { data = await r.json(); } catch (e) { data = { problems: [`The server answered ${r.status}.`] }; }
    if (!r.ok && !data.problems) data.problems = [data.error || `The server answered ${r.status}.`];
    return { ok: r.ok, status: r.status, data };
  }
  /** GET, returns {ok, status, data}. */
  const get = async (path) => answer(await fetch(path));
  /** POST JSON with the X-Tvai header, returns {ok, status, data}. */
  const post = async (path, body = {}) => answer(await fetch(path, {
    method: "POST", headers: { "Content-Type": "application/json", "X-Tvai": "1" }, body: JSON.stringify(body) }));

  /** Show a message in a role="status" element. kind: "", "ok", "warn", "error". */
  function status(box, text, kind = "", list = []) {
    box.className = `status ${kind}`;
    const prefix = { error: "Error: ", warn: "Warning: " }[kind] || "";
    box.textContent = text ? prefix + text : "";
    if (list.length) box.append(el("ul", {}, list.map((x) => el("li", {}, x))));
  }

  /** The command as the user would type it in fish, with a Copy button. */
  function cli(cmd, args) {
    const q = (a) => (/^[\w@%+=:,./-]+$/.test(a) ? a : `'${a.replace(/\\/g, "\\\\").replace(/'/g, "\\'")}'`);
    const line = ["python3", "tvai.py", cmd, ...args].map(q).join(" ");
    const b = el("button", { class: "btn", type: "button", "aria-label": "Copy command" }, "Copy");
    b.addEventListener("click", async () => {
      await navigator.clipboard.writeText(line); b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy"), 1500);
    });
    return el("div", { class: "cli" }, el("code", { tabindex: "0" }, line), b);
  }

  /** Put a job's state and live log into box. info is the answer of a job POST. Resolves with the final info. */
  function job(box, info) {
    const state = el("span", { class: "jobstate", role: "status" }, info.status);
    const cancel = el("button", { class: "btn", type: "button" }, "Cancel Job");
    cancel.addEventListener("click", () => post("/api/job/cancel", { id: info.id }));
    const log = el("pre", { class: "log", tabindex: "0", "aria-label": `Log of ${info.cmd}` });
    // A copy to the card is never stopped from the page.
    const head = el("div", { class: "jobhead" }, state, info.cmd === "push" ? null : cancel);
    box.replaceChildren(cli(info.cmd, info.args), head, log);
    box.jobStream?.close();   // one open log stream per box
    return new Promise((resolve) => {
      const src = new EventSource(`/api/job/events?id=${encodeURIComponent(info.id)}`);
      box.jobStream = src;
      state.textContent = "Running or waiting…";
      src.onmessage = (e) => {
        const stick = log.scrollTop + log.clientHeight >= log.scrollHeight - 4;
        log.textContent += JSON.parse(e.data) + "\n";
        if (stick) log.scrollTop = log.scrollHeight;
      };
      src.addEventListener("end", (e) => {
        src.close();
        const final = JSON.parse(e.data);
        const words = { done: "Done", failed: `Failed (exit code ${final.rc})`, cancelled: "Cancelled" };
        state.textContent = words[final.status] || final.status;
        state.className = `jobstate ${final.status}`;
        cancel.remove();
        resolve(final);
      });
      src.onerror = () => { src.close(); state.textContent = "Lost contact with the server."; cancel.remove(); resolve(null); };
    });
  }

  /** A sheet that asks before an action. Resolves true or false. With `typed`, the button stays off until the
   *  user types that text. The verb names the result ("Copy to Card"); Cancel is the default. */
  function confirm({ title, message, verb, detail = "", typed = "" }) {
    const d = $("confirm"), input = $("confirmTyped"), ok = $("confirmOk");
    $("confirmTitle").textContent = title;
    $("confirmMessage").textContent = message;
    $("confirmDetail").textContent = detail;
    ok.textContent = verb;
    $("confirmTypedRow").hidden = !typed;
    $("confirmTypedLabel").textContent = typed ? `Type ${typed} to confirm` : "";
    input.value = "";
    ok.disabled = !!typed;
    input.oninput = () => { ok.disabled = input.value !== typed; };
    d.returnValue = "cancel";
    d.showModal();
    (typed ? input : $("confirmCancel")).focus();
    return new Promise((resolve) => d.addEventListener("close", () => resolve(d.returnValue === "ok"), { once: true }));
  }

  function panel(name, def) { panels[name] = { ...def, name, mounted: false }; }

  async function show(name) {
    const p = panels[name] || panels.card;
    current = p.name;
    for (const s of document.querySelectorAll("section.panel")) s.hidden = s.id !== `panel-${p.name}`;
    for (const a of document.querySelectorAll("#nav a")) {
      if (a.hash === `#${p.name}`) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    }
    $("panelTitle").textContent = p.title;
    $("picker").hidden = !p.picker;
    document.title = `${p.title} · tvai Studio`;
    status($("appStatus"), "");
    const root = $(`panel-${p.name}`);
    try {
      if (!p.mounted) {
        p.mounted = true;
        p.ready = (async () => {
          const r = await fetch(`/static/${p.name}.html`);
          root.innerHTML = await r.text();
          await p.mount?.(root);
        })();
      }
      await p.ready;
      await p.show?.(root);
    } catch (e) {
      status($("appStatus"), `${p.title} could not load: ${e.message || e}`, "error");
    }
  }

  async function loadPatterns() {
    const sel = $("patternSelect");
    sel.replaceChildren();
    if (!ctx.project) return;
    const { ok, data } = await get(`/api/patterns?project=${encodeURIComponent(ctx.project)}`);
    if (!ok) { status($("appStatus"), "Could not read the patterns:", "error", data.problems); return; }
    for (const n of data) sel.append(el("option", { value: n }, n));
    if (!data.includes(ctx.pattern)) ctx.pattern = data[0] || "A01";
    sel.value = ctx.pattern;
  }

  async function loadProjects() {
    const { data, ok } = await get("/api/projects");
    if (!ok) return;
    ctx.projects = data.projects;
    const sel = $("projectSelect");
    const groups = {};
    for (const p of data.projects) (groups[p.folder] ||= []).push(p);
    sel.replaceChildren(...Object.entries(groups).map(([folder, list]) =>
      el("optgroup", { label: folder }, list.map((p) => el("option", { value: p.id }, p.name)))));
    if (!data.projects.some((p) => p.id === ctx.project)) ctx.project = data.start || data.projects[0]?.id || "";
    sel.value = ctx.project;
    await loadPatterns();
  }

  const save = () => { try { localStorage.setItem("studio", JSON.stringify({ project: ctx.project, pattern: ctx.pattern })); } catch (e) { /* private mode */ } };

  async function start() {
    try { Object.assign(ctx, JSON.parse(localStorage.getItem("studio") || "{}")); } catch (e) { /* ignore */ }
    const q = new URLSearchParams(location.search);
    if (q.get("project")) ctx.project = q.get("project");
    if (q.get("pattern")) ctx.pattern = q.get("pattern");
    await loadProjects();
    $("projectSelect").addEventListener("change", async (e) => {
      ctx.project = e.target.value; await loadPatterns(); save(); show(current);
    });
    $("patternSelect").addEventListener("change", (e) => { ctx.pattern = e.target.value; save(); show(current); });
    window.addEventListener("hashchange", () => show(location.hash.slice(1)));
    await show(location.hash.slice(1) || "card");
  }

  return { panel, el, get, post, status, cli, job, confirm, ctx, start, loadProjects };
})();
