(function () {
  "use strict";
  function calculate(values) {
    const fields = ["course", "units", "other", "evaluation", "domestic", "international", "attempts", "rate"];
    const n = {};
    for (const field of fields) {
      const value = values[field];
      if (typeof value !== "string" || value.trim() === "") return null;
      n[field] = Number(value);
      if (!Number.isFinite(n[field]) || n[field] < 0 || n[field] > 1000000000) return null;
    }
    if (!Number.isInteger(n.attempts) || n.attempts < 4 || n.attempts > 100 || n.rate < 0.01 || n.rate > 1000000) return null;
    const usd = n.evaluation + n.domestic + n.international * n.attempts;
    return {usd, yen: Math.round(n.course + n.units + n.other + usd * n.rate)};
  }

  // Keep missing costs unknown while showing the amounts already entered.
  function summarizeKnown(values) {
    const fields = ["course", "units", "other", "evaluation", "domestic", "international", "attempts", "rate"];
    const n = {}, missing = [];
    for (const field of fields) {
      const value = values[field];
      if (typeof value !== "string" || value.trim() === "") { missing.push(field); continue; }
      const number = Number(value);
      if (!Number.isFinite(number) || number < 0 || number > 1000000000) return null;
      n[field] = number;
    }
    if (n.attempts !== undefined && (!Number.isInteger(n.attempts) || n.attempts < 4 || n.attempts > 100)) return null;
    if (n.rate !== undefined && (n.rate < 0.01 || n.rate > 1000000)) return null;
    const yenParts = ["course", "units", "other"].filter(k => n[k] !== undefined);
    const usdParts = ["evaluation", "domestic"].filter(k => n[k] !== undefined);
    let yen = yenParts.reduce((sum, k) => sum + n[k], 0);
    let usd = usdParts.reduce((sum, k) => sum + n[k], 0);
    const internationalKnown = n.international !== undefined && n.attempts !== undefined;
    if (internationalKnown) usd += n.international * n.attempts;
    return {yen, usd, hasYen: yenParts.length > 0, hasUsd: usdParts.length > 0 || internationalKnown, missing};
  }

  if (typeof document === "undefined") {
    if (typeof module === "object" && module.exports) module.exports = {calculate, summarizeKnown};
    return;
  }
  function initialize() {
    const panel = document.getElementById("uscpa-budget-fields");
    const result = document.getElementById("uscpa-budget-result");
    if (!panel || !result) return;
    const inputs = Array.from(panel.querySelectorAll("input[name]"));
    const reset = panel.querySelector("[data-budget-reset]");
    const course = inputs.find(input => input.name === "course");
    const presetStatus = document.getElementById("uscpa-budget-preset-status");
    const presets = Array.from(panel.querySelectorAll("[data-course-yen]"));
    const yenFormat = new Intl.NumberFormat("ja-JP", {maximumFractionDigits: 0});
    const usdFormat = new Intl.NumberFormat("ja-JP", {maximumFractionDigits: 2});
    function update() {
      const values = Object.fromEntries(inputs.map(input => [input.name, input.value]));
      const invalid = inputs.some(input => input.validity.badInput ||
        (input.value.trim() !== "" && !input.validity.valid));
      const total = !invalid && calculate(values);
      if (total) {
        result.textContent = `概算 ${yenFormat.format(total.yen)} 円（ドル建て費用 ${usdFormat.format(total.usd)} ドルを含む）`;
        return;
      }
      const known = !invalid && summarizeKnown(values);
      if (!known) {
        result.textContent = "入力値の範囲と形式を確認してください。";
        return;
      }
      const labels = {
        course:"講座・教材費", units:"追加単位", other:"その他", evaluation:"学歴評価費",
        domestic:"出願・試験料", international:"国際受験料", attempts:"受験回数", rate:"為替レート"
      };
      const parts = [];
      if (known.hasYen) parts.push(`${yenFormat.format(known.yen)} 円`);
      if (known.hasUsd) parts.push(`${usdFormat.format(known.usd)} ドル`);
      result.textContent = (parts.length ? `入力済み小計 ${parts.join(" ＋ ")}。 ` : "") +
        "合計は未確定です。未入力 " + known.missing.map(k => labels[k]).join("、") + "。";
    }
    presets.forEach(button => {
      button.addEventListener("click", () => {
        const amount = button.dataset.courseYen;
        if (!course || !/^\d+$/.test(amount) || !Number.isSafeInteger(Number(amount)) || Number(amount) > 1000000000) return;
        course.value = amount;
        if (presetStatus) presetStatus.textContent = button.dataset.courseName + " の通常受講料を入力しました。ほかの費用も確認してください。";
        update();
      });
      button.disabled = false;
    });
    panel.addEventListener("input", event => {
      if (event.target === course && presetStatus) presetStatus.textContent = "";
      update();
    });
    reset.addEventListener("click", () => {
      inputs.forEach(input => { input.value = input.defaultValue; });
      if (presetStatus) presetStatus.textContent = "";
      update();
    });
    reset.disabled = false;
    update();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, {once: true});
  else initialize();
})();
