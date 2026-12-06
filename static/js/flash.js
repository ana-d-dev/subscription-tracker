document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".flash-message").forEach((message) => {
        const close = document.createElement("button");
        close.type = "button";
        close.className = "flash-close";
        close.setAttribute("aria-label", "Dismiss notification");
        close.textContent = "×";
        close.addEventListener("click", () => message.remove());
        message.appendChild(close);

        window.setTimeout(() => {
            message.classList.add("flash-hiding");
            window.setTimeout(() => message.remove(), 300);
        }, 5000);
    });
});
