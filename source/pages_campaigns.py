"""Town Centre Dental: Google Ads converting pages and Meta ad pages (21 Dec 2026).

Built on the Dentalook ad-page core (the tested Dentalook template): phone first on Google pages, the service and a
2-field form on the first phone screen on Meta pages, checkable facts only, every form ending on its set's thank-you page.
The look follows the Town Centre staging site (navy, teal and gold, Poppins and Manrope, pill buttons): see layout.css.
Every clinic fact comes from the staging site, dentalookd11.sg-host.com, read on 21 Dec 2026.
Ontario rules (RCDSO, dentalook-site-standards canada.md): no reviews, ratings, offers, "free", years in practice, timing
promises, coverage promises or superlatives; the dentist is named as a general dentist on every page.
"""
import json
import re
from common import *                                   # noqa: F401,F403
from content import OPEN, LINKS
from pages_ads import AD_CSS, adhead, adbar, trust, leadform, ghl_slot, contact_fields, ad_steps, DR, NT


def alternate(html_, white_first=False):
    """Sections take turns, page colour then white (Marwan, 10 Dec), whatever order a page uses."""
    n = [0]
    def fix(m):
        cls = [c for c in m.group(1).split() if c != "white"]
        if (n[0] % 2 == 1) != white_first:
            cls.append("white")
        n[0] += 1
        return '<section class="' + " ".join(cls) + '"'
    return re.sub(r'<section class="(sec(?: [^"]*)?)"', fix, html_)


TEL, TELH = C["tel"], C["telh"]
DRN, DRS = DR["name"], DR["short"]   # the full name the first time on a page, the short name after that
ADDR = f'{e(C["street"])}, {C["city"]}, {C["prov"]} {C["postal"]}'
WHERE = "Ridgeway Dr &amp; Laird Rd, Erin Mills"
MONDAY = "Open Mondays until 6:00 pm"
PM = " pm"   # the face photo has its own position on phones (--pm)
ALT_SAT = "Alternating Saturdays, 8:00 am to 1:30 pm"
NERVOUS = "Nitrous oxide and oral moderate sedation are available for nervous patients. Ask whether they suit your visit."
PAYMENT = "Any amount your plan doesn't pay is due at the visit. We accept Visa, Mastercard, American Express, debit and cheque."

CSS = '''<style>
.btn.big{font-size:19px;min-height:60px;padding:14px 26px}
.gcta{display:flex;flex-wrap:wrap;gap:10px}
.elist{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;width:100%}
.elist li{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:20px;display:grid;gap:6px;align-content:start}
.elist b{color:var(--navy);font-size:18px}
.elist p{margin:0;font-size:16px}
.er{border-left:4px solid #B3261E;background:#FDF1EF;padding:14px 18px;border-radius:10px;font-size:16px;color:#5A1A12;margin:0}
.proof{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;font-size:15px;margin:0}.proof a{color:inherit;text-decoration:none;display:inline-flex;gap:6px 12px;align-items:center}.proof a:hover{text-decoration:underline}
.adhero .proof{color:#E4EEF2}
.proof .dot{opacity:.6}
.mhero .w{grid-template-areas:"copy form" "more form";align-items:start}
.mhero .copy{grid-area:copy}.mhero .adform{grid-area:form}.mhero .more{grid-area:more}
.photo{width:100%;border-radius:var(--radius);aspect-ratio:4/3;object-fit:cover;display:block}
.photo.tall{aspect-ratio:4/5}
.fineprint{font-size:14px;color:var(--muted);max-width:760px}
.mapcard{position:relative;display:block;border-radius:var(--radius);overflow:hidden;text-decoration:none}
.mapcard img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;transition:transform .3s}
.mapcard:hover img{transform:scale(1.03)}
.mapcard .cap{position:absolute;left:12px;bottom:12px;background:#fff;color:var(--navy);font-weight:700;font-size:15px;padding:8px 14px;border-radius:999px}
@container site (max-width:900px){.elist{grid-template-columns:1fr 1fr}.mhero .w{grid-template-areas:"copy" "form" "more"}}
@container site (max-width:620px){.elist{grid-template-columns:1fr}</style>'''


def call(loc, label=None, cls="btn go"):
    return f'<a class="{cls}" href="tel:{TELH}" data-cta="call" data-loc="{loc}">{ic("phone")}{label or "Call " + TEL}</a>'


def text(loc, cls="btn line"):
    return f'<button class="{cls}" data-contact="text" data-loc="{loc}">{ic("msg")}Text us</button>'


def to_form(loc, label, cls="btn go"):
    return f'<a class="{cls}" href="#form" data-cta="lead" data-loc="{loc}">{e(label)}</a>'


def proof(key=""):
    """Checkable facts only: no ratings, review counts or reviews on ad pages (RCDSO)."""
    if key == "whitening":
        return f'<p class="proof"><b>New patients welcome</b><span class="dot">·</span><a href="{C["maps"]}" {NT} data-cta="directions" data-loc="proof">Free parking at 3100 Ridgeway Dr</a></p>'
    if key == "implants":      # CDCP does not cover implants, so no "CDCP accepted" here
        return f'<p class="proof"><b>New patients welcome</b><span class="dot">·</span><a href="{LINKS["insurance"]}" {NT} data-cta="insurance" data-loc="proof">Direct billing when your plan allows it</a></p>'
    return (f'<p class="proof"><b>New patients welcome</b><span class="dot">·</span><a href="{LINKS["insurance"]}" {NT} data-cta="insurance" data-loc="proof">Direct billing</a>'
            f'<span class="dot">·</span><a href="{LINKS["cdcp"]}" {NT} data-cta="cdcp" data-loc="proof">CDCP accepted</a></p>')


COST = "The cost depends on the care you need, so call us to ask. We explain the fee and what your plan is likely to cover before any treatment starts."
REFERRAL = "Some cases, such as major bone loss, are better treated by a specialist. If that applies to you, we explain why and refer you."


