const assert = require("node:assert/strict");
const {calculate} = require("../site/static/uscpa-budget-worksheet.js");
const values = {course:"300000", units:"100000", other:"10000", evaluation:"250", domestic:"1000", international:"390", attempts:"4", rate:"150"};
assert.deepEqual(calculate(values), {usd:2810, yen:831500});
assert.deepEqual(calculate({...values, attempts:"5", domestic:"1250"}), {usd:3450, yen:927500});
for (const change of [{rate:""}, {rate:"0"}, {rate:"Infinity"}, {attempts:"3"}, {attempts:"4.5"}, {units:"-1"}, {course:""}, {domestic:"NaN"}]) {
  assert.equal(calculate({...values, ...change}), null);
}
assert.deepEqual(calculate({...values, course:"0", units:"0", other:"0", evaluation:"0", domestic:"0", rate:"150"}), {usd:1560, yen:234000});
// A page may also expose a CommonJS-like global. Browser initialization must still run.
const vm = require("node:vm");
const fs = require("node:fs");
const fields = Object.entries(values).map(([name, value]) => ({
  name, value, defaultValue: name === "attempts" ? "4" : "", validity:{valid:true}
}));
const events = {};
const reset = {disabled:true, addEventListener:(name,fn) => {events["reset-"+name]=fn;}};
const panel = {
  querySelectorAll:() => fields, querySelector:() => reset,
  addEventListener:(name,fn) => {events[name]=fn;}
};
const result = {textContent:""};
const document = {readyState:"complete", getElementById:id => id === "uscpa-budget-fields" ? panel : result};
vm.runInNewContext(fs.readFileSync(require.resolve("../site/static/uscpa-budget-worksheet.js"), "utf8"),
  {document, Intl, module:{exports:{}}});
assert.equal(reset.disabled, false);
assert.match(result.textContent, /831,500/);
events["reset-click"]();
assert.match(result.textContent, /入力/);
console.log("USCPA budget calculations and invalid inputs OK");
