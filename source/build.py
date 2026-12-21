"""Build every Town Centre page into one flat folder (FW_OUT). Normally run through rebuild.py."""
import common as CM
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pages_campaigns as CP

OUT = os.environ.get("FW_OUT")
if not OUT:
    sys.exit("Set FW_OUT to an empty folder, or run rebuild.py instead.")
os.makedirs(OUT, exist_ok=True)

# Town Centre: ad landing pages only. The website is the developer's WordPress site, so no website pages are built here.
pages = {}
pages.update(CP.all_campaign_pages())   # Google Ads (g-*) and Meta (m-*) pages for lp/google/ and lp/meta/
for name, html_ in pages.items():
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(CM.public_code(html_))
print(len(pages), "pages built")
