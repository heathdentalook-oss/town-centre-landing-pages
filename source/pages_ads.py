from common import *
from content import OPEN, LINKS

AD_CSS = '''<style>
.adhead{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
.adhead .w{display:flex;align-items:center;gap:14px;padding-block:10px}
.adhead .brand{pointer-events:none}
.adhead .tel{margin-left:auto;font-weight:800;color:var(--navy);text-decoration:none;display:inline-flex;gap:8px;align-items:center;font-size:17px}
.adhead .tel svg{width:20px;height:20px;color:var(--fern)}
.adhero{position:relative;background:var(--navy);color:#fff;overflow:hidden}
.adhero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.adhero::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,36,80,.89),rgba(11,36,80,.69) 55%,rgba(11,36,80,.34))}
.adhero.red::after{background:linear-gradient(90deg,rgba(84,26,16,.89),rgba(84,26,16,.74) 55%,rgba(84,26,16,.39))}
.adhero .w{position:relative;z-index:1;display:grid;grid-template-columns:1.1fr .9fr;gap:40px;align-items:center;padding-block:56px 64px}
.adhero .w>*{min-width:0}
.adhero p{color:#E4EAF5}.adhero .eyebrow{color:var(--mint)}.adhero h1 em{color:#FFC94D}
.adhero .ticks{list-style:none;padding:0;display:grid;gap:8px;font-weight:600}
.adhero .ticks li{display:flex;gap:10px}.adhero .ticks li::before{content:"✓";color:var(--mint);font-weight:800}
.adform{background:#fff;color:var(--navy);border-radius:22px;padding:24px;display:grid;gap:12px;box-shadow:0 20px 50px rgba(0,0,0,.25)}
.adform h2{font-size:28px!important}
.adform label{font-size:15px;font-weight:600;display:grid;gap:5px}
.adform input,.adform select{font:inherit;font-size:17px;padding:12px 14px;border:1px solid #B9C0CC;border-radius:12px;min-height:52px;color:var(--navy);background:#fff}
.adform .fine{font-size:13px;color:var(--muted)}
.trust{background:#fff;border-bottom:1px solid var(--line)}
.trust .w{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding-block:18px;text-align:center}
.trust b{display:block;font-family:var(--serif);font-weight:400;font-size:26px;line-height:1.1}
.trust span{font-size:14px;color:var(--muted)}
.adbar{display:none;position:sticky;bottom:0;z-index:15;background:#fff;border-top:1px solid var(--line);padding:10px 12px calc(10px + env(safe-area-inset-bottom,0px));gap:8px}
.adbar .btn{flex:1;min-height:52px;padding:8px 6px;box-shadow:none;font-size:16px}
.adfoot{background:var(--navy);color:#C9D3E6;font-size:14px;padding-block:22px 90px;border-radius:0 0 14px 14px}
.adfoot .w{display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}
.adfoot a{color:#fff}
.qz{display:grid;gap:14px}
.qz fieldset{border:0;padding:0;margin:0;display:grid;gap:8px}
.qz legend{font-weight:700;margin-bottom:6px}
.qz .chips label{cursor:pointer}
.qz input[type=radio]{accent-color:var(--orange);margin-right:6px}
.adhero.red{background:#5A1F14}
@container site (min-width:1000px){.adhero>img.face{left:auto;right:0;top:0;width:50%;height:360px;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%),linear-gradient(0deg,transparent 0,#000 28%);-webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent 0,#000 30%),linear-gradient(0deg,transparent 0,#000 28%);mask-composite:intersect}.adhero::after{background:linear-gradient(90deg,rgba(11,36,80,.89) 0%,rgba(11,36,80,.72) 45%,rgba(11,36,80,.3) 70%,rgba(11,36,80,.2) 100%)}.adhero.red::after{background:linear-gradient(90deg,rgba(84,26,16,.89) 0%,rgba(84,26,16,.74) 45%,rgba(84,26,16,.34) 70%,rgba(84,26,16,.24) 100%)}.adhero:not(.mhero) .w>:last-child{align-self:start;margin-top:236px}.mhero .adform{margin-top:236px}.mhero .w{grid-template-rows:auto 1fr}.adhero .w{align-items:start}}
@container site (max-width:900px){.adhero .w{grid-template-columns:1fr}.trust .w{grid-template-columns:1fr 1fr}}
@container site (max-width:620px){.adhead .w{gap:8px}.adhead .tel{font-size:15px;gap:5px;white-space:nowrap;flex:none}.adhead .tel svg{width:17px;height:17px}.adhead .w{display:grid;grid-template-columns:auto auto;justify-content:space-between;align-items:center;gap:6px 10px}.adhead .brand{grid-column:1/3}.adhead .tel{margin-left:0;justify-self:start}.adhead .btn{display:inline-flex;justify-self:end;white-space:nowrap}.adbar{display:flex}.adhero .w{padding-block:36px 40px}}

@container site (max-width:999px){.adhero>img{position:relative;inset:auto;display:block;width:100%;height:250px;object-fit:cover}.adhero::after{background:linear-gradient(180deg,rgba(11,36,80,0) 0,rgba(11,36,80,0) 160px,var(--navy) 250px)}.adhero.red::after{background:linear-gradient(180deg,rgba(90,31,20,0) 0,rgba(90,31,20,0) 160px,#5A1F14 250px)}.adhero .w{padding-top:4px}}
@container site (max-width:620px){.adhero>img{height:200px}.adhero::after{background:linear-gradient(180deg,rgba(11,36,80,0) 0,rgba(11,36,80,0) 120px,var(--navy) 200px)}.adhero.red::after{background:linear-gradient(180deg,rgba(90,31,20,0) 0,rgba(90,31,20,0) 120px,#5A1F14 200px)}.adhero .w{padding-top:4px}}
@container site (max-width:420px){.adhead .w{padding-inline:14px}.adhead .tel{font-size:15px;gap:6px}.adhead .tel svg{width:19px;height:19px}.adhead .btn{padding:8px 14px;font-size:14.5px}}
@container site (max-width:385px){.adhead .tel{font-size:14px;gap:5px}.adhead .tel svg{width:18px;height:18px}.adhead .btn{padding:8px 10px;font-size:13.5px}}@container site (max-width:350px){.adhead .w{padding-inline:10px;column-gap:6px}.adhead .tel{font-size:13.5px}.adhead .tel svg{width:17px;height:17px}.adhead .btn{padding:8px 9px;font-size:13px}}
/* phones: the sticky bar at the bottom holds Call and the main button, so the header is just the logo (Marwan, 10 Dec) */
@container site (max-width:620px){.adhead .w>.tel,.adhead .w>.btn{display:none}}
.trust a{color:inherit;text-decoration:none;border-radius:12px}.trust a:hover b,.trust a:focus-visible b{text-decoration:underline}
.stl{display:block;text-decoration:none;color:inherit}.stl:hover .status{text-decoration:underline}#visit{scroll-margin-top:80px}
</style>'''

