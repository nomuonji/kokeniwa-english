// Exercise the production searchable() function with a minimal DOM adapter.
// No network, browser install, or third-party dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../site/static/experience.js'), 'utf8');
const start = source.indexOf('  function searchable(');
const end = source.indexOf('  var lists = ', start);
assert.ok(start >= 0 && end > start, 'searchable implementation missing');
function run({size=803, hash='', state={}} = {}) {
  const controls = [];
  function node(tag, cls, text) {
    const e = {tag, cls, textContent:text || '', value:'', hidden:false, listeners:{},
      append(){}, before(){}, after(){}, setAttribute(){},
      addEventListener(name, fn){this.listeners[name]=fn;}, focus(){}, scrollIntoView(){}};
    controls.push(e); return e;
  }
  const items = Array.from({length:size}, (_,i)=>({
    id:'w'+(i+1), textContent:'word '+(i+1),
    hidden:false, classList:{contains(){return false},toggle(){}}, focus(){},scrollIntoView(){}
  }));
  const anchor = {before(){},after(){},dispatchEvent(){}};
  const context = {node, ja:false, items, anchor,
    location:{pathname:'/vocab/n3/',search:'?utm_source=threads&utm_content=hook-w727',hash},
    sessionStorage:{getItem(){return JSON.stringify(state)},setItem(){}},
    Event:class {}, document:{querySelectorAll(){return []}}};
  vm.runInNewContext(source.slice(start,end)+'\nsearchable(items, anchor, true);',context);
  const input=controls.find(e=>e.tag==='input');
  return {items,input,visible:()=>items.filter(x=>!x.hidden).map(x=>x.id)};
}
for (const id of [1,44,48,49,727]) {
  const r=run({hash:'#w'+id,state:{query:'not found',limit:48}});
  assert.equal(r.input.value,'');
  for(let i=id;i<id+6;i++) assert.ok(r.visible().includes('w'+i),'linked batch missing w'+i);
  assert.equal(r.visible().length,Math.min(803,Math.max(48,id+5)));
}
const nearEnd=run({hash:'#w801'});
assert.equal(nearEnd.visible().length,803);
for(const id of [801,802,803,1,2,3]) assert.ok(nearEnd.visible().includes('w'+id),'wrapped batch missing');
const normal=run();
assert.equal(normal.visible().length,48);
normal.input.value='word 727';normal.input.listeners.input();
assert.deepEqual(normal.visible(),['w727']);
const invalid=run({hash:'#w99999',state:{query:'word 727',limit:48}});
assert.deepEqual(invalid.visible(),['w727']);
console.log('Study deep-link batch visibility: late anchors, boundary, wrap, search and invalid anchor passed');

const pathStart = source.indexOf('  function practiceResumePath(');
const pathEnd = source.indexOf('  function rememberPractice(', pathStart);
assert.ok(pathStart >= 0 && pathEnd > pathStart);
const resumeContext = {URL, location:{origin:'https://en.kokeniwa.net'}};
const resume = vm.runInNewContext(source.slice(pathStart,pathEnd)+'\npracticeResumePath;',resumeContext);
assert.equal(resume('/vocab/uscpa/?utm_source=threads&utm_medium=social&subject=far&utm_content=hook-w727#w727'),'/vocab/uscpa/?subject=far#w727');
assert.equal(resume('/vocab/n3/?UTM_SOURCE=threads&utm_campaign=a&utm_campaign=b#w727'),'/vocab/n3/#w727');
assert.equal(resume('/reading/29/'),'/reading/29/');
assert.equal(resume('/training/idioms/?subject=far#w44'),'/training/idioms/?subject=far#w44');
// Both the write path and old stored entries must be sanitized.
assert.ok(source.includes('path: practiceResumePath(location.pathname + location.search + location.hash)'));
assert.ok(source.includes('link.href = practiceResumePath(saved.path);'));
console.log('Study resume removes attribution parameters without losing lesson destination');
