const assert=require("node:assert/strict");
const {classify,publicPath,referralCohort}=require("../site/static/public-navigation.js");
const origin="https://example.test";
assert.equal(classify("/blog/test/","/vocab/n2/?search=private#x",origin).name,"practice_open");
assert.equal(classify("/blog/test/","/vocab/n2/?search=private#x",origin).params.destination,"/vocab/n2/");
assert.equal(classify("/blog/test/","/books/",origin).name,"book_detail_open");
assert.equal(classify("/books/","#book-reading",origin).params.destination,"/books/book-reading");
const store=classify("/books/","https://www.amazon.co.jp/dp/B0H8WJ25GS?tag=private",origin);
assert.equal(store.name,"book_store_click");
assert.equal(store.params.book_id,"B0H8WJ25GS");
assert.ok(!JSON.stringify(store).includes("private"));
for(const path of ["/kindle/bonus/","/vocab/adult/","/downloads/","/my-study/"]) {
 assert.equal(publicPath(path),false);
 assert.equal(classify(path,"/books/",origin),null);
 assert.equal(classify("/",""+path,origin),null);
}
assert.equal(classify("/","https://amazon.com.evil.test/dp/B0H8WJ25GS",origin),null);
assert.equal(classify("/library/","/library/?q=private",origin),null);
assert.equal(classify("/blog/test/","#section-1",origin),null);
const ad="https://h.accesstrade.net/sp/cc?rk=PrivateTrackingKey";
const click=classify("/blog/uscpa-eligibility-cost/",ad,origin,"eligibility-guide");
assert.equal(click.name,"course_ad_click");
assert.equal(click.params.placement,"eligibility-guide");
assert.ok(!JSON.stringify(click).includes("PrivateTrackingKey"));
assert.equal(classify("/blog/uscpa-eligibility-cost/",ad,origin,"accounting-article"),null);
assert.equal(classify("/blog/uscpa-eligibility-cost/",ad.replace(".net/",".net.evil.test/"),origin,"eligibility-guide"),null);
assert.equal(classify("/blog/uscpa-eligibility-cost/",ad,origin),null);
const guide=classify("/blog/accounting-english-basics/","/blog/uscpa-eligibility-cost/?private=secret",origin);
assert.equal(guide.name,"uscpa_guide_open");
const vocabGuide=classify("/vocab/uscpa/","/blog/uscpa-eligibility-cost/?private=secret",origin);
assert.equal(vocabGuide.name,"uscpa_guide_open");
assert.equal(vocabGuide.params.source_section,"vocab");
assert.ok(!JSON.stringify(vocabGuide).includes("secret"));
assert.equal(classify("/vocab/legal/","/blog/uscpa-eligibility-cost/",origin),null);
assert.ok(!JSON.stringify(guide).includes("secret"));
for(const [url,id] of [
 ["https://www.abitus.co.jp/uscpa/entry/tuition/?private=secret","abitus_uscpa"],
 ["https://www.abitus.co.jp/information/uscpa/general_cb.html?private=secret","abitus_uscpa_campaign"],
 ["https://cpa-net.jp/course/uscpa/info/uscpa_courseoutline/","cpa_uscpa"]
]){
 const hit=classify("/blog/uscpa-eligibility-cost/",url,origin);
 assert.equal(hit.name,"course_source_click");
 assert.equal(hit.params.offer_id,id);
 assert.ok(!JSON.stringify(hit).includes("secret"));
 assert.equal(classify("/blog/other/",url,origin),null);
}
assert.equal(classify("/blog/uscpa-eligibility-cost/","https://www.abitus.co.jp.evil.test/uscpa/entry/tuition/",origin),null);
// Preserve the USCPA book identity when linking from a learning page.
for(const source of ["/blog/accounting-english-basics/","/vocab/uscpa/"]) {
  const hit=classify(source,"/books/#book-uscpa",origin);
  assert.deepEqual(hit,{name:"book_detail_open",params:{
    source_section:source.split("/")[1],source_path:source,destination:"/books/book-uscpa"
  }});
  const withQuery=classify(source,"/books/?private=secret#book-uscpa",origin);
  assert.deepEqual(withQuery,hit);
  assert.ok(!JSON.stringify(withQuery).includes("secret"));
}
assert.equal(classify("/books/","#book-uscpa",origin).params.destination,"/books/book-uscpa");
assert.equal(classify("/blog/accounting-english-basics/","/books/#book-unknown",origin).params.destination,"/books/");
console.log("Public navigation events: route safety, product identity and query exclusion OK");


