# Town Centre Dental: AD LANDING PAGES ONLY (21 Dec 2026). The website itself is the developer's WordPress build
# (staging https://dentalookd11.sg-host.com/); every fact below is taken from that staging site on 21 Dec 2026.
CLINIC = dict(
    name="Town Centre Dental",
    formerly="",
    street="3100 Ridgeway Drive, Units 20 & 21", city="Mississauga", prov="ON", postal="L5L 5M5", area="Ridgeway Drive, Erin Mills",
    corner="Ridgeway & Laird",
    tel="(905) 569-1513", telh="+19055691513",   # the number on the staging site and the storefront sign
    email="towncentredental@rogers.com",
    facebook="https://www.facebook.com/towncentredentalyyz", instagram="https://www.instagram.com/towncentredentalyyz/",
    # The staging site's own map link (name and address). Swap for a place ID link once the Google profile's place ID is confirmed.
    maps="https://www.google.com/maps/search/?api=1&query=Town+Centre+Dental+3100+Ridgeway+Drive+Mississauga+ON+L5L+5M5",
    reviews="", writereview="",
    site="https://towncentredental.org",
    gtm="",   # this clinic's own Google Tag Manager container (from Nabeel). "" leaves it out until then
)
# Links from the ad pages to the main website (privacy, terms, insurance, CDCP). Staging for now; at launch set this to
# CLINIC["site"] and rebuild, so every link points at the live site.
MAIN_SITE = "https://dentalookd11.sg-host.com"
LINKS = dict(
    privacy=MAIN_SITE + "/privacy-policy/", sms=MAIN_SITE + "/privacy-policy/", terms=MAIN_SITE + "/terms-conditions/",
    insurance=MAIN_SITE + "/patient-information/", cdcp=MAIN_SITE + "/patient-information/canadian-dental-care-plan/",
    home=MAIN_SITE + "/",
)
# Friday and Saturday hours run on alternating weeks (staging site: "Alternating weeks. Call to confirm.")
HOURS_NOTE = "Friday and Saturday hours are on alternating weeks. Please call to confirm."
# ---- Opening hours: the ONLY place to change them. ----
# (day, opens, closes) in 24-hour "HH:MM", or None, None when closed. Every page, the footer, the "open now" badge,
# the booking calendar and Google's search data are built from this list.
OPEN = [("Monday", "08:00", "18:00"), ("Tuesday", "08:00", "16:00"), ("Wednesday", "08:00", "16:00"), ("Thursday", "08:00", "16:00"),
        ("Friday", "08:00", "13:00"), ("Saturday", "08:00", "13:30"), ("Sunday", None, None)]

def _t(hhmm):                      # "19:30" -> "7:30 pm"
    h, m = map(int, hhmm.split(":"))
    return f"{(h - 1) % 12 + 1}:{m:02d} {'am' if h < 12 else 'pm'}"
def _mins(hhmm):
    h, m = map(int, hhmm.split(":")); return h * 60 + m
def _join(days):
    return days[0] if len(days) == 1 else ", ".join(days[:-1]) + " and " + days[-1]