def faq_schema(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def foot():
    return (f'<footer class="adfoot"><div class="w"><img class="flogo" src="media/tc-logo-white.svg" alt="{e(C["name"])}" width="150" height="50" loading="lazy">'
            f'<span>{ADDR} · <a href="tel:{TELH}" data-cta="call" data-loc="ad-foot">{TEL}</a><br>{FOOT_LINE}</span>'
            f'<span><a href="{LINKS["home"]}" {NT}>Website</a> · <a href="{LINKS["privacy"]}" {NT}>Privacy</a> · <a href="{LINKS["terms"]}" {NT}>Terms</a> · © 2026</span></div></footer>')


THANKS = {"google": "g-thank-you.html", "meta": "m-thank-you.html"}   # export.py turns them into lp/google/thank-you.html and lp/meta/thank-you.html


def lead_js(channel):
    return ('<script>document.querySelectorAll("form[data-lead]").forEach(function(f){f.addEventListener("submit",function(ev){ev.preventDefault();if(!window.FW_CHECK(f))return;'
            'var t=f.querySelector("input[type=tel]");if(t&&t.value.replace(/\\D/g,"").length<10){t.setAttribute("aria-invalid","true");t.focus();return}'
            'var n=((f.querySelector("input[autocomplete=name],input[autocomplete=given-name]")||{}).value||"").trim().split(/\\s+/)[0];'
            'if(window.dataLayer)dataLayer.push({event:"lead_submit",form:f.dataset.lead,channel:"' + channel + '"});'
            'try{sessionStorage.setItem("fw5-name",n)}catch(x){}location.href="' + THANKS[channel] + '#"+f.dataset.thanks})});</script>')


def wrap(title, desc, body, cta, channel, call_first, faqs=None):
    schema = [schema_dentist()] + ([faq_schema(faqs)] if faqs else [])
    full = adhead(cta, call_first=call_first) + body + foot() + adbar(cta, call_first)
    return page(title, desc, full, "ads", "", None, schema=schema, chrome=False, extra_head=AD_CSS + CSS).replace("</body>", lead_js(channel) + "</body>")


def day_select(fid):
    opts = "".join(f'<option>{d}{" (alternating weeks)" if d in ("Friday", "Saturday") else ""}</option>' for d, o, c in OPEN if o)
    return f'<label>Best day for you<select id="{fid}-day">{opts}<option>Any day</option></select></label>'


def visit_section(loc):
    return (f'<section class="sec" id="visit"><div class="w split"><div class="stack"><span class="eyebrow">Visit us</span><h2>Ridgeway Drive <em>in Erin Mills</em></h2>'
            f'<p><a class="link" href="{C["maps"]}" {NT}>{ADDR}&nbsp;↗</a></p>'
            '<p>Free parking at the plaza, accessible parking close to the door and a bus stop in front of the clinic (MiWay 36, 1 and 101). The entrance and the restroom are wheelchair accessible.</p>'
            f'<a class="stl" href="tel:{TELH}" data-cta="call" data-loc="{loc}-status"><p class="status" data-status>Open hours</p></a>{hours_table()}'
            f'<div class="btns">{call(loc)}<a class="btn line" href="{C["maps"]}" {NT} data-cta="directions" data-loc="{loc}">{ic("pin")}Get directions</a></div></div>'
            f'<a class="mapcard" href="{C["maps"]}" {NT} aria-label="Open Town Centre Dental in Google Maps"><img src="media/tc-storefront.webp" alt="The Town Centre Dental storefront on Ridgeway Drive" loading="lazy"><span class="cap">Open in Google Maps ↗</span></a></div></section>')


def hero(d, slot, copy_extra="", more_extra="", kind="meta"):
    """The ad-page hero, Google and Meta alike: headline, then the GHL form slot, then the rest.
    Desktop: text, then the framed photo on the left; the form card on the right from the top of the hero. Phone: the form comes right after the headline."""
    return (f'<section class="adhero mhero {kind}-hero"><img src="media/{d["img"]}" class="face{PM if d.get("pm") else ""}" style="object-position:{d.get("pos", "50% 25%")};--pm:{d.get("pm", "50% 25%")}" alt="" fetchpriority="high"><div class="w">'
            f'<div class="copy stack"><span class="eyebrow">{d["eyebrow"]}</span><h1>{d["h1"]}</h1><p class="lead lead-d">{d["lead"]}</p>{copy_extra}</div>'
            f'{slot}<div class="more stack"><p class="lead lead-m">{d["lead"]}</p>' + (f'<div class="acts stack">{more_extra}</div>' if more_extra else "") +
            '<ul class="ticks">' + "".join(f"<li>{t}</li>" for t in d["ticks"]) + '</ul></div>'
            # desktop: the same photo, framed under the text, fills the left column down to the bottom of the form card (Marwan, 21 Dec)
            f'<img class="hpic" src="media/{d["img"]}" style="object-position:{d.get("dpos", d.get("pos", "50% 25%"))}" alt="" loading="lazy"></div></section>')


def hstat(loc):
    """Slim line under the hero text: open now, and the address."""
    return (f'<p class="hstat"><a class="stl" href="#visit"><span class="status" data-status>Open hours</span></a>'
            f'<span class="dot">·</span><a href="{C["maps"]}" {NT} data-cta="directions" data-loc="{loc}">3100 Ridgeway Dr, Erin Mills&nbsp;↗</a><span class="dot">·</span>free parking</p>')


# ---------------------------------------------------------------- Google Ads converting pages

def mini_pay(key):
    """Last line of the closing band. Whitening is usually not covered, so those pages give the parking instead."""
    return ("<div><span>Parking</span><b>Free at the plaza</b></div>" if key == "whitening" else
            "<div><span>Insurance</span><b>Ask your plan first</b></div>" if key == "implants" else
            "<div><span>Insurance</span><b>Direct billing &amp; CDCP</b></div>")


def google_page(d):
    k = d["key"]
    gcta = f'<div class="gcta">{call("g-hero", "Call " + TEL, "btn go big")}{text("g-hero", "btn glass")}</div>'
    form = ghl_slot("google/" + d["slug"], leadform("g" + k, d["form_title"], d["form_sub"], d["form_button"], d["form_field"], k))
    # urgent care: a caller in pain sees the Call button before the form, on every screen size
    top = hero(d, form, gcta + hstat("g-hero"), "", "google") if k == "emergency" else hero(d, form, "", gcta + hstat("g-hero"), "google")
    items = "".join(f"<li><b>{t}</b><p>{p}</p></li>" for t, p in d["items"])
    er = ('<p class="er"><b>Go to the nearest emergency department or call 911</b> for swelling that affects breathing or swallowing, a high fever with facial swelling, '
          'heavy bleeding that won\'t stop, or a head or jaw injury.</p>') if d.get("er") else ""
    listsec = (f'<section class="sec"><div class="w stack"><span class="eyebrow">{d["list_eyebrow"]}</span><h2>{d["list_h2"]}</h2><p class="lead">{d["list_intro"]}</p>'
               f'<ul class="elist">{items}</ul>{er}<div class="btns">{call("g-list")}{text("g-list")}</div></div></section>')
    steps = "".join(f"<li><span><b>{t}</b><p>{p}</p></span></li>" for t, p in d["steps"])
    simg, salt = d.get("steps_img", ("tc-front-desk.webp", "The front desk team at Town Centre Dental"))
    stepsec = (f'<section class="sec white"><div class="w split"><div class="stack"><span class="eyebrow">How it works</span><h2>{d["steps_h2"]}</h2><ol class="nsteps">{steps}</ol>'
               f'<div class="btns">{call("g-steps")}</div></div><img class="photo" src="media/{simg}" alt="{salt}" loading="lazy"></div></section>')
    dr = DRS if DRN in top + listsec + stepsec else DRN   # full name the first time on the page (Nabeel, 14 Dec)
    team = (f'<section class="sec"><div class="w split"><img class="photo tall" style="object-position:50% 15%" src="media/tc-dr-ahmad.webp" alt="{DRN}, general dentist at Town Centre Dental" loading="lazy"><div class="stack">'
            f'<span class="eyebrow">Your dental team</span><h2>{dr} <em>and the Town Centre team</em></h2><p>{d["team"]}</p>'
            f'<p>{DRS} earned his Doctor of Dental Surgery (DDS) at the University of Toronto. New patients of all ages are welcome, and you don\'t need a referral.</p>'
            f'<div class="btns">{call("g-team")}</div></div></div></section>')
    pay = (f'<section class="sec white"><div class="w stack center"><span class="eyebrow">{d.get("pay_eyebrow", "Insurance and costs")}</span><h2>{d.get("pay_h2", "Direct billing <em>when your plan allows it</em>")}</h2><div class="grid" style="width:100%;text-align:left">'
           + "".join(f'<div class="card pad"><span class="ic">{ic(i)}</span><h3>{t}</h3><p>{p}</p></div>' for i, t, p in d.get("pay", [
               ("card", "Direct billing", "We bill most dental insurance plans directly when your plan allows it. Bring your plan details and we send the claim for you."),
               ("shield", "CDCP", "The Canadian Dental Care Plan does not cover implants.") if k == "implants" else
               ("shield", "CDCP accepted", "We accept the Canadian Dental Care Plan and bill Sun Life for you. We explain any co-payment or fee difference before treatment."),
               ("info", "Costs before treatment", d.get("cost_line", COST))]))
           + f'</div><p class="fineprint">{PAYMENT}</p><div class="btns">{call("g-pay")}</div></div></section>')
    faqsec = (f'<section class="sec white"><div class="w stack"><span class="eyebrow">Questions</span><h2>{d["faq_h2"]}</h2>{faq(d["faqs"])}'
              f'<div class="btns">{call("g-faq")}{to_form("g-faq", "Request a time", "btn line")}</div></div></section>')
    band = (f'<section class="ready sec"><div class="w row"><div class="stack"><span class="eyebrow">{d["band_eyebrow"]}</span><h2>{d["band_h2"]}</h2>'
            f'<p class="lead">{d["band_text"]}</p><div class="btns">{call("g-band", "Call " + TEL, "btn white")}{text("g-band", "btn glass")}</div></div>'
            f'<div class="mini"><div><span>Right now</span><a class="stl" href="#visit"><b class="status" data-status>Open hours</b></a></div><div><span>Mondays</span><b>Until 6:00 pm</b></div>'
            f'<div><span>New patients</span><b>Welcome, all ages</b></div>{mini_pay(k)}</div></div></section>')
    body = top + trust(k) + alternate(listsec + stepsec + team + pay + faqsec + visit_section("g-visit")) + band
    return wrap(d["title"], d["desc"], body, "Call now", "google", True, d["faqs"])


WHAT = '<label>What\'s it about?<select id="ge-what"><option>Toothache</option><option>Broken or chipped tooth</option><option>Swelling</option><option>Knocked-out tooth</option><option>Lost filling or crown</option><option>Something else</option></select></label>'
WHO = '<label>Who is the visit for?<select id="gf-who"><option>Just me</option><option>Me and my kids</option><option>My whole family</option><option>My child</option><option>A parent or grandparent</option></select></label>'
DENT = '<label>What do you need?<select id="gd-what"><option>A new complete denture</option><option>A partial denture</option><option>My denture is loose or uncomfortable</option><option>Ask about implant-supported dentures</option><option>Not sure yet</option></select></label>'

GOOGLE = [
    dict(slug="urgent-dental-care-appointment-mississauga", key="emergency", img="tc-emergency.webp", pos="35% 30%", dpos="50% 30%",
         title="Urgent Dental Care Mississauga | Town Centre Dental",
         desc="Urgent dental care at 3100 Ridgeway Drive, Mississauga. Toothache, a broken tooth or swelling? Call " + TEL + " early in the day. Direct billing and CDCP.",
         eyebrow="Urgent dental care · Mississauga", h1="Urgent dental care <em>in Mississauga</em>",
         lead=f"Toothache, swelling or a broken tooth? Call Town Centre Dental on Ridgeway Drive as early in the day as you can. We make emergencies a priority and will do our best to see you as soon as possible. {DRN} is a general dentist.",
         ticks=["New and current patients", "Call first and we tell you what to do until you get here", "Direct billing when your plan allows it, and CDCP", "Free parking at the plaza"],
         list_eyebrow="Urgent problems we see", list_h2="Call us right away <em>for any of these</em>",
         list_intro="Here is what to do until you get to us. If you're not sure how urgent it is, call and we'll tell you how soon you need to be seen.",
         items=[("Severe toothache", "Pain that throbs, keeps you up at night or doesn't ease with over-the-counter pain relief. Take it as directed and use a cold pack on your cheek."),
                ("Swelling or an abscess", "A swollen face or gum, or a pimple-like bump on the gum, can be an infection. It needs treatment even if the pain fades."),
                ("Broken, chipped or cracked tooth", "Save any pieces in a clean container, rinse gently with warm water and avoid chewing on that side."),
                ("Knocked-out adult tooth", "Hold it by the crown, not the root. Put it back in the socket or in milk, and call us straight away. Time matters."),
                ("Lost filling or crown", "Keep the crown and bring it with you. Avoid sticky and hard food on that side until we see you."),
                ("Cut lip, cheek or tongue", "Press a clean, damp cloth on the area. If the bleeding doesn't slow after about 15 minutes of steady pressure, go to the hospital.")],
         er=True, steps_h2="We find the cause, <em>then explain your options</em>",
         steps=[("Call us early", "Tell us what happened. We give you advice and the first available time."),
                ("Exam and an X-ray if needed", "We ask what happened and which medications you take, then examine the area."),
                ("Your options, explained", "We explain what we found, your options and the cost before any treatment starts."),
                ("Treatment or a follow-up", "We treat the problem or make the tooth comfortable, and book any follow-up before you leave.")],
         steps_img=("tc-treating.webp", "Dr. Ahmad treating a patient with his assistant at Town Centre Dental"),
         team=f"{DRS} is a general dentist. When a case is better treated by an endodontist or an oral surgeon, we refer you. {NERVOUS}",
         form_title="Ask about the next opening", form_sub="Leave your details and we contact you about the next opening.", form_button="Contact me about the next opening", form_field=WHAT,
         faq_h2="Urgent dental care <em>questions</em>",
         faqs=[("Can I see a dentist today in Mississauga?", f"Call {TEL} as early in the day as you can. We make emergencies a priority and will do our best to see you as soon as possible."),
               ("What counts as a dental emergency?", "Severe pain, swelling, a broken or knocked-out tooth, a lost filling or crown, or bleeding. If you're unsure, call and we'll tell you how soon you need to be seen."),
               ("Do I need to be a Town Centre Dental patient?", "No. New patients are welcome for urgent visits, and you don't need a referral."),
               ("How much does an emergency visit cost?", "It depends on what your tooth needs, starting with an exam and X-rays, then any treatment. We tell you the cost before we begin. We bill most plans directly when they allow it and accept CDCP."),
               ("What if it happens on a weekend or after hours?", "We're open on alternating Saturdays and closed on Sundays. Call us for instructions. For trouble breathing or swallowing, severe swelling, heavy bleeding or a head injury, go to the nearest emergency department or call 911.")],
         band_eyebrow="In pain right now?", band_h2="Call us <em>now</em>", band_text="Tell us what happened and we will do our best to see you as soon as possible."),

    dict(slug="family-dentistry-appointment-mississauga", key="family", img="tc-family.webp", pos="45% 30%",
         title="Family Dentist Mississauga | New Patients Welcome | Town Centre Dental",
         desc="Family dentist on Ridgeway Drive, Mississauga, for babies, kids, adults and seniors. New patients welcome, no referral needed. Direct billing and CDCP.",
         eyebrow="Family dentist · Mississauga", h1="Family dentist in Mississauga, <em>accepting new patients</em>",
         lead=f"Check-ups, cleanings, children's visits and urgent care for the whole family at 3100 Ridgeway Drive in Erin Mills. {DRN} is a general dentist. We bill your plan directly when it allows it.",
         ticks=["New patients of all ages, no referral needed", "Babies, kids, teens, adults and seniors", "Direct billing when your plan allows it, and CDCP", MONDAY],
         list_eyebrow="Care for every age", list_h2="Everything your family needs, <em>in one place</em>",
         list_intro="From a baby's first visit to a grandparent's denture, our team looks after the whole family at one address with free parking.",
         items=[("Check-ups and cleanings", "An exam by the dentist and a cleaning by a dental hygienist, at the same visit."),
                ("Children's dentistry", "Guidance for infants, check-ups for children, and cleanings and sport guards for teens."),
                ("Fillings and crowns", "Tooth-coloured fillings and crowns, with the cost explained before we start."),
                ("Urgent care", "Toothache or a broken tooth? Call early and we will do our best to see you as soon as possible."),
                ("Bridges, dentures and implants", "Ways to replace missing teeth, planned at a consultation with your options and costs."),
                ("Whitening, bonding and veneers", "Cosmetic options, with your teeth and gums checked first.")],
         steps_h2="Your first visit, <em>step by step</em>",
         steps=[("Call or text to book", "Tell us who is coming. Patients under 18 come with a parent or guardian to their first visit."),
                ("Bring your plan details", "Your insurance card or CDCP details. We send the claim for you when your plan allows it."),
                ("Exam, cleaning and a plan", "We check, clean and explain what we see, with any costs, before anything else.")],
         team=f"{DRS} is a general dentist who sees patients of every age, with a hygiene team for cleanings. Orthodontic care, when a child needs it, is by referral to an orthodontist.",
         form_title="Request your family's visits", form_sub="Leave your details and we contact you about the next openings.", form_button="Find us a time", form_field=WHO,
         faq_h2="Family dentist <em>questions</em>",
         faqs=[("Are you accepting new patients?", "Yes. Town Centre Dental is accepting new patients of all ages, from babies to seniors, and you don't need a referral."),
               ("Do you see children?", "Yes. We see infants, children and teens. Patients under 18 come with a parent or guardian to their first visit."),
               ("Do you bill insurance directly?", "We bill most dental insurance plans directly when your plan allows it, and we accept the Canadian Dental Care Plan (CDCP)."),
               ("Is there parking?", "Yes. Parking at the plaza is free, with accessible parking close to the door and a bus stop in front of the clinic."),
               ("What are your hours?", "Monday 8:00 am to 6:00 pm, Tuesday to Thursday 8:00 am to 4:00 pm. Friday (8:00 am to 1:00 pm) and Saturday (8:00 am to 1:30 pm) are on alternating weeks, so please call to confirm. We are closed Sunday.")],
         band_eyebrow="New patients welcome", band_h2="Request your family's <em>first visit</em>", band_text="One call, and we help you plan visits for everyone in the family."),

    dict(slug="dental-checkup-cleaning-appointment-mississauga", key="checkup", img="tc-hygiene.webp", pos="40% 30%",
         title="Dental Check-up & Cleaning Mississauga | Town Centre Dental",
         desc="Dental check-up and cleaning at 3100 Ridgeway Drive, Mississauga. Exam and hygiene visit together, direct billing and CDCP. Call " + TEL + ".",
         eyebrow="Check-ups and cleanings · Mississauga", h1="Dental check-up and cleaning <em>in Mississauga</em>",
         lead=f"An exam and a cleaning at the same visit, on Ridgeway Drive in Erin Mills. Your hygienist cleans your teeth and {DRN}, general dentist, does your check-up.",
         ticks=["Exam and cleaning at one visit", "Oral cancer screening at every check-up", "Direct billing when your plan allows it, and CDCP", MONDAY],
         list_eyebrow="What your visit includes", list_h2="More than <em>a polish</em>",
         list_intro="Here is what we check and clean at a visit. Your dentist explains what they see as they go.",
         items=[("Health history", "We ask about changes in your health and the medicines you take, so we can plan safe care."),
                ("Teeth and fillings", "Every tooth is checked for decay, cracks and worn fillings or crowns."),
                ("Gum check", "We check your gums and, if needed, measure the space between each tooth and the gum."),
                ("Cleaning", "Your hygienist removes plaque and tartar, then polishes and flosses. Fluoride if it would help."),
                ("Oral cancer screening", "A check of your cheeks, tongue, the roof and floor of your mouth and your throat."),
                ("X-rays when they are due", "Digital X-rays, only when they are due or needed.")],
         steps_h2="Your visit, <em>step by step</em>",
         steps=[("Call or text to book", "Pick a time that suits you. We're open Mondays until 6:00 pm."),
                ("Cleaning and exam", "Your hygienist cleans your teeth, then the dentist does your check-up. Tell us if anything is sensitive."),
                ("Your results, explained", "Before any treatment, you hear what turned up, which options fit and what each would cost.")],
         steps_img=("tc-checkup-mirror.webp", "A patient checking her smile in a hand mirror after a dental visit"),
         team=f"{DRS} is a general dentist, and our dental hygienists do your cleaning. If it's been a while since your last visit, tell us when you book and we plan the next steps together. {NERVOUS}",
         form_title="Request my check-up", form_sub="Leave your details and we contact you about the next openings.", form_button="Find me a time", form_field=day_select("gc"),
         faq_h2="Check-up and cleaning <em>questions</em>",
         faqs=[("How often should I get a check-up and cleaning?", "Every six months suits many people. If you have had gum disease, your hygienist may suggest every three or four months. We set a schedule for each person."),
               ("Is a check-up covered by insurance or CDCP?", "Each plan sets how often it pays for an exam, so check your plan or ask us. We bill most plans directly when they allow it. CDCP lists dental exams, cleanings and X-rays among the services it covers."),
               ("Can I have my exam and cleaning at the same visit?", "Yes. Your hygienist cleans your teeth and the dentist does your check-up at the same visit."),
               ("I'm nervous about cleanings. Can you help?", "Tell us when you book. We go at your pace and explain each step. Nitrous oxide is available; ask whether it suits your cleaning."),
               ("How much does a check-up cost?", "It depends on the type of exam and which X-rays you need. Call us before you book and we tell you what to expect.")],
         band_eyebrow="Due for a check-up?", band_h2="Request your <em>check-up and cleaning</em>", band_text="We bill your plan directly when it allows it, and accept CDCP."),

    dict(slug="dental-implants-appointment-mississauga", key="implants", img="tc-dr-ahmad.webp", pos="50% 9%",
         title="Dental Implants Mississauga | Town Centre Dental",
         desc="Missing a tooth? Request a dental implant consultation at Town Centre Dental, 3100 Ridgeway Drive, Mississauga. Call " + TEL + ".",
         eyebrow="Dental implants · Mississauga", h1="Dental implants in Mississauga, <em>book a consultation</em>",
         lead=f"A dental implant is a small titanium post that replaces the root of a missing tooth and holds a crown, bridge or denture. Treatment at Town Centre Dental starts with a consultation. {DRN} is a general dentist.",
         ticks=["An exam and X-rays to see whether an implant suits you", "Your options and an estimate before you decide", "Direct billing when your plan allows it", "Free parking at the plaza"],
         list_eyebrow="Implant options", list_h2="Ways to replace <em>missing teeth</em>",
         list_intro="At your consultation we look at your bone, your gums and your health, then explain which option fits.",
         items=[("One missing tooth", "A single implant holds a single crown. The teeth on either side are left as they are."),
                ("Several missing teeth", "When a few teeth in a row are missing, implants can sometimes hold a bridge across the gap."),
                ("A loose denture", "An implant-supported denture clips onto a small number of implants, so it is held more firmly."),
                ("Implant or bridge?", "A bridge needs the teeth beside the gap reshaped for crowns. An implant doesn't."),
                ("Not enough bone?", "A bone graft can rebuild the area first. Your X-rays at the consultation show how much bone is there."),
                ("Not sure yet?", "Come for the consultation. If an implant isn't a good fit, we go over a bridge or a denture.")],
         steps_h2="Implant treatment, <em>in stages</em>",
         steps=[("Consultation", "An exam, digital X-rays and a review of your health, then your options and an estimate."),
                ("Placing the implant", "The area is numbed with local anaesthetic and the post is placed in the jawbone."),
                ("Healing", "The bone bonds to the implant over a few months. We check how it is healing."),
                ("Your new tooth", "A crown made for your bite and shaded to match your teeth is fixed in place.")],
         steps_img=("tc-implant-model.webp", "A dental implant model held in a gloved hand"),
         team=f"{DRS} is a general dentist. He explains each option in plain language so you can make an informed choice. {REFERRAL}",
         pay_h2="Ask your plan <em>about coverage first</em>",
         cost_line="The cost depends on how many teeth are replaced and whether a graft is needed. You get an estimate for each option before you decide.",
         form_title="Request a consultation", form_sub="Leave your details and we text you to find a time.", form_button="Request my consultation", form_field=day_select("gi"),
         faq_h2="Dental implant <em>questions</em>",
         faqs=[("How much do dental implants cost in Mississauga?", "It depends on how many teeth are replaced, whether a tooth must be removed or bone rebuilt first, and the type of crown. You get an estimate at your consultation, before you decide."),
               ("Does getting an implant hurt?", "The area is numbed with local anaesthetic before the post is placed. Some tenderness and swelling for a few days afterwards is common. If you feel nervous, ask about nitrous oxide or oral moderate sedation."),
               ("How long does the whole process take?", "Several months, because the bone needs time to bond to the implant. Your plan may add or skip a step."),
               ("Am I a candidate for implants?", "The only way to know is an exam. We look at your jawbone, your gums, your general health and medications, and smoking. Implants are an adult treatment."),
               ("Does insurance cover implants?", "Some private plans pay part of the cost, so ask your plan for an estimate first. The Canadian Dental Care Plan does not cover implants.")],
         band_eyebrow="Missing a tooth?", band_h2="Request your <em>consultation</em>", band_text="Your options and an estimate for each, before you decide."),

    dict(slug="denture-dentist-appointment-mississauga", key="dentures", img="tc-dentures.webp", pos="60% 30%", dpos="10% 30%",
         title="Dentures Mississauga | Complete & Partial Dentures | Town Centre Dental",
         desc="Complete, partial and implant-supported dentures planned and fitted by a dentist at 3100 Ridgeway Drive, Mississauga. CDCP accepted. Call " + TEL + ".",
         eyebrow="Dentures · Mississauga", h1="Dentures in Mississauga, <em>planned and fitted by a dentist</em>",
         lead=f"Complete and partial dentures for adults missing some or all of their teeth, at 3100 Ridgeway Drive in Erin Mills. {DRN}, general dentist, examines your mouth, plans your dentures and fits them.",
         ticks=["Complete, partial and implant-supported dentures", "Adjusted at follow-up visits for fit", "Direct billing when your plan allows it, and CDCP", "Accessible entrance and free parking"],
         list_eyebrow="Denture options", list_h2="Which denture <em>fits your mouth?</em>",
         list_intro="The right type depends on how many teeth you have left, the health of those teeth and your gums, and how much jawbone there is.",
         items=[("Complete dentures", "Replace all the teeth in your upper or lower jaw. A gum-coloured base fits closely to your gums."),
                ("Partial dentures", "Fill gaps when some natural teeth remain, with clasps that hold onto your own teeth."),
                ("Implant-supported dentures", "Clip onto a small number of implants, so they are held more firmly. You still take them out to clean."),
                ("A loose or sore denture", "We check the fit and adjust it as your mouth changes over the years."),
                ("Teeth that can't be saved", "A dentist at the same office can remove them and plan your denture at the same time."),
                ("A bridge instead?", "If you still have strong teeth on both sides of a gap, a fixed bridge may be another choice.")],
         steps_h2="Your dentures, <em>step by step</em>",
         steps=[("Consultation", "An exam of your gums and any remaining teeth, and your options with their costs."),
                ("Planning and fitting", "Your dentures are planned for your mouth and fitted at the office."),
                ("Follow-up visits", "We adjust the fit. New dentures feel bulky at first, and most people adjust within a few weeks.")],
         steps_img=("tc-denture-model.webp", "A hand holding a denture"),
         team=f"{DRS} is a general dentist. In Ontario, both dentists and denturists can provide dentures. At Town Centre Dental, a dentist plans and fits them, and can also check your gums and remaining teeth.",
         pay=[("card", "Direct billing", "We bill most dental insurance plans directly when your plan allows it."),
              ("shield", "CDCP accepted", "The Canadian Dental Care Plan lists complete and partial dentures. Partial dentures need preauthorization first. CDCP does not cover implants."),
              ("info", "Costs before treatment", COST)],
         form_title="Request a denture consultation", form_sub="Leave your details and we text you to find a time.", form_button="Request my consultation", form_field=DENT,
         faq_h2="Denture <em>questions</em>",
         faqs=[("Do I see a dentist or a denturist for dentures?", "In Ontario, both can provide dentures. At Town Centre Dental, a dentist examines your mouth, plans your dentures and fits them."),
               ("Does CDCP cover dentures?", "The Canadian Dental Care Plan lists complete and partial dentures among the services it covers. Partial dentures need preauthorization. Your family income sets any co-payment, and we explain it before treatment."),
               ("What is it like getting used to new dentures?", "New dentures feel bulky at first, and you may notice more saliva for a few days. Most people adjust within a few weeks. Come back if any spot feels sore."),
               ("Can implants hold my denture in place?", "An implant-supported denture clips onto a small number of implants. It needs enough jawbone and minor surgery, so we check whether it is an option for you."),
               ("How much do dentures cost?", "It depends on the type of denture and whether any teeth need treatment first. We explain the cost before treatment starts.")],
         band_eyebrow="Thinking about dentures?", band_h2="Request your <em>denture consultation</em>", band_text="Your options and their costs, explained before you decide."),

    dict(slug="teeth-whitening-dentist-appointment-mississauga", key="whitening", img="tc-whitening.webp", pos="50% 60%", pm="50% 60%",
         title="Teeth Whitening Mississauga | In-Office & Take-Home | Town Centre Dental",
         desc="Professional teeth whitening at Town Centre Dental, 3100 Ridgeway Drive, Mississauga. In-office or take-home with custom trays. Teeth and gums checked first.",
         eyebrow="Teeth whitening · Erin Mills", h1="Professional teeth whitening <em>in Mississauga</em>",
         lead=f"In-office whitening or take-home whitening with custom trays, at 3100 Ridgeway Drive. We check your teeth and gums first. Treatment provided by {DRN}, general dentist, and his team.",
         ticks=["In-office or take-home, you choose", "Teeth and gums checked first", "Tell us if your teeth are sensitive", "Free parking at the plaza"],
         list_eyebrow="What whitening can fix", list_h2="Checked first, <em>then whitened</em>",
         list_intro="Coffee, tea, red wine, smoking, some medications and age can all leave teeth looking darker. Professional whitening uses a peroxide gel to lighten the natural colour of the enamel.",
         items=[("Food and drink stains", "Discolouration from coffee, tea, red wine and dark sauces."),
                ("Tobacco stains", "Yellow or brown staining from smoking or chewing tobacco."),
                ("Natural yellowing", "Teeth that have darkened gradually with age."),
                ("In-office whitening", "A stronger gel applied by our team in the chair, with your gums protected. Usually one appointment."),
                ("Take-home whitening", "Custom trays made for your teeth and a milder gel you wear for a set time each day."),
                ("When it won't work", "Crowns, veneers, bonding and fillings keep their colour. We plan around them so your smile matches.")],
         steps_h2="Whitening, <em>step by step</em>",
         steps=[("Call or text to book", "Tell us a day that suits you and we find a time."),
                ("Teeth and gums checked", "We look at what is causing the discolouration and talk about the shade you'd like."),
                ("In-office or take-home", "We help you choose. Results vary from person to person and fade gradually.")],
         steps_img=("tc-room.webp", "A treatment room at Town Centre Dental"),
         team=f"{DRS} is a general dentist. He and the team check your teeth and gums first, and suggest waiting if a cavity or gum problem needs treatment before whitening.",
         pay_h2="What whitening <em>costs</em>", pay_eyebrow="Costs",
         pay=[("info", "Costs before treatment", "The cost depends on the option you choose, so call us to ask. We explain the cost before we start."),
              ("card", "Insurance", "Whitening is a cosmetic treatment, so most insurance plans don't cover it."),
              ("shield", "CDCP", "The Canadian Dental Care Plan does not cover whitening.")],
         form_title="Request your whitening visit", form_sub="Leave your details and we text you to find a time.", form_button="Request my whitening visit", form_field=day_select("gw"),
         faq_h2="Teeth whitening <em>questions</em>",
         faqs=[("Which is better, in-office or take-home whitening?", "Both use a peroxide gel. In-office uses a stronger gel applied by our team, usually in one appointment. Take-home uses custom trays and a milder gel over a couple of weeks. We help you choose."),
               ("Will whitening make my teeth sensitive?", "Some people feel sensitivity. Tell us if your teeth are already sensitive, and we look for the cause before we start."),
               ("How long does whitening last?", "Whitening isn't permanent. Teeth slowly pick up new stains, and occasional touch-ups help keep your shade. Results vary from person to person."),
               ("Who should wait before whitening?", "We suggest waiting if you are pregnant or breastfeeding, for children whose teeth are still developing, or if a cavity or gum problem needs treatment first."),
               ("Does insurance or CDCP cover whitening?", "Whitening is cosmetic, so most plans don't cover it, and the Canadian Dental Care Plan does not cover it.")],
         band_eyebrow="Teeth whitening", band_h2="Request your <em>whitening visit</em>", band_text="In-office or take-home, with your teeth checked first."),
]


# ---------------------------------------------------------------- Meta ad pages

def meta_page(d):
    top = hero(d, ghl_slot("meta/" + d["slug"], d["form"]), "", proof(d["key"]) + d.get("more", ""))
    cards = "".join(f'<div class="card pad"><span class="ic">{ic(i)}</span><h3>{t}</h3><p>{p}</p></div>' for i, t, p in d["reasons"])
    why = (f'<section class="sec white"><div class="w stack center"><span class="eyebrow">{d["why_eyebrow"]}</span><h2>{d["why_h2"]}</h2>'
           f'<div class="grid" style="width:100%;text-align:left">{cards}</div><div class="btns">{to_form("m-why", d["cta"])}</div></div></section>')
    faqsec = (f'<section class="sec"><div class="w stack"><span class="eyebrow">Good to know</span><h2>{d["faq_h2"]}</h2>{faq(d["faqs"])}'
              f'<div class="btns">{to_form("m-faq", d["cta"])}{call("m-faq", "Call " + TEL, "btn line")}</div>'
              + (f'<p class="fineprint">{d["terms"]}</p>' if d.get("terms") else "") + '</div></section>')
    band = (f'<section class="ready sec"><div class="w row"><div class="stack"><span class="eyebrow">{d["band_eyebrow"]}</span><h2>{d["band_h2"]}</h2>'
            f'<p class="lead">{d["band_text"]}</p><div class="btns">{to_form("m-band", d["cta"], "btn white")}{text("m-band", "btn glass")}</div></div>'
            f'<div class="mini"><div><span>New patients</span><b>Welcome, all ages</b></div><div><span>Mondays</span><b>Until 6:00 pm</b></div>'
            f'{mini_pay(d["key"]) if d["key"] != "whitening" else ""}<div><span>Where</span><b>3100 Ridgeway Dr</b></div></div></div></section>')
    body = top + trust(d["key"]) + alternate(d["middle"] + why + faqsec + visit_section("m-visit")) + band
    return wrap(d["title"], d["desc"], body, d["cta"], "meta", False, d["faqs"])


def implant_quiz():
    q = [("How many teeth are missing?", ["One", "A few", "Most or all"]), ("Do you wear a denture now?", ["No", "Yes, a partial", "Yes, a full one"]),
         ("What matters most to you?", ["Looks natural", "Eating comfortably", "Cost"])]
    sets = "".join(f'<fieldset><legend>{t}</legend><div class="chips">' + "".join(f'<label class="chip"><input type="radio" name="mi{n}" value="{o}">{o}</label>' for o in opts) + '</div></fieldset>'
                   for n, (t, opts) in enumerate(q))
    return ('<form class="adform qz" data-lead="mi" data-thanks="implants" novalidate>'
            '<h2>Is an implant right for you?</h2><p class="muted">Three taps and your details, then we text you to find a time for your consultation.</p>' + sets + contact_fields("mi") +
            '<p class="err" role="alert" hidden></p><button class="btn go" type="submit">Request my consultation</button><p class="fine">' + SMS_CONSENT + '</p></form>')


IMPLANT_TABLE = ('<section class="sec"><div class="w stack"><span class="eyebrow">Compare your options</span><h2>Implant, bridge <em>or denture?</em></h2><div class="table-wrap"><table class="cmp">'
                 '<thead><tr><th scope="col"></th><th scope="col" class="hl">Implant</th><th scope="col">Bridge</th><th scope="col">Denture</th></tr></thead><tbody>'
                 '<tr><th scope="row">How it is held</th><td class="hl">Post in the jawbone</td><td>Crowns on the teeth beside the gap</td><td>Suction on the gums, or clasps on your own teeth</td></tr>'
                 '<tr><th scope="row">Removable?</th><td class="hl">No</td><td>No</td><td>Yes</td></tr>'
                 '<tr><th scope="row">Surgery needed?</th><td class="hl">Yes</td><td>No</td><td>No, unless teeth need removing</td></tr>'
                 '<tr><th scope="row">Teeth beside the gap</th><td class="hl">Left as they are</td><td>Reshaped for crowns</td><td>Clasps rest on some teeth (partial)</td></tr>'
                 '<tr><th scope="row">CDCP</th><td class="hl">Not covered</td><td>Ask us</td><td>Complete and partial dentures listed</td></tr></tbody></table></div>'
                 '<p class="swipe">Swipe the table for more →</p><p class="muted">The Canadian Dental Care Plan does not cover dental implants. Ask your private plan for an estimate first.</p>'
                 '<div class="btns"><a class="btn go" href="#form" data-cta="lead" data-loc="m-cmp">Take the 3-tap check</a></div></div></section>')

STEPS_IMG = ("<section class=\"sec\"><div class=\"w stack center\"><span class=\"eyebrow\">Your first visit</span><h2>Three steps, <em>start to finish</em></h2><ol class=\"steps slider\" style=\"width:100%;text-align:left\">"
             + ad_steps([
                 ("tc-front-desk.webp", "The front desk team at Town Centre Dental", "Request in a minute", "Leave your number and we contact you about the next openings."),
                 ("tc-waiting.webp", "The waiting room at Town Centre Dental", "Bring your plan details", "Insurance or CDCP details. We bill your plan directly when it allows it."),
                 ("tc-room.webp", "A treatment room at Town Centre Dental", "A clear plan", "We explain what we see and the cost before anything starts.")])
             + '</ol><p class="swipe">Swipe for more →</p><div class="btns"><a class="btn go" href="#form" data-cta="lead" data-loc="m-steps">Find me a time</a></div></div></section>')

META = [
    dict(slug="teeth-whitening-mississauga", key="whitening", img="tc-whitening.webp", pos="50% 60%", pm="50% 60%", cta="Request whitening",
         title="Teeth Whitening Mississauga | Town Centre Dental",
         desc="Professional teeth whitening at Town Centre Dental in Erin Mills, Mississauga. In-office or take-home with custom trays. Teeth and gums checked first.",
         eyebrow="Teeth whitening · Erin Mills", h1="Professional <em>teeth whitening</em>",
         lead="In-office whitening or take-home trays made for your teeth, at Town Centre Dental on Ridgeway Drive, Mississauga. Your teeth and gums are checked first.",
         form=leadform("mw", "Request your whitening visit", "Leave your details and we text you to find a time.", "Request my whitening visit",
                       '<label>Which option interests you?<select id="mw-opt"><option>In-office whitening</option><option>Take-home trays</option><option>Not sure yet</option></select></label>', "whitening"),
         ticks=["Teeth and gums checked first", "Tell us if your teeth are sensitive", f"Treatment provided by {DRN}, general dentist"],
         middle="",
         why_eyebrow="Two ways to whiten", why_h2="In-office <em>or take-home</em>",
         reasons=[("spark", "In-office whitening", "A stronger gel applied by our team in the chair, with your gums protected. Usually one appointment."),
                  ("tooth", "Take-home trays", "Trays made from impressions of your teeth and a milder gel you wear for a set time each day."),
                  ("shield", "Checked first", "We check that your teeth and gums are healthy and talk about the shade you'd like before we start.")],
         faq_h2="Before you <em>book</em>",
         faqs=[("How does professional whitening work?", "A peroxide gel lightens the natural colour of the enamel, with your dental team checking your teeth first and watching for sensitivity."),
               ("Will it make my teeth sensitive?", "Some people feel sensitivity. Tell us if your teeth are already sensitive, and we look for the cause before we start."),
               ("How white will my teeth get?", "Results vary from person to person, and they fade gradually. Occasional touch-ups help keep your shade."),
               ("Can I use my insurance?", "Whitening is cosmetic, so most insurance plans don't cover it, and the Canadian Dental Care Plan does not cover it. Call us to ask about the cost."),
               ("Do I need to be a Town Centre Dental patient?", "No. New patients are welcome. We check your teeth first to make sure whitening suits you.")],
         terms="Crowns, veneers, bonding and fillings don't whiten. We suggest waiting during pregnancy or breastfeeding. Results vary.",
         band_eyebrow="Teeth whitening", band_h2="Request your <em>whitening visit</em>", band_text="Leave your details and we text you to find a time."),

    dict(slug="new-patient-welcome-mississauga", key="new-patient", img="tc-team.webp", pos="50% 30%", cta="Find me a time",
         title="New Patients Welcome | Family Dentist Mississauga | Town Centre Dental",
         desc="Looking for a family dentist in Mississauga? Town Centre Dental on Ridgeway Drive welcomes new patients of all ages. Direct billing and CDCP.",
         eyebrow="New patients welcome · Mississauga", h1="Looking for a family dentist <em>in Mississauga?</em>",
         lead=f"Town Centre Dental on Ridgeway Drive in Erin Mills welcomes new patients of all ages, with no referral needed. {DRN} is a general dentist.",
         form=leadform("mn", "Request your first visit", "Leave your details and we contact you about the next openings.", "Find me a time",
                       WHO.replace("gf-who", "mn-who"), "new-patient"),
         ticks=["Direct billing when your plan allows it, and CDCP", MONDAY, "Free parking and a wheelchair-accessible entrance"],
         middle=STEPS_IMG,
         why_eyebrow="About the office", why_h2="Care that fits <em>real life</em>",
         reasons=[("users", "The whole family", "Babies, children, teens, adults and seniors, at one address."),
                  ("clock", "Mondays until 6:00 pm", ALT_SAT + ". Please call to confirm Fridays and Saturdays."),
                  ("card", "Direct billing", "We bill your plan directly when it allows it and accept CDCP."),
                  ("heart", "Nervous? Tell us", "We go at your pace and explain each step. Nitrous oxide and oral moderate sedation are available."),
                  ("info", "Costs up front", "We explain what we see and what it costs before anything starts."),
                  ("pin", "Easy to reach", "Free parking, accessible parking by the door and a MiWay stop in front of the clinic.")],
         faq_h2="Before your <em>first visit</em>",
         faqs=[("Are you accepting new patients?", "Yes, all ages, and you don't need a referral. Leave your number and we contact you about the next openings."),
               ("Do you accept CDCP?", "Yes. We accept the Canadian Dental Care Plan and bill Sun Life for you. We also bill most private plans directly when they allow it."),
               ("What happens at the first visit?", "A complete exam, a cleaning and X-rays if needed. Then we explain what we see and any costs before treatment."),
               ("Do you see kids?", "Yes, from babies to teens. Patients under 18 come with a parent or guardian to their first visit."),
               ("I'm nervous about the dentist. Can you help?", "Tell us when you book. We go at your pace and explain each step before we start. For treatment, we also offer nitrous oxide and oral moderate sedation.")],
         band_eyebrow="New patients welcome", band_h2="Request your <em>first visit</em>", band_text="Leave your details and we contact you about the next openings."),

    dict(slug="dental-implants-consultation-mississauga", key="implants", img="tc-dr-ahmad-sm.webp", pos="50% 12%", cta="Request a visit",
         title="Dental Implants Mississauga | Town Centre Dental",
         desc="Missing a tooth or tired of a loose denture? Request a dental implant consultation at Town Centre Dental in Erin Mills, Mississauga.",
         eyebrow="Dental implants · Erin Mills", h1="Missing a tooth? <em>Ask about dental implants.</em>",
         lead=f"Book a dental implant consultation at Town Centre Dental on Ridgeway Drive. {DRN} is a general dentist. {REFERRAL}",
         form=implant_quiz(),
         ticks=["An exam and X-rays, then your options and an estimate", "Direct billing when your plan allows it", "Free parking at the plaza"],
         middle=IMPLANT_TABLE + ('<section class="sec white"><div class="w split"><div class="stack"><span class="eyebrow">How it works</span><h2>Implant treatment, <em>in stages</em></h2><ol class="nsteps">'
                                 '<li><span><b>Consultation</b><p>An exam, digital X-rays and a review of your health, then your options and an estimate.</p></span></li>'
                                 '<li><span><b>Placing the implant</b><p>The area is numbed with local anaesthetic and the post is placed.</p></span></li>'
                                 '<li><span><b>Healing</b><p>The bone bonds to the implant over a few months.</p></span></li>'
                                 '<li><span><b>Your new tooth</b><p>A crown made for your bite and shaded to match.</p></span></li></ol>'
                                 '<div class="btns"><a class="btn go" href="#form" data-cta="lead" data-loc="m-steps">Request my consultation</a></div></div>'
                                 '<img class="photo" src="media/tc-implant-model.webp" alt="A dental implant model held in a gloved hand" loading="lazy"></div></section>'),
         why_eyebrow="Before you decide", why_h2="Clear answers <em>before you decide</em>",
         reasons=[("tooth", "Your options explained", "Implant, bridge or denture: we explain which may suit you, in plain language."),
                  ("info", "An estimate for each option", "You see your X-rays and get an estimate for each option before you decide."),
                  ("card", "Direct billing", "We bill your plan directly when it allows it. Ask your plan for an estimate first.")],
         faq_h2="Before you <em>book</em>",
         faqs=[("How much do implants cost?", "It depends on how many teeth are replaced, whether a tooth must be removed or bone rebuilt first, and the type of crown. You get an estimate at your consultation."),
               ("Does it hurt?", "The area is numbed with local anaesthetic before the post is placed. Some tenderness and swelling for a few days is common. Ask about nitrous oxide or oral moderate sedation if you feel nervous."),
               ("How long does it take?", "Several months, because the bone needs time to bond to the implant."),
               ("Can implants help a loose denture?", "An implant-supported denture clips onto a small number of implants, so it is held more firmly. We check whether it is an option for you."),
               ("What happens at the consultation?", "An exam of your teeth and gums, digital X-rays and a review of your health and medications. Then your options and an estimate, with no need to decide that day.")],
         band_eyebrow="Missing a tooth?", band_h2="Request your <em>consultation</em>", band_text="Three taps, then we text you to find a time."),
]


# ---------------------------------------------------------------- thank-you pages

def thanks(channel, msgs):
    js = ('<script>(function(){var k=location.hash.slice(1),M=' + json.dumps(msgs) + ',m=M[k]||M._,n="";try{n=sessionStorage.getItem("fw5-name")||""}catch(x){}'
          'document.getElementById("ty-h").textContent=m[0]+(n?", "+n:"")+"!";document.getElementById("ty-p").textContent=m[1];'
          'if(window.dataLayer)dataLayer.push({event:"lead_thanks",form:k,channel:"' + channel + '"});'
          '/* Live site: fire the conversion here. Meta: fbq("track","Lead"). Google Ads: gtag("event","conversion",{send_to:"AW-XXXX/XXXX"}). */})();</script>')
    body = (f'<section class="sec"><div class="w stack center" style="max-width:720px"><span class="ic tyok"><svg viewBox="0 0 24 24" fill="none" stroke-width="2.5" stroke-linecap="round"><path d="m5 12 5 5 9-10"/></svg></span>'
            f'<h1 id="ty-h" style="font-size:44px">Thank you!</h1><p class="lead" id="ty-p">We got your request. A team member will text or call you back.</p>'
            f'<div class="card pad" style="text-align:left;width:100%"><b>What happens next</b><ol class="nsteps" style="margin-top:8px">'
            f'<li><span><b>A text or call back</b><p>From Town Centre Dental, to the number you gave us, during open hours.</p></span></li>'
            f'<li><span><b>Pick your time</b><p>Reply to the text, or call us if that\'s easier.</p></span></li>'
            f'<li><span><b>See you on Ridgeway Drive</b><p>{ADDR}. Free parking at the plaza. Bring your insurance card or CDCP details.</p></span></li></ol></div>'
            f'<div class="btns">{call("thanks")}<a class="btn line" href="{C["maps"]}" {NT} data-cta="directions" data-loc="thanks">{ic("pin")}Directions</a></div>'
            f'<p class="fineprint">{FOOT_LINE}</p></div></section>')
    return wrap("Thank You | Town Centre Dental", "Thank you for contacting Town Centre Dental.", body, "Call now", channel, True).replace("</body>", js + "</body>")


G_THANKS = {"emergency": ["We got your request", f"A team member will text or call you back. In a lot of pain? Call {TEL} and we will do our best to see you as soon as possible."],
            "family": ["Welcome to Town Centre Dental", "We got your request. A team member will text or call you back to plan your family's visits."],
            "checkup": ["We got your request", "A team member will text or call you back to book your check-up and cleaning."],
            "implants": ["We got your request", "A team member will text or call you back to book your implant consultation."],
            "dentures": ["We got your request", "A team member will text or call you back to book your denture consultation."],
            "whitening": ["We got your request", "A team member will text or call you back to book your whitening visit."],
            "_": ["We got your request", "A team member will text or call you back."]}
M_THANKS = {"whitening": G_THANKS["whitening"], "implants": G_THANKS["implants"],
            "new-patient": ["Welcome to Town Centre Dental", "We got your request. A team member will text or call you back to book your first visit."], "_": G_THANKS["_"]}


# ---------------------------------------------------------------- all pages, for build.py

def all_campaign_pages():
    pages = {"g-" + p["slug"] + ".html": google_page(p) for p in GOOGLE}
    pages["g-thank-you.html"] = thanks("google", G_THANKS)
    pages.update({"m-" + p["slug"] + ".html": meta_page(p) for p in META})
    pages["m-thank-you.html"] = thanks("meta", M_THANKS)
    return pages
