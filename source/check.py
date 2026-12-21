"""Check the built pages before they go to GitHub. Exits with 1 if anything is wrong.

Everything here was once a real mistake on a Dentalook site, found by a reviewer (Nabeel's fix list of 15 Dec 2026 and the
rounds before it). The checks:
  links      every link, picture and file exists; no "#" links that go nowhere; links inside a page land on something
  pages      one title, description, H1 and canonical address each; ad pages kept out of Google; nothing public outside 1-website/
  leftovers  the writer's notes, "(existing tel link)", red lines, [CONFIRM ...], table dash rows, "Demo only", review notes
  facts      one phone number; only the hours in content.OPEN; the top bar names every open day; the dentist line on every page
  forms      name and phone are required; consent boxes start empty; "Send a quick question" always has its form
  headings   step titles are H3
  page code  valid, the breadcrumb trail and the questions are the same as on the page
  rules      the province's advertising rules, with a stricter word list for ad pages (they don't come from the writer's guide)
  updates    styles and scripts carry ?v=..., so browsers load the new ones after an update
Usage: python3 check.py REPO_ROOT   (rebuild.py runs it for you). What a person has to see is in look_check.js (the skill's scripts/).
"""
import html as H, json, os, re, sys

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CLINIC, OPEN, HOURS_LINES, _t
from common import GTM_ID
from content import LATE_DAYS
DAY = r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day"
TIME = r"\d{1,2}(?::\d{2})? ?[ap]m"
BYDAY = {d: (_t(o), _t(c)) if o else None for d, o, c in OPEN}
WEEK = [d for d, _, _ in OPEN]
OPEN_TIMES = {_t(x) for _, o, c in OPEN if o for x in (o, c)}
SITE = CLINIC["site"].rstrip("/")
def full(t):                                 # "9 am" -> "9:00 am"
    return re.sub(r"^(\d{1,2}) ?([ap]m)$", r"\1:00 \2", t)
def said_hours(words):
    """Hours written as a sentence ("Monday and Friday 9:00 am to 5:00 pm", "open late on Tuesdays") that aren't this clinic's."""
    for m in re.finditer(rf"({DAY}(?:(?:, and |, | and | to ){DAY})*):? ({TIME}) (?:to|–|-) ({TIME})", words):
        days = re.findall(DAY, m.group(1))
        if " to " in m.group(1) and len(days) == 2: days = WEEK[WEEK.index(days[0]):WEEK.index(days[1]) + 1]
        for d in days:
            if BYDAY[d] != (full(m.group(2)), full(m.group(3))): yield f"says {m.group(0)!r}, but {d} is {' to '.join(BYDAY[d]) if BYDAY[d] else 'closed'} in OPEN"; break
    for m in re.finditer(rf"open late (?:on )?({DAY})s?(?: and ({DAY})s?)?", words, re.I):
        late = {x.capitalize() for x in m.groups() if x}
        if late != set(LATE_DAYS): yield f"says {m.group(0)!r}, but the late day in OPEN is {' and '.join(LATE_DAYS)}"
STRICT = CLINIC["prov"] in ("ON", "SK")      # no reviews, ratings or testimonials (RCDSO, CDSS); Alberta allows true ones

FOLDERS = ["1-website", "on-hold", "3-booking-and-messaging"]
# On every public page, anywhere
BANNED = ["% off", "Demo only", "index.html", "reply in minutes", "within minutes", "free consultation", "painless", "pain-free", "state of the art",
          "state-of-the-art", "guaranteed", "best dentist", "#1 dentist", "same-day emergencies"]
BANNED_STRICT = ["\u2605", "aggregateRating", "Google rating", "testimonial"]
# On ad pages only: lines that promise a result, make a claim nobody can prove, or promise coverage (Nabeel, 15 Dec)
BANNED_ADS = [r"\bgentle\b", r"\bfriendly\b", r"\bunhurried\b", r"\bknown for\b", r"\bpain relief first\b", r"\bout of pain\b", r"\bwe treat the pain\b", r"\bbrighter\b", r"\bstraighter\b",
              r"\bthat last\b", r"\bright fix\b", r"matched to your smile", r"only pay your share", r"most insurance plans cover", r"billed straight to your insurance",
              r"the sooner (?:we|you)", r"easy and inexpensive", r"comfort planned", r"sensitivity managed", r"why families choose", r"nobody misses", r"it shouldn't\b", r"first opening",
              r"\b(?:our|an?|this|special|limited|claim your) offer\b"]
