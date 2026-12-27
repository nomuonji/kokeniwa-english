# Repository instructions

## SEO article ownership

Before proposing, creating, or retargeting SEO content, read `docs/seo/keyword-stock.md`, search all existing `content/blog/` sources and other public routes, and compare search intent across keyword groups. `covered` means reuse the canonical page; `review` requires source/intent comparison before deciding; `unassigned` is not permission to create a page. Keep one canonical destination per intent. When a new SEO article is genuinely warranted, update its keyword row(s) to `covered` and link its canonical URL in the same commit or PR, recording the distinct intent in the change description. Remove an obsolete legacy exception if applicable. New non-SEO articles require an explicit per-file exception with a reason in the stock. Retain search-volume evidence and respect Kindle/noindex restrictions. Run the existing build and `python tests/audit_public_site.py` before completion.


## Search Console indexing requests

Request indexing only for a published, indexable canonical URL after reviewing its actual content against the search intent and existing pages. Check that it gives a useful, distinct answer with concrete examples or exercises where appropriate, that factual references and links are accurate, and that the live page returns successfully with the intended canonical. Record the URL and the reason for the decision in the work record. If the answer is thin, repetitive, unsupported, or uncertain, improve it and review again before requesting indexing. Do not request indexing in bulk, solely because a URL is in the sitemap, or for noindex and Kindle-only pages. A request queues a crawl and does not guarantee indexing.