_DNUM = {"Sunday": 0, "Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5, "Saturday": 6}
_open = [(d, o, c) for d, o, c in OPEN if o]
_patterns = {}
for _d, _o, _c in _open:
    _patterns.setdefault((_o, _c), []).append(_d)
USUAL = max(_patterns, key=lambda k: len(_patterns[k]))                     # the most common opening times
_latest = max(_mins(c) for _, _, c in _open)
LATE_DAYS = [d for d, o, c in _open if _mins(c) == _latest]                  # the day(s) open latest
LATE_DAY = _join(LATE_DAYS)                                                  # "Tuesday", or "Tuesday and Thursday"
LATE_PLURAL = _join([d + "s" for d in LATE_DAYS])                            # "Tuesdays"
LATE_OPENS, LATE_CLOSES = next((o, c) for d, o, c in _open if d == LATE_DAYS[0])
if _latest <= _mins(USUAL[1]):
    raise SystemExit("content.py: no day closes later than the usual hours, so there is no late day. Rewrite the "
                     "'Open late' wording: run  grep -n LATE_ *.py  in source/ (the info strip and booking band in common.py and "
                     "copyrender.py, pages_ads.py, pages_campaigns.py) and the late-evening sentences in copy/*.md, then remove this stop.")
USUAL_DAYS = _patterns[USUAL]
CLOSED_DAYS = [d for d, o, c in OPEN if not o]
USUAL_HOURS = f"{_t(USUAL[0])} – {_t(USUAL[1])}"                             # "7:30 am – 2:30 pm"
LATE_CLOSE = _t(LATE_CLOSES)                                                 # "7:30 pm"
LATE_HOURS = f"{_t(LATE_OPENS)} – {LATE_CLOSE}"
HOURS = [(d, f"{_t(o)} – {_t(c)}" if o else "Closed", _DNUM[d], d in LATE_DAYS) for d, o, c in OPEN]
USUAL_ABBR = ", ".join(d[:3] for d in USUAL_DAYS)                                # "Mon, Wed, Fri"
CLOSED_ABBR = ", ".join(d[:3] for d in CLOSED_DAYS)                              # "Thu, Sat, Sun"
# footer: one line per kind of opening times (any number of them), in weekday order, then the closed days
HOURS_LINES = ([(", ".join(d[:3] for d in days), f"{_t(o)} – {_t(c)}", _mins(c) == _latest) for (o, c), days in _patterns.items()]
               + ([(CLOSED_ABBR, "Closed", False)] if CLOSED_DAYS else []))
HOURS_SHORT = f"{', '.join(d[:3] for d in USUAL_DAYS)} {USUAL_HOURS}"         # "Mon, Wed, Fri 7:30 am – 2:30 pm"
_parts = [f"{_join(days)} {_t(o)} to {_t(c)}" for (o, c), days in _patterns.items()]
HOURS_SENTENCE = ((", ".join(_parts[:-1]) + ", and " + _parts[-1] if len(_parts) > 1 else _parts[0]) + "."
                  + (f" We are closed {_join(CLOSED_DAYS)}." if CLOSED_DAYS else ""))
HOURS_JS = {_DNUM[d]: [_mins(o), _mins(c)] for d, o, c in _open}               # minutes from midnight, for the scripts
LATE_JS = {"d": [_DNUM[d] for d in LATE_DAYS], "t": LATE_CLOSE.rsplit(" ", 1)[0]}   # booking calendar label "till 7:30"
SCHEMA_HOURS = [{"@type": "OpeningHoursSpecification", "dayOfWeek": days, "opens": o, "closes": c} for (o, c), days in _patterns.items()]
CTA = "Request Appointment"   # Marwan, 9 Dec: Town Centre books through a GHL request form, so the main call to action is "Request Appointment" (secondary: Call). Use "Book Online" only once a real online booking tool is live.
# No offers, discounts, "free" services, countdowns, reviews or star ratings anywhere on the site or the ad pages:
# Ontario's advertising rules (RCDSO) and Nabeel's audit, 14 Dec 2026. See the dentalook-site-standards canada.md.
PROMOS = []

# ---- Holiday hours (Celeste, forwarded by Marwan on 11 Dec 2026). They show in the promo bar, under every hours table and in
# the footer until the office reopens; the open-now status and the booking calendar skip the closed days; Google gets them in
# the schema. On HOLIDAY_REOPENS they all disappear by themselves. Next year, change the three lines below
# (HOLIDAY_CLOSED = [] when there are none).
HOLIDAY_CLOSED = []   # e.g. [("2026-12-24", "2026-12-28"), ("2026-12-31", "2027-01-03")]: first and last day of each closure. [] = none
HOLIDAY_OPEN = []     # e.g. ["2026-12-29", "2026-12-30"]: open in between, at that weekday's usual hours
HOLIDAY_REOPENS = "2027-01-04"                                                     # back to the usual hours

import datetime as _dt
def _d(x): return _dt.date.fromisoformat(x)
def _md(d): return d.strftime("%b ") + str(d.day)                                   # "Dec 24"
def _wmd(d): return d.strftime("%a, ") + _md(d)                                     # "Thu, Dec 24"
CLOSED_DATES = [(_d(a) + _dt.timedelta(days=i)).isoformat() for a, b in HOLIDAY_CLOSED for i in range((_d(b) - _d(a)).days + 1)]
_byday = {d: (o, c) for d, o, c in OPEN}
_rows = [(_d(a), f"{_wmd(_d(a))} – {_wmd(_d(b))}" if a != b else _wmd(_d(a)), "Closed") for a, b in HOLIDAY_CLOSED]
for x in HOLIDAY_OPEN:
    o, c = _byday[_d(x).strftime("%A")]
    _rows.append((_d(x), _wmd(_d(x)), f"{_t(o)} – {_t(c)}" if o else "Closed"))
if HOLIDAY_CLOSED:
    _rows.append((_d(HOLIDAY_REOPENS), _wmd(_d(HOLIDAY_REOPENS)), "Back to usual hours"))
HOLIDAY_LINES = [(when, h) for _, when, h in sorted(_rows)]                         # for the hours tables
HOLIDAY_SHORT = " and ".join(f"{_md(_d(a))}–{_md(_d(b)) if _d(a).month != _d(b).month else _d(b).day}" for a, b in HOLIDAY_CLOSED)   # "Dec 24–28 and Dec 31–Jan 3"
HOLIDAY_UNTIL = HOLIDAY_REOPENS + "T00:00:00-05:00"                                  # hide the notices from this moment (Toronto)
SCHEMA_SPECIAL = [{"@type": "OpeningHoursSpecification", "opens": "00:00", "closes": "00:00", "validFrom": a, "validThrough": b} for a, b in HOLIDAY_CLOSED]

# ---- Services menu promo (Marwan, 10 Dec meeting): the picture, headline and button beside the services list in the menu.
# For now it points to all services. To promote one service later (Invisalign, whitening...), change these lines only.
MEGA_PROMO = dict(img="svc-checkups.jpg", alt="Dental hygienist cleaning a patient's teeth", eyebrow="15 services, one office", title="Care for every smile in the family",
                  text="Checkups, kids, urgent care, implants and more.", href="services.html", cta="See all services")

# ---- The team (Marwan, 10 Dec meeting): "Our team" lists everyone; every dentist also gets a page of their own
# at our-doctors/<slug>/ with its own breadcrumbs, so the link can be shared on its own. To add a dentist, add one entry here.
DENTISTS = [
    dict(slug="dr-atyub-ahmad", name="Dr. Atyub Ahmad", short="Dr. Ahmad", surname="Ahmad", role="General dentist", photo="tc-dr-ahmad.webp", poster="tc-dr-ahmad.webp", video=""),
]
STAFF = []   # the staging site names no other team members

CATS = [
    ("preventive", "Preventive & family", "Checkups, cleanings and care for every age"),
    ("restore", "Restore & replace", "Repair damaged teeth and replace missing ones"),
    ("cosmetic", "Cosmetic & straightening", "Brighter, straighter, more confident smiles"),
    ("urgent", "Urgent care", "Pain, swelling or a broken tooth"),
]

# The services: menu name, group, card picture; hero / hero_pos = another photo for the page header. The words of each page
# (and of the cards that point to it) are in source/copy/. Two cards on one page never share a picture.
SERVICES = [
 dict(slug="checkups-and-cleanings", name="Checkups & cleanings", cat="preventive", img="clinic-exam.jpg"),
 dict(slug="childrens-dentistry", name="Children's dentistry", cat="preventive", img="kids.jpg", stock=True),
 dict(slug="dental-sealants", name="Dental sealants", cat="preventive", img="svc-dental-sealants.jpg", stock=True),
 dict(slug="oral-cancer-screening", name="Oral cancer screening", cat="preventive", img="clinic-close.jpg", hero="svc-oral-screening.jpg", hero_pos="50% 24%"),
 dict(slug="dental-fillings", name="Fillings", cat="restore", img="clinic-treat.jpg", hero="svc-fillings.jpg", hero_pos="50% 50%"),
 dict(slug="dental-crowns", name="Crowns", cat="restore", img="svc-dental-crowns.jpg", stock=True),
 dict(slug="dental-bridges", name="Bridges", cat="restore", img="svc-dental-bridges.jpg", stock=True),
 dict(slug="root-canals", name="Root canal therapy", cat="restore", img="svc-root-canals.jpg", stock=True),
 dict(slug="dental-extractions", name="Extractions", cat="restore", img="svc-dental-extractions.jpg", stock=True),
 dict(slug="dentures", name="Dentures", cat="restore", img="svc-dentures.jpg", stock=True),
 dict(slug="dental-implants", name="Dental implants", cat="restore", img="svc-dental-implants.jpg", stock=True),
 dict(slug="teeth-whitening", name="Teeth whitening (GLO)", cat="cosmetic", img="svc-teeth-whitening.jpg", stock=True),
 dict(slug="veneers", name="Veneers", cat="cosmetic", img="svc-veneers.jpg", stock=True),
 dict(slug="invisalign", name="Invisalign", cat="cosmetic", img="svc-invisalign.jpg", stock=True),
 dict(slug="emergency", name="Urgent dental care", cat="urgent", img="svc-emergency.jpg", stock=True, alert=True),
]
SVC = {s["slug"]: s for s in SERVICES}
def href(slug):
    return "emergency.html" if slug == "emergency" else f"service-{slug}.html"

# ---- Page addresses. Keep the clinic's CURRENT live addresses wherever it has them, so the pages keep their Google ranking
# (the SEO writer's site structure says which). Each copy file's "Page address" has to match.
GENERAL = ["checkups-and-cleanings", "childrens-dentistry", "dental-sealants", "oral-cancer-screening", "dental-fillings", "dental-crowns", "dental-bridges", "root-canals", "dental-extractions", "dentures", "invisalign"]
COSMETIC = ["dental-implants", "teeth-whitening", "veneers"]
SVC_PATH = {s: f"/services/general-dentistry/{s}/" for s in GENERAL} | {s: f"/services/cosmetic-dentistry/{s}/" for s in COSMETIC} | {"emergency": "/services/emergency-dental-care/"}
# CHANGE: the clinic's old addresses that move, as (old, new). They become one-step 301 redirects in docs/launch-htaccess.txt.
OLD_PAGES = []   # e.g. ("/special-offers/", "/services/cosmetic-dentistry/teeth-whitening/")

# ---- Pages on hold: built into on-hold/, not 1-website/, so they are not on the site. Links to them point to the page on the
# right meanwhile (None = plain text), and menus, breadcrumbs, the sitemap and the page code leave them out.
# Put a page here only while someone still has to approve it (say who). When it is approved, delete its line and rebuild: it
# moves into 1-website/ and every link to it comes back. Check the links, menu and breadcrumbs again after that.
HELD = {
    "/editorial-policy/": None,   # waits for the dentist's approval
}
