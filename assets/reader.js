"use strict";

const preferences = {
  get(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  },
  set(key, value) {
    try { localStorage.setItem(key, value); } catch { /* Storage can be disabled. */ }
  },
};
const root = document.documentElement;
const themeButton = document.getElementById("theme");
function setTheme(dark) {
  root.dataset.theme = dark ? "dark" : "light";
  themeButton.setAttribute("aria-pressed", String(dark));
}
const savedTheme = preferences.get("serial-theme");
setTheme(savedTheme ? savedTheme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches);
themeButton.addEventListener("click", () => {
  setTheme(root.dataset.theme !== "dark");
  preferences.set("serial-theme", root.dataset.theme);
});

let size = Math.min(32, Math.max(16, Number(preferences.get("serial-size")) || 20));
function setSize(delta) {
  size = Math.min(32, Math.max(16, size + delta));
  root.style.setProperty("--text-size", size + "px");
  if (delta) preferences.set("serial-size", size);
}
setSize(0);
document.getElementById("smaller")?.addEventListener("click", () => setSize(-2));
document.getElementById("larger")?.addEventListener("click", () => setSize(2));

const page = location.pathname.split("/").pop();
const installmentPath = /^read-\d{4}\.html$/;
const resumeLink = document.getElementById("resume");
const lastPage = preferences.get("serial-page");
if (resumeLink && installmentPath.test(lastPage || "")) {
  resumeLink.href = lastPage;
  resumeLink.hidden = false;
}
if (document.body.dataset.reading) {
  const offsetKey = "serial-scroll:" + location.pathname;
  const offset = Number(preferences.get(offsetKey));
  if (offset > 0 && !location.hash && performance.getEntriesByType("navigation")[0]?.type !== "back_forward") {
    requestAnimationFrame(() => window.scrollTo(0, offset));
  }
  if (installmentPath.test(page)) preferences.set("serial-page", page);
  window.addEventListener("pagehide", () => preferences.set(offsetKey, window.scrollY));
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") preferences.set(offsetKey, window.scrollY);
  });
}
