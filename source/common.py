import html, json, re, urllib.parse, os
PROD = os.environ.get("FW_PROD", "1") == "1"   # clean build for publishing: no review bar, no build notes
CLAUDE_META = "" if PROD else '<meta name="claude:viewport-fit-sides" content="cover">'
from content import LINKS, HOURS_NOTE
from content import CLINIC as C, HOURS, CTA, PROMOS, CATS, SERVICES, SVC, href, MEGA_PROMO, DENTISTS, STAFF, HELD, SVC_PATH
from content import (LATE_DAY, LATE_CLOSE, LATE_HOURS, USUAL_DAYS, USUAL_HOURS, CLOSED_DAYS, HOURS_SHORT, HOURS_SENTENCE,
                     HOURS_JS, LATE_JS, SCHEMA_HOURS, USUAL_ABBR, CLOSED_ABBR, HOURS_LINES, LATE_DAYS, LATE_PLURAL,
                     CLOSED_DATES, HOLIDAY_LINES, HOLIDAY_SHORT, HOLIDAY_UNTIL, SCHEMA_SPECIAL)
SMS_CONSENT = ('By sending, you agree to get texts from Town Centre Dental about your request. Msg &amp; data rates may apply. '
               f'Reply STOP to opt out, HELP for help. <a href="{LINKS["sms"]}" target="_blank" rel="noopener">SMS policy</a>')   # A2P wording (Marwan, 9 Dec)
LATE_ATTR = ' class="late"'
HOURS_LI = "".join(f"<li{LATE_ATTR if late else ''}>{days}: {hrs}</li>" for days, hrs, late in HOURS_LINES)
# Opening hours for the scripts (open-now badge, booking calendar), from content.OPEN
HOURS_SCRIPT = f'<script>window.FW_HOURS={json.dumps(HOURS_JS)};window.FW_LATE={json.dumps(LATE_JS)};window.FW_CLOSED={json.dumps(CLOSED_DATES)};</script>'
FOOT_HOL = (f'<li class="hol" data-hide-after="{HOLIDAY_UNTIL}">Holidays: closed {HOLIDAY_SHORT}</li>' if HOLIDAY_LINES else "")   # footer line until the office reopens

import layout as L   # this site's layout (layout.py): fonts and the parts that differ from clinic to clinic
e = html.escape

# Google Tag Manager (Nabeel's launch plan, 14 Dec 2026): on every page, the script as high in <head> as possible and the
# noscript frame straight after <body>. Analytics, call tracking (Patient Prism), chat and ad tags all load through it.
GTM_ID = C["gtm"]   # this clinic's own container, set in content.py
GTM_HEAD = "" if not GTM_ID else ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
            "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
            "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','" + GTM_ID + "');</script>")
GTM_BODY = "" if not GTM_ID else (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" '
            'style="display:none;visibility:hidden"></iframe></noscript>')
def dentist_line():
    """"Dr. A B is a general dentist." or "Dr. A B, Dr. C D and Dr. E F are general dentists." Specialists get their own words in DENTISTS."""
    g = [d["name"] for d in DENTISTS if d["role"].lower() == "general dentist"]
    out = [] if not g else [f"{g[0]} is a general dentist."] if len(g) == 1 else [", ".join(g[:-1]) + " and " + g[-1] + " are general dentists."]
    return " ".join(out + [f'{d["name"]} is {"an" if d["role"][:1].lower() in "aeiou" else "a"} {d["role"].lower()}.' for d in DENTISTS if d["role"].lower() != "general dentist"])

def info_strip():
    """Late hours, emergency, insurance and the main button in one strip. Not on every site: a layout can put it under the homepage hero (L09 does)."""
    return (f'<div class="info"><div class="w"><div>'
            f'<a class="cell late" href="contact.html" data-cta="hours" data-loc="info"><small>Open late {LATE_PLURAL}</small><b>Until {LATE_CLOSE}</b><span>All hours and directions</span></a>'
            f'<div class="cell"><small>Urgent dental care</small><b><a href="tel:{C["telh"]}" data-cta="call" data-loc="info">Call {C["tel"]}</a></b><span><a href="#contact-sheet" data-contact="text" data-loc="info">or text us</a></span><a class="status" href="contact.html" data-status>Open hours</a></div>'
            f'<div class="cell"><small>Insurance</small><b><a href="insurance.html">Direct billing</a> &amp; <a href="cdcp.html">CDCP</a></b><span>When your plan allows it</span></div>'
            f'<div class="cell"><a class="btn go" href="book.html" data-cta="book" data-loc="info">{CTA}</a></div></div></div></div>')

