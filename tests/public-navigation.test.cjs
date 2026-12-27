const assert=require("node:assert/strict");
const {classify,publicPath}=require("../site/static/public-navigation.js");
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
assert.ok(!JSON.stringify(guide).includes("secret"));
for(const [url,id] of [
 ["https://www.abitus.co.jp/uscpa/entry/tuition/?private=secret","abitus_uscpa"],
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
