// ============================================================
// TripPilot frontend — shared API helper.
// This is plain vanilla JS on purpose (learning focus is the
// FastAPI backend); every page includes this file then calls
// the functions below.
// ============================================================

const API_BASE = "http://127.0.0.1:8000";

const Auth = {
  getToken: () => localStorage.getItem("tp_token"),
  setToken: (token) => localStorage.setItem("tp_token", token),
  clear: () => localStorage.removeItem("tp_token"),
  isLoggedIn: () => !!localStorage.getItem("tp_token"),
};

/**
 * Wrapper around fetch() that:
 *  - prefixes API_BASE
 *  - attaches the JWT if present
 *  - throws a readable Error on non-2xx responses
 */
async function apiFetch(path, { method = "GET", body, isForm = false } = {}) {
  const headers = {};
  const token = Auth.getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  let payload = undefined;
  if (body !== undefined) {
    if (isForm) {
      payload = body; // URLSearchParams, for the OAuth2 login endpoint
      headers["Content-Type"] = "application/x-www-form-urlencoded";
    } else {
      payload = JSON.stringify(body);
      headers["Content-Type"] = "application/json";
    }
  }

  const res = await fetch(`${API_BASE}${path}`, { method, headers, body: payload });

  if (res.status === 204) return null;

  const contentType = res.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await res.json() : await res.text();

  if (!res.ok) {
    const detail = (data && data.detail) ? data.detail : res.statusText;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}

function showError(elId, message) {
  const el = document.getElementById(elId);
  if (!el) return;
  el.textContent = message;
  el.classList.add("show");
}

function requireLogin() {
  if (!Auth.isLoggedIn()) {
    window.location.href = "login.html";
  }
}

function logout() {
  Auth.clear();
  window.location.href = "index.html";
}

function money(n) {
  return "₹" + Number(n || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });
}

function fmtDate(d) {
  if (!d) return "";
  return new Date(d).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
}