def two_lines(name):
    """The clinic's name beside the logo, broken where its two lines are most even, so a long name never pushes the button out."""
    w = name.split()
    return e(name) if len(w) < 2 else min((f'{e(" ".join(w[:i]))}<br>{e(" ".join(w[i:]))}' for i in range(1, len(w))), key=lambda x: max(len(y) for y in x.split("<br>")))
BRAND_LINES = two_lines(C["name"])
BRAND_SMALL = f'<small>{C["formerly"]}</small>' if C["formerly"] else ""   # held until the takeover date is confirmed
FOOT_LINE = dentist_line()   # on every page (Ontario and Saskatchewan: say general dentist or specialist)

def on(path):
    """True when a page is live (not in content.HELD)."""
    return path not in HELD
FONTS = L.FONTS or '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Inter:wght@400;500;600;700;800&display=swap">'

def ic(name, cls=""):
    P = {
     "expand": '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>',
     "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
     "msg": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
     "pin": '<path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.6"/>',
     "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
     "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
     "cal": '<rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M3 9.5h18M8 2.5v4M16 2.5v4"/>',
     "tooth": '<path d="M12 5.5c-2-1.8-5.5-2.2-7 .2-1.6 2.6-.2 6 .8 8.6.8 2 1 6.2 2.6 6.2 1.8 0 1.5-4.5 3.6-4.5s1.8 4.5 3.6 4.5c1.6 0 1.8-4.2 2.6-6.2 1-2.6 2.4-6-.8-8.6-1.5-2.4-5-2-7-.2z"/>',
     "shield": '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
     "alert": '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
     "star": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
     "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
     "down": '<path d="m6 9 6 6 6-6"/>',
     "check": '<path d="m5 12 5 5 9-10"/>',
     "smile": '<circle cx="12" cy="12" r="9"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01"/>',
     "heart": '<path d="M12 20s-7-4.5-9-9a4.8 4.8 0 0 1 9-3 4.8 4.8 0 0 1 9 3c-2 4.5-9 9-9 9z"/>',
     "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>',
     "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
     "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5.5 6.5-5.5s5.7 2 6.5 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M16.5 14.2c2.4.2 4.3 2 5 4.8"/>',
     "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
     "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
     "card": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M2.5 10h19M6 15h4"/>',
    }
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[name]}</svg>'

FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 20.5V13h2.6l.4-3h-3V8.1c0-.9.3-1.5 1.5-1.5h1.6V3.9c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9V10H8v3h2.5v7.5z"/></svg>'
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.3a4.7 4.7 0 1 0 0 9.4 4.7 4.7 0 0 0 0-9.4zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6zM17 6a1.1 1.1 0 1 0 0 2.2A1.1 1.1 0 0 0 17 6zM12 2.5c-2.6 0-2.9 0-3.9.1-3.5.2-5.4 2.1-5.6 5.6-.1 1-.1 1.3-.1 3.8s0 2.9.1 3.9c.2 3.5 2.1 5.4 5.6 5.6 1 .1 1.3.1 3.9.1s2.9 0 3.9-.1c3.5-.2 5.4-2.1 5.6-5.6.1-1 .1-1.3.1-3.9s0-2.8-.1-3.8c-.2-3.5-2.1-5.4-5.6-5.6-1-.1-1.3-.1-3.9-.1zm0 1.7c2.5 0 2.8 0 3.8.1 2.5.1 3.7 1.3 3.8 3.8.1 1 .1 1.3.1 3.8s0 2.9-.1 3.9c-.1 2.5-1.3 3.7-3.8 3.8-1 .1-1.3.1-3.8.1s-2.9 0-3.9-.1c-2.5-.1-3.7-1.3-3.8-3.8-.1-1-.1-1.3-.1-3.9s0-2.8.1-3.8c.1-2.5 1.3-3.7 3.8-3.8 1-.1 1.3-.1 3.9-.1z"/></svg>'