LEFTOVERS = ['class="note"', "claude:viewport", 'class="pv"', "<b>First name</b>", "First name, last initial", "Lorem ipsum", "TODO", "existing tel link", "ADD HERE", "\U0001F534", "[CONFIRM",
             "*[", "](", "|---", "---|", "[H2]", "[H3]", "YYYY-MM-DD"]
errors, warnings, pages = [], [], 0
txt = lambda x: re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", x))).strip()

# SiteGround serves only 1-website/, so pages must not be built anywhere else at the top level
for d in sorted(os.listdir(REPO)):
    if os.path.isdir(os.path.join(REPO, d)) and d not in FOLDERS + ["source", "docs"] and not d.startswith("."):
        errors.append(f"{d}/: unexpected top-level folder. Public pages belong in 1-website/ (ad pages in 1-website/lp/)")
if not GTM_ID:
    warnings.append("content.py: no Google Tag Manager container yet (gtm). Ask the SEO writer for this clinic's own")


def links(html, rel, root, folder, err):
    ids = set(re.findall(r'\sid="([^"]+)"', html))
    for u in re.findall(r'(?:href|src|poster)="([^"]*)"', html):
        if u in ("", "#"):
            err("a link or picture with no address"); continue
        if u.startswith("#"):
            if u[1:] not in ids: err(f"link to {u}, which isn't on the page")
            continue
        if u.startswith(("http:", "https:", "tel:", "mailto:", "data:", "javascript:", "//")):
            continue
        u0, frag = u.split("#")[0].split("?")[0], u.partition("#")[2]
        if u0.startswith("/"):      # clean address from the site root: /about/ is 1-website/about/index.html
            bases = [os.path.join(REPO, "1-website")] + ([os.path.join(REPO, "on-hold")] if folder == "on-hold" else [])
            hit = [p for p in (os.path.join(b, u0.lstrip("/"), "index.html") if u0.endswith("/") else os.path.join(b, u0.lstrip("/")) for b in bases) if os.path.exists(p)]
        else:
            p = os.path.normpath(os.path.join(root, u0)); hit = [p] if os.path.exists(p) else []
        if not hit: err(f"broken link {u}")
        elif frag and hit[0].endswith(".html") and f'id="{frag}"' not in open(hit[0], encoding="utf-8").read(): err(f"{u}: there is no such place on that page")
    for m in re.finditer(r"'([./A-Za-z0-9_-]+\.html)#", html):
        t = m.group(1)
        if not os.path.exists(os.path.join(REPO, "1-website", t.lstrip("/")) if t.startswith("/") else os.path.normpath(os.path.join(root, t))):
            err(f"broken script link {m.group(1)}")
    if re.search(r'<button\b[^>]*data-cta="call"', html): err("a Call button that isn't a phone link")
    if 'href="sms:' in html: err('an sms: link ("Text us" opens the form)')


def forms(html, err):
    for fm in re.findall(r"<form\b.*?</form>", html, re.S):
        tag = fm[:120]
        inputs = re.findall(r"<input\b[^>]*>", fm)
        if any(re.search(r"\schecked\b", i) for i in inputs if "checkbox" in i): err("a consent box that is already ticked: the patient has to choose")
        contact = [i for i in inputs if re.search(r'type="(?:tel|email)"', i)]
        if contact and not any(" required" in i for i in contact) and "data-text-form" not in tag and "data-step" not in tag: err(f"a form where the phone number or email isn't required: {tag[:70]}")
        if contact and 'class="err"' not in fm: err(f"a form with no message for a missing field: {tag[:70]}")
    if re.search(r">\s*Send a quick question", html) and not re.search(r"<form\b[^>]*data-demo", html): err('says "Send a quick question" but has no form')


def page_code(html, err):
    trail = re.search(r'<nav class="crumbs"[^>]*>(.*?)</nav>', html, re.S)
    asked = [txt(q) for q in re.findall(r'<details><summary>((?:(?!</summary>).)*)</summary><div class="ans">', html, re.S)]
    crumbs, faq = None, None
    def walk(x):
        nonlocal crumbs, faq
        if isinstance(x, dict):
            if x.get("@type") == "BreadcrumbList": crumbs = [i.get("name") or (i.get("item") or {}).get("name", "") for i in x["itemListElement"]]
            if x.get("@type") == "FAQPage": faq = [txt(q["name"]) for q in x["mainEntity"]]
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try: walk(json.loads(j))
        except ValueError as x: err(f"page code isn't valid: {x}")
    if trail and crumbs is not None:
        n = len([x for x in txt(trail.group(1)).split(" / ") if x])
        if n != len(crumbs): err(f"the breadcrumb trail has {n} steps on the page and {len(crumbs)} in the page code")
    if faq is not None and asked:
        miss = [q for q in asked if q not in faq] + [q for q in faq if q not in asked]
        if miss: err(f"the questions on the page and in the page code differ: {miss[0][:60]!r}")


