"""Inspect the actual built public article; never bundle Kindle/data/download assets."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import shutil, json, re, hashlib
D=Path("dist"); P=Path("/tmp/cursive-entry-review")
page=D/"blog/cursive-connections/index.html"
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.assets=set();self.details=[];self.images=[];self.robots=[];self.canon=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="details": self.details.append(a)
        if tag=="img": self.images.append(a)
        if tag=="meta" and a.get("name")=="robots": self.robots.append(a.get("content",""))
        if tag=="link" and a.get("rel")=="canonical":self.canon.append(a.get("href",""))
        for key in ("src","href"):
            v=urlsplit(a.get(key,""))
            if not v.netloc and v.path.startswith("/static/"):self.assets.add(v.path.lstrip("/"))
p=Parser();p.feed(page.read_text())
assert len(p.details)==2 and all("open" not in x for x in p.details),"Answers must start closed"
assert all("noindex" not in x for x in p.robots),"Candidate search entry must be indexable if approved"
assert len(p.canon)==1 and p.canon[0].endswith("/blog/cursive-connections/"),"Canonical mismatch"
for word in ("it","in"):
    assert any(x.get("src")=="/static/cursive-lab/"+word+".svg" and x.get("alt") for x in p.images)
    assert (D/"static/cursive-lab"/(word+".svg")).read_bytes()==(Path("site/static/cursive-lab")/(word+".svg")).read_bytes()
sitemap=(D/"sitemap.xml").read_text()
assert "/blog/cursive-connections/</loc>" in sitemap
assert not re.search(r"<loc>[^<]*/kindle/",sitemap),"Kindle noindex boundary changed"
for path in [str(page.relative_to(D)),*sorted(p.assets)]:
    assert not path.startswith(("static/data/","downloads/","kindle/"))
    source=D/path
    if not source.is_file(): continue
    target=P/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
(P/"receipt.json").write_text(json.dumps({"articleSha256":hashlib.sha256(page.read_bytes()).hexdigest(),"assets":sorted(p.assets),"details":len(p.details),"canonical":p.canon[0],"kindleSitemapExcluded":True},ensure_ascii=False,indent=2))
print("Cursive entry: generated page, independent SVG bytes, closed answers, canonical, sitemap and Kindle exclusion PASS")