def social():
    return (f'<div class="social"><a href="{C["facebook"]}" target="_blank" rel="noopener" aria-label="Town Centre on Facebook">{FB}</a>'
            f'<a href="{C["instagram"]}" target="_blank" rel="noopener" aria-label="Town Centre on Instagram">{IG}</a></div>')

def note(t): return '' if PROD else f'<span class="note">{e(t)}</span>'

PV_LINKS = [("home.html", "Website", "site"), ("services.html", "Service pages", "services"), ("journey.html", "Booking & text", "journey")]

def preview_bar(group):
    if PROD: return ''
    links = "".join(f'<a href="{h}"{" aria-current=page" if g == group else ""}>{t}</a>' for h, t, g in PV_LINKS)
    return (f'<div class="pv"><a class="pv-title" href="index.html">Town Centre website<small>Draft 5</small></a><nav aria-label="Draft sections">{links}</nav>'
            '<div class="pv-tools"><div class="seg" role="group" aria-label="Preview size"><button data-view="desktop" aria-pressed="true">Desktop</button><button data-view="phone" aria-pressed="false">Phone</button></div>'
            '<button class="ghost" id="pv-notes" aria-pressed="false">Build notes</button></div></div>')

_top = [f"{days} {hrs}" for days, hrs, _ in HOURS_LINES if hrs != "Closed"]
if len(_top) > 2:      # many different hours: "Mon, Tue 9–5 · Wed 9–8", so the bar stays on one line
    _top = [re.sub(r" [ap]m\b", "", x.replace(":00", "").replace(" – ", "–")) for x in _top]
TOPBAR_HOURS = " · ".join(_top)   # every open day, never only the usual ones (15 Dec)

def topbar():
    return (f'<div class="topbar"><div class="w">'
            f'<a class="hide-s" href="{C["maps"]}" target="_blank" rel="noopener">{ic("pin")}{e(C["street"])}, {e(C["city"])}</a>'
            f'<a class="hide-s" href="mailto:{C["email"]}">{ic("mail")}{C["email"]}</a>'
            f'<div class="right"><span class="hide-s">{e(TOPBAR_HOURS)}</span>{social()}</div>'
            f'</div></div>')

PILLARS = [("/services/general-dentistry/", "General &amp; Family Dentistry"), ("/services/cosmetic-dentistry/", "Cosmetic Dentistry")]

def mega():
    cols = ""
    for key, title, _ in CATS:
        items = "".join(f'<a href="{href(s["slug"])}">{e(s["name"])}</a>' for s in SERVICES if s["cat"] == key)
        cols += f'<div class="col"><h4>{e(title)}</h4>{items}</div>'
    pillars = "".join(f'<a href="{h}">{t} →</a>' for h, t in PILLARS if on(h))   # Nabeel: both under Services, once approved
    P = MEGA_PROMO   # Marwan, 10 Dec: a picture with a headline and a button beside the list (content.py)
    promo = (f'<a class="mpromo" href="{P["href"]}" data-cta="menu-promo" data-loc="menu"><img src="media/{P["img"]}" alt="{e(P["alt"])}" loading="lazy">'
             f'<span class="mp-t"><small>{e(P["eyebrow"])}</small><b>{e(P["title"])}</b><span>{e(P["text"])}</span><span class="mp-go">{e(P["cta"])} →</span></span></a>')
    return (f'<div class="menu mega"><div class="cols">{cols}<div class="all">{pillars}<a href="services.html">See all services →</a></div></div>{fix_alts(promo)}</div>')

