/* Pengaturan tema terang/gelap: hormati prefers-color-scheme dan dukung override manual (PRD 21.7 #8). */
(function () {
  const STORAGE_KEY = "beautybank_theme";
  const root = document.documentElement;

  function applyTheme(theme) {
    if (theme === "dark" || theme === "light") {
      root.setAttribute("data-theme", theme);
    } else {
      root.removeAttribute("data-theme");
    }
    const btn = document.getElementById("themeToggleBtn");
    if (btn) {
      const isDark =
        theme === "dark" ||
        (!theme && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
      btn.setAttribute("aria-pressed", String(isDark));
      btn.textContent = isDark ? "Mode Terang" : "Mode Gelap";
    }
  }

  const saved = localStorage.getItem(STORAGE_KEY);
  applyTheme(saved);

  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(localStorage.getItem(STORAGE_KEY));
    const btn = document.getElementById("themeToggleBtn");
    if (!btn) return;
    btn.addEventListener("click", function () {
      const currentDark =
        root.getAttribute("data-theme") === "dark" ||
        (!root.getAttribute("data-theme") &&
          window.matchMedia &&
          window.matchMedia("(prefers-color-scheme: dark)").matches);
      const nextTheme = currentDark ? "light" : "dark";
      localStorage.setItem(STORAGE_KEY, nextTheme);
      applyTheme(nextTheme);
    });
  });
})();