def adhead(cta, cta_href="#form", call_first=False):
    """Logo left (it doesn't link anywhere on an ad page), then the phone icon, the number and the page's own button together."""
    btn = f'<a class="btn go sm" href="tel:{C["telh"]}" data-cta="call" data-loc="ad-head">{ic("phone")}Call now</a>' if call_first else f'<a class="btn go sm" href="{cta_href}" data-cta="lead" data-loc="ad-head">{e(cta)}</a>'
    return (f'<header class="adhead"><div class="w"><span class="brand"><img class="logo" src="media/tc-logo.svg" alt="{e(C["name"])}" width="174" height="58"></span>'
            f'<a class="tel" href="tel:{C["telh"]}" data-cta="call" data-loc="ad-head" aria-label="Call {C["tel"]}">{ic("phone")}<span>{C["tel"]}</span></a>{btn}</div></header>')

def adbar(cta, call_first=False):
    if call_first:
        return f'<div class="adbar"><a class="btn go" href="tel:{C["telh"]}" data-cta="call" data-loc="ad-bar">{ic("phone")}Call now</a><button class="btn line" data-contact="text" data-loc="ad-bar">{ic("msg")}Text us</button></div>'
    return f'<div class="adbar"><a class="btn line" href="tel:{C["telh"]}" data-cta="call" data-loc="ad-bar">{ic("phone")}Call</a><a class="btn go" href="#form" data-cta="lead" data-loc="ad-bar">{e(cta)}</a></div>'