for folder in FOLDERS:
    for root, _, files in os.walk(os.path.join(REPO, folder)):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, REPO)
            size = os.path.getsize(p)
            if f.endswith((".jpg", ".jpeg", ".png", ".webp")) and size > 600_000:
                warnings.append(f"{rel} is {size // 1000} KB; compress images to under 600 KB")
            if f.endswith(".mp4") and size > 3_000_000:
                warnings.append(f"{rel} is {size // 1_000_000} MB; keep clips under 3 MB")
            if not f.endswith(".html"):
                continue
            pages += 1
            html = open(p, encoding="utf-8").read()
            err = lambda m, rel=rel: errors.append(f"{rel}: {m}")
            body = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S)
            links(html, rel, root, folder, err)
            for bad in LEFTOVERS:
                if bad in body:
                    err(f"contains {bad!r}")
            for num in set(re.findall(r'href="tel:([^"]+)"', html)):
                if num != CLINIC["telh"]:
                    err(f"phone link tel:{num} differs from content.py ({CLINIC['telh']})")
            if folder == "3-booking-and-messaging":          # for the team, with example chat times on purpose
                continue
            is_lp = rel.startswith(os.path.join("1-website", "lp") + os.sep)
            low = body.lower()
            for bad in BANNED + (BANNED_STRICT if STRICT else []):
                if bad.lower() in (html.lower() if bad in ("aggregateRating", "index.html") else low):
                    err(f"contains {bad!r} (advertising rules, canada.md)")
            if is_lp:
                words = txt(body)
                for bad in BANNED_ADS:
                    m = re.search(bad, words, re.I)
                    if m: err(f"ad wording {words[max(0, m.start() - 25):m.end() + 25]!r}: no promises, claims or coverage promises on ad pages")
                if "implant" in f and "cdcp accepted" in words.lower(): err("says 'CDCP accepted' on an implant page, but CDCP doesn't cover implants")
                if "whitening" in f and "direct billing" in words.lower(): err("says 'Direct billing' on a whitening page, but whitening is usually not covered")
                if '<meta name="robots" content="noindex">' not in html:
                    err("ad pages need noindex so Google doesn't list them")
            if STRICT and "thank-you" not in f and not re.search(r"general dentists?\b|specialist", low):
                err("never says what kind of dentist (general dentist or specialist)")
            if GTM_ID and html.count(GTM_ID) < 2:
                err(f"Google Tag Manager ({GTM_ID}) missing from <head> or <body>")
            if not is_lp and f != "404.html":
                for need, pat in [("title", r"<title>[^<]+</title>"), ("description", r'<meta name="description" content="[^"]+"'),
                                  ("canonical URL", r'<link rel="canonical" href="' + re.escape(SITE) + "/"), ("H1", r"<h1[ >]")]:
                    n = len(re.findall(pat, html))
                    if n != 1:
                        err(f"{n} {need}s (needs exactly one)")
                if 'name="robots" content="noindex"' in html:
                    err("website pages must not be noindex")
            top = re.search(r'<div class="top(?:bar)?\b.*?</div></div>', body, re.S)
            if top and re.search(r"\d [ap]m", top.group(0)):
                for days, _, _ in HOURS_LINES:
                    if days != HOURS_LINES[-1][0] or HOURS_LINES[-1][1] != "Closed":
                        if days not in txt(top.group(0)): err(f"the top bar hours leave out {days}")
            for t in sorted(set(re.findall(r"\b\d{1,2}:\d{2} [ap]m\b", body)) - OPEN_TIMES):
                err(f"shows {t!r}, which isn't an opening or closing time in OPEN (content.py). Typed-in hours?")
            for m in dict.fromkeys(said_hours(txt(body))): err(m)
            forms(html, err)
            page_code(html, err)
            for ol in [] if is_lp else re.findall(r'<ol class="(?:nsteps|steps)\b.*?</ol>', body, re.S):
                if "<li" in ol and "<h3" not in ol: err("step titles aren't H3 headings")
            for im in re.findall(r"<img\b[^>]*>", body):
                if " alt=" not in im: err(f"a picture without alt text: {im[:80]}")
            for u in re.findall(r'(?:href|src)="(/assets/[^"]+\.(?:css|js))"', html):
                err(f"{u} has no ?v=: browsers would keep the old one after an update")

for w in warnings:
    print("WARNING", w)
for e in errors:
    print("ERROR  ", e)
print(f"Checked {pages} pages: {len(errors)} errors, {len(warnings)} warnings")
sys.exit(1 if errors else 0)
