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

(async () => {
  const me = await api("/api/me");
  if (me.username) showLoggedIn(me.username);
})();
