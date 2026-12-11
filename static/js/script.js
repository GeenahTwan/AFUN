document.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-favorite]");
  if (!btn || btn.dataset.busy) return;
  e.preventDefault();
  btn.dataset.busy = "1";
  try {
    const res = await fetch(`/favorites/toggle/${btn.dataset.favorite}/`, {
      method: "POST",
      headers: { "X-CSRFToken": document.body.dataset.csrf },
      credentials: "same-origin",
    });
    if (res.redirected) {
      window.location.href = res.url;
      return;
    }
    if (!res.ok) throw new Error("Erreur");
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
  } catch (err) {
    console.error(err);
  } finally {
    delete btn.dataset.busy;
  }
});