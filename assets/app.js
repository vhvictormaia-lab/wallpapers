(() => {
  const grid = document.getElementById("grid");
  const q = document.getElementById("q");
  const count = document.getElementById("count");
  const empty = document.getElementById("empty");
  const buttons = document.querySelectorAll(".seg button");
  let mode = "all";

  function apply() {
    if (!grid) return;
    const terms = (q ? q.value : "").toLowerCase().trim().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const c of grid.children) {
      const ok = (mode === "all" || c.dataset.o === mode) && terms.every(t => c.dataset.s.includes(t));
      c.hidden = !ok;
      if (ok) shown++;
    }
    if (count) count.textContent = shown + (shown === 1 ? " wallpaper" : " wallpapers");
    if (empty) empty.hidden = shown > 0;
  }

  const params = new URLSearchParams(location.search);
  if (q && params.get("q")) q.value = params.get("q");
  const savedMode = params.get("f");
  if (savedMode) mode = savedMode;
  buttons.forEach(b => {
    b.classList.toggle("on", b.dataset.f === mode);
    b.addEventListener("click", () => {
      mode = b.dataset.f;
      buttons.forEach(x => x.classList.toggle("on", x === b));
      sync();
      apply();
    });
  });

  let t;
  function sync() {
    const p = new URLSearchParams();
    if (q && q.value.trim()) p.set("q", q.value.trim());
    if (mode !== "all") p.set("f", mode);
    const s = p.toString();
    history.replaceState(null, "", s ? "?" + s : location.pathname);
  }
  if (q) q.addEventListener("input", () => { apply(); clearTimeout(t); t = setTimeout(sync, 300); });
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
