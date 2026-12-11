const csrfToken = () => document.body.dataset.csrf;
// FAVORIS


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

async function toggleFavorite(btn) {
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
}

// COMPARAISON


function syncCompare(ids) {
  document.querySelectorAll("[data-compare]").forEach((b) => {
    const on = ids.includes(Number(b.dataset.compare));
    b.setAttribute("aria-pressed", String(on));
    const label = b.querySelector("[data-compare-label]");
    if (label) label.textContent = on ? "Retirer de la comparaison" : "Comparer";
  });
  document.querySelectorAll("[data-compare-count]").forEach((el) => {
    el.textContent = ids.length;
  });
  const bar = document.getElementById("compare-bar");
  if (bar) bar.classList.toggle("hidden", ids.length === 0);
  const go = document.getElementById("compare-go");
  if (go) {
    go.classList.toggle("pointer-events-none", ids.length < 2);
    go.classList.toggle("opacity-50", ids.length < 2);
  }
}

function compareMessage(text) {
  const el = document.querySelector("[data-compare-msg]");
  if (!el) return;
  el.textContent = text;
  setTimeout(() => (el.textContent = ""), 2500);
}

async function toggleCompare(btn) {
  const res = await fetch(`/universities/compare/toggle/${btn.dataset.compare}/`, {
    method: "POST",
    headers: { "X-CSRFToken": csrfToken() },
    credentials: "same-origin",
  });
  if (res.redirected) {
    window.location.href = res.url;
    return;
  }
  if (res.status === 409) {
    compareMessage("Maximum 3 universités.");
    return;
  }
  if (!res.ok) throw new Error("Erreur " + res.status);
  const data = await res.json();
  syncCompare(data.ids);
  if (btn.hasAttribute("data-reload")) window.location.reload();
}

async function clearCompare() {
  const res = await fetch("/universities/compare/clear/", {
    method: "POST",
    headers: { "X-CSRFToken": csrfToken() },
    credentials: "same-origin",
  });
  if (!res.ok) throw new Error("Erreur " + res.status);
  syncCompare([]);
  if (window.location.pathname.includes("/compare/")) window.location.reload();
}


// CLICK


document.addEventListener("click", async (e) => {
  if (e.target.closest("[data-fav-open]")) return setPanel(true);
  if (e.target.closest("[data-fav-close]")) return setPanel(false);

  const fav = e.target.closest("[data-favorite]");
  const cmp = e.target.closest("[data-compare]");
  const clear = e.target.closest("[data-compare-clear]");
  const target = fav || cmp || clear;
  if (!target || target.dataset.busy) return;

  e.preventDefault();
  target.dataset.busy = "1";
  try {
    if (fav) await toggleFavorite(fav);
    else if (cmp) await toggleCompare(cmp);
    else await clearCompare();
  } catch (err) {
    console.error(err);
  } finally {
    delete target.dataset.busy;
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") setPanel(false);
});