/* Public navigation events only. Never transmit search text, answers or purchaser paths. */
(function(root){
  "use strict";
  function publicPath(path) {
    return typeof path==="string" && (path==="/" ||
      /^\/(?:library|blog|reading|quiz|training|vocab|books|fans|collocations)(?:\/[a-z0-9_-]+)*\/$/i.test(path))
      && !/^\/vocab\/adult(?:\/|$)/i.test(path);
  }
  function category(path) {
    return path==="/"?"home":path.split("/")[1];
  }
  function classify(source, href, origin, placement) {
    if (!publicPath(source)) return null;
    let url;
    try {url=new URL(href,new URL(source,origin));} catch (_) {return null;}
    if(url.origin===origin){
      if(source==="/blog/accounting-english-basics/" && url.pathname==="/blog/uscpa-eligibility-cost/")
        return {name:"uscpa_guide_open",params:{source_section:"blog",source_path:source}};
      if(url.pathname==="/books/" && url.hash==="#book-uscpa" && source!=="/books/")
        return {name:"book_detail_open",params:{source_section:category(source),source_path:source,destination:"/books/book-uscpa"}};
      if(!publicPath(url.pathname)||url.pathname===source) {
        if(url.pathname===source && source==="/books/" && /^#book-(reading|uscpa|legal)$/.test(url.hash))
          return {name:"book_detail_open",params:{source_section:"books",destination:"/books/"+url.hash.slice(1)}};
        return null;
      }
      const target=category(url.pathname);
      const name=target==="books"?"book_detail_open":
        ["reading","quiz","vocab","training","collocations"].includes(target)?"practice_open":
        target==="library"?"library_open":null;
      if(!name)return null;
      return {name,params:{source_section:category(source),source_path:source,destination:url.pathname}};
    }
    if(url.protocol==="https:"&&/^(?:www\.)?amazon\.(?:co\.jp|com)$/.test(url.hostname)){
      const match=url.pathname.match(/^\/(?:dp|gp\/product)\/([A-Z0-9]{10})(?:\/|$)/i);
      if(match)return {name:"book_store_click",params:{source_section:category(source),source_path:source,book_id:match[1].toUpperCase(),marketplace:url.hostname}};
    }
    if(source==="/blog/uscpa-eligibility-cost/" && url.protocol==="https:"){
      const sources = {
        "https://www.abitus.co.jp/uscpa/entry/tuition/":"abitus_uscpa",
        "https://cpa-net.jp/course/uscpa/info/uscpa_courseoutline/":"cpa_uscpa"
      };
      const offer=sources[url.origin+url.pathname];
      if(offer)return {name:"course_source_click",params:{source_section:"blog",source_path:source,offer_id:offer}};
    }
    const courseSources = {
      "accounting-article":"/blog/accounting-english-basics/",
      "eligibility-guide":"/blog/uscpa-eligibility-cost/"
    };
    if (Object.prototype.hasOwnProperty.call(courseSources, placement) &&
        courseSources[placement] === source && url.origin === "https://h.accesstrade.net" &&
        url.pathname === "/sp/cc" && url.searchParams.get("rk")) {
      return {name:"course_ad_click",params:{source_section:"blog",source_path:source,
        offer_id:"abitus_uscpa",placement}};
    }
    return null;
  }
  const api={classify,publicPath};
  if(typeof module==="object"&&module.exports){module.exports=api;return;}
  const doc=root.document;
  if(!doc||root.KokeniwaAnalyticsEnabled!==true||typeof root.gtag!=="function")return;
  const source=root.location.pathname;
  if(!publicPath(source))return;
  const main=doc.getElementById("main");
  if(!main)return;
  function track(event){
    const a=event.target&&event.target.closest&&event.target.closest("a[href]");
    if(!a||!main.contains(a)||event.defaultPrevented)return;
    const section=a.closest("[data-course-placement]");
    const hit=classify(source,a.href,root.location.origin,section&&section.dataset.coursePlacement);
    if(hit)root.gtag("event",hit.name,{...hit.params,page_location:root.location.origin+source,transport_type:"beacon"});
  }
  main.addEventListener("click",track);
  main.addEventListener("auxclick",e=>{if(e.button===1)track(e);});
})(typeof globalThis==="object"?globalThis:this);
