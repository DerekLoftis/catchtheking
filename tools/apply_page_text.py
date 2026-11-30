"""Apply the shared 2027 calendar page wording and layout fixes to a state's web_template.html and its built
index.html (the built page is the template with data inlined, so both get the same edits).

Usage:  python tools/apply_page_text.py <state> "<coast phrase>" "<area phrase>"
  e.g.  python tools/apply_page_text.py fl "the Florida coast" "Florida"

- Intro paragraph (Derek, 2026-11-30; all states except VA): Catch the King origin + Guinness World Record wording.
- Intro links in two columns, two per line, with wider spacing.
- Document head: doctype, UTF-8 charset and phone viewport (the templates began at <title>, so phones got the
  desktop layout and the page ran in quirks mode).
- Bottom region strip pinned to the bottom of the day cell (`.day>span{position:relative}` was overriding it).
Safe to re-run: each edit is skipped if already applied.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

INTRO = ('<p><b>Catch the King</b> is a community science tidal flood mapping effort, originated in Virginia by Wetlands Watch, '
         'the Virginia Institute of Marine Science (VIMS), and Virginia local media organizations. Catch the King is the '
         'Guinness World Record-holding initiative that invites community volunteers to use Wetlands Watch\'s "Sea Level Rise" '
         'mobile app to collect king tide and storm tide inundation data in their neighborhoods. This dynamic calendar brings '
         'the same approach to {coast}. It shows when the highest tides of 2027 are most likely to inundate low-lying areas in '
         '{area}, so you can plan flood mapping all year.</p>')

LINKS_OLD = ".intro .links{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px}"
LINKS_NEW = (".intro .links{display:grid;grid-template-columns:repeat(2,max-content);gap:4px 32px;font-size:14px}\n"
             "@media (max-width:520px){.intro .links{grid-template-columns:minmax(0,1fr)}}")
STRIP_OLD = ".strip{position:absolute;"
STRIP_NEW = ".day>.strip{position:absolute;"


HEAD = '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'


def patch(text, state, coast, area):
    if not text.lstrip().lower().startswith("<!doctype"):
        text = HEAD + text
    if LINKS_OLD in text:
        text = text.replace(LINKS_OLD, LINKS_NEW)
    if STRIP_NEW not in text:
        assert text.count(STRIP_OLD) == 1, "strip css"
        text = text.replace(STRIP_OLD, STRIP_NEW)
    if state != "va":
        m = re.search(r'<p><b>Catch the King</b> is [^\n]*?</p>', text)
        assert m, "intro paragraph"
        text = text[:m.start()] + INTRO.format(coast=coast, area=area) + text[m.end():]
    return text


def main():
    state, coast, area = sys.argv[1], sys.argv[2], sys.argv[3]
    for p in (ROOT / "src" / "2027" / state / "web_template.html", ROOT / "2027" / state / "index.html"):
        t = p.read_text(encoding="utf-8")
        p.write_text(patch(t, state, coast, area), encoding="utf-8")
        print("patched", p.relative_to(ROOT))


if __name__ == "__main__":
    main()
