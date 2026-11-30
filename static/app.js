const $ = (id) => document.getElementById(id);
let registerMode = false;
let currentUser = null;

// ---------- theme: dark by default, light on request, remembered in this browser ----------
function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  $("themebtn").textContent = theme === "light" ? "Dark mode" : "Light mode";
}

$("themebtn").onclick = () => {
  const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  applyTheme(next);
  try {
    localStorage.setItem("jobscout_theme", next);
  } catch {
    // storage blocked (for example a private window): the choice just is not remembered
  }
};
applyTheme(document.documentElement.dataset.theme === "light" ? "light" : "dark");

async function api(path, method = "GET", body) {
  const res = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

// ---------- small helpers ----------
function esc(s) {
  const d = document.createElement("div");
  d.textContent = s ?? "";
  return d.innerHTML;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Company "logos": the first letter on a color taken from the name, like a job board does.
function hueFor(text) {
  let h = 0;
  for (const ch of text || "") h = (h * 31 + ch.charCodeAt(0)) % 360;
  return h;
}
function initial(text) {
  const m = (text || "").match(/[A-Za-z0-9]/);
  return m ? m[0].toUpperCase() : "?";
}
function avatarHtml(name) {
  return `<span class="avatar" style="--h:${hueFor(name)}" aria-hidden="true">${esc(initial(name))}</span>`;
}

// ---------- routes: real-looking URLs (#/applications, #/discover, #/login, #/signup) ----------
const PAGE_TITLES = {
  home: "JobScout: find, rank and track jobs",
  login: "Log in | JobScout",
  signup: "Create your account | JobScout",
  applications: "Applications | JobScout",
  discover: "Discover jobs | JobScout",
};
const APP_ROUTES = ["applications", "discover"];

function currentRoute() {
  return location.hash.replace(/^#\/?/, "").split("?")[0];
}

function setVisible(id, on) {
  const node = $(id);
  if (node) node.hidden = !on;
}

function syncAuthText() {
  const signup = registerMode;
  $("authtitle").textContent = signup ? "Create your account" : "Welcome back";
  $("authsub").textContent = signup ? "Pick a username and a password. No email needed." : "Log in to see your applications.";
  $("authsubmit").textContent = signup ? "Create account" : "Log in";
  $("authswitchtext").textContent = signup ? "Already have an account? " : "No account yet? ";
  $("toggleauth").textContent = signup ? "Log in" : "Create one";
  $("toggleauth").setAttribute("href", signup ? "#/login" : "#/signup");
  $("password").autocomplete = signup ? "new-password" : "current-password";
  $("autherr").textContent = "";
}

function route() {
  let r = currentRoute();
  let view;
  if (currentUser) {
    view = r === "discover" ? "discover" : "applications";
    if (r !== view) history.replaceState(null, "", "#/" + view);
  } else if (r === "login" || r === "signup" || APP_ROUTES.includes(r) || !$("landing")) {
    view = r === "signup" ? "signup" : "login";
    if (APP_ROUTES.includes(r)) history.replaceState(null, "", "#/login");
  } else {
    view = "home";
  }
  registerMode = view === "signup";

  setVisible("landing", view === "home");
  setVisible("auth", view === "login" || view === "signup");
  setVisible("app", view === "applications" || view === "discover");
  setVisible("tracker", view === "applications");
  setVisible("discover", view === "discover");
  setVisible("appnav", Boolean(currentUser));
  setVisible("publicnav", !currentUser);
  setVisible("userbox", Boolean(currentUser));
  setVisible("guestbox", !currentUser);

  for (const [id, name] of [["tab-tracker", "applications"], ["tab-discover", "discover"]]) {
    $(id).classList.toggle("active", view === name);
    if (view === name) $(id).setAttribute("aria-current", "page");
    else $(id).removeAttribute("aria-current");
  }
  if (view === "login" || view === "signup") syncAuthText();
  document.title = PAGE_TITLES[view];
}
window.addEventListener("hashchange", route);

function showLoggedIn(username) {
  currentUser = username;
  $("whoami").textContent = username;
  $("useravatar").style.setProperty("--h", hueFor(username));
  $("useravatar").textContent = initial(username);
  loadBoard();
  loadPrefs();
  route();
}

function showLoggedOut() {
  currentUser = null;
  $("password").value = "";
  $("whoami").textContent = "";
  location.hash = "#/";
  route();
}

$("authform").onsubmit = async (e) => {
  e.preventDefault();
  const creds = { username: $("username").value, password: $("password").value };
  try {
    if (registerMode) await api("/api/register", "POST", creds);
    const user = await api("/api/login", "POST", creds);
    $("autherr").textContent = "";
    showLoggedIn(user.username);
    location.hash = "#/applications";
  } catch (err) {
    $("autherr").textContent = err.message;
  }
};

$("logout").onclick = async () => {
  await api("/api/logout", "POST");
  showLoggedOut();
};

// ---------- dialogs: close with the X, Cancel, Esc, or a click on the dim background ----------
for (const dlg of document.querySelectorAll("dialog")) {
  dlg.addEventListener("click", (e) => {
    if (e.target === dlg) dlg.close();
  });
}

// ---------- add / edit job ----------
const STATUSES = ["To apply", "Applied", "Interview", "Offer", "Rejected"];
$("status").innerHTML = STATUSES.map((s) => `<option>${s}</option>`).join("");

let boardMsgTimer;
function showBoardMessage(text, isError = false) {
  const box = $("boardmsg");
  box.textContent = text;
  box.className = isError ? "error" : "success";
  clearTimeout(boardMsgTimer);
  boardMsgTimer = setTimeout(() => (box.textContent = ""), 5000);
}

$("jobform").onsubmit = async (e) => {
  e.preventDefault();
  $("joberr").textContent = "";
  try {
    const verb = editingId ? "Updated" : "Saved";
    const data = Object.fromEntries(new FormData(e.target));
    const job = editingId
      ? await api("/api/jobs/" + editingId, "PUT", data)
      : await api("/api/jobs", "POST", data);
    $("jobdlg").close();
    showBoardMessage(`${verb}: ${job.role} at ${job.company} (${job.status})`);
    loadBoard();
  } catch (err) {
    $("joberr").textContent = err.message;
  }
};

// ---------- board ----------
let jobs = [];
let editingId = null;

async function loadBoard() {
  const term = $("search").value.trim();
  jobs = await api("/api/jobs?q=" + encodeURIComponent(term));
  const noJobs = jobs.length === 0;
  $("boardempty").hidden = !noJobs; // the five columns always stay visible below this message
  $("emptyimg").src = "/static/img/" + (term ? "empty-search.svg" : "empty-board.svg");
  $("emptytitle").textContent = term ? "No matches" : "No applications yet";
  $("emptytext").textContent = term
    ? `Nothing matches "${term}". Try a different word, or clear the search.`
    : "Add a job you found, or open the Discover tab to find some.";
  $("emptyactions").hidden = Boolean(term);
  $("board").innerHTML = STATUSES.map((status) => {
    const items = jobs.filter((j) => j.status === status);
    const cards = items.map((j) =>
      `<article class="job" draggable="true" data-id="${j.id}">` +
      `<div class="job-top">${avatarHtml(j.company)}<div class="job-main"><h4>${esc(j.role)}</h4><p>${esc(j.company)}</p></div></div>` +
      (j.deadline ? `<div class="job-tags"><span class="tag due">Due ${esc(j.deadline)}</span></div>` : "") +
      `<div class="job-actions">` +
      `<div class="action-group">` +
      (/^https?:\/\//i.test(j.link || "")
        ? `<a class="linkbtn view-link" href="${esc(j.link).replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer" title="Open the original posting to apply">Open posting ↗</a>`
        : "") +
      `<button type="button" class="linkbtn" data-act="letter" data-id="${j.id}">Cover letter</button>` +
      `<button type="button" class="linkbtn" data-act="questions" data-id="${j.id}">Interview prep</button>` +
      `</div><div class="action-group">` +
      `<button type="button" class="linkbtn" data-act="edit" data-id="${j.id}">Edit</button>` +
      `<button type="button" class="linkbtn danger" data-act="delete" data-id="${j.id}">Delete</button>` +
      `</div></div></article>`).join("");
    const body = cards || `<p class="empty">Nothing here yet</p>`;
    return `<div class="col" data-status="${status}"><h3>${status}<span class="count">${items.length}</span></h3>${body}</div>`;
  }).join("");
  loadStats();
}

$("emptyadd").onclick = () => $("addbtn").click();

async function loadStats() {
  const s = await api("/api/stats");
  const stat = (value, label) => `<span class="stat"><b>${value}</b>${label}</span>`;
  // Per-status counts are shown in the board column headers, so they are not repeated here.
  $("stats").innerHTML =
    stat(s.total, s.total === 1 ? "application" : "applications") +
    stat(s.response_rate + "%", "response rate") +
    stat(s.upcoming_deadlines, s.upcoming_deadlines === 1 ? "deadline ahead" : "deadlines ahead");
}

let searchTimer;
$("search").oninput = () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadBoard, 250);
};

// ---------- edit and delete ----------
function startEditing(job) {
  editingId = job.id;
  const form = $("jobform");
  for (const key of ["company", "role", "link", "deadline", "status", "description", "notes"]) {
    form.elements[key].value = job[key] || "";
  }
  $("formtitle").textContent = "Edit job";
  $("jobsubmit").textContent = "Update job";
  $("joberr").textContent = "";
  $("jobdlg").showModal();
}

function stopEditing() {
  editingId = null;
  $("jobform").reset();
  $("formtitle").textContent = "Add a job";
  $("jobsubmit").textContent = "Save job";
  $("joberr").textContent = "";
}

$("addbtn").onclick = () => {
  stopEditing();
  $("jobdlg").showModal();
};
$("canceledit").onclick = () => $("jobdlg").close();
$("closejob").onclick = () => $("jobdlg").close();
// Closing the dialog any way (Save, Cancel, Esc) resets the form for the next use.
$("jobdlg").addEventListener("close", stopEditing);

$("board").onclick = async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const job = jobs.find((j) => String(j.id) === btn.dataset.id);
  if (!job) return;
  if (btn.dataset.act === "edit") {
    startEditing(job);
  } else if (btn.dataset.act === "letter" || btn.dataset.act === "questions") {
    runAI(job, btn.dataset.act);
  } else if (confirm(`Delete "${job.role}" at ${job.company}?`)) {
    try {
      await api("/api/jobs/" + job.id, "DELETE");
      if (editingId === job.id) stopEditing();
      loadBoard();
    } catch (err) {
      showBoardMessage(err.message, true);
    }
  }
};

