const $ = (id) => document.getElementById(id);
let registerMode = false;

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

$("jobform").onsubmit = async (e) => {
  e.preventDefault();
  $("jobmsg").textContent = "";
  $("joberr").textContent = "";
  try {
    const job = await api("/api/jobs", "POST", Object.fromEntries(new FormData(e.target)));
    $("jobmsg").textContent = `Saved: ${job.role} at ${job.company} (${job.status})`;
    e.target.reset();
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

async function loadBoard() {
  const jobs = await api("/api/jobs");
  $("board").innerHTML = STATUSES.map((status) => {
    const items = jobs.filter((j) => j.status === status);
    const cards = items.map((j) =>
      `<div class="job"><h4>${esc(j.role)}</h4><p>${esc(j.company)}</p>` +
      (j.deadline ? `<span class="badge">Due ${esc(j.deadline)}</span>` : "") +
      `</div>`).join("");
    return `<div class="col"><h3>${status} <span>${items.length}</span></h3>${cards}</div>`;
  }).join("");
}

(async () => {
  const me = await api("/api/me");
  if (me.username) showLoggedIn(me.username);
})();
