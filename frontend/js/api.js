// Shared helpers used by every page
const TOKEN_KEY = "cp_token", USER_KEY = "cp_user";
const $ = (id) => document.getElementById(id);

const getToken = () => localStorage.getItem(TOKEN_KEY);
function getUser() { try { return JSON.parse(localStorage.getItem(USER_KEY)); } catch { return null; } }
function saveSession(data) {
    localStorage.setItem(TOKEN_KEY, data.token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
}
function logout() {
    localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(USER_KEY);
    location.href = "login.html";
}
function requireLogin() { if (!getToken()) location.href = "login.html"; }
function requireAdmin() {
    requireLogin();
    const u = getUser();
    if (!u || u.role !== "admin") location.href = "dashboard.html";
}

// One function for every backend call. Adds the login token automatically.
async function api(path, { method = "GET", body, form } = {}) {
    const headers = {};
    const token = getToken();
    if (token) headers.Authorization = "Bearer " + token;
    let payload;
    if (form) payload = form;                       // file upload (FormData)
    else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

    let res;
    try { res = await fetch(API_URL + path, { method, headers, body: payload }); }
    catch { throw new Error("Cannot reach the server. Check that the backend is running."); }

    let data = {};
    try { data = await res.json(); } catch { /* empty body */ }
    if (res.status === 401 && token) { logout(); throw new Error(data.error || "Session expired"); }
    if (!res.ok) throw new Error(data.error || "Something went wrong");
    return data;
}

// Makes any text safe before it is placed inside innerHTML (stops injected HTML/scripts)
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeUrl = (u) => (/^https?:\/\//i.test(u) ? u : "#");

function toast(msg, type = "err") {
    const t = document.createElement("div");
    t.className = "toast " + type; t.textContent = msg; t.setAttribute("role", "alert");
    document.body.appendChild(t); setTimeout(() => t.remove(), 4000);
}
function showError(id, msg) { const b = $(id); b.textContent = msg; b.style.display = "block"; }
function hideError(id) { $(id).style.display = "none"; }

// Disables a button and shows a loading text. Returns a function that restores it.
function busy(btn, text) {
    const old = btn.textContent; btn.textContent = text; btn.disabled = true;
    return () => { btn.textContent = old; btn.disabled = false; };
}

function levelOf(n) {
    return n >= 85 ? ["Excellent", "good"] : n >= 70 ? ["Good", "good"] : n >= 50 ? ["Average", "warn"] : ["Needs work", "bad"];
}
function ringHtml(value) {
    const v = Math.max(0, Math.min(100, Math.round(value)));
    return `<div class="ring ${levelOf(v)[1]}" style="--v:${v}" role="img" aria-label="Score ${v} out of 100"><span>${v}</span></div>`;
}
function listHtml(items, cls = "") {
    return `<ul class="clean ${cls}">${(items || []).map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;
}
function tagsHtml(items, cls = "") {
    return (items || []).map((i) => `<span class="tag ${cls}">${esc(i)}</span>`).join("");
}
function timeAgo(iso) {
    const s = (Date.now() - new Date(iso + "Z").getTime()) / 1000;
    if (s < 60) return "just now"; if (s < 3600) return Math.floor(s / 60) + " min ago";
    if (s < 86400) return Math.floor(s / 3600) + " h ago"; return Math.floor(s / 86400) + " d ago";
}