// ---------- AI helper (cover letter, interview questions) ----------
const AI_TITLES = { letter: "Cover letter", questions: "Interview preparation" };

async function runAI(job, kind) {
  $("aititle").textContent = `${AI_TITLES[kind]}: ${job.role} at ${job.company}`;
  $("aitext").textContent = "Working on it...";
  $("ainote").textContent = "";
  $("aicopy").disabled = true;
  $("aidlg").showModal();
  try {
    const r = await api(`/api/jobs/${job.id}/ai`, "POST", { kind });
    $("aitext").textContent = r.text;
    $("ainote").textContent = r.ai
      ? "Written by Claude from your skills profile and the job description. Review before using."
      : "Generic template (no Claude API key set). Add a key in .env for a tailored version.";
    $("aicopy").disabled = false;
  } catch (err) {
    $("aitext").textContent = err.message;
  }
}

$("aiclose").onclick = () => $("aidlg").close();
$("aiclose2").onclick = () => $("aidlg").close();
$("aicopy").onclick = async () => {
  try {
    await navigator.clipboard.writeText($("aitext").textContent);
    $("ainote").textContent = "Copied to clipboard.";
  } catch {
    $("ainote").textContent = "Could not copy automatically: select the text and copy it.";
  }
};

// ---------- preferences ----------
const prefsForm = $("prefsform");

