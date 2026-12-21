"""This site's layout: the look that differs from clinic to clinic (see layout-system.md in the website-building-agent skill).

A layout is 7 parts: header, homepage hero, section style, services display, fonts, shapes and footer. Everything else
(pages, services, contact, the header rule, booking, Text us, ad pages, compliance) is the same on every Dentalook site
and stays in the other source files.

The template's own look is layout L01 "Fernwood". A different layout changes only what it needs:
  FONTS          the Google Fonts <link> tag for its fonts (None keeps the template's fonts)
  header(html, cur), footer(html), home_hero(html), home_services(html), page_hero(html)
                 each gets the template's HTML for that part and returns it unchanged, adjusted, or replaced
  static/assets/layout.css
                 the layout's styles, loaded after site.css on every page (ad pages too: scope website-only rules
                 under .lay-web, ad-page rules under .lay-ad)
Rules: take every fact (name, phone, hours, CTA wording) from content.py and common.py, never type it here, so the
layout can be reused by a clinic far away (save it with the skill's save_layout.py). The clinic's colours stay in
site.css :root, not here. The header rule, one-click calls, the Text us form and the phone bottom bar never change.
"""
LAYOUT = "TC"
LAYOUT_NAME = "Town Centre staging look (ad pages only)"
# The fonts of the developer's Town Centre site (Elementor kit): Poppins headings, Manrope text
FONTS = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Poppins:wght@500;600;700&display=swap">'


def header(html, cur):
    return html


def footer(html):
    return html


def home_hero(html):
    return html


def home_services(html):
    return html


def page_hero(html):
    return html
