# Catch the King tidal flooding calendars

Public site for the Catch the King (CTK) tidal flooding calendars, run by VIMS CCRM and Wetlands Watch with local media and community partners.
It is published with GitHub Pages at **https://derekloftis.github.io/catchtheking/**.

| Page | Path |
|---|---|
| Home (pick a state) | `index.html` |
| Subscribe instructions and every calendar feed (Google, Apple, Outlook) | `subscribe/index.html` |
| Virginia 2027 interactive calendar, print PDF, data workbook, 12 `.ics` feeds | `2027/va/` |
| Maryland 2027 (12 gauges incl. DC, Dahlgren, Lewes, Delaware City) | `2027/md/` |
| Georgia 2027 (Skidaway Island, 5 stations + Fort Pulaski) | `2027/ga/` |
| Georgia coast 2027 (Tybee to St. Marys: 3 NOAA gauges + 7 prediction-only stations) | `2027/ga-coast/` |
| Florida 2027 (23 gauges in 8 regions, plus 11 predicted-only NOAA tide stations) | `2027/fl/` |
| Virginia and North Carolina 2026, graded live every day (original and dynamic calendars) | `2026/va/`, `2026/nc/` |

Feed addresses look like `https://derekloftis.github.io/catchtheking/2027/va/ics/CTK2027_SWPT_high_tides.ics`.
Keep these paths stable once people subscribe: a renamed or moved file breaks every subscription to it.

## Repository layout

```
index.html, subscribe/      built by tools/build_index.py (don't hand-edit)
<year>/<state>/             one published calendar: index.html, *_print.pdf, *_data.xlsx, ics/
assets/                     CTK king, crown and community partner logos
calendars.json              list of published calendars (drives the home and subscribe pages)
src/<year>/<state>/         Python pipeline that builds each calendar (see the README in each)
tools/site_config.py        the site's public address (BASE_URL)
tools/repoint_links.py      rewrites a built calendar's feed links to this site
tools/build_index.py        rebuilds index.html and subscribe/index.html
tools/check_site.py         checks feeds and links; runs on every push (GitHub Actions)
src/2026/live/              daily grading of the 2026 calendars (.github/workflows/update-2026.yml, 12:30 pm ET)
```

## Updating a calendar

1. Rebuild it with its pipeline in `src/<year>/<state>/` (steps in that folder's README). `export.py` already writes feed links for this site.
2. Copy the outputs into `<year>/<state>/`: the web page as `index.html`, the print PDF, the data workbook and the `ics/` folder.
3. If the build still used an older feed address, run `python tools/repoint_links.py <year> <state> --old-path <old host/path>/`.
4. `python tools/build_index.py` then `python tools/check_site.py`.
5. Commit on a branch and open a pull request. Once it merges, Pages republishes in a minute or two, and subscribed calendars pick up changes on their next refresh (Google: up to a day; the feeds ask for a weekly refresh).

## Adding a new calendar (a new state or year)

Add its folder under `<year>/<state>/`, add an entry to `calendars.json`, and run steps 3 to 5 above.

## Moving to a custom domain

Set the domain under Settings > Pages, change `BASE_URL` in `tools/site_config.py`, run `tools/repoint_links.py` for each calendar with `--old-path derekloftis.github.io/catchtheking/<year>/<state>/ics/`, rebuild the index and commit.
People already subscribed to the old address would need to resubscribe, so settle the address before promoting the feeds widely.

## Data and privacy

Only NOAA tide predictions and observations, NWS flood levels and derived statistics are published here. No volunteer names, CTK high water marks or other personal data belong in this repository.
