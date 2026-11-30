"""Build the site's home page (index.html) and subscribe page (subscribe/index.html)
from calendars.json and the .ics files in each calendar's ics/ folder.

Usage:  python tools/build_index.py
Standard library only.
"""
import html
import json
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from site_config import BASE_URL, ics_dir_url  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

CSS = """
:root{--bg:#f7f9fb;--card:#fff;--ink:#14202b;--muted:#5b6b78;--line:#d9e1e8;--accent:#1f5f8b;--accent-ink:#fff;--king:#0b3c5d;--amp:#9cc7e4}
@media (prefers-color-scheme:dark){:root{--bg:#0f1720;--card:#16212c;--ink:#e6edf3;--muted:#9aabb9;--line:#2a3846;--accent:#5aa9dd;--accent-ink:#0f1720;--king:#5aa9dd;--amp:#2d5a7a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:960px;margin:0 auto;padding:32px 16px 64px}
header img{height:72px;width:auto}
h1{font-size:1.9rem;line-height:1.2;margin:.4em 0 .2em}
h2{font-size:1.3rem;margin:1.8em 0 .5em}
h3{font-size:1.05rem;margin:1.2em 0 .3em}
p.lede{color:var(--muted);max-width:62ch;margin-top:0}
a{color:var(--accent)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;display:flex;flex-direction:column;gap:8px}
.card h3{margin:0}
.card p{margin:0;color:var(--muted);font-size:.95rem}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:8px}
.btn{display:inline-block;padding:7px 12px;border-radius:8px;border:1px solid var(--line);text-decoration:none;font-size:.9rem;color:var(--ink);background:var(--card)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.btn:hover{border-color:var(--accent)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.93rem}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
td.links{white-space:nowrap}
td.links a{margin-right:10px}
.wrap{overflow-x:auto}
ol li{margin:.25em 0}
.note{color:var(--muted);font-size:.9rem}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.85rem}
footer img{max-width:100%;height:auto;margin-top:12px;background:#fff;border-radius:8px;padding:6px}
code{background:var(--line);padding:1px 5px;border-radius:4px;font-size:.88em;word-break:break-all}
"""


def gauges(year, state):
    out = []
    for f in sorted((ROOT / year / state / "ics").glob("*.ics")):
        txt = f.read_text(encoding="utf-8")
        m = re.search(r"^X-WR-CALNAME:(.*)$", txt, re.M)
        name = m.group(1).strip() if m else f.stem
        name = re.split(r"\s+-\s+", name)[-1]
        n = txt.count("BEGIN:VEVENT")
        url = ics_dir_url(year, state) + f.name
        hostpath = url.split("://", 1)[1]
        out.append(dict(
            name=name, file=f.name, events=n, url=url,
            google="https://calendar.google.com/calendar/r?cid=" + urllib.parse.quote("webcal://" + hostpath, safe=""),
            apple="webcal://" + hostpath,
            outlook="https://outlook.live.com/calendar/0/addfromweb?url=" + urllib.parse.quote(url, safe="")
                    + "&name=" + urllib.parse.quote(name + " high tides " + year, safe=""),
        ))
    out.sort(key=lambda g: g["name"])
    return out


