/* TaskFlow Pro — shared front-end enhancements
   Dark mode toggle, toast notifications, animated counters, sidebar toggle. */

(function () {
    "use strict";

    /* ---------------- Theme (dark mode) ---------------- */
    const THEME_KEY = "taskflow-theme";

    function applyTheme(theme) {
        document.documentElement.setAttribute("data-theme", theme);
        const icon = document.querySelector("#themeToggle i");
        if (icon) {
            icon.className = theme === "dark" ? "fas fa-sun" : "fas fa-moon";
        }
    }

    function initTheme() {
        const saved = localStorage.getItem(THEME_KEY);
        const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
        applyTheme(saved || (prefersDark ? "dark" : "light"));
    }

    function toggleTheme() {
        const current = document.documentElement.getAttribute("data-theme") || "light";
        const next = current === "dark" ? "light" : "dark";
        localStorage.setItem(THEME_KEY, next);
        applyTheme(next);
    }

    /* ---------------- Toasts ---------------- */
    function ensureToastStack() {
        let stack = document.getElementById("toast-stack");
        if (!stack) {
            stack = document.createElement("div");
            stack.id = "toast-stack";
            document.body.appendChild(stack);
        }
        return stack;
    }

    const ICONS = {
        success: "fa-circle-check",
        error: "fa-circle-exclamation",
        info: "fa-circle-info",
    };

    function showToast(message, type) {
        type = type || "info";
        const stack = ensureToastStack();
        const toast = document.createElement("div");
        toast.className = "toast-pro " + type;
        toast.innerHTML =
            '<i class="fas ' + (ICONS[type] || ICONS.info) + '"></i>' +
            '<span>' + message + '</span>' +
            '<button class="toast-close" aria-label="Dismiss">&times;</button>';
        stack.appendChild(toast);

        const remove = () => {
            toast.classList.add("hide");
            setTimeout(() => toast.remove(), 220);
        };
        toast.querySelector(".toast-close").addEventListener("click", remove);
        setTimeout(remove, 4000);
    }
    window.TaskFlow = window.TaskFlow || {};
    window.TaskFlow.toast = showToast;

    /* ---------------- Animated counters ---------------- */
    function animateCounters() {
        document.querySelectorAll("[data-counter]").forEach((el) => {
            const target = parseInt(el.getAttribute("data-counter"), 10) || 0;
            const duration = 800;
            const start = performance.now();
            function step(now) {
                const progress = Math.min((now - start) / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                el.textContent = Math.round(eased * target);
                if (progress < 1) requestAnimationFrame(step);
            }
            requestAnimationFrame(step);
        });
    }

    /* ---------------- Init ---------------- */
    document.addEventListener("DOMContentLoaded", function () {
        initTheme();
        animateCounters();

        const themeBtn = document.getElementById("themeToggle");
        if (themeBtn) themeBtn.addEventListener("click", toggleTheme);
    });
})();
