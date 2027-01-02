"""Amazon Associates links and contextual book guidance."""
from html import escape

ASSOCIATE_TAG = "kokeniwa-22"
KU_LANDING = "https://www.amazon.co.jp/kindle-dbs/hz/subscribe/ku"
USCPA_ASIN = "B0HBJ6BKVZ"
LEGAL_ASIN = "B0GYRD22QP"
_AFFILIATE_NOTICE = (
    '<p class="affiliate-note">※ 当サイトは Amazon.co.jp アソシエイトとして、'
    '適格販売により収入を得ています。</p>'
)


def with_tag(url):
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}tag={ASSOCIATE_TAG}"


def amazon_url(asin):
    return with_tag(f"https://www.amazon.co.jp/dp/{asin}")


def uscpa_book_cta(placement):
    """Only call on the USCPA article and vocabulary trainer."""
    if placement not in ("accounting-article", "uscpa-vocab", "eligibility-guide"):
        raise ValueError("Unknown USCPA placement")
    url = escape(amazon_url(USCPA_ASIN), quote=True)
    if placement == "eligibility-guide":
        description = ("受験準備で会計英語の例文も続けて読みたい方へ。"
                       "無料カードを試したうえで、KokeniwaのKindle版"
                       "『USCPA頻出英単語1000』の科目別単語・例文・和訳を"
                       "まとめて復習するか、収録内容を確認できます。")
    else:
        description = ("無料カードで意味を確認したあと、例文と和訳をまとめて読みたい方へ。"
                       "KokeniwaのKindle版『USCPA頻出英単語1000』には科目別の単語と例文を収録しています。")
    return f"""
<section class="note-box" aria-label="USCPA英単語の教材">
  <strong>USCPA英単語を例文と対訳で復習する</strong>
  <p>{description}</p>
  <p><a class="follow-btn" href="{url}" rel="sponsored noopener" target="_blank"
        data-affiliate-placement="{placement}" data-affiliate-book="uscpa">Amazonで教材を見る ↗</a>
     <a href="/books/#book-uscpa">収録内容・読者特典を確認する →</a></p>
  {_AFFILIATE_NOTICE}
</section>
"""


def legal_book_cta(placement):
    """Show the matching legal vocabulary book only on related learning pages."""
    if placement not in ("legal-vocab", "legal-contract-article", "legal-first-steps-article"):
        raise ValueError("Unknown legal placement")
    url = escape(amazon_url(LEGAL_ASIN), quote=True)
    return f"""
<section class="note-box" aria-label="法律英単語の教材">
  <strong>法律英単語を例文と対訳で復習する</strong>
  <p>契約や会社法など10分野の英単語を例文で確認したい方へ。KokeniwaのKindle版『法律英単語1000』に定訳と例文の和訳を収録しています。</p>
  <p><a class="follow-btn" href="{url}" rel="sponsored noopener" target="_blank"
        data-affiliate-placement="{placement}" data-affiliate-book="legal">Amazonで教材を見る ↗</a>
     <a href="/books/#book-legal">収録内容・読者特典を確認する →</a></p>
  {_AFFILIATE_NOTICE}
</section>
"""
