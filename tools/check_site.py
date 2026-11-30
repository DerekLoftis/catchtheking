"""Sanity checks run on every push and pull request (see .github/workflows/check-site.yml).

- every .ics file has matching BEGIN/END blocks and at least one event
- every feed linked from the home, subscribe and calendar pages exists in the repo
- no page still points at the old proposed vims.edu/kingtide/<year>/... feed paths
Standard library only.  Usage: python tools/check_site.py
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from site_config import BASE_URL  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []

for f in sorted(ROOT.glob("*/*/ics/*.ics")):
    t = f.read_text(encoding="utf-8")
    for tag in ("VCALENDAR", "VEVENT", "VTIMEZONE"):
        if t.count(f"BEGIN:{tag}") != t.count(f"END:{tag}"):
            errors.append(f"{f.relative_to(ROOT)}: BEGIN/END:{tag} mismatch")
    if t.count("BEGIN:VEVENT") == 0:
        errors.append(f"{f.relative_to(ROOT)}: no events")

pages = [ROOT / "index.html", ROOT / "subscribe" / "index.html", *ROOT.glob("*/*/index.html")]
for p in pages:
    if not p.exists():
        errors.append(f"missing page {p.relative_to(ROOT)}")
        continue
    t = p.read_text(encoding="utf-8")
    if re.search(r"vims\.edu(/|%2F)kingtide(/|%2F)20\d\d(?!(/|%2F)archive)", t):
        errors.append(f"{p.relative_to(ROOT)}: still links to old vims.edu/kingtide/<year> feed path")
    for url in set(re.findall(re.escape(BASE_URL) + r"[^\"'\s<>)]+\.ics", t)):
        local = ROOT / url[len(BASE_URL):]
        if not local.exists():
            errors.append(f"{p.relative_to(ROOT)}: links to {url} but {local.relative_to(ROOT)} is missing")

n_ics = len(list(ROOT.glob("*/*/ics/*.ics")))
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {n_ics} calendar feeds, {len(pages)} pages checked")