// Distinguish a site-tagged link from ordinary store navigation without sending the tag.
const bookUrl = "https://www.amazon.co.jp/dp/B0HBJ6BKVZ";
const bookSource = "/blog/uscpa-eligibility-cost/";
const bookMeta = {book:"uscpa", placement:"eligibility-guide"};
const tagged = classify(bookSource, bookUrl + "?tag=kokeniwa-22&private=secret", origin, null, bookMeta);
assert.equal(tagged.params.affiliate_status, "site_tag");
assert.equal(tagged.params.placement, "eligibility-guide");
assert.ok(!JSON.stringify(tagged).includes("kokeniwa-22"));
assert.ok(!JSON.stringify(tagged).includes("secret"));
assert.equal(classify(bookSource, bookUrl, origin, null, bookMeta).params.affiliate_status, "untagged");
assert.equal(classify(bookSource, bookUrl + "?tag=another", origin, null, bookMeta).params.affiliate_status, "other_tag");
assert.equal(classify(bookSource, bookUrl + "?tag=kokeniwa-22&tag=another", origin, null, bookMeta).params.affiliate_status, "ambiguous_tag");
assert.equal(classify(bookSource, bookUrl + "?tag=kokeniwa-22", origin, null, {book:"uscpa",placement:"uscpa-vocab"}).params.placement, undefined);
assert.equal(classify(bookSource, bookUrl.replace("co.jp","com") + "?tag=kokeniwa-22", origin, null, bookMeta).params.affiliate_status, "other_tag");
assert.equal(classify(bookSource, bookUrl.replace("B0HBJ6BKVZ","B0H8WJ25GS") + "?tag=kokeniwa-22", origin, null, bookMeta).params.placement, undefined);

// Compare only known campaign cohorts, without recording raw query or item IDs.
const social = "?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_vocab_uscpa&utm_content=legacy-w42";
assert.deepEqual(referralCohort("/vocab/uscpa/", social), {
  referral_source:"threads", referral_kind:"vocab", referral_topic:"uscpa", referral_variant:"legacy"
});
assert.deepEqual(referralCohort("/training/idioms/",
  "?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_training_idioms&utm_content=quiz-w12"), {
  referral_source:"threads", referral_kind:"training", referral_topic:"idioms", referral_variant:"quiz"
});
assert.deepEqual(referralCohort("/reading/13/",
  "?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_reading_reading&utm_content=legacy-13"), {
  referral_source:"threads", referral_kind:"reading", referral_topic:"reading", referral_variant:"legacy"
});
for (const [path, query] of [
  ["/vocab/uscpa/", ""],
  ["/vocab/legal/", social],
  ["/vocab/uscpa/", social.replace("threads", "other")],
  ["/vocab/uscpa/", social + "&utm_source=threads"],
  ["/vocab/uscpa/", social.replace("legacy-w42", "quiz-w42")],
  ["/vocab/uscpa/", social.replace("legacy-w42", "legacy-email@example.com")],
  ["/reading/12/", "?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_reading_reading&utm_content=legacy-13"],
  ["/training/news/", "?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_training_news&utm_content=quiz-w12"],
  ["/blog/uscpa-eligibility-cost/", social]
]) assert.equal(referralCohort(path, query), null);

const vm = require("node:vm");
const fs = require("node:fs");
const handlers = {}, hits = [];
const anchor = {href:"https://www.amazon.co.jp/dp/B0HBJ6BKVZ?tag=kokeniwa-22&private=secret",
  dataset:{affiliateBook:"uscpa", affiliatePlacement:"uscpa-vocab"}, closest:() => null};
