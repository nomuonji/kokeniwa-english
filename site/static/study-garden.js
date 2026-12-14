(() => {
  "use strict";
  const M=window.KokeniwaGarden;
  if (!M) return;
  const ja=document.documentElement.lang==="ja";
  const t=(a,b)=>ja?a:b;
  const key="kokeniwa-study-garden-v1";
  const $=id=>document.getElementById(id);
  const el=(tag,cls,txt)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(txt)n.textContent=txt;return n;};
  function load(){return M.clean(JSON.parse(localStorage.getItem(key)||"null"));}
  function store(s){localStorage.setItem(key,JSON.stringify(s));}
  function read(){try{return load();}catch(_){return null;}}
  function link(path,title){const a=el("a","kg-resource",title);a.href=path;return a;}
  const path=location.pathname;
  if(M.isPractice(path)){
    const main=$("main"), title=document.querySelector("main h1");
    if(main&&title&&read()!==null){
      const box=el("section","kg-checkin");
      box.setAttribute("aria-label",t("学習記録","Study check-in"));
      box.append(el("div","kg-kicker",t("わたしの苔庭","MY STUDY GARDEN")),
                 el("h2","",t("今日の学習を記録する","Record your practice")),
                 el("p","",t("学び終わったら自己評価。次の復習日を設定します。","When you finish, choose how it went. We'll set your next review date.")));
      const actions=el("div","kg-actions");
      const status=el("p","kg-feedback");status.setAttribute("role","status");
      [["review",t("学習した","Studied")],["again",t("もう一度確認したい","Review again")]].forEach(([result,label])=>{
        const b=el("button",result==="review"?"kg-primary":"kg-secondary",label);b.type="button";
        b.addEventListener("click",()=>{
          try{
            const s=M.record(load(),path,title.textContent.trim(),M.today(),result);store(s);
            status.textContent=t("記録しました。次回の復習：","Recorded. Next review: ")+s.records[path].due;
          }catch(_){status.textContent=t("保存できませんでした。","Could not save on this device.");}
        });actions.append(b);
      });
      actions.append(link("/my-study/",t("学習記録を見る →","Open my garden →")));
      box.append(actions,status);
      main.append(box);
    }
  }
  const workspace=$("kg-workspace");
  if(!workspace)return;
  function rows(target,items,empty){
    target.replaceChildren();
    if(!items.length){target.append(el("p","kg-empty",empty));return;}
    const list=el("ul","kg-record-list");
    for(const r of items){const li=el("li");li.append(link(r.path,r.title),el("small","",t("次回 ","Review ")+r.due));list.append(li);}
    target.append(list);
  }
  function render(){
    const data=read();
    if(data===null){$("kg-status").textContent=t("このブラウザでは学習記録を利用できません。","Study history is unavailable in this browser.");return;}
    const now=M.today(), week=M.week(data,now), q=M.queues(data,now);
    $("kg-status").textContent="";
    const stat=el("div","kg-week-card"), head=el("div","kg-week-heading");
    head.append(el("h2","",t("この7日間","Your last 7 days")),
      el("strong","",week.filter(d=>d.count>0).length+t(" / 7 日"," / 7 days")));
    const strip=el("div","kg-week-strip");
    for(const d of week){const cell=el("div","kg-day"+(d.count?" is-grown":""));cell.append(el("span","",d.day.slice(5)),el("strong","",String(d.count)));cell.setAttribute("aria-label",d.day+": "+d.count+t("教材"," resources"));strip.append(cell);}
    stat.append(head,strip,el("p","kg-local-note",t("数字は、その日に自己申告で学習したページの数です。","Numbers show distinct resources you marked as studied.")));
    $("kg-week").replaceChildren(stat);
    rows($("kg-due"),q.due,t("今日の復習はありません。","Nothing is due today."));
    rows($("kg-upcoming"),q.upcoming.slice(0,20),t("まだ復習予定がありません。","No upcoming reviews yet."));
    rows($("kg-recent"),q.recent,t("教材を学んで記録すると、ここに表示されます。","Mark a resource as studied to see it here."));
    const bm=$("kg-bookmarks");bm.replaceChildren();
    let count=0;
    try{const v=JSON.parse(localStorage.getItem("kokeniwa-library-saved-v1")||"[]");count=Array.isArray(v)?v.filter(x=>typeof x==="string").length:0;}catch(_){}
    bm.append(el("p","",count+t(" 件保存"," saved resources")));
    const saved=link("/library/?saved=1",t("保存済みの教材を開く →","Open saved resources →"));bm.append(saved);
  }
  workspace.hidden=false;render();
  $("kg-reset").addEventListener("click",()=>{
    if(!confirm(t("学習記録を消去しますか？ 保存した教材は残ります。","Clear study history? Your saved resources will remain.")))return;
    try{localStorage.removeItem(key);render();}catch(_){$("kg-status").textContent=t("消去できませんでした。","Could not clear history.");}
  });
  addEventListener("pageshow",render);
})();