def header(cur=""):
    def a(h, t, key, cls=""):
        return f'<a href="{h}"{" aria-current=page" if cur == key else ""}{f" class={cls}" if cls else ""}>{t}</a>'
    # Menu order (Marwan, 10 Dec meeting): Services first, About last. Contact lives inside the About menu only, on every
    # screen (Heath and Marwan, 11 Dec), never as its own top-level link.
    about_cur = cur in ("about", "team", "careers", "contact")
    nav = (f'<nav class="nav" aria-label="Main">'
           f'<div class="dd dd-svc{" cur" if cur == "services" else ""}"><button aria-expanded="false" aria-haspopup="true">Services {ic("down")}</button>{mega()}</div>'
           + a("emergency.html", "Emergency", "emergency", "emerg") + a("new-patients.html", "New Patients", "new") + a("insurance.html", "Insurance", "insurance")
           + a("cdcp.html", "CDCP", "cdcp")
           + f'<div class="dd{" cur" if about_cur else ""}"><button aria-expanded="false" aria-haspopup="true">About {ic("down")}</button>'
           f'<div class="menu"><a href="about.html">About us<small>Our story and our office</small></a><a href="team.html">Our team<small>Meet the people who care for you</small></a>'
           f'<a href="careers.html">Careers<small>Join the Town Centre team</small></a><a href="contact.html">Contact us<small>Call, text, email or visit</small></a></div></div>'
           + '</nav>')
    groups = "".join(f'<a href="{h}"><b>{t}</b></a>' for h, t in PILLARS if on(h))
    for key, title, _ in CATS:
        groups += f'<h5>{e(title)}</h5>' + "".join(f'<a href="{href(s["slug"])}">{e(s["name"])}</a>' for s in SERVICES if s["cat"] == key)
    mnav = (f'<div class="mnav" id="mnav"><details><summary>Services</summary>{groups}<a href="services.html"><b>See all services →</b></a></details>'
            f'<a href="emergency.html">Emergency</a><a href="new-patients.html">New Patients</a><a href="insurance.html">Insurance</a><a href="cdcp.html">CDCP</a>'
            f'<details><summary>About</summary><a href="about.html">About us</a><a href="team.html">Our team</a><a href="careers.html">Careers</a><a href="contact.html">Contact us</a></details>'
            f'<div class="btns"><a class="btn line" href="tel:{C["telh"]}" data-cta="call" data-loc="menu">{ic("phone")}Call {C["tel"]}</a><a class="btn go" href="book.html" data-cta="book" data-loc="menu">{CTA}</a></div></div>')
    return L.header(f'<header class="head"><div class="w"><a class="brand" href="home.html" aria-label="Town Centre Dental, home">'
            f'<img class="mark" src="media/clinic-logo.png" alt="" width="58" height="58"><span><b>{BRAND_LINES}</b>{BRAND_SMALL}</span></a>'
            f'{nav}<a class="tel" href="tel:{C["telh"]}" data-cta="call" data-loc="header" aria-label="Call {C["tel"]}">{ic("phone")}<span class="t">{C["tel"]}</span></a>'
            f'<a class="btn go" href="book.html" data-cta="book" data-loc="header">{CTA}</a>'
            f'<button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="mnav">{ic("menu")}</button></div>{mnav}</header>', cur)

def promo_bar():
    hol = (f'<a class="hol" href="contact.html" data-hide-after="{HOLIDAY_UNTIL}"><b>Holiday hours:</b> closed {HOLIDAY_SHORT} →</a>' if HOLIDAY_LINES else "")
    return f'<div class="promo-bar"><div class="w">{hol}</div></div>' if hol else ""   # no offers (Ontario rules, Nabeel 14 Dec)

def hours_table(compact=False):
    rows = "".join(f'<tr data-d="{d}"><th>{day}{"*" if day in ("Friday", "Saturday") and HOURS_NOTE else ""}</th><td>{h}</td></tr>' for day, h, d, late in HOURS)
    hol = ""
    if HOLIDAY_LINES:   # Celeste via Marwan, 11 Dec; hides itself once the office reopens
        hol = (f'<div class="holiday" data-hide-after="{HOLIDAY_UNTIL}"><b>Holiday hours</b><ul>'
               + "".join(f'<li><span>{w}</span><span>{h}</span></li>' for w, h in HOLIDAY_LINES) + '</ul></div>')
    note_ = f'<p class="hours-note">*{e(HOURS_NOTE)}</p>' if HOURS_NOTE else ""
    return f'<table class="hours"><tbody>{rows}</tbody></table>{note_}{hol}'

