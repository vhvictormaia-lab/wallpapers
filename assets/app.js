(() => {
  const grid = document.getElementById("grid");
  const empty = document.getElementById("empty");
  const tabs = document.querySelectorAll(".tabs button");
  const params = new URLSearchParams(location.search);
  let who = params.get("w") || "all";

  function apply() {
    if (!grid) return;
    let shown = 0;
    for (const c of grid.children) {
      const ok = who === "all" || c.dataset.w === who;
      c.hidden = !ok;
      if (ok) shown++;
    }
    if (empty) empty.hidden = shown > 0;
    tabs.forEach(b => b.classList.toggle("on", b.dataset.f === who));
  }

  tabs.forEach(b => b.addEventListener("click", () => {
    who = b.dataset.f;
    history.replaceState(null, "", who === "all" ? location.pathname : "?w=" + who);
    apply();
  }));
  apply();

  // Detail page: share button
  const share = document.querySelector(".share");
  if (share) share.addEventListener("click", async () => {
    const data = { title: share.dataset.title + " wallpaper", url: location.href };
    try {
      if (navigator.share) await navigator.share(data);
      else { await navigator.clipboard.writeText(location.href); share.textContent = "Link copied"; setTimeout(() => share.textContent = "Share", 1800); }
    } catch (e) { /* cancelled */ }
  });
})();
