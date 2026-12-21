"""Keep the built pages in step with source/.

SiteGround serves 1-website/ straight from GitHub and never runs the build, so a commit that
changes source/ without the rebuilt pages would never reach the site.

  python3 source/stamp.py            records that the pages were just rebuilt from the current
                                     source/ (rebuild.py runs this after a clean check)
  python3 source/stamp.py --verify   run by the pre-commit hook (.githooks/pre-commit): stops the
                                     commit if source/ changed since the last rebuild, or if rebuilt
                                     pages were left out of the commit
"""
import hashlib, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STAMP = os.path.join(HERE, "build-stamp.txt")
BUILT = ["1-website", "3-booking-and-messaging/booking-and-text-journey.html", "source/build-stamp.txt"]


def fingerprint():
    h = hashlib.sha256()
    for root, dirs, files in os.walk(HERE):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__")
        for f in sorted(files):
            p = os.path.join(root, f)
            if f.startswith(".") or f.endswith(".pyc") or p == STAMP:
                continue
            h.update(os.path.relpath(p, HERE).replace(os.sep, "/").encode() + b"\0")
            with open(p, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()


if "--verify" not in sys.argv:
    with open(STAMP, "w") as fh:
        fh.write(fingerprint() + "\n")
    sys.exit(0)

saved = open(STAMP).read().strip() if os.path.exists(STAMP) else ""
if saved != fingerprint():
    sys.exit("Commit stopped: source/ changed since the last rebuild, so the pages SiteGround serves would be out of date.\n"
             "Run  python3 source/rebuild.py  (it must end with 0 errors), then  git add -A  and commit again.")
left = [l for l in subprocess.run(["git", "status", "--porcelain", "--", *BUILT], cwd=REPO,
                                  capture_output=True, text=True, check=True).stdout.splitlines() if l[1:2] != " "]
if left:
    sys.exit("Commit stopped: rebuilt pages aren't in this commit, and SiteGround only serves what is committed:\n  "
             + "\n  ".join(left[:10]) + ("\n  ..." if len(left) > 10 else "") + "\nRun  git add -A  and commit again.")