def footer():
    return L.footer(f'<footer class="foot"><div class="w"><div class="cols">'
            f'<div><a class="logo-link" href="home.html" aria-label="Town Centre Dental, home"><img src="media/clinic-logo-white.png" alt="Town Centre Dental logo" width="160" height="160" loading="lazy"></a>'
            f'<div class="contact"><a href="{C["maps"]}" target="_blank" rel="noopener">{ic("pin")}<span>{e(C["street"])}<br>{e(C["city"])}, {C["prov"]} {C["postal"]}</span></a>'
            f'<a href="tel:{C["telh"]}" data-cta="call" data-loc="footer">{ic("phone")}{C["tel"]}</a>'
            f'<a href="mailto:{C["email"]}">{ic("mail")}{C["email"]}</a></div><div style="margin-top:14px">{social()}</div></div>'
            f'<div><b>Hours</b><ul>{HOURS_LI}{FOOT_HOL}</ul><p style="margin-top:12px;color:#C9D3E6" class="status" data-status>Open hours</p></div>'
            f'<div><b>Patients</b><ul><li><a href="new-patients.html">New patients</a></li><li><a href="book.html">{CTA}</a></li><li><a href="insurance.html">Insurance</a></li><li><a href="cdcp.html">CDCP</a></li><li><a href="emergency.html">Emergency care</a></li><li><a href="contact.html">Contact us</a></li></ul></div>'
            f'<div><b>Clinic</b><ul><li><a href="about.html">About us</a></li><li><a href="team.html">Our team</a></li><li><a href="services.html">All services</a></li><li><a href="/blog/">Dental articles</a></li>'
            f'{"<li><a href=/editorial-policy/>Editorial policy</a></li>" if on("/editorial-policy/") else ""}<li><a href="careers.html">Careers</a></li></ul></div>'
            f'</div><p class="fine" style="margin-top:20px;color:#C9D3E6">{FOOT_LINE}</p><div class="legal"><span>© 2026 Town Centre Dental. All rights reserved.{" " + C["formerly"] + "." if C["formerly"] else ""}</span>'
            f'<span class="links"><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms &amp; Conditions</a><a href="accessibility.html">Accessibility</a></span></div></div></footer>')

def dock():
    return (f'<div class="dock"><a class="btn line" href="tel:{C["telh"]}" data-cta="call" data-loc="dock">{ic("phone")}Call</a>'
            f'<button class="btn line" data-contact="text" data-loc="dock">{ic("msg")}Text</button>'
            f'<a class="btn go" href="book.html" data-cta="book" data-loc="dock">{CTA}</a></div>'
            f'<div class="ask"><button data-contact="text" data-loc="float">{ic("msg")}Text us</button></div>')

TEXT_REASONS = ["Book a visit", "Tooth pain or emergency", "Insurance or CDCP", "A question about a treatment", "Change or cancel a visit", "Something else"]

def sheet():
    """The "Text us" pop-up (Heath, 10 Dec): a simple form with name, mobile number and the reason. The team texts back from GHL."""
    opts = "".join(f"<option>{r}</option>" for r in TEXT_REASONS)
    return (f'<dialog class="sheet" id="contact-sheet" aria-labelledby="cs-t"><div class="in">'
            f'<button class="x" data-close aria-label="Close">×</button>'
            f'<h3 id="cs-t">Text us</h3><p class="sub">Leave your name and number and the team will text you back.</p>'
            f'<form class="tx" data-text-form novalidate>'
            f'<label for="tx-name">Your name</label><input id="tx-name" name="name" autocomplete="name" required>'
            f'<label for="tx-tel">Mobile number</label><input id="tx-tel" name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="(905) 555-0123" required>'
            f'<label for="tx-why">Reason for the text</label><select id="tx-why" name="reason" required><option value="">Choose one</option>{opts}</select>'
            f'<p class="err" role="alert" hidden></p>'
            f'<button class="btn go" type="submit">{ic("msg")}Text me</button>'
            f'<p class="fine">{SMS_CONSENT}</p></form>'
            f'<div class="tx-done" tabindex="-1" hidden><b class="tx-thanks">Thanks! We\'ll text you shortly.</b>'
            f'</div>'
            f'<p class="num">Prefer to call? <a href="tel:{C["telh"]}" data-cta="call" data-loc="sheet">Call {C["tel"]}</a></p>'
            f'</div></dialog>')

