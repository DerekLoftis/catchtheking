"""Add Fort Pulaski (FTPU) to config/wind_response.json, built the same way as the 2026-11-29 rescoring tables:
mean detrended hourly residual (observed - predicted, minus a 30-day centred running median) by 6-h vector-mean wind
(from-direction sector of 22.5 deg x speed bin in kt), bins with >= 20 hours. Hourly NOAA data 2019-2025.
Usage: python setup/ga_wind_response.py <scratch dir>"""
import json, os, sys, pathlib, urllib.request, time
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; CFG = HERE.parent / "config"
S = pathlib.Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
NOS, CODE = "8670870", "FTPU"
B = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?format=json&application=ctk_calendar&units=english&time_zone=lst_ldt"
SPD = [0, 5, 10, 15, 20, 25, 99]; LAB = ["0-5", "5-10", "10-15", "15-20", "20-25", "25+"]
def get(u):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(u, timeout=120))
        except Exception: time.sleep(2 ** k)
    raise RuntimeError(u)
def series(prod, key, extra=""):
    out = []
    for y in range(2019, 2026):
        f = S / f"{prod}_{y}.json"
        if not f.exists():
            f.write_text(json.dumps(get(f"{B}&product={prod}&station={NOS}&begin_date={y}0101&end_date={y}1231{extra}")))
        out += json.loads(f.read_text()).get(key, [])
    return out
o = pd.DataFrame(series("hourly_height", "data", "&datum=MLLW")); o = pd.Series(pd.to_numeric(o.v, errors="coerce").values, index=pd.to_datetime(o.t))
p = pd.DataFrame(series("predictions", "predictions", "&datum=MLLW&interval=h")); p = pd.Series(p.v.astype(float).values, index=pd.to_datetime(p.t))
w = pd.DataFrame(series("wind", "data", "&interval=h")); w["t"] = pd.to_datetime(w.t); w = w.drop_duplicates("t").set_index("t")
H = pd.DataFrame({"obs": o[~o.index.duplicated()], "pred": p[~p.index.duplicated()]})
H["res"] = H.obs - H.pred
H["res_dt"] = H.res - H.res.rolling("30D", center=True, min_periods=24 * 10).median()
ws = pd.to_numeric(w.s, errors="coerce").reindex(H.index); wd = pd.to_numeric(w.d, errors="coerce").reindex(H.index)
ws[(ws > 80) | (ws < 0)] = np.nan
u, v = -(ws * np.sin(np.radians(wd))), -(ws * np.cos(np.radians(wd)))
U, V = u.rolling(6, min_periods=4).mean(), v.rolling(6, min_periods=4).mean()
sp = np.hypot(U, V); dr = (np.degrees(np.arctan2(-U, -V)) + 360) % 360
d = pd.DataFrame({"r": H.res_dt, "sp": sp, "dr": dr}).dropna()
d["sec"] = ((d.dr + 11.25) // 22.5 % 16).astype(int); d["sb"] = pd.cut(d.sp, SPD, right=False, labels=False)
T = d.groupby(["sec", "sb"]).r.agg(["mean", "count"]).reset_index(); T = T[T["count"] >= 20]
print("wind hours", int(ws.notna().sum()), "table rows", len(T))
J = json.loads((CFG / "wind_response.json").read_text())
J["tables"][CODE] = [[int(r.sec), LAB[int(r.sb)], round(float(r["mean"]), 3), int(r["count"])] for _, r in T.iterrows()]
(CFG / "wind_response.json").write_text(json.dumps(J, separators=(",", ":")))
print(T.sort_values("mean").tail(6).to_string())