const main = {contains:a => a === anchor, addEventListener:(name, fn) => {handlers[name] = fn;}};
const sandbox = {
  URL, URLSearchParams, KokeniwaAnalyticsEnabled:true,
  location:{origin:"https://en.kokeniwa.net", pathname:"/vocab/uscpa/", search:social+"&private=secret"},
  document:{getElementById:id => id === "main" ? main : null},
  gtag:(...args) => hits.push(JSON.parse(JSON.stringify(args)))
};
vm.runInNewContext(fs.readFileSync(require.resolve("../site/static/public-navigation.js"), "utf8"), sandbox);
handlers.click({target:{closest:() => anchor}, defaultPrevented:false});
assert.equal(hits.length, 2);
assert.equal(hits[0][1], "book_store_click");
assert.equal(hits[1][1], "book_affiliate_click");
assert.deepEqual(hits[1][2], hits[0][2]);
assert.equal(hits[0][2].referral_topic, "uscpa");
assert.equal(hits[0][2].affiliate_status, "site_tag");
assert.equal(hits[0][2].placement, "uscpa-vocab");
assert.equal(hits[0][2].page_location, "https://en.kokeniwa.net/vocab/uscpa/");
for (const secret of ["private", "secret", "w42", "utm_"]) assert.ok(!JSON.stringify(hits).includes(secret));
handlers.auxclick({button:2, target:{closest:() => anchor}});
assert.equal(hits.length, 2);
console.log("Threads revenue cohort attribution and query privacy OK");

const {visitCohort}=require("../site/static/public-navigation.js");
const savedValues=new Map();
const storage={
  setItem:(key,value)=>savedValues.set(key,value),
  getItem:key=>savedValues.get(key)||null,
  removeItem:key=>savedValues.delete(key)
};
const landing="/vocab/uscpa/";
const tags="?utm_source=threads&utm_medium=social&utm_campaign=kokeniwa_en_vocab_uscpa&utm_content=legacy-w42&private=secret";
const expected={referral_source:"threads",referral_kind:"vocab",referral_topic:"uscpa",referral_variant:"legacy"};
assert.deepEqual(visitCohort(landing,tags,"https://www.threads.com/",origin,storage,1000),expected);
assert.ok(![...savedValues.values()].join().includes("secret"));
assert.ok(![...savedValues.values()].join().includes("w42"));
assert.deepEqual(visitCohort("/blog/uscpa-eligibility-cost/","",origin+landing,origin,storage,2000),expected);
assert.deepEqual(visitCohort("/books/","",origin+"/blog/uscpa-eligibility-cost/",origin,storage,3000),expected);
assert.equal(visitCohort("/books/","", "https://other.test/",origin,storage,4000),null);
assert.equal(visitCohort("/books/","",origin+landing,origin,storage,5000),null);
visitCohort(landing,tags,"",origin,storage,1000);
assert.equal(visitCohort("/books/","",origin+landing,origin,storage,1801000),null);
visitCohort(landing,tags,"",origin,storage,1000);
assert.equal(visitCohort("/books/","?utm_source=other",origin+landing,origin,storage,2000),null);
visitCohort(landing,tags,"",origin,storage,1000);
assert.equal(visitCohort("/privacy/","",origin+landing,origin,storage,2000),null);
storage.setItem("kokeniwa_threads_cohort_v1",JSON.stringify({at:1000,cohort:{...expected,referral_topic:"private"}}));
assert.equal(visitCohort("/books/","",origin+landing,origin,storage,2000),null);
storage.setItem("kokeniwa_threads_cohort_v1","{invalid");
assert.equal(visitCohort("/books/","",origin+landing,origin,storage,2000),null);
const denied={setItem(){throw Error("disabled")},getItem(){throw Error("disabled")},removeItem(){throw Error("disabled")}};
assert.deepEqual(visitCohort(landing,tags,"",origin,denied,1000),expected);
assert.equal(visitCohort("/books/","",origin+landing,origin,denied,2000),null);
console.log("Tab-scoped referral journey and expiry OK");

const journeyHits=[];
function openPage(path,search,referrer,href) {
  let onClick;
  const link={href,closest:()=>null};
  const area={contains:a=>a===link,addEventListener:(name,fn)=>{if(name==="click")onClick=fn;}};
  const context={URL,URLSearchParams,sessionStorage:storage,KokeniwaAnalyticsEnabled:true,
    location:{origin,pathname:path,search},document:{referrer,getElementById:()=>area},
    gtag:(...args)=>journeyHits.push(JSON.parse(JSON.stringify(args)))};
  vm.runInNewContext(fs.readFileSync(require.resolve("../site/static/public-navigation.js"),"utf8"),context);
  onClick({target:{closest:()=>link},defaultPrevented:false});
}
savedValues.clear();
openPage(landing,tags,"https://www.threads.com/",origin+"/blog/uscpa-eligibility-cost/");
openPage("/blog/uscpa-eligibility-cost/","",origin+landing,"https://www.abitus.co.jp/uscpa/entry/tuition/?private=secret");
assert.equal(journeyHits.length,2);
assert.equal(journeyHits[0][1],"uscpa_guide_open");
assert.equal(journeyHits[0][2].source_section,"vocab");
assert.equal(journeyHits[0][2].referral_topic,"uscpa");
assert.equal(journeyHits[1][1],"course_source_click");
assert.equal(journeyHits[1][2].referral_topic,"uscpa");
assert.ok(!JSON.stringify(journeyHits).includes("secret"));
console.log("Revenue click after internal navigation OK");