def ask_block(topic, loc):
    """Ask-a-question form for service pages (Marwan, 9 Dec): goes to GHL on the live site, a team member calls back."""
    return (f'<section class="sec ask-sec"><div class="w split top"><div class="stack"><span class="eyebrow">Ask a question</span>'
            f'<h2>Questions about {e(topic)}? <em>Ask us</em></h2>'
            f'<p class="lead">Send a quick question. A team member will text or call you back and can book you in if you like.</p>'
            f'<p>Prefer to talk? <a class="link" href="tel:{C["telh"]}" data-cta="call" data-loc="ask-{loc}">Call {C["tel"]}</a></p></div>'
            f'<form class="form" data-demo="ask-{loc}" novalidate><h3>Send a question</h3>'
            f'<div class="row2"><label>First name<input id="q-first-{loc}" autocomplete="given-name"></label><label>Mobile<input id="q-tel-{loc}" type="tel" autocomplete="tel"></label></div>'
            f'<label>Your question<textarea id="q-msg-{loc}"></textarea></label><button class="btn go" type="submit">Send my question</button>'
            f'<p class="fine">{SMS_CONSENT}. Please don\'t include detailed health information.</p>'
            f'<p class="ok" hidden tabindex="-1">Thank you. A team member will text or call you back.</p></form></div></section>')

def faq(items):
    return '<div class="faq">' + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

def ready(title="Ready when <em>you are</em>", text="Send a request in under a minute, or call us and we'll find you a time.", loc="ready", service=""):
    hash_ = f"#{service}" if service else ""
    return (f'<section class="ready sec"><div class="w row"><div class="stack"><span class="eyebrow">Book your visit</span><h2>{title}</h2><p class="lead">{e(text)}</p>'
            f'<div class="btns"><a class="btn white" href="book.html{hash_}" data-cta="book" data-loc="{loc}">{CTA}</a><a class="btn glass" href="tel:{C["telh"]}" data-cta="call" data-loc="{loc}">{ic("phone")}Call {C["tel"]}</a></div></div>'
            f'<div class="mini"><div><span>New patients</span><b>Welcome, all ages</b></div><div><span>Late hours</span><b>{LATE_PLURAL} until {LATE_CLOSE}</b></div>'
            f'<div><span>Insurance</span><b>Direct billing &amp; CDCP</b></div><div><span>Right now</span><b class="status" data-status>Open hours</b></div></div></div></section>')

def schema_dentist():
    return {"@context": "https://schema.org", "@type": "Dentist", "name": C["name"], "telephone": C["tel"], "email": C["email"], "url": C["site"] + "/",
            "address": {"@type": "PostalAddress", "streetAddress": C["street"], "addressLocality": C["city"], "addressRegion": C["prov"], "postalCode": C["postal"], "addressCountry": "CA"},
            "openingHoursSpecification": SCHEMA_HOURS, **({"specialOpeningHoursSpecification": SCHEMA_SPECIAL} if SCHEMA_SPECIAL else {}),
            "sameAs": [C["facebook"], C["instagram"]], "areaServed": ["Mississauga", "Erin Mills"]}

