const csrfToken = () => document.body.dataset.csrf;

function updateCount(count) {
  document.querySelectorAll("[data-fav-count]").forEach((el) => {
    el.textContent = count;
    el.classList.toggle("hidden", count === 0);
  });
}

async function refreshPanel() {
  const box = document.getElementById("fav-panel-content");
  if (!box) return;
  const res = await fetch("/favorites/panel/", { credentials: "same-origin" });
  if (res.ok) box.innerHTML = await res.text();
}

function setPanel(open) {
  const panel = document.getElementById("fav-panel");
  const overlay = document.getElementById("fav-overlay");
  if (!panel || !overlay) return;
  panel.classList.toggle("translate-x-full", !open);
  overlay.classList.toggle("hidden", !open);
}

document.addEventListener("click", async (e) => {
  if (e.target.closest("[data-fav-open]")) {
    setPanel(true);
    return;
  }
  if (e.target.closest("[data-fav-close]")) {
    setPanel(false);
    return;
  }

  const btn = e.target.closest("[data-favorite]");
  if (!btn || btn.dataset.busy) return;
  e.preventDefault();
  btn.dataset.busy = "1";
  try {
    const res = await fetch(`/favorites/toggle/${btn.dataset.favorite}/`, {
      method: "POST",
      headers: { "X-CSRFToken": csrfToken() },
      credentials: "same-origin",
    });
    if (res.redirected) {
      window.location.href = res.url;
      return;
    }
    if (!res.ok) throw new Error("Erreur " + res.status);
    const data = await res.json();
    document
      .querySelectorAll(`[data-favorite="${btn.dataset.favorite}"]`)
      .forEach((b) => {
        b.setAttribute("aria-pressed", String(data.saved));
        const label = b.querySelector("[data-fav-label]");
        if (label) {
          label.textContent = data.saved ? "Retirer des favoris" : "Ajouter aux favoris";
        }
      });
    updateCount(data.count);
    await refreshPanel();
  } catch (err) {
    console.error(err);
  } finally {
    delete btn.dataset.busy;
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") setPanel(false);
});