const ownedUs="/blog/uscpa-eligibility-cost/";
const ownedLegal="/blog/legal-english-contract-terms/";
const ownedQuery="?utm_source=threads&utm_medium=social&utm_campaign=owned_threads_otonano_reset&utm_content=run-12.candidate_34";
const legalQuery=ownedQuery.replace("otonano_reset","velvetrain8");
const ownedUsCohort={referral_source:"threads",referral_kind:"guide",referral_topic:"uscpa-eligibility-cost",referral_variant:"owned"};
const ownedLegalCohort={...ownedUsCohort,referral_topic:"legal-english-contract-terms"};
assert.deepEqual(referralCohort(ownedUs,ownedQuery),ownedUsCohort);
assert.deepEqual(referralCohort(ownedLegal,legalQuery),ownedLegalCohort);
for(const [path,query] of [
  [ownedLegal,ownedQuery], [ownedUs,legalQuery],
  [ownedUs,ownedQuery+"&utm_content=run.other"],
  [ownedUs,ownedQuery.replace("run-12.candidate_34","private@example.com")],
  [ownedUs,ownedQuery.replace("threads","other")],
  ["/blog/other/",ownedQuery]
]) assert.equal(referralCohort(path,query),null);
savedValues.clear();
assert.deepEqual(visitCohort(ownedUs,ownedQuery+"&private=secret","https://www.threads.com/",origin,storage,1000),ownedUsCohort);
assert.deepEqual(visitCohort("/books/","",origin+ownedUs,origin,storage,2000),ownedUsCohort);
for(const secret of ["run-12","candidate_34","private","secret"]) assert.ok(![...savedValues.values()].join().includes(secret));
assert.equal(visitCohort("/books/","", "https://other.test/",origin,storage,3000),null);
journeyHits.length=0;
openPage(ownedUs,ownedQuery+"&private=secret","https://www.threads.com/",origin+"/books/#book-uscpa");
assert.equal(journeyHits[0][1],"book_detail_open");
assert.equal(journeyHits[0][2].referral_topic,"uscpa-eligibility-cost");
assert.ok(!JSON.stringify(journeyHits).includes("candidate_34"));
journeyHits.length=0;
openPage(ownedLegal,legalQuery,"https://www.threads.com/",origin+"/books/#book-legal");
openPage("/books/","",origin+ownedLegal,"https://www.amazon.co.jp/dp/B0GYRD22QP?tag=kokeniwa-22");
assert.equal(journeyHits[0][1],"book_detail_open");
assert.equal(journeyHits[1][1],"book_store_click");
assert.equal(journeyHits[1][2].referral_topic,"legal-english-contract-terms");
assert.equal(journeyHits[2][1],"book_affiliate_click");
assert.ok(!JSON.stringify(journeyHits).includes("kokeniwa-22"));
console.log("Owned Threads guide attribution and private token exclusion OK");

// Legal placements must match the product, book and actual source page.
for(const [source,placement] of [
  ["/vocab/legal/","legal-vocab"],
  ["/blog/legal-english-contract-terms/","legal-contract-article"],
  ["/blog/legal-english-first-steps/","legal-first-steps-article"]
]) {
  const url="https://www.amazon.co.jp/dp/B0GYRD22QP?tag=kokeniwa-22";
  const meta={book:"legal",placement};
  assert.equal(classify(source,url,origin,null,meta).params.placement,placement);
  assert.equal(classify(source,url,origin,null,{book:"uscpa",placement}).params.placement,undefined);
  assert.equal(classify(source,url.replace("B0GYRD22QP","B0HBJ6BKVZ"),origin,null,meta).params.placement,undefined);
  assert.equal(classify("/blog/other/",url,origin,null,meta).params.placement,undefined);
  assert.equal(classify(source,"/books/#book-legal",origin).params.destination,"/books/book-legal");
}
