// Projects are listed in /projects.json, which is built automatically
// from the photo folders in /assets/projects/ (see HOW-TO-ADD-PHOTOS.md).
let currentProject = 0;
let slides = [];
let dots = [];

function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function slideHTML(p, i) {
    const t = esc(p.title);
    const extras = (p.photos || []).map(src =>
        `<a href="${esc(src)}" target="_blank" rel="noopener"><img src="${esc(src)}" alt="${t} photo" loading="lazy"></a>`).join("");
    return `<div class="project-slide${i === 0 ? " active" : ""}">
        <h2>${t}</h2>
        ${p.description ? `<p class="project-desc">${esc(p.description)}</p>` : ""}
        <div class="before-after">
            <div><span>Before</span><img src="${esc(p.before)}" alt="${t} before" ${i ? 'loading="lazy"' : ""}></div>
            <div><span>After</span><img src="${esc(p.after)}" alt="${t} after" ${i ? 'loading="lazy"' : ""}></div>
        </div>
        ${extras ? `<div class="project-photos">${extras}</div>` : ""}
    </div>`;
}

function showProject(index) {
    slides.forEach(s => s.classList.remove("active"));
    dots.forEach(d => d.classList.remove("active-dot"));
    if (!slides[index]) return;
    slides[index].classList.add("active");
    dots[index].classList.add("active-dot");
}

function nextProject() {
    currentProject = (currentProject + 1) % slides.length;
    showProject(currentProject);
}

function previousProject() {
    currentProject = (currentProject - 1 + slides.length) % slides.length;
    showProject(currentProject);
}

async function loadProjects() {
    const box = document.getElementById("project-slides");
    const dotBox = document.querySelector(".slider-dots");
    try {
        const res = await fetch("/projects.json", { cache: "no-cache" });
        const list = (await res.json()).filter(p => p.before && p.after);
        if (list.length) {
            box.innerHTML = list.map(slideHTML).join("");
            dotBox.innerHTML = list.map((_, i) => `<span class="dot${i === 0 ? " active-dot" : ""}"></span>`).join("");
        }
    } catch (e) {
        console.warn("Could not load projects.json; showing the built-in projects.", e);
    }
    slides = [...document.querySelectorAll(".project-slide")];
    dots = [...document.querySelectorAll(".dot")];
    dots.forEach((d, i) => d.addEventListener("click", () => { currentProject = i; showProject(i); }));
}

loadProjects();
