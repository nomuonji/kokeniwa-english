(() => {
  "use strict";
  const catalog = document.querySelector(".kl-catalog");
  if (!catalog) return;
  const controls = document.querySelector(".kl-controls");
  const search = document.getElementById("kl-search");
  const savedOnly = document.getElementById("kl-saved");
  const status = document.getElementById("kl-status");
  const key = "kokeniwa-library-saved-v1";
  const entries = [...catalog.querySelectorAll(".kl-item")];
  const sections = [...catalog.querySelectorAll(".kl-section")];
  const normalize = text => text.normalize("NFKC").toLocaleLowerCase().trim();
  let saved = new Set();
  let storageAvailable = true;
  try {
    const value = JSON.parse(localStorage.getItem(key) || "[]");
    if (Array.isArray(value)) saved = new Set(value.filter(v => typeof v === "string"));
    localStorage.setItem(key, JSON.stringify([...saved]));
  } catch (_) { storageAvailable = false; }
  const metadata = entries.map(el => ({
    el, path: el.dataset.resource,
    text: normalize(el.querySelector("a").textContent), button: el.querySelector("button")
  }));
  function paintButton(item) {
    const active = saved.has(item.path);
    item.button.setAttribute("aria-pressed", String(active));
    item.button.textContent = active ? catalog.dataset.saved : catalog.dataset.save;
  }
  function filter() {
    const terms = normalize(search.value).split(/\s+/).filter(Boolean);
    const restricted = terms.length > 0 || savedOnly.checked;
    let count = 0;
    for (const item of metadata) {
      const match = terms.every(t => item.text.includes(t)) && (!savedOnly.checked || saved.has(item.path));
      item.el.hidden = !match;
      if (match) count++;
    }
    for (const section of sections) {
      const available = !!section.querySelector(".kl-item:not([hidden])");
      section.hidden = !available;
      if (restricted && available) section.querySelector("details").open = true;
    }
    status.textContent = count + " " + catalog.dataset.count + (!storageAvailable ? " · " + catalog.dataset.error : "");
  }
  for (const item of metadata) {
    paintButton(item);
    item.button.hidden = !storageAvailable;
    item.button.addEventListener("click", () => {
      const next = new Set(saved);
      if (next.has(item.path)) next.delete(item.path); else next.add(item.path);
      try { localStorage.setItem(key, JSON.stringify([...next])); saved = next; }
      catch (_) {
        storageAvailable = false;
        savedOnly.checked = false;
        savedOnly.disabled = true;
        metadata.forEach(x => {x.button.hidden = true;});
      }
      paintButton(item);
      filter();
    });
  }
  savedOnly.disabled = !storageAvailable;
  search.addEventListener("input", filter);
  savedOnly.addEventListener("change", filter);
  controls.hidden = false;
  filter();
})();
