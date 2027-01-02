const assert = require("node:assert/strict");
const {calculate, summarizeKnown} = require("../site/static/uscpa-budget-worksheet.js");
const values = {course:"300000", units:"100000", other:"10000", evaluation:"250", domestic:"1000", international:"390", attempts:"4", rate:"150"};
assert.deepEqual(calculate(values), {usd:2810, yen:831500});
assert.deepEqual(calculate({...values, attempts:"5", domestic:"1250"}), {usd:3450, yen:927500});
for (const change of [{rate:""}, {rate:"0"}, {rate:"Infinity"}, {attempts:"3"}, {attempts:"4.5"}, {units:"-1"}, {course:""}, {domestic:"NaN"}]) {
  assert.equal(calculate({...values, ...change}), null);
}
assert.deepEqual(calculate({...values, course:"0", units:"0", other:"0", evaluation:"0", domestic:"0", rate:"150"}), {usd:1560, yen:234000});
// An unknown fee is excluded from the subtotal, and remains explicitly missing.
assert.deepEqual(summarizeKnown({...values, course:"", domestic:"", rate:""}), {
  yen:110000, usd:1810, hasYen:true, hasUsd:true, missing:["course", "domestic", "rate"]
});
assert.deepEqual(summarizeKnown({...values, attempts:""}), {
  yen:410000, usd:1250, hasYen:true, hasUsd:true, missing:["attempts"]
});
assert.equal(summarizeKnown({...values, units:"-1"}), null);
assert.equal(summarizeKnown({...values, attempts:"3"}), null);
// A page may also expose a CommonJS-like global. Browser initialization must still run.
const vm = require("node:vm");
const fs = require("node:fs");
const fields = Object.entries(values).map(([name, value]) => ({
  name, value, defaultValue: name === "attempts" ? "4" : "", validity:{valid:true}
}));
const events = {};
const reset = {disabled:true, addEventListener:(name,fn) => {events["reset-"+name]=fn;}};
const presets = [
  {dataset:{courseYen:"713900", courseName:"アビタス ライト"}, disabled:true},
  {dataset:{courseYen:"429000", courseName:"CPA会計学院 レギュラー"}, disabled:true},
  {dataset:{courseYen:"-1", courseName:"無効"}, disabled:true}
].map((button, index) => ({...button, addEventListener:(name, fn) => {events["preset-"+index+"-"+name]=fn;}}));
const panel = {
  querySelectorAll:selector => selector === "input[name]" ? fields : presets, querySelector:() => reset,
  addEventListener:(name,fn) => {events[name]=fn;}
};
const result = {textContent:""};
const presetStatus = {textContent:""};
const document = {readyState:"complete", getElementById:id => id === "uscpa-budget-fields" ? panel : id === "uscpa-budget-preset-status" ? presetStatus : result};
vm.runInNewContext(fs.readFileSync(require.resolve("../site/static/uscpa-budget-worksheet.js"), "utf8"),
  {document, Intl, module:{exports:{}}});
assert.equal(reset.disabled, false);
assert.match(result.textContent, /831,500/);
assert.equal(presets[0].disabled, false);
events["preset-0-click"]();
assert.equal(fields.find(field => field.name === "course").value, "713900");
assert.equal(fields.find(field => field.name === "units").value, "100000");
assert.match(presetStatus.textContent, /アビタス/);
assert.match(result.textContent, /1,245,400/);
events["preset-1-click"]();
assert.equal(fields.find(field => field.name === "course").value, "429000");
events["preset-2-click"]();
assert.equal(fields.find(field => field.name === "course").value, "429000");
events.input({target:fields.find(field => field.name === "course")});
assert.equal(presetStatus.textContent, "");
fields.find(field => field.name === "rate").value = "";
events.input({target:fields.find(field => field.name === "rate")});
assert.match(result.textContent, /入力済み小計/);
assert.match(result.textContent, /為替レート/);
assert.match(result.textContent, /2,810 ドル/);
events["reset-click"]();
assert.match(result.textContent, /入力/);
console.log("USCPA budget calculations and invalid inputs OK");