function prefsBody() {
  return {
    roles: prefsForm.elements.roles.value,
    location: prefsForm.elements.location.value,
    remote_only: prefsForm.elements.remote_only.checked,
    profile: prefsForm.elements.profile.value,
  };
}

async function loadPrefs() {
  const p = await api("/api/preferences");
  prefsForm.elements.roles.value = p.roles;
  prefsForm.elements.location.value = p.location;
  prefsForm.elements.remote_only.checked = p.remote_only;
  prefsForm.elements.profile.value = p.profile;
}

prefsForm.onsubmit = async (e) => {
  e.preventDefault();
  $("prefsmsg").textContent = "";
  $("prefserr").textContent = "";
  try {
    await api("/api/preferences", "PUT", prefsBody());
    $("prefsmsg").textContent = "Preferences saved";
  } catch (err) {
    $("prefserr").textContent = err.message;
  }
};

// ---------- discover: find and review jobs ----------
// Skipped jobs are remembered in this browser (per user) so they do not come back.
const skipKey = () => "jobscout_skipped_" + $("whoami").textContent;

function skippedUrls() {
  try {
    return new Set(JSON.parse(localStorage.getItem(skipKey()) || "[]"));
  } catch {
    return new Set();
  }
}

function rememberSkipped(url) {
  try {
    const urls = skippedUrls();
    urls.add(url);
    localStorage.setItem(skipKey(), JSON.stringify([...urls].slice(-500)));
  } catch {
    // storage unavailable: the job is just hidden until the next search
  }
}

