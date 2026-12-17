// The Projects page is built from /projects.json, which is made automatically
// from the photo folders in /assets/projects/<type>/<town>/ (see HOW-TO-ADD-PHOTOS.md).
const tabsBox = document.getElementById("project-tabs");
const grid = document.getElementById("project-grid");
const gallery = document.getElementById("gallery");
let categories = [];
let current = null;

function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function photoCount(p) {
    return (p.before ? 2 : 0) + (p.photos || []).length;
}

function showCategory(slug) {
    current = categories.find(c => c.slug === slug) || categories[0];
    if (!current) return;
    tabsBox.querySelectorAll("button").forEach(b => b.setAttribute("aria-selected", b.dataset.slug === current.slug));
    if (!current.projects.length) {
        grid.innerHTML = `<p class="project-empty">${esc(current.name)} photos coming soon.</p>`;
        return;
    }
    grid.innerHTML = current.projects.map((p, i) => `
        <button class="project-card" data-i="${i}">
            <img src="${esc(p.cover)}" alt="${esc(current.name)} project in ${esc(p.town)}" loading="lazy">
            <span class="project-card-text">
                <strong>${esc(p.title)}</strong>
                ${p.title !== p.town ? `<span>${esc(p.town)}</span>` : ""}
                <small>${photoCount(p)} photos</small>
            </span>
        </button>`).join("");
}

function openProject(i) {
    const p = current.projects[i];
    document.getElementById("gallery-title").textContent = p.title;
    document.getElementById("gallery-sub").textContent =
        [current.name, p.title !== p.town ? p.town : "", p.description].filter(Boolean).join(" · ");
    const pair = p.before ? `
        <div class="before-after">
            <div><span>Before</span><img src="${esc(p.before)}" alt="${esc(p.title)} before"></div>
            <div><span>After</span><img src="${esc(p.after)}" alt="${esc(p.title)} after"></div>
        </div>` : "";
    const rest = (p.photos || []).map(src =>
        `<a href="${esc(src)}" target="_blank" rel="noopener"><img src="${esc(src)}" alt="${esc(p.title)} photo" loading="lazy"></a>`).join("");
    document.getElementById("gallery-body").innerHTML = pair + (rest ? `<div class="project-photos">${rest}</div>` : "");
    gallery.showModal();
    gallery.scrollTop = 0;
}

tabsBox.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (b) location.hash = b.dataset.slug;
});
grid.addEventListener("click", e => {
    const b = e.target.closest(".project-card");
    if (b) openProject(+b.dataset.i);
});
document.getElementById("gallery-close").addEventListener("click", () => gallery.close());
gallery.addEventListener("click", e => { if (e.target === gallery) gallery.close(); });
window.addEventListener("hashchange", () => showCategory(location.hash.slice(1)));

fetch("/projects.json", { cache: "no-cache" })
    .then(r => r.json())
    .then(data => {
        categories = data.categories || [];
        tabsBox.innerHTML = categories.map(c =>
            `<button role="tab" data-slug="${esc(c.slug)}">${esc(c.name)} <span>${c.projects.length}</span></button>`).join("");
        const start = location.hash.slice(1) || (categories.find(c => c.projects.length) || {}).slug;
        showCategory(start);
    })
    .catch(() => { grid.innerHTML = '<p class="project-empty">Projects could not be loaded. Please refresh the page.</p>'; });
