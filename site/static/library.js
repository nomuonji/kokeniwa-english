(() => {
  "use strict";
  const catalog=document.querySelector(".kl-catalog"), controls=document.querySelector(".kl-controls");
  if(!catalog||!controls)return;
  const search=document.getElementById("kl-search"), status=document.getElementById("kl-status"), clear=document.getElementById("kl-clear");
  const normalize=s=>s.normalize("NFKC").toLocaleLowerCase().trim();
  const sections=[...catalog.querySelectorAll(".kl-section")];
  const entries=[...catalog.querySelectorAll(".kl-item")].map(el=>({el,text:normalize(el.querySelector("a").textContent+" "+el.closest(".kl-section").querySelector("h2").textContent)}));
  function filter(){
    const words=normalize(search.value).split(/\s+/).filter(Boolean);
    let count=0;
    entries.forEach(({el,text})=>{const match=words.every(w=>text.includes(w));el.hidden=!match;if(match)count++;});
    sections.forEach(section=>{const match=!!section.querySelector(".kl-item:not([hidden])");section.hidden=!match;if(words.length&&match)section.querySelector("details").open=true;});
    clear.hidden=!search.value;
    status.textContent=count+" "+catalog.dataset.count+(count===0?" · "+catalog.dataset.empty:"");
  }
  search.addEventListener("input",filter);
  clear.addEventListener("click",()=>{search.value="";filter();search.focus();});
  const query=new URLSearchParams(location.search).get("q");
  if(query)search.value=query.slice(0,200);
  controls.hidden=false;filter();
})();