def page(title, body, depth):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="Catch the King tidal flooding calendars: when the highest tides are expected near you, with phone calendar feeds.">
<link rel="icon" href="{up}assets/CTK_crown_clean.png">
<style>{CSS}</style></head>
<body><main>
<header><a href="{up}"><img src="{up}assets/CTK2027_king_cutout.png" alt="Catch the King"></a></header>
{body}
<footer>
<p>Catch the King is a community science king tide flood mapping effort led by Wetlands Watch and the Virginia Institute of Marine Science (VIMS) Center for Coastal Resources Management, with local media and community partners.
Tide predictions come from NOAA CO-OPS. The chances shown on each calendar are estimates from past water levels and are not a flood forecast; check
<a href="https://tidesandcurrents.noaa.gov/high-tide-flooding/monthly-outlook.html">NOAA's Monthly High Tide Flooding Outlook</a>, your National Weather Service water level forecast, or
<a href="https://cmap22.vims.edu/SCHISM/TidewatchViewer.html">VIMS Tidewatch</a> before you go.</p>
<p><a href="https://www.vims.edu/kingtide/">VIMS | Catch the King</a> · <a href="https://wetlandswatch.org/catchtheking">Wetlands Watch | Catch the King</a></p>
<img src="{up}assets/CTK2027_community_partners_logos.png" alt="Catch the King community partners">
</footer>
</main></body></html>
"""


def build():
    cfg = json.loads((ROOT / "calendars.json").read_text())["calendars"]
    years = sorted({c["year"] for c in cfg}, reverse=True)

    # Home page
    b = ["<h1>Catch the King Tidal Flooding Calendars</h1>",
         '<p class="lede">Find the days when the highest tides are expected near you, and add them to your phone calendar. '
         "Each calendar shades the days when a predicted high tide has a good chance of reaching the local flood level at a NOAA tide gauge.</p>"]
    for y in years:
        b.append(f"<h2>{y}</h2><div class=\"cards\">")
        for c in [c for c in cfg if c["year"] == y]:
            d = f"{c['year']}/{c['state']}/"
            if c.get("live"):
                b.append(
                    f'<div class="card"><h3>{html.escape(c["name"])}</h3><p>{html.escape(c["blurb"])}</p>'
                    f'<div class="btns"><a class="btn primary" href="{d}">Open live scorecard</a>'
                    f'<a class="btn" href="{c["year"]}/{c["scores"]}">Scores (csv)</a></div></div>')
                continue
            n = len(gauges(c["year"], c["state"]))
            b.append(
                f'<div class="card"><h3>{html.escape(c["name"])}</h3><p>{html.escape(c["blurb"])}</p>'
                f'<div class="btns"><a class="btn primary" href="{d}">Open calendar</a>'
                f'<a class="btn" href="subscribe/#{y}-{c["state"]}">Subscribe ({n} feeds)</a>'
                f'<a class="btn" href="{d}{c["pdf"]}">Print PDF</a>'
                f'<a class="btn" href="{d}{c["xlsx"]}">Data (xlsx)</a></div></div>')
        b.append("</div>")
    b.append('<h2>Add the high tides to your calendar</h2>'
             '<p>Every tide gauge has its own calendar feed. Subscribe once and your phone or computer picks up any updates automatically. '
             '<a href="subscribe/">Pick your gauge and calendar app</a>.</p>')
    (ROOT / "index.html").write_text(page("Catch the King Tidal Flooding Calendars", "\n".join(b), 0), encoding="utf-8")

    # Subscribe page
    s = ["<h1>Subscribe to the high tide calendars</h1>",
         '<p class="lede">Pick the tide gauge nearest the place you want to map. Each feed lists that gauge\'s shaded high tides for the year '
         "(time, predicted height and the chance of reaching the flood level), plus the month's highest tides. "
         "Subscribing keeps your calendar in step if we post a correction.</p>",
         "<h2>How to subscribe</h2>",
         "<h3>Google Calendar</h3><ol>"
         "<li>Click <b>Google</b> next to your gauge below while signed in to Google on a computer.</li>"
         "<li>Google asks whether to add the calendar. Click <b>Add</b>.</li>"
         "<li>It may take a few hours to show on your phone. On Android it appears in the Google Calendar app; turn it on under Settings if it is hidden.</li></ol>"
         '<p class="note">Or by hand: in Google Calendar on a computer, open <b>Other calendars</b>, choose <b>+</b> then <b>From URL</b>, and paste the feed address from the <b>Copy link</b> column.</p>'
         "<h3>iPhone, iPad and Mac</h3><ol><li>Tap <b>Apple</b> next to your gauge below.</li><li>Choose <b>Subscribe</b>.</li></ol>"
         '<p class="note">Or by hand: Settings, Calendar, Accounts, Add Account, Other, Add Subscribed Calendar, then paste the feed address.</p>'
         "<h3>Outlook</h3><ol><li>Click <b>Outlook</b> next to your gauge below (Outlook.com or Microsoft 365 on the web).</li><li>Click <b>Import</b>.</li></ol>"
         '<p class="note">Desktop Outlook: Add Calendar, From Internet, and paste the feed address.</p>']
    for y in years:
        for c in [c for c in cfg if c["year"] == y and not c.get("live")]:
            s.append(f'<h2 id="{y}-{c["state"]}">{html.escape(c["name"])} {y}</h2>'
                     f'<p class="note"><a href="../{y}/{c["state"]}/">Open the {html.escape(c["name"])} calendar</a></p>'
                     '<div class="wrap"><table><thead><tr><th>Tide gauge</th><th>Events</th><th>Subscribe</th><th>Copy link</th></tr></thead><tbody>')
            for g in gauges(y, c["state"]):
                s.append(f'<tr><td>{html.escape(g["name"])}</td><td>{g["events"]}</td>'
                         f'<td class="links"><a href="{g["google"]}" target="_blank" rel="noopener">Google</a>'
                         f'<a href="{g["apple"]}">Apple</a>'
                         f'<a href="{g["outlook"]}" target="_blank" rel="noopener">Outlook</a></td>'
                         f'<td><code>{html.escape(g["url"])}</code></td></tr>')
            s.append("</tbody></table></div>")
    (ROOT / "subscribe").mkdir(exist_ok=True)
    (ROOT / "subscribe" / "index.html").write_text(page("Subscribe to high tide calendars", "\n".join(s), 1), encoding="utf-8")
    print("wrote index.html and subscribe/index.html")


if __name__ == "__main__":
    build()
