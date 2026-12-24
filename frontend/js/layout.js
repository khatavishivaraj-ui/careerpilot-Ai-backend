// Builds the sidebar and wraps the page's <div id="content"> for every logged-in page.
function mountLayout(active) {
    requireLogin();
    const user = getUser() || { name: "Student", role: "student" };
    const links = [
        ["dashboard", "Dashboard", "🏠"], ["resume", "Resume Analyzer", "📄"], ["ats", "ATS Checker", "🎯"],
        ["skillgap", "Skill Gap", "🧭"], ["interview", "Interview Practice", "💬"], ["mock", "Mock Interview", "🎤"],
        ["coding", "Coding Practice", "💻"], ["aptitude", "Aptitude", "🧮"], ["jobs", "Jobs & Internships", "💼"],
    ];
    const nav = links.map(([k, label, ico]) =>
        `<a href="${k}.html" class="${k === active ? "active" : ""}"><span>${ico}</span>${label}</a>`).join("");
    const admin = user.role === "admin"
        ? `<a href="admin.html" class="${active === "admin" ? "active" : ""}"><span>🛠</span>Admin Panel</a>` : "";

    const app = document.createElement("div");
    app.className = "app";
    app.innerHTML = `
    <aside class="sidebar" id="sidebar">
      <a class="brand" href="dashboard.html">Career<i>Pilot</i> AI</a>
      <nav>${nav}<div class="sep"></div>
        <a href="profile.html" class="${active === "profile" ? "active" : ""}"><span>⚙️</span>Profile & Settings</a>
        ${admin}
        <a href="#" id="logoutLink"><span>🚪</span>Logout</a>
      </nav>
      <div class="me"><div class="avatar">${esc((user.name || "S")[0].toUpperCase())}</div>
        <div><b>${esc(user.name)}</b><span>${user.role === "admin" ? "Administrator" : "Student"}</span></div></div>
    </aside>
    <main class="main"><div class="topbar"><button class="menu-btn" id="menuBtn" aria-label="Open menu">☰</button><b>CareerPilot AI</b></div></main>`;
    app.querySelector(".main").appendChild($("content"));
    document.body.appendChild(app);
    $("logoutLink").onclick = (e) => { e.preventDefault(); logout(); };
    $("menuBtn").onclick = () => $("sidebar").classList.toggle("open");
}