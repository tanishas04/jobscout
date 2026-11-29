const $ = (id) => document.getElementById(id);
let registerMode = false;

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

function showLoggedIn(username) {
  $("auth").hidden = true;
  $("app").hidden = false;
  $("userbox").hidden = false;
  $("whoami").textContent = username;
  loadBoard();
  loadPrefs();
}

function showLoggedOut() {
  $("auth").hidden = false;
  $("app").hidden = true;
  $("userbox").hidden = true;
  $("password").value = "";
}

$("toggleauth").onclick = (e) => {
  e.preventDefault();
  registerMode = !registerMode;
  $("authtitle").textContent = registerMode ? "Register" : "Log in";
  $("authsubmit").textContent = registerMode ? "Create account" : "Log in";
  $("toggleauth").textContent = registerMode ? "Have an account? Log in" : "No account? Register";
  $("password").autocomplete = registerMode ? "new-password" : "current-password";
  $("autherr").textContent = "";
};

$("authform").onsubmit = async (e) => {
  e.preventDefault();
  const creds = { username: $("username").value, password: $("password").value };
  try {
    if (registerMode) await api("/api/register", "POST", creds);
    const user = await api("/api/login", "POST", creds);
    $("autherr").textContent = "";
    showLoggedIn(user.username);
  } catch (err) {
    $("autherr").textContent = err.message;
  }
};

$("logout").onclick = async () => {
  await api("/api/logout", "POST");
  showLoggedOut();
};

// ---------- add job ----------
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
function esc(s) {
  const d = document.createElement("div");
  d.textContent = s ?? "";
  return d.innerHTML;
}

let jobs = [];
let editingId = null;

async function loadBoard() {
  const term = $("search").value.trim();
  jobs = await api("/api/jobs?q=" + encodeURIComponent(term));
  const noJobs = jobs.length === 0;
  $("boardempty").hidden = !noJobs; // the five columns always stay visible below this message
  $("emptytitle").textContent = term ? "No matches" : "No applications yet";
  $("emptytext").textContent = term
    ? `Nothing matches "${term}". Try a different word, or clear the search.`
    : "Add a job you found, or let JobScout find some for you.";
  $("emptyactions").hidden = Boolean(term);
  $("board").innerHTML = STATUSES.map((status) => {
    const items = jobs.filter((j) => j.status === status);
    const cards = items.map((j) =>
      `<div class="job" draggable="true" data-id="${j.id}"><h4>${esc(j.role)}</h4><p>${esc(j.company)}</p>` +
      (j.deadline ? `<span class="badge">Due ${esc(j.deadline)}</span>` : "") +
      `<div class="actions">` +
      `<button type="button" class="small" data-act="letter" data-id="${j.id}">Cover letter</button>` +
      `<button type="button" class="small" data-act="questions" data-id="${j.id}">Interview Qs</button>` +
      `<button type="button" class="small ghost" data-act="edit" data-id="${j.id}">Edit</button>` +
      `<button type="button" class="small danger" data-act="delete" data-id="${j.id}">Delete</button>` +
      `</div></div>`).join("");
    const body = cards || `<p class="empty">Nothing here yet</p>`;
    return `<div class="col" data-status="${status}"><h3>${status} <span>${items.length}</span></h3>${body}</div>`;
  }).join("");
  loadStats();
}

$("emptyadd").onclick = () => $("addbtn").click();
$("emptydiscover").onclick = () => showTab("discover");

async function loadStats() {
  const s = await api("/api/stats");
  const tile = (value, label) => `<div class="stat"><b>${value}</b><span>${label}</span></div>`;
  // Per-status counts are shown in the board column headers, so they are not repeated here.
  $("stats").innerHTML =
    tile(s.total, "Total applications") +
    tile(s.response_rate + "%", "Response rate") +
    tile(s.upcoming_deadlines, "Upcoming deadlines");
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

// ---------- AI helper (cover letter) ----------
const AI_TITLES = { letter: "Cover letter", questions: "Interview questions" };

async function runAI(job, kind) {
  $("aititle").textContent = `${AI_TITLES[kind]} - ${job.role} at ${job.company}`;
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
$("aicopy").onclick = async () => {
  try {
    await navigator.clipboard.writeText($("aitext").textContent);
    $("ainote").textContent = "Copied to clipboard.";
  } catch {
    $("ainote").textContent = "Could not copy automatically: select the text and copy it.";
  }
};

// ---------- tabs ----------
function showTab(name) {
  $("tracker").hidden = name !== "tracker";
  $("discover").hidden = name !== "discover";
  $("tab-tracker").classList.toggle("active", name === "tracker");
  $("tab-discover").classList.toggle("active", name === "discover");
}
$("tab-tracker").onclick = () => showTab("tracker");
$("tab-discover").onclick = () => showTab("discover");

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
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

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

function renderResults(list) {
  const box = $("results");
  box.innerHTML = "";
  const skipped = skippedUrls();
  for (const j of list.filter((job) => !skipped.has(job.url))) {
    const row = el("div", "result");
    const info = el("div");
    const tier = j.score >= 70 ? "high" : j.score >= 40 ? "mid" : "low";
    info.append(
      el("span", `score ${tier}`, `${j.score}% ${j.ai ? "AI match" : "match"}`),
      el("h4", "", j.title),
      el("p", "reason", j.reason || ""),
      el("p", "", `${j.company} - ${j.location || "location n/a"}${j.remote ? " (remote)" : ""} - via ${j.source}`),
      el("p", "", j.description.length > 220 ? j.description.slice(0, 220) + "..." : j.description),
    );
    const buttons = el("div", "btns");
    if (/^https?:\/\//i.test(j.url)) {
      const link = el("a", "btn", "View / Apply");
      link.href = j.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      buttons.append(link);
    }
    const save = el("button", "small", "Save");
    save.type = "button";
    save.onclick = async () => {
      save.disabled = true;
      try {
        await api("/api/discover/save", "POST", j);
        $("discstatus").textContent = `Saved "${j.title}" to My applications (To apply).`;
        row.remove();
        loadBoard();
      } catch (err) {
        $("discstatus").textContent = err.message;
        save.disabled = false;
      }
    };
    const skip = el("button", "small ghost", "Skip");
    skip.type = "button";
    skip.onclick = () => {
      rememberSkipped(j.url);
      row.remove();
    };
    buttons.append(save, skip);
    row.append(info, buttons);
    box.append(row);
  }
  if (!box.children.length) {
    box.append(el("p", "empty center",
      "No new jobs to show. Try different roles, turn off Remote only, or check back later."));
  }
}

$("findjobs").onclick = async () => {
  $("prefsmsg").textContent = "";
  $("prefserr").textContent = "";
  $("discstatus").textContent = "Searching job sources...";
  $("results").innerHTML = "";
  try {
    await api("/api/preferences", "PUT", prefsBody());
    const r = await api("/api/discover");
    const sources = Object.entries(r.sources)
      .map(([name, s]) => `${name}: ${s.status === "ok" ? s.count + " jobs" : s.status}`)
      .join(" | ");
    $("discstatus").textContent = `${r.jobs.length} jobs found. ${sources}`;
    renderResults(r.jobs);
  } catch (err) {
    $("discstatus").textContent = "";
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
})();