DR = DENTISTS[0]   # DR["name"] (the full name) the first time on a page, DR["short"] after that
NT = 'target="_blank" rel="noopener"'

def trust(key=""):
    """Only facts anyone can check (RCDSO): no ratings, reviews or years. Whitening: no billing or CDCP; implants: no CDCP."""
    hours = f'<a href="#visit" data-cta="hours" data-loc="trust"><b>Mon until 6 pm</b><span>alternating Saturdays</span></a>'
    newp = '<div><b>New patients</b><span>welcome, all ages</span></div>'
    gd = f'<div><b>General dentist</b><span>{DR["name"]}</span></div>'
    bill = f'<a href="{LINKS["insurance"]}" {NT} data-cta="insurance" data-loc="trust"><b>Direct billing</b><span>when your plan allows ↗</span></a>'
    cdcp = f'<a href="{LINKS["cdcp"]}" {NT} data-cta="cdcp" data-loc="trust"><b>CDCP</b><span>accepted ↗</span></a>'
    park = f'<a href="{C["maps"]}" {NT} data-cta="directions" data-loc="trust"><b>Free parking</b><span>3100 Ridgeway Dr ↗</span></a>'
    cells = {"whitening": [hours, newp, park, gd], "implants": [hours, newp, bill, gd]}.get(key, [hours, newp, bill, cdcp])
    return '<div class="trust"><div class="w">' + "".join(cells) + '</div></div>'

def ad_steps(items):
    """The three first-visit steps, each a link: request here, insurance and CDCP, and the first visit guide on the website (new tab)."""
    nt = ' ' + NT
    links = [("#form", "", "Request a time"), (LINKS["cdcp"], nt, "Insurance and CDCP"), (LINKS["home"] + "patient-information/your-first-visit/", nt, "First visit guide")]
    return "".join(f'<li><a href="{h}"{x} data-cta="step" data-loc="ad-steps"><span class="pic"><img class="ph" src="media/{i}" alt="{e(a)}" loading="lazy"></span>'
                   f'<span class="txt"><b>{t}</b><p>{d}</p><span class="go2">{g} →</span></span></a></li>' for (i, a, t, d), (h, x, g) in zip(items, links))


REQ = '<span class="req" aria-hidden="true">*</span>'


def contact_fields(fid):
    """Full name, phone and email, as on the GHL forms the team supplies (Marwan, 21 Dec: Crossroads pattern)."""
    return (f'<label><span>Full name {REQ}</span><input id="{fid}-name" autocomplete="name" required></label>'
            f'<label><span>Phone number {REQ}</span><input id="{fid}-tel" type="tel" inputmode="tel" autocomplete="tel" required></label>'
            f'<label><span>Email address {REQ}</span><input id="{fid}-email" type="email" autocomplete="email" required></label>')


def leadform(fid, title, sub, button, extra_field, thanks):
    """Placeholder form inside the GHL slot: the form people see until the real GHL embed replaces it."""
    return (f'<form class="adform" data-lead="{fid}" data-thanks="{thanks}" novalidate><h2>{title}</h2><p class="muted">{sub}</p>'
            + contact_fields(fid) + extra_field +
            f'<p class="err" role="alert" hidden></p><button class="btn go" type="submit">{e(button)}</button><p class="fine">' + SMS_CONSENT + '</p></form>')


def ghl_slot(page, form):
    """One GHL slot per ad page, in the hero. Developers: replace the placeholder <form> inside with the GHL embed
    (an iframe about 440 wide). The card hugs what it holds: its final height comes from the GHL embed."""
    return (f'<!-- GHL FORM SLOT "{page}": replace the placeholder form below with the GHL embed (iframe about 440 wide). Keep the wrapper and its id. The card grows with the embed: its final height comes from the GHL form. -->'
            f'<div class="ghl-slot" id="form" data-ghl-slot="{page}" data-ghl="replace with GHL embed">{form}</div>')

