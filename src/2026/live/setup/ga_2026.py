"""Set up the live 2026 Skidaway Island (Georgia) page, graded at Fort Pulaski (NOAA 8670870, the only NOAA water level
gauge near Skidaway Island). Two versions, both set as they would have been at the end of 2025 (offset = mean of
2023-2025, weather residual pool 2019-2025), with the 2027 Skidaway calendar rules (src/2027/ga):
  original ("static" in update.py): flood level = NWS action level 9.2 ft MLLW; King = about a 50% chance of reaching it,
            Amplified = King - 0.25 ft (same rule as the 2027 Georgia Coast and SC calendars).
  10.5 ft ("dynamic" in update.py): The Landings Association's nuisance flooding level, 10.5 ft MLLW read on the Isle of
            Hope tide table (Derek, 2026-12-07) = 9.39 ft at Fort Pulaski (Isle of Hope = Fort Pulaski + 1.11 ft, src/2027/ga
            ga_prep.py); Amplified = King - 0.30 ft (0.25 ft x 1.89/1.7, see src/2027/ga-skidaway-105).
Grading: HIGH_WATER["FTPU"] = 9.2 in stations.py ("fm" columns), dynamic flood level 9.39 ("L" columns).
Writes config/ga_static_2026.json (original calendar's King/Amplified days), the FTPU entry in config/dynamic_2026.json,
and 2026/ga/data/chance.json (chance of reaching 9.2 and 10.5 ft for days not yet graded).
Usage: python setup/ga_2026.py <G>   where G is a 2027 Skidaway build folder after fetch.py, daily.py and ga_prep.py
       (src/2027/ga/README.md steps 1-4), i.e. G/data/daily.pkl and G/data/daily_predhighs.pkl exist."""
import json, sys, pathlib
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; LIVE = HERE.parent; ROOT = LIVE.parents[2]
G = pathlib.Path(sys.argv[1])
d = pd.read_pickle(G / "data/daily.pkl"); d = d[d.st == "FTPU"].copy()
d["y"] = d.date.dt.year; d["mo"] = d.date.dt.month; d["r"] = d.obs_max - d.pred_max
ann = d.groupby("y").r.mean()
off = float(np.mean([ann[y] for y in (2023, 2024, 2025)]))
d["e"] = d.r - [np.mean([ann.get(yy, np.nan) for yy in range(y - 3, y)]) for y in d.y]
pool = d[(d.y >= 2019) & (d.y <= 2025)].dropna(subset=["e"])
r05 = lambda x: float(np.round(np.round(x / 0.05) * 0.05, 2))
e50 = float(pool.e.quantile(.5))
ACTION, MHHW, IOHP_LEVEL, IOHP_SHIFT = 9.2, 7.5, 10.5, 1.111
ROB = round(IOHP_LEVEL - IOHP_SHIFT, 3)   # 9.389 ft at Fort Pulaski
kO = r05(ACTION - off - e50); aO = r05(kO - 0.25)
drop = round(round(0.25 * (ROB - MHHW) / (ACTION - MHHW) / 0.05) * 0.05, 2)
kR = r05(ROB - off - e50); aR = r05(kR - drop)
p26 = d[d.y == 2026].set_index("date").pred_max
static = {k.strftime("%Y-%m-%d"): (2 if v >= kO - 1e-9 else 1) for k, v in p26.items() if v >= aO - 1e-9}
(LIVE / "config/ga_static_2026.json").write_text(json.dumps(dict(
    _about=f"Original 2026 Skidaway Island calendar at Fort Pulaski (setup/ga_2026.py): King >= {kO} ft MLLW predicted daily high, "
           f"Amplified {aO}-{kO} ft; flood level NWS action 9.2 ft; offset {off:.3f} ft (2023-2025), median residual {e50:.3f} ft (2019-2025).",
    king_ft=kO, amp_ft=aO, flood_level_ft=ACTION, tiers=static), indent=0))
dyn = json.loads((LIVE / "config/dynamic_2026.json").read_text())
dyn["FTPU"] = dict(king_ft=kR, amp_ft=aR, flood_level_ft=ROB, nws_action_ft=ACTION,
                   level_source="The Landings nuisance flooding level (10.5 ft at Isle of Hope)", offset_ft=round(off, 3),
                   nws={"major": 10.5, "moderate": 10.0, "minor": 9.5, "action": 9.2}, mhhw_mllw=MHHW,
                   lat=32.034695, lon=-80.90303, nwps="FPKG1", nws_name="Savannah River at Fort Pulaski (IN MLLW)",
                   static_king_ft=kO, static_amp_ft=aO, static_flood_level_ft=ACTION, amp_drop_ft=drop, iohp_level_ft=IOHP_LEVEL)
(LIVE / "config/dynamic_2026.json").write_text(json.dumps(dyn, indent=1))
q = []
for mo in range(1, 13):
    mm = (pool.mo - mo) % 12
    e = pool[(mm <= 1) | (mm == 11)].e.values
    q.append([round(float(x), 3) for x in np.quantile(e, np.linspace(0, 1, 101))])
out = ROOT / "2026/ga/data"; out.mkdir(parents=True, exist_ok=True)
(out / "chance.json").write_text(json.dumps({"note": "e quantiles (ft) per month, 0..100th percentile; chance = P(e >= flood_level - offset - predicted high). "
    "flood_level = 9.389 ft (The Landings, 10.5 ft at Isle of Hope), flood_level_static = 9.2 ft (NWS action).",
    "gauges": {"FTPU": dict(offset=round(off, 3), flood_level=ROB, flood_level_static=ACTION, q=q)}}, separators=(",", ":")))
print(f"offset {off:.3f} e50 {e50:.3f} | original King {kO} Amp {aO} ({sum(v==2 for v in static.values())} K, {sum(v==1 for v in static.values())} A days) | 10.5 King {kR} Amp {aR} drop {drop}")
