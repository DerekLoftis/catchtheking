"""Write 2026/va/index.html and 2026/nc/index.html from web_template.html, and 2026/ga/index.html (Skidaway Island) from web_template_ga.html. The pages read 2026/<state>/data/*.json,
which update.py rewrites every day, so the pages themselves only need rebuilding when the template changes."""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAGES = {
    "va": dict(TITLE="2026 Virginia Tidal Flooding Calendar",
               DESC="The 2026 Virginia tidal flooding calendar, original and dynamic versions, graded every day against 12 NOAA tide gauges.",
               H1="2026 Virginia <span>Tidal Flooding</span> Calendar",
               SUB="Every day of 2026 so far, graded against what the water actually did at 12 NOAA tide gauges, with wind, rain and the Gulf Stream taken into account.",
               STATIC_LABEL="Original 2026 Calendar", NEXT="2027 Virginia Calendar", NEXT_HREF="../../2027/va/"),
    "nc": dict(TITLE="2026 North Carolina King Tides Calendar",
               DESC="The 2026 North Carolina King Tides calendar, original and dynamic versions, graded every day against 6 NOAA tide gauges.",
               H1="2026 North Carolina <span>King Tides</span> Calendar",
               SUB="Every day of 2026 so far, graded against what the water actually did at the six NOAA tide gauges in North Carolina, with wind, rain and the Gulf Stream taken into account.",
               STATIC_LABEL="Original 2026 Calendar", NEXT="2027 North Carolina Calendar", NEXT_HREF="../../2027/nc/"),
    "ga": dict(TITLE="2026 Skidaway Island Tidal Flooding Calendar",
               DESC="The 2026 Skidaway Island, Georgia tidal flooding calendar, original (NWS action level) and The Landings 10.5 ft (Isle of Hope) versions, graded every day at the Fort Pulaski NOAA tide gauge.",
               H1="2026 Skidaway Island <span>Tidal Flooding</span> Calendar",
               SUB="Every day of 2026 so far, graded against what the water actually did at Fort Pulaski, the NOAA tide gauge nearest Skidaway Island, Georgia. Compare the original calendar (NWS action level, 9.2 ft) with The Landings' nuisance flooding level, 10.5 ft on the Isle of Hope tide table (9.4 ft at Fort Pulaski).",
               STATIC_LABEL="Original Calendar (9.2 ft NWS Action)", DYNAMIC_LABEL="The Landings' 10.5 ft Calendar",
               NEXT="2027 Skidaway Island Calendar", NEXT_HREF="../../2027/ga/", TEMPLATE="web_template_ga.html"),
}
for st, p in PAGES.items():
    h = (HERE / p.pop("TEMPLATE", "web_template.html")).read_text(encoding="utf-8").replace("__STATE__", st)
    for k, v in p.items():
        h = h.replace(f"__{k}__", v)
    out = ROOT / "2026" / st / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))
