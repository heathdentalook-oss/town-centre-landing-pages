# Town Centre Dental: ad landing pages

Google Ads and Meta landing pages for Town Centre Dental (3100 Ridgeway Drive, Mississauga). The website itself is the WordPress site on SiteGround; this folder holds only the ad pages.

| Folder | What it is |
|---|---|
| `1-website/` | The public files: `lp/google/` (6 Google Ads pages and their thank-you page), `lp/meta/` (3 Meta pages and their thank-you page), `assets/` and `media/`. Pages load `/assets/` and `/media/` from the site root. |
| `source/` | The generator. `content.py` holds the clinic facts, `pages_campaigns.py` the page text, `static/assets/layout.css` the Town Centre look. |

Rebuild after any change: `python3 source/rebuild.py` (ends with 0 errors). Never edit the HTML in `1-website/` by hand.

Before launch: point the privacy, terms and insurance links in `source/content.py` (`MAIN_SITE`) at the live domain, add the GTM container, and connect the forms (developers).