# Picture descriptions that match the pictures (Nabeel, 15 Dec 2026), used wherever the picture appears. Update a line when the
# clinic's own photo replaces the stock one.
ALT = {
    "svc-cdcp.jpg": "Older woman hugged by a child",
    "svc-checkups.jpg": "Dental professional talking with a patient in a treatment room",
    "svc-dental-bridges.jpg": "Hands working on a dental model",
    "svc-dental-crowns.jpg": "Tooth model showing the inside of a tooth",
    "svc-dental-sealants.jpg": "Child having a dental exam",
    "svc-dentures.jpg": "Hands holding a denture model",
    "svc-emergency.jpg": "Woman holding a cold pack to her cheek",
    "svc-fillings.jpg": "Close-up of a dental exam with a mirror",
    "svc-insurance.jpg": "Team member in a white coat talking with a patient",
    "svc-invisalign.jpg": "Person putting in a clear aligner",
    "svc-root-canals.jpg": "Dental X-rays being checked on a light box",
    "svc-veneers.jpg": "Close-up of a smile",
    "hero-photo.jpg": f"{DENTISTS[0]['name']} in a treatment room at {C['name']}",
    "clinic-talk.jpg": f"{DENTISTS[0]['name']} talking with a patient",
}

def fix_alts(html_):
    def one(m):
        tag = m.group(0)
        f = re.search(r'src="/?media/([^"]+)"', tag)
        if not f or f.group(1) not in ALT:
            return tag
        alt = f'alt="{e(ALT[f.group(1)])}"'
        return re.sub(r'alt="[^"]*"', lambda _: alt, tag, count=1) if 'alt="' in tag else tag.replace("<img", "<img " + alt, 1)
    return re.sub(r"<img\b[^>]*>", one, html_)

def page(title, desc, body, group="site", cur="", path="", schema=None, chrome=True, extra_head="", promo=True, full_doc=True, site_class="", pre_site=""):
    # site pages get a canonical URL; pages without one (ad landing pages) stay out of Google
    index_tag = f'<link rel="canonical" href="{C["site"]}/{path}">' if path is not None else '<meta name="robots" content="noindex">'
    sc = schema or []
    if chrome and not any("@graph" in x for x in sc): sc = [schema_dentist()] + sc
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s)}</script>' for s in sc)
    head = (f'<meta charset="utf-8">{GTM_HEAD}<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{e(title)}</title><link rel="icon" type="image/png" href="media/clinic-favicon.png"><link rel="apple-touch-icon" href="media/clinic-apple-touch.png">'
            f'<meta name="description" content="{e(desc)}">{index_tag}'
            f'{CLAUDE_META}{HOURS_SCRIPT}{FONTS}<link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/layout.css">{extra_head}{ld}')
    site_class = f'{site_class} lay-{"web" if chrome else "ad"} layout-{L.LAYOUT.lower()}'.strip()
    body = fix_alts(body)
    site = (topbar() + header(cur) + (promo_bar() if promo else "") if chrome else "") + f'<main>{body}</main>' + (footer() + dock() if chrome else "")
    doc = f'{preview_bar(group)}<div class="stage">{pre_site}<div class="site {site_class}">{site}</div></div>{sheet()}<script src="assets/site.js"></script>'
    if PROD:
        doc = f'{pre_site}<div class="site {site_class}">{site}</div>{sheet()}<script src="assets/site.js"></script>'
        return f'<!doctype html><html lang="en-CA"><head>{head}</head><body class="prod">{GTM_BODY}{doc}</body></html>'
    if full_doc:
        return f'<!doctype html><html lang="en-CA"><head>{head}</head><body>{GTM_BODY}{doc}</body></html>'
    return head + doc


# ---------------------------------------------------------------- what visitors can read in the page code
_TEAM = r"(?:Heath|Marwan|Nabeel|Israa|Christine|Muhannad|Jesse|Dr\. Sam)\b"

def public_code(t):
    """Our review notes stay in source/: comments that name someone on the team don't go to the public files."""
    import re
    t = re.sub(r"[ \t]*/\*(?:(?!\*/).)*?\b" + _TEAM + r"(?:(?!\*/).)*\*/[ \t]*\n?", lambda m: "\n" if m.group(0).endswith("\n") and not m.group(0).startswith("/*") else "", t, flags=re.S)
    return re.sub(r"^[ \t]*//[^\n]*\b" + _TEAM + r"[^\n]*\n", "", t, flags=re.M)
