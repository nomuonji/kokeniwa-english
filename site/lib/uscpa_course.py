"""Render only a site-approved, unmodified AccessTrade text creative for USCPA."""
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

OFFER_FILE = Path(__file__).resolve().parents[2] / "data" / "uscpa_abitus_ad.json"
PROGRAM_ID = "548908"


def _tracking_key(value, path):
    try:
        url = urlsplit(value)
        if (url.scheme != "https" or url.netloc != "h.accesstrade.net"
                or url.path != path or url.fragment):
            return None
        keys = parse_qs(url.query).get("rk", [])
        if len(keys) == 1 and keys[0] and keys[0].isascii() and keys[0].isalnum():
            return keys[0]
    except (TypeError, ValueError):
        pass
    return None


class _TextCreative(HTMLParser):
    """Accept a text link and its optional tracking pixel, preserving vendor markup."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.valid = True
        self.in_link = False
        self.links = []
        self.pixels = []
        self.label = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if len(a) != len(attrs) or any(v is None for v in a.values()):
            self.valid = False
            return
        if tag == "a":
            if self.in_link or set(a) - {"href", "rel", "target", "title"}:
                self.valid = False
                return
            key = _tracking_key(a.get("href", ""), "/sp/cc")
            if not key or a.get("target", "_blank") not in {"_blank", "_self"}:
                self.valid = False
                return
            self.links.append(key)
            self.in_link = True
        elif tag == "img":
            if self.in_link or set(a) - {"src", "alt", "width", "height", "border"}:
                self.valid = False
                return
            key = _tracking_key(a.get("src", ""), "/sp/rr")
            if not key or any(a.get(k, "1") not in {"0", "1"} for k in ("width", "height", "border")):
                self.valid = False
                return
            self.pixels.append(key)
        else:
            self.valid = False

    def handle_startendtag(self, tag, attrs):
        if tag != "img":
            self.valid = False
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag != "a" or not self.in_link:
            self.valid = False
        else:
            self.in_link = False

    def handle_data(self, data):
        if self.in_link:
            self.label.append(data)
        elif data.strip():
            self.valid = False

    def handle_comment(self, data):
        self.valid = False

    def handle_decl(self, decl):
        self.valid = False

    def handle_pi(self, data):
        self.valid = False

    def unknown_decl(self, data):
        self.valid = False


def approved_creative(offer, base_url):
    """Approval and creative must have been checked for this specific site in the ASP."""
    if not isinstance(offer, dict):
        return ""
    site_url = offer.get("site_url")
    if (offer.get("provider") != "accesstrade" or offer.get("status") != "approved"
            or offer.get("program_id") != PROGRAM_ID or not isinstance(site_url, str)
            or not isinstance(base_url, str) or site_url.rstrip("/") != base_url.rstrip("/")):
        return ""
    try:
        date.fromisoformat(offer.get("verified_on", ""))
    except (TypeError, ValueError):
        return ""
    code = offer.get("link_code", "")
    if not isinstance(code, str) or len(code) > 4096:
        return ""
    parser = _TextCreative()
    try:
        parser.feed(code)
        parser.close()
    except (ValueError, AssertionError):
        return ""
    if (not parser.valid or parser.in_link or len(parser.links) != 1
            or len(parser.pixels) > 1 or any(k != parser.links[0] for k in parser.pixels)
            or not "".join(parser.label).strip()):
        return ""
    return code


def course_ad_html(offer, base_url, placement="accounting-article"):
    copy = {
        "accounting-article": "単語の復習を続けても学習計画や受験手続きに不安がある場合は、講座の説明会で受講範囲、費用の内訳、出願支援の対象を確認してください。",
        "eligibility-guide": "講座を検討する場合は、追加単位の費用、出願支援の範囲、受講期限を説明会で確認してください。",
    }
    if placement not in copy:
        raise ValueError("Unknown USCPA course placement")
    code = approved_creative(offer, base_url)
    if not code:
        return ""
    return f"""
<aside class="note-box" aria-label="USCPA講座の広告" data-course-placement="{placement}">
  <p class="affiliate-note">広告</p>
  <h2>USCPA講座を検討している方へ</h2>
  <p>{copy[placement]}</p>
  <p>{code}</p>
</aside>
"""


def uscpa_course_ad(base_url, placement="accounting-article"):
    try:
        offer = json.loads(OFFER_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return course_ad_html(offer, base_url, placement)
