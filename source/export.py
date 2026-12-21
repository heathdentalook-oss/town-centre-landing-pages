"""Sort the flat build into the repo folders and fix every link.

Usage: python3 export.py FLAT_BUILD STATIC_FOLDER REPO_ROOT   (normally run through rebuild.py)

  1-website/                 everything public, and the only folder SiteGround serves:
                             website pages at the live site's folder addresses (about/, services/general-dentistry/dental-crowns/ ...),
                             the Meta and Google landing pages + thank-you page in lp/ (Google Ads pages in lp/google/, Meta in lp/meta/),
                             404.html, sitemap.xml and robots.txt
  on-hold/                   pages waiting for approval (content.HELD): same layout as 1-website/, not served
  3-booking-and-messaging/   booking-and-text-journey.html (the .md files there are hand-written)

Links between pages are clean folder addresses from the site root, like /services/general-dentistry/dental-crowns/
(Nabeel's audit, 14 Dec 2026: never index.html). Photos and scripts are linked the same way (/media/..., /assets/...).
1-website gets assets/ and media/ with only the files its pages (and the pages on hold) use. Files come from source/static/.
"""
from common import public_code
import hashlib, os, re, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CLINIC, HELD, GENERAL, COSMETIC, OLD_PAGES

FLAT, SRC, REPO = (os.path.abspath(a) for a in sys.argv[1:4])
SITE = CLINIC["site"].rstrip("/") + "/"   # the live domain, from content.py
SERVED = {"1-website", "on-hold"}

MAP = {}
for f in sorted(os.listdir(FLAT)):
    if not f.endswith(".html"):
        continue
    m = re.search(r'<link rel="canonical" href="([^"]*)"', open(os.path.join(FLAT, f), encoding="utf-8").read())
    if m and m.group(1).startswith(SITE):
        path = m.group(1)[len(SITE):]
        MAP[f] = ("on-hold/" if "/" + path in HELD else "1-website/") + path + "index.html"
MAP.update({
    "ad-emergency.html": "1-website/lp/emergency.html", "ad-whitening.html": "1-website/lp/whitening.html",
    "ad-implants.html": "1-website/lp/implants.html", "ad-new-patients.html": "1-website/lp/new-patients.html",
    "ad-thanks.html": "1-website/lp/thank-you.html", "404.html": "1-website/404.html",
    "journey.html": "3-booking-and-messaging/booking-and-text-journey.html",
})
# Google Ads and Meta campaign pages (pages_campaigns.py): g-<name> -> lp/google/<name>, m-<name> -> lp/meta/<name>
for f in os.listdir(FLAT):
    m = re.match(r"([gm])-(.+\.html)$", f)
    if m:
        MAP[f] = "1-website/lp/" + {"g": "google", "m": "meta"}[m.group(1)] + "/" + m.group(2)
missing = [f for f in os.listdir(FLAT) if f.endswith(".html") and f not in MAP]
if missing:
    sys.exit(f"No folder for these pages (give them a canonical path or add them to MAP in export.py): {missing}")

REF = re.compile(r'(?<=["\'(])/?((?:assets|media)/[A-Za-z0-9_./-]+|[A-Za-z0-9_-]+\.html)(?=[#?"\')])')
copies, unknown = set(), set()
_fp = {}
def fingerprint(ref):
    if ref not in _fp:
        _fp[ref] = hashlib.sha256(open(os.path.join(SRC, ref), "rb").read()).hexdigest()[:8]
    return _fp[ref]

def url(target):
    """1-website/about/index.html -> /about/ ; 1-website/lp/emergency.html -> /lp/emergency.html
    Styles and scripts get ?v=<fingerprint>: when a file changes its address changes, so nobody keeps seeing the old design
    from their browser's memory after an update (16 Dec 2026: text looked glued to the pictures on an updated site)."""
    p = target.split("/", 1)[1]
    if p.endswith((".css", ".js")) and target.startswith("1-website/assets/"):
        return f"/{p}?v={fingerprint(p)}"
    return "/" + (p[:-len("index.html")] if p.endswith("index.html") else p)

MAP = {k: v for k, v in MAP.items() if os.path.exists(os.path.join(FLAT, k))}   # ad pages only: drop the website entries
for f in sorted(MAP):
    new = MAP[f]
    top, nd = new.split("/")[0], os.path.dirname(new)
    html = open(os.path.join(FLAT, f), encoding="utf-8").read()
    def sub(m):
        ref = m.group(1)
        if ref.endswith(".html"):
            t = MAP.get(ref)
            if t is None:
                unknown.add(ref); return m.group(0)
            if t.split("/")[0] == "on-hold" and top != "on-hold":
                sys.exit(f"{f} links to {ref}, which is on hold. Link to its stand-in page instead (content.HELD).")
        else:
            copies.add(ref)
            t = "1-website/" + ref
        if top in SERVED:
            return url(t)
        return os.path.relpath(t, nd)      # the journey page is opened from the repo, so its links stay relative
    dest = os.path.join(REPO, new)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(REF.sub(sub, html))

for ref in sorted(copies):
    src = os.path.join(SRC, ref)
    if not os.path.exists(src):
        sys.exit(f"Missing file: source/static/{ref}. Add it to source/static/{os.path.dirname(ref)}/")
    dest = os.path.join(REPO, "1-website", ref)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if ref.endswith((".css", ".js")):
        open(dest, "w", encoding="utf-8").write(public_code(open(src, encoding="utf-8").read()))
    else:
        shutil.copy2(src, dest)

# Town Centre: ad pages only. No sitemap.xml, robots.txt or .htaccess here: the WordPress site owns those at the root.
live = []
print(len(MAP), "pages placed,", len(copies), "asset and media files copied,", len(live), "pages in sitemap.xml")
if unknown:
    print("Links left as they are (not Town Centre pages):", sorted(unknown))
