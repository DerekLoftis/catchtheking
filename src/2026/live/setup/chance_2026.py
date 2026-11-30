"""Write 2026/<state>/data/chance.json: what each live page needs to show a day's chance of reaching the gauge's
flood level, the same quantity the 2027 calendars print on each day.

chance = share of the gauge's weather residuals e (observed daily high - predicted daily high - recent offset,
2019-2025, the month and its two neighbours) that are at least (flood level - offset - predicted daily high).
Offset and flood level are the end-of-2025 values in config/dynamic_2026.json, so the chance matches the dynamic
2026 calendar's King (about 50%) and Amplified (about 1 in 3) days. 2026 itself is left out, as for the heights.

The page stores, per gauge and month, the 1st..99th percentiles (plus min and max) of e and interpolates.

Usage (after setup/fetch.py and setup/daily.py into scratch dir S):
    python setup/chance_2026.py S
"""
import sys, os, json, pathlib
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LIVE = HERE.parent
ROOT = LIVE.parents[2]
S = sys.argv[1]
d = pd.read_pickle(f"{S}/data/daily.pkl")
d["r"] = d.obs_max - d.pred_max
d["y"] = d.date.dt.year
d["mo"] = d.date.dt.month
ann = d.groupby(["st", "y"]).r.mean()


def offset(st, y, k=3):  # same as setup/model.py
    v = [ann.get((st, yy)) for yy in range(y - k, y)]
    v = [x for x in v if x is not None and x == x]
    return float(np.mean(v))


d = d[(d.y >= 2019) & (d.y <= 2025)].copy()
d["e"] = d.r - [offset(s, y) for s, y in zip(d.st, d.y)]
d = d[d.e.notna()]
dyn = json.load(open(LIVE / "config" / "dynamic_2026.json"))
for state in ("va", "nc"):
    cal = json.load(open(ROOT / "2026" / state / "data" / "calendar.json"))
    out = {"note": "e quantiles (ft) per month, 0..100th percentile; chance = P(e >= flood_level - offset - predicted high)",
           "gauges": {}}
    for g in cal["gauges"]:
        st = g["id"]
        q = []
        for mo in range(1, 13):
            mm = (d.mo - mo) % 12
            e = d[(d.st == st) & ((mm <= 1) | (mm == 11))].e.values
            q.append([round(float(x), 3) for x in np.quantile(e, np.linspace(0, 1, 101))])
        out["gauges"][st] = dict(offset=dyn[st]["offset_ft"], flood_level=dyn[st]["flood_level_ft"], q=q)
    p = ROOT / "2026" / state / "data" / "chance.json"
    p.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", p.relative_to(ROOT), p.stat().st_size, "bytes")
