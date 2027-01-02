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
  // Accept only the cohort labels produced by format_referral.py. Never send
  // item IDs, arbitrary query parameters, or the affiliate tracking key.
  function referralCohort(source, search) {
    if (typeof source !== "string" || typeof search !== "string" || search.length > 1024) return null;
    let query;
    try { query = new URLSearchParams(search); } catch (_) { return null; }
    const keys = ["utm_source", "utm_medium", "utm_campaign", "utm_content"];
    if (keys.some(key => query.getAll(key).length !== 1) ||
        query.get("utm_source") !== "threads" || query.get("utm_medium") !== "social") return null;
    // The owned-content router uses a reviewed runId.candidateId token. Retain
    // only the known guide and account cohort, never the token itself.
    const guides = {
      "/blog/uscpa-eligibility-cost/": {campaign:"owned_threads_otonano_reset", topic:"uscpa-eligibility-cost"},
      "/blog/legal-english-contract-terms/": {campaign:"owned_threads_velvetrain8", topic:"legal-english-contract-terms"}
    };
    if (Object.prototype.hasOwnProperty.call(guides, source)) {
      const guide = guides[source];
      if (query.get("utm_campaign") !== guide.campaign ||
          !/^[a-z0-9_-]{1,80}\.[a-z0-9_-]{1,80}$/i.test(query.get("utm_content"))) return null;
      return {referral_source:"threads", referral_kind:"guide", referral_topic:guide.topic, referral_variant:"owned"};
    }
    let kind, topic, item;
    const words = /^\/(vocab|training)\/([a-z0-9-]+)\/$/.exec(source);
    const reading = /^\/reading\/(\d{1,9})\/$/.exec(source);
    if (words) {
      kind = words[1];
      topic = words[2];
      if (kind === "vocab" && !["uscpa", "legal"].includes(topic)) return null;
      if (kind === "training" && !["news", "drama", "phrasal", "idioms", "eiken-pre1"].includes(topic)) return null;
    } else if (reading) {
      kind = "reading";
      topic = "reading";
      item = reading[1];
    } else return null;
    if (query.get("utm_campaign") !== "kokeniwa_en_" + kind + "_" + topic) return null;
    const content = /^(legacy|control|hook|quiz)-(w?\d{1,9})$/.exec(query.get("utm_content"));
    if (!content) return null;
    const variant = content[1], token = content[2];
    if (kind === "reading" && (variant !== "legacy" || token !== item)) return null;
    if (kind !== "reading" && !/^w\d{1,9}$/.test(token)) return null;
    if (kind === "vocab" && variant !== "legacy") return null;
    if (kind === "training" && topic !== "idioms" && !["legacy", "control"].includes(variant)) return null;
    return {referral_source: "threads", referral_kind: kind, referral_topic: topic, referral_variant: variant};
  }
  // Keep only the validated labels for a short time in this tab, so that
  // navigation to a guide or book page does not lose the landing cohort.
  function storedCohort(value) {
    if (!value || value.referral_source !== "threads") return null;
    const kind = value.referral_kind, topic = value.referral_topic, variant = value.referral_variant;
    const topics = {
      vocab: ["uscpa", "legal"],
      training: ["news", "drama", "phrasal", "idioms", "eiken-pre1"],
      reading: ["reading"],
      guide: ["uscpa-eligibility-cost", "legal-english-contract-terms"]
    };
    if (typeof kind !== "string" || !Object.prototype.hasOwnProperty.call(topics, kind) ||
        !topics[kind].includes(topic)) return null;
    const variants = kind === "guide" ? ["owned"] : kind !== "training" ? ["legacy"] :
      topic === "idioms" ? ["legacy", "control", "hook", "quiz"] : ["legacy", "control"];
    if (!variants.includes(variant)) return null;
    return {referral_source:"threads", referral_kind:kind, referral_topic:topic, referral_variant:variant};
  }
  function visitCohort(source, search, referrer, origin, storage, now) {
    const direct = referralCohort(source, search);
    const key = "kokeniwa_threads_cohort_v1";
    try {
      if (direct) {
        if (storage) storage.setItem(key, JSON.stringify({at:now, cohort:direct}));
        return direct;
      }
      if (!storage) return null;
      let internal = false;
      try { internal = !!referrer && new URL(referrer).origin === origin; } catch (_) {}
      const tagged = [...new URLSearchParams(search).keys()].some(k => /^utm_/i.test(k));
      if (!publicPath(source) || !internal || tagged) {
        storage.removeItem(key);
        return null;
      }
      const saved = JSON.parse(storage.getItem(key) || "null");
      const cohort = storedCohort(saved && saved.cohort);
      if (!cohort || !Number.isFinite(saved.at) || now < saved.at || now - saved.at >= 30 * 60 * 1000) {
        storage.removeItem(key);
        return null;
      }
      return cohort;
    } catch (_) {
      if (storage) { try { storage.removeItem(key); } catch (_) {} }
      return direct;
    }
  }
  function classify(source, href, origin, placement, bookPlacement) {
    if (!publicPath(source)) return null;
    let url;
    try {url=new URL(href,new URL(source,origin));} catch (_) {return null;}
    if(url.origin===origin){
      if(["/blog/accounting-english-basics/","/vocab/uscpa/"].includes(source) && url.pathname==="/blog/uscpa-eligibility-cost/")
        return {name:"uscpa_guide_open",params:{source_section:category(source),source_path:source}};
      if(url.pathname==="/books/" && /^#book-(uscpa|legal)$/.test(url.hash) && source!=="/books/")
        return {name:"book_detail_open",params:{source_section:category(source),source_path:source,destination:"/books/"+url.hash.slice(1)}};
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
      if (match) {
        const bookId = match[1].toUpperCase();
        const tags = url.searchParams.getAll("tag");
        const affiliateStatus = tags.length > 1 ? "ambiguous_tag" :
          !tags[0] ? "untagged" :
          tags[0] === "kokeniwa-22" && /^(?:www\.)?amazon\.co\.jp$/.test(url.hostname) ? "site_tag" : "other_tag";
        const params = {source_section:category(source),source_path:source,book_id:bookId,
          marketplace:url.hostname,affiliate_status:affiliateStatus};
        const placements = {
          "accounting-article":{source:"/blog/accounting-english-basics/",book:"uscpa",id:"B0HBJ6BKVZ"},
          "uscpa-vocab":{source:"/vocab/uscpa/",book:"uscpa",id:"B0HBJ6BKVZ"},
          "eligibility-guide":{source:"/blog/uscpa-eligibility-cost/",book:"uscpa",id:"B0HBJ6BKVZ"},
          "legal-vocab":{source:"/vocab/legal/",book:"legal",id:"B0GYRD22QP"},
          "legal-contract-article":{source:"/blog/legal-english-contract-terms/",book:"legal",id:"B0GYRD22QP"},
          "legal-first-steps-article":{source:"/blog/legal-english-first-steps/",book:"legal",id:"B0GYRD22QP"}
        };
        const expected = bookPlacement && Object.prototype.hasOwnProperty.call(placements, bookPlacement.placement)
          ? placements[bookPlacement.placement] : null;
        if (affiliateStatus === "site_tag" && expected && expected.id === bookId &&
            expected.book === bookPlacement.book && expected.source === source) {
          params.placement = bookPlacement.placement;
        }
        return {name:"book_store_click",params};
      }
    }
    if(source==="/blog/uscpa-eligibility-cost/" && url.protocol==="https:"){
      const sources = {
        "https://www.abitus.co.jp/uscpa/entry/tuition/":"abitus_uscpa",
        "https://www.abitus.co.jp/information/uscpa/general_cb.html":"abitus_uscpa_campaign",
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
  const api={classify,publicPath,referralCohort,visitCohort};
  if(typeof module==="object"&&module.exports){module.exports=api;return;}
  const doc=root.document;
  if(!doc||root.KokeniwaAnalyticsEnabled!==true||typeof root.gtag!=="function")return;
  const source=root.location.pathname;
  let storage;
  try { storage=root.sessionStorage; } catch (_) {}
  const cohort=visitCohort(source,root.location.search,doc.referrer,root.location.origin,storage,Date.now());
  if(!publicPath(source))return;
  const main=doc.getElementById("main");
  if(!main)return;
  function track(event){
    const a=event.target&&event.target.closest&&event.target.closest("a[href]");
    if(!a||!main.contains(a)||event.defaultPrevented)return;
    const section=a.closest("[data-course-placement]");
    const bookPlacement = a.dataset && {
      book:a.dataset.affiliateBook, placement:a.dataset.affiliatePlacement
    };
    const hit=classify(source,a.href,root.location.origin,section&&section.dataset.coursePlacement,bookPlacement);
    if(hit) {
      const params={...hit.params,page_location:root.location.origin+source,transport_type:"beacon"};
      if(cohort && ["book_store_click","course_ad_click","course_source_click","book_detail_open","uscpa_guide_open"].includes(hit.name))
        Object.assign(params,cohort);
      root.gtag("event",hit.name,params);
      // A separate GA4 event makes the site-tagged subset visible without
      // requiring a custom dimension. It measures a click, never a sale.
      if (hit.name === "book_store_click" && hit.params.affiliate_status === "site_tag")
        root.gtag("event","book_affiliate_click",params);
    }
  }
  main.addEventListener("click",track);
  main.addEventListener("auxclick",e=>{if(e.button===1)track(e);});
})(typeof globalThis==="object"?globalThis:this);
