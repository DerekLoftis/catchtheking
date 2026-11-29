"""Point a built calendar's calendar-feed links at this site.

The calendar pipelines in src/<year>/<state>/ were first written for a
proposed vims.edu hosting path. This script rewrites every form of that path
(plain https, webcal://, URL-encoded inside Google Calendar subscribe links,
and the short display text) to the GitHub Pages address in site_config.py.

It works on a published calendar folder in place:
  index.html                      (interactive calendar)
  *_data.xlsx                     (Calendar subscriptions sheet etc.)
  *_print.pdf                     (footer "Phone calendar:" line)

Usage:  python tools/repoint_links.py 2027 va
        python tools/repoint_links.py 2027 md --old-path kingtide/2027/md/ics/

Running it twice is harmless: once the old path is gone there is nothing to
replace.
"""
import argparse
import pathlib
import shutil
import sys
import tempfile
import urllib.parse
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from site_config import BASE_URL, ics_dir_url  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Where each calendar's pipeline originally pointed its feeds.
DEFAULT_OLD = {
    ("2027", "va"): "www.vims.edu/kingtide/2027/ics/",
    ("2027", "ga"): "www.vims.edu/kingtide/2027/ga/ics/",
    ("2027", "md"): "www.vims.edu/kingtide/2027/md/ics/",
}


def replacements(old_hostpath: str, new_url: str):
    """Ordered (old, new) pairs, longest/most specific first."""
    new_hostpath = new_url.split("://", 1)[1]
    old_short = old_hostpath.removeprefix("www.")
    new_short = new_hostpath
    pairs = [
        # The note under the calendar that said the links were not live yet.
        (f"Calendar subscribe links go live once the .ics files are posted at {old_short}.",
         f"Calendar feeds are posted at {new_short}. Subscribe once and your calendar picks up any updates."),
        ("https://" + old_hostpath, new_url),
        ("http://" + old_hostpath, new_url),
        ("webcal://" + old_hostpath, "webcal://" + new_hostpath),
        (urllib.parse.quote("webcal://" + old_hostpath, safe=""),
         urllib.parse.quote("webcal://" + new_hostpath, safe="")),
        (urllib.parse.quote(old_hostpath, safe=""), urllib.parse.quote(new_hostpath, safe="")),
        (old_hostpath, new_hostpath),
        (old_short, new_short),
    ]
    return pairs


def apply(text: str, pairs):
    n = 0
    for a, b in pairs:
        c = text.count(a)
        if c:
            text = text.replace(a, b)
            n += c
    return text, n


def fix_html(path, pairs):
    t = path.read_text(encoding="utf-8")
    t, n = apply(t, pairs)
    path.write_text(t, encoding="utf-8")
    return n


def fix_xlsx(path, pairs):
    """Rewrite strings inside the workbook's XML parts (keeps all formatting)."""
    total = 0
    tmp = pathlib.Path(tempfile.mkstemp(suffix=".xlsx")[1])
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith((".xml", ".rels")):
                s, n = apply(data.decode("utf-8"), pairs)
                total += n
                data = s.encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, path)
    return total


def fix_pdf(path, old_hostpath, new_url):
    """Swap the short display path printed in each page footer."""
    try:
        import pymupdf
    except ImportError:
        print("  pymupdf not installed; skipping PDF (pip install pymupdf)")
        return 0
    old_short = old_hostpath.removeprefix("www.")
    new_short = new_url.split("://", 1)[1]
    doc = pymupdf.open(path)
    n = 0
    for page in doc:
        hits = page.search_for(old_short)
        if not hits:
            continue
        size = 6.75
        for span in (s for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])
                     for s in l["spans"] if old_short in s["text"]):
            size = span["size"]
        for r in hits:
            page.add_redact_annot(r, fill=(1, 1, 1))
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE)
        for r in hits:
            page.insert_text((r.x0, r.y1 - size * 0.22), new_short, fontsize=size * 0.94,
                             fontname="helv", color=(0.36, 0.40, 0.43))
            n += 1
    if n:
        tmp = path.with_suffix(".tmp.pdf")
        doc.save(tmp, garbage=3, deflate=True)
        doc.close()
        shutil.move(tmp, path)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("year")
    ap.add_argument("state")
    ap.add_argument("--old-path", help="old host+path of the ics folder, e.g. www.vims.edu/kingtide/2027/ics/")
    a = ap.parse_args()
    old = a.old_path or DEFAULT_OLD.get((a.year, a.state))
    if not old:
        sys.exit("No known old path for this calendar; pass --old-path")
    new = ics_dir_url(a.year, a.state)
    folder = ROOT / a.year / a.state
    pairs = replacements(old, new)
    print(f"{a.year}/{a.state}: {old} -> {new}")
    for p in sorted(folder.glob("*.html")):
        print(f"  {p.name}: {fix_html(p, pairs)} replacements")
    for p in sorted(folder.glob("*.xlsx")):
        print(f"  {p.name}: {fix_xlsx(p, pairs)} replacements")
    for p in sorted(folder.glob("*.pdf")):
        print(f"  {p.name}: {fix_pdf(p, old, new)} replacements")


if __name__ == "__main__":
    main()
