"""Render opt-in SEO article covers from metadata before static build."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib.md import parse_front_matter

FONT_DIR = Path("/usr/share/fonts/opentype/noto")
FONTS = {"regular":"NotoSansCJK-Regular.ttc","bold":"NotoSansCJK-Bold.ttc","serif":"NotoSerifCJK-Bold.ttc"}
INK,PAPER,MOSS,BORDER,CLAY,FOREST="#21392D","#F5F3E9","#D8E6CC","#B9C5AC","#E9DCC7","#395B45"
OUT = ROOT / "site/static/og/blog"

def fitted(draw, xy, value, size, width, kind="regular", color=INK, minimum=18):
    if not isinstance(value,str) or not value.strip() or "\n" in value:
        raise ValueError("Cover labels must be nonempty single-line strings")
    while size >= minimum:
        f=ImageFont.truetype(str(FONT_DIR/FONTS[kind]),size,index=0)
        if draw.textlength(value,font=f)<=width:
            draw.text(xy,value,font=f,fill=color)
            return
        size-=1
    raise ValueError(f"Cover label does not fit: {value}")

def render(slug,spec,brand,domain):
    if len(spec["panels"])!=3 or any(len(p)!=2 for p in spec["panels"]):
        raise ValueError(f"{slug}: exactly three two-line panels required")
    im=Image.new("RGB",(1200,630),PAPER)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((26,26,1174,604),radius=22,outline=BORDER,width=2)
    d.rectangle((48,50,52,580),fill=FOREST)
    fitted(d,(77,54),brand.upper()+"   /   FIELD NOTES",25,1040,"bold",FOREST)
    d.line((77,102,1120,102),fill=BORDER,width=2)
    fitted(d,(77,132),spec["headline"],80,600,"serif",minimum=38)
    fitted(d,(77,239),spec["subheadline"],43,600,"bold",minimum=27)
    fitted(d,(79,311),spec["line1"],28,600,color=FOREST)
    fitted(d,(79,359),spec["line2"],29,600,color=FOREST)
    for i,(tag,caption) in enumerate(spec["panels"]):
        y=126+i*130
        d.rounded_rectangle((706,y,1125,y+111),radius=15,fill=CLAY if i==1 else MOSS)
        fitted(d,(729,y+9),tag,30,380,"bold",minimum=21)
        fitted(d,(730,y+55),caption,28,380,color=FOREST,minimum=20)
    d.line((77,529,1120,529),fill=BORDER,width=2)
    fitted(d,(77,547),spec["footer"]+"  /  "+domain,24,1040,"bold",FOREST)
    OUT.mkdir(parents=True,exist_ok=True)
    im.save(OUT/(slug+".png"),optimize=True)
    im.resize((640,336),Image.Resampling.LANCZOS).save(OUT/(slug+"-card.webp"),quality=88,method=6)
    print(f"Rendered dedicated article cover: {slug}")

def main():
    cfg=json.loads((ROOT/"site_config.json").read_text(encoding="utf-8"))
    for path in sorted((ROOT/"content/blog").glob("*.md")):
        meta,_=parse_front_matter(path.read_text(encoding="utf-8"))
        if meta.get("draft")=="true" or "seo_cover" not in meta:
            continue
        render(path.stem,json.loads(meta["seo_cover"]),cfg["site_name"],cfg["base_url"].split("://",1)[-1].rstrip("/"))

if __name__=="__main__":
    main()
