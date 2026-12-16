(() => {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(error => console.warn("Laya offline notice unavailable", error));
  }
  const button = document.querySelector("[data-install]");
  if (!button || matchMedia("(display-mode: standalone)").matches || navigator.standalone) return;

  let pending;
  button.hidden = false;
  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    pending = event;
  });
  window.addEventListener("appinstalled", () => {
    button.hidden = true;
    pending = null;
  });

  function instructions() {
    const dialog = document.createElement("dialog");
    dialog.className = "laya-install";
    dialog.setAttribute("aria-labelledby", "install-title");
    dialog.innerHTML = `<h2 id="install-title">Install Laya</h2>
      <p></p><p>Chat requires an internet connection.</p>
      <form method="dialog"><button class="btn btn-primary">Close</button></form>`;
    const apple = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
      (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    dialog.querySelector("p").textContent = !isSecureContext
      ? "Open Laya over HTTPS to install it on this device."
      : apple ? "Open this page in Safari. Tap Share, then Add to Home Screen and Add."
      : /Android/.test(navigator.userAgent)
        ? "Open this page in Chrome. Open the three-dot menu and choose Add to Home screen, then Install."
        : "In Chrome or Edge, use the install icon in the address bar or the browser menu. In Safari on Mac, choose File, then Add to Dock.";
    dialog.addEventListener("close", () => dialog.remove(), { once: true });
    document.body.append(dialog);
    dialog.showModal();
  }

  button.addEventListener("click", async () => {
    if (!pending) return instructions();
    const prompt = pending;
    pending = null;
    try {
      await prompt.prompt();
      await prompt.userChoice;
    } catch {
      instructions();
    }
  });
})();