function resultRow(j) {
  const row = el("article", "result");

  const logo = el("span", "avatar lg", initial(j.company));
  logo.style.setProperty("--h", hueFor(j.company));
  logo.setAttribute("aria-hidden", "true");

  const main = el("div", "result-main");
  const heading = el("h4");
  if (/^https?:\/\//i.test(j.url)) {
    const link = el("a", "", j.title);
    link.href = j.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    heading.append(link);
  } else {
    heading.textContent = j.title;
  }
  const meta = el("p", "meta");
  meta.append(el("strong", "", j.company || "Unknown company"));
  if (j.location) meta.append(el("span", "", j.location));
  if (j.remote) meta.append(el("span", "tag remote", "Remote"));
  meta.append(el("span", "tag", j.source));
  main.append(heading, meta);
  if (j.description) {
    main.append(el("p", "snippet", j.description));
  }
  if (j.reason) main.append(el("p", "reason", j.reason));

  const side = el("div", "result-side");
  const tier = j.score >= 70 ? "high" : j.score >= 40 ? "mid" : "low";
  side.append(el("p", `match-text ${tier}`, `${j.score}% ${j.ai ? "AI match" : "match"}`));

  const save = el("button", "btn primary sm", "Save");
  save.type = "button";
  save.onclick = async () => {
    save.disabled = true;
    try {
      await api("/api/discover/save", "POST", j);
      $("discstatus").textContent = `Saved "${j.title}" to Applications (To apply).`;
      row.remove();
      loadBoard();
    } catch (err) {
      $("discstatus").textContent = err.message;
      save.disabled = false;
    }
  };
  const skip = el("button", "linkbtn", "Skip");
  skip.type = "button";
  skip.onclick = () => {
    rememberSkipped(j.url);
    row.remove();
  };
  if (/^https?:\/\//i.test(j.url)) {
    const view = el("a", "linkbtn view-link", "View job ↗");
    view.href = j.url;
    view.target = "_blank";
    view.rel = "noopener noreferrer";
    view.title = "Open the original posting to apply";
    side.append(view);
  }
  side.append(save, skip);

  row.append(logo, main, side);
  return row;
}

function renderResults(list) {
  const box = $("results");
  box.innerHTML = "";
  const skipped = skippedUrls();
  for (const j of list.filter((job) => !skipped.has(job.url))) box.append(resultRow(j));
  if (!box.children.length) {
    const empty = el("div", "empty-state");
    const img = el("img");
    img.src = "/static/img/empty-search.svg";
    img.alt = "";
    img.width = 260;
    img.height = 173;
    empty.append(img, el("h3", "", "No new jobs to show"),
      el("p", "", "Try different roles, turn off Remote only, or check back later."));
    box.append(empty);
  }
}

function showSkeletons() {
  $("results").innerHTML = "";
  for (let i = 0; i < 3; i++) {
    const row = el("div", "result skeleton");
    row.setAttribute("aria-hidden", "true");
    row.innerHTML = `<span class="avatar lg"></span><div><div class="bar" style="width:55%"></div>` +
      `<div class="bar" style="width:35%;margin-top:12px"></div><div class="bar" style="width:90%;margin-top:16px"></div></div><div></div>`;
    $("results").append(row);
  }
}

$("findjobs").onclick = async () => {
  $("prefsmsg").textContent = "";
  $("prefserr").textContent = "";
  $("discstatus").textContent = "Searching job sources...";
  showSkeletons();
  try {
    await api("/api/preferences", "PUT", prefsBody());
    const r = await api("/api/discover");
    const sources = Object.entries(r.sources)
      .map(([name, s]) => (s.status === "ok" ? `${name} (${s.count})` : `${name} (${s.status})`))
      .join(", ");
    $("discstatus").textContent = `${r.jobs.length} jobs found. Sources: ${sources}.`;
    renderResults(r.jobs);
  } catch (err) {
    $("discstatus").textContent = "Fill in your search and click Find jobs.";
    $("results").innerHTML = "";
    $("prefserr").textContent = err.message;
  }
};

// ---------- drag and drop ----------
$("board").addEventListener("dragstart", (e) => {
  const card = e.target.closest(".job");
  if (card) e.dataTransfer.setData("text/plain", card.dataset.id);
});

$("board").addEventListener("dragover", (e) => {
  const col = e.target.closest(".col");
  if (!col) return;
  e.preventDefault();
  col.classList.add("over");
});

$("board").addEventListener("dragleave", (e) => {
  const col = e.target.closest(".col");
  if (col && !col.contains(e.relatedTarget)) col.classList.remove("over");
});

$("board").addEventListener("drop", async (e) => {
  const col = e.target.closest(".col");
  if (!col) return;
  e.preventDefault();
  col.classList.remove("over");
  const job = jobs.find((j) => String(j.id) === e.dataTransfer.getData("text/plain"));
  if (!job || job.status === col.dataset.status) return;
  try {
    await api("/api/jobs/" + job.id, "PUT", { status: col.dataset.status });
  } catch (err) {
    showBoardMessage(err.message, true);
  }
  loadBoard();
});

(async () => {
  const me = await api("/api/me");
  if (me.username) showLoggedIn(me.username);
  else route();
})();
