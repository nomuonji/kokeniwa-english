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

  if (typeof document === "undefined") {
    if (typeof module === "object" && module.exports) module.exports = {calculate};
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
      const total = inputs.every(input => input.validity.valid) && calculate(values);
      result.textContent = total
        ? `概算 ${yenFormat.format(total.yen)} 円（ドル建て費用 ${usdFormat.format(total.usd)} ドルを含む）`
        : "すべての項目に有効な金額を入力すると概算を表示します。";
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
