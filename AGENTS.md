# Repository instructions

## SEO article ownership

Before proposing, creating, or retargeting SEO content, read `docs/seo/keyword-stock.md`, search all existing `content/blog/` sources and other public routes, and compare search intent across keyword groups. `covered` means reuse the canonical page; `review` requires source/intent comparison before deciding; `unassigned` is not permission to create a page. Keep one canonical destination per intent. When a new SEO article is genuinely warranted, update its keyword row(s) to `covered` and link its canonical URL in the same commit or PR, recording the distinct intent in the change description. Remove an obsolete legacy exception if applicable. New non-SEO articles require an explicit per-file exception with a reason in the stock. Retain search-volume evidence and respect Kindle/noindex restrictions. Run the existing build and `python tests/audit_public_site.py` before completion.
