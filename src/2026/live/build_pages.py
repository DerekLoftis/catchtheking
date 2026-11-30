"""Write 2026/va/index.html and 2026/nc/index.html from web_template.html. The pages read 2026/<state>/data/*.json,
which update.py rewrites every day, so the pages themselves only need rebuilding when the template changes."""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
T = (HERE / "web_template.html").read_text(encoding="utf-8")
PAGES = {
    "va": dict(TITLE="2026 Virginia Tidal Flooding Calendar, graded live",
               DESC="The 2026 Virginia tidal flooding calendar, original and dynamic versions, graded every day against 12 NOAA tide gauges.",
               H1="2026 Virginia <span>Tidal Flooding</span> Calendar, graded live",
               SUB="Every day of 2026 so far, graded against what the water actually did at 12 NOAA tide gauges, with wind, rain and the Gulf Stream taken into account.",
               STATIC_LABEL="Original 2026 calendar", NEXT="2027 Virginia calendar", NEXT_HREF="../../2027/va/"),
    "nc": dict(TITLE="2026 North Carolina King Tides Calendar, graded live",
               DESC="The 2026 North Carolina King Tides calendar, original and dynamic versions, graded every day against 6 NOAA tide gauges.",
               H1="2026 North Carolina <span>King Tides</span> Calendar, graded live",
               SUB="Every day of 2026 so far, graded against what the water actually did at the six NOAA tide gauges in North Carolina, with wind, rain and the Gulf Stream taken into account.",
               STATIC_LABEL="Original 2026 calendar", NEXT="2027 calendars", NEXT_HREF="../../"),
}
for st, p in PAGES.items():
    h = T.replace("__STATE__", st)
    for k, v in p.items():
        h = h.replace(f"__{k}__", v)
    out = ROOT / "2026" / st / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))
