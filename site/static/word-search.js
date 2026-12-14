/* Search only the public card payloads already shipped to each trainer. */
(function(root){
"use strict";
const norm=s=>String(s||"").normalize("NFKC").toLocaleLowerCase().trim().replace(/\s+/g," ");
function search(decks,query,limit=40){
 const q=norm(query);if(!q)return {total:0,items:[]};
 const parts=q.split(" ").filter(Boolean),hits=[];
 for(const deck of decks)for(const w of deck.words||[]){
  const term=w.t||w.j||"",meaning=w.m||w.e||"",reading=[w.k,w.r].filter(Boolean).join(" ");
  const fields=[term,meaning,reading].map(norm);
  if(!parts.every(p=>fields.some(f=>f.includes(p))))continue;
  const rank=fields[0]===q?0:fields.some(f=>f===q)?1:fields[0].startsWith(q)?2:fields.some(f=>f.startsWith(q))?3:4;
  if(!Number.isSafeInteger(w.id)||w.id<0)continue;
  const link=deck.path+(w.s?"?subject="+encodeURIComponent(w.s):"")+"#w"+w.id;
  hits.push({term,meaning,reading,label:deck.label,link,rank});
 }
 hits.sort((a,b)=>a.rank-b.rank||a.term.length-b.term.length);
 return {total:hits.length,items:hits.slice(0,limit)};
}
if(typeof module==="object"&&module.exports){module.exports={search};return;}
const doc=root.document,app=doc&&doc.getElementById("kw-app");if(!app)return;
const ja=doc.documentElement.lang==="ja";
const form=app.querySelector("form"),input=app.querySelector("input"),status=app.querySelector("[role=status]"),list=app.querySelector("ul"),button=form.querySelector("button");
const configs=JSON.parse(app.dataset.decks);let cache=null,busy=false;
function el(tag,value,cls){const e=doc.createElement(tag);if(value)e.textContent=value;if(cls)e.className=cls;return e;}
async function load(){
 const results=await Promise.allSettled(configs.map(async d=>{
  const r=await fetch(d.src,{credentials:"same-origin"});if(!r.ok)throw Error("deck unavailable");const j=await r.json();if(!Array.isArray(j.words))throw Error("invalid deck");
  return {path:d.path,label:d.label,words:j.words};
 }));
 return {decks:results.filter(r=>r.status==="fulfilled").map(r=>r.value),failed:results.filter(r=>r.status==="rejected").length};
}
form.addEventListener("submit",async e=>{
 e.preventDefault();if(busy)return;const query=input.value.trim().slice(0,100);if(!query){status.textContent=ja?"検索語を入力してください。":"Enter a word or meaning.";list.replaceChildren();return;}
 busy=true;button.disabled=true;list.replaceChildren();status.textContent=ja?"公開単語帳を読み込み中…":"Loading public decks…";
 try{
  if(!cache||cache.failed)cache=await load();
  const r=search(cache.decks,query);
  for(const item of r.items){
   const li=el("li"),a=el("a");a.href=item.link;a.append(el("strong",item.term),el("span",item.reading,"kw-reading"),el("span",item.meaning),el("small",item.label+" →"));li.append(a);list.append(li);
  }
  status.textContent=(ja?r.total+"件（最大40件を表示）":r.total+" matches (up to 40 shown)")+(cache.failed?(ja?" · "+cache.failed+"単語帳は取得できませんでした。再検索で再試行します。":" · "+cache.failed+" decks unavailable. Search again to retry."):"");
 }catch(_){status.textContent=ja?"検索できませんでした。再試行してください。":"Search failed. Please try again.";}
 finally{busy=false;button.disabled=false;}
});
})(typeof globalThis==="object"?globalThis:this);
