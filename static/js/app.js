(function () {
  const root = document.documentElement;
  const saved = localStorage.getItem("tp-theme") || "light";
  root.setAttribute("data-theme", saved);

  document.addEventListener("DOMContentLoaded", function () {
    const themeBtn = document.getElementById("tp-theme-toggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", function () {
        const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        localStorage.setItem("tp-theme", next);
      });
    }
  });
})();
