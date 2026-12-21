"""Rebuild every Town Centre page from source, place it in the repo folders, and check it.

Run from anywhere:  python3 source/rebuild.py
Exit code 0 means the pages are ready to commit, and stamp.py records which source they came from.
Commit the rebuilt pages together with the source change: SiteGround serves 1-website/ straight
from GitHub and never runs this build. Needs Python 3.9 or newer, no extra packages.
"""
import os, sys, shutil, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PY = sys.executable

with tempfile.TemporaryDirectory() as flat:
    if subprocess.run([PY, os.path.join(HERE, "build.py")], env=dict(os.environ, FW_PROD="1", FW_OUT=flat)).returncode:
        sys.exit(1)   # build.py printed why
    # these are fully generated, so clear them first (pages that were removed must not linger)
    shutil.rmtree(os.path.join(REPO, "1-website"), ignore_errors=True)
    shutil.rmtree(os.path.join(REPO, "on-hold"), ignore_errors=True)
    journey = os.path.join(REPO, "3-booking-and-messaging", "booking-and-text-journey.html")
    if os.path.exists(journey):
        os.remove(journey)
    subprocess.run([PY, os.path.join(HERE, "export.py"), flat, os.path.join(HERE, "static"), REPO], check=True)

code = subprocess.run([PY, os.path.join(HERE, "check.py"), REPO]).returncode
if code == 0:
    subprocess.run([PY, os.path.join(HERE, "stamp.py")], check=True)
sys.exit(code)
