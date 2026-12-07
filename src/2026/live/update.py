"""Daily update for the live, self-grading 2026 VA, NC and Skidaway Island (GA) tidal flooding calendars.

Fetches NOAA CO-OPS water levels (with NOAA's preliminary/verified flag), tide predictions and wind, IEM ASOS rain and
wind, and the Lake Worth Gulf Stream proxy; grades every day from 1 Jan 2026 to yesterday for both calendar versions
(the published static calendar and the dynamic per-gauge calendar); writes 2026/<state>/data/*.json and the score
tables. Run by .github/workflows/update-2026.yml at 12:30 pm America/New_York.

  python src/2026/live/update.py            # only runs once per day, after 12:30 pm ET
  python src/2026/live/update.py --force    # run now
Needs numpy and pandas.
"""
import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from stations import (GAUGES, ASOS_NET, REGION, HIGH_WATER, WIND_KT, RAIN_IN, W_OFF, W_ON,  # noqa: E402
                      static_tiers, CTK_DAYS)

ET = ZoneInfo("America/New_York")
CACHE = HERE / "cache"
CFG = HERE / "config"
YEAR = 2026
Y0, Y1 = dt.date(YEAR, 1, 1), dt.date(YEAR, 12, 31)
NOAA = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?format=json&application=ctk_calendar"
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request"
SPD = [0, 5, 10, 15, 20, 25, 99]
SB = {"0-5": 0, "5-10": 1, "10-15": 2, "15-20": 3, "20-25": 4, "25+": 5}
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s, flush=True)


def get(url, kind="json", tries=5):
    err = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ctk-calendar-grader/1.0"})
            b = urllib.request.urlopen(req, timeout=120).read()
            return json.loads(b) if kind == "json" else b.decode("utf-8", "replace")
        except Exception as e:  # network hiccup: back off and retry
            err = e
            time.sleep(2 ** k)
    raise RuntimeError(f"failed {url}: {err}")


def jload(p, default):
    p = CACHE / p
    return json.loads(p.read_text()) if p.exists() else default


def jsave(p, obj):
    CACHE.mkdir(exist_ok=True)
    (CACHE / p).write_text(json.dumps(obj, separators=(",", ":")))


def ymd(d):
    return d.strftime("%Y%m%d")


def month_ranges(a, b):
    """(first, last) date pairs for each calendar month between dates a and b."""
    out = []
    m = dt.date(a.year, a.month, 1)
    while m <= b:
        nm = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
        out.append((max(m, a), min(nm - dt.timedelta(1), b)))
        m = nm
    return out


# ---------------------------------------------------------------- fetch
def fetch_pred(code):
    """2026 predictions: 30-min curve and high/low events (fixed; fetched once)."""
    f = f"pred_{code}.json"
    c = jload(f, None)
    if c:
        return c
    nos = GAUGES[code][0]
    base = f"{NOAA}&product=predictions&datum=MLLW&units=english&time_zone=lst_ldt&station={nos}"
    cur = get(f"{base}&interval=30&begin_date={YEAR}0101&end_date={YEAR}1231")["predictions"]
    hl = get(f"{base}&interval=hilo&begin_date={YEAR - 1}1231&end_date={YEAR + 1}0101")["predictions"]
    c = {"c": {}, "hilo": [[x["t"], round(float(x["v"]), 3), x["type"]] for x in hl]}
    for x in cur:
        d, hm = x["t"][:10], x["t"][11:16]
        i = int(hm[:2]) * 2 + int(hm[3:]) // 30
        c["c"].setdefault(d, [None] * 48)
        if c["c"][d][i] is None:
            c["c"][d][i] = int(round(float(x["v"]) * 100))
    jsave(f, c)
    return c


def fetch_obs(code, today):
    """6-min water levels, re-fetched month by month until NOAA has verified the whole month."""
    f = f"obs_{code}.json"
    c = jload(f, {"verified_months": [], "days": {}})
    nos = GAUGES[code][0]
    end = min(today, dt.date(YEAR + 1, 1, 1))
    for a, b in month_ranges(Y0, min(end, Y1)):
        mkey = a.strftime("%Y-%m")
        if mkey in c["verified_months"]:
            continue
        url = (f"{NOAA}&product=water_level&datum=MLLW&units=english&time_zone=lst_ldt&station={nos}"
               f"&begin_date={ymd(a)}&end_date={ymd(b)}")
        try:
            data = get(url).get("data", [])
        except Exception as e:
            log("WARN obs", code, mkey, e)
            continue
        byday = {}
        for x in data:
            if x.get("v") in ("", None):
                continue
            byday.setdefault(x["t"][:10], []).append((x["t"][11:16], float(x["v"]), x.get("q", "p")))
        for d, rows in byday.items():
            cur = [None] * 48
            for hm, v, q in rows:
                mm = int(hm[3:])
                if mm in (0, 30):
                    i = int(hm[:2]) * 2 + mm // 30
                    if cur[i] is None:
                        cur[i] = int(round(v * 100))
            k = max(range(len(rows)), key=lambda j: rows[j][1])
            c["days"][d] = {"c": cur, "max": round(rows[k][1], 3), "t": rows[k][0], "n": len(rows),
                            "q": "v" if all(r[2] == "v" for r in rows) else "p"}
        month_done = b < today and (b.month != (b + dt.timedelta(1)).month)
        if month_done and data and all(x.get("q") == "v" for x in data if x.get("v") not in ("", None)):
            c["verified_months"].append(mkey)
            log("verified", code, mkey)
    jsave(f, c)
    return c


def fetch_wind(code, today):
    f = f"wind_{code}.json"
    c = jload(f, {})
    nos = GAUGES[code][0]
    start = dt.date(YEAR - 1, 12, 25)
    if c:
        start = max(start, dt.date.fromisoformat(max(c)[:10]) - dt.timedelta(4))
    end = min(today, dt.date(YEAR + 1, 1, 1))
    while start <= end:
        stop = min(end, dt.date(start.year, 12, 31))
        try:
            d = get(f"{NOAA}&product=wind&interval=h&units=english&time_zone=lst_ldt&station={nos}"
                    f"&begin_date={ymd(start)}&end_date={ymd(stop)}")
            for x in d.get("data", []):
                s = pd.to_numeric(x.get("s"), errors="coerce")
                if np.isfinite(s) and 0 <= s <= 80:
                    c[x["t"][:13]] = [round(float(s), 2), float(pd.to_numeric(x.get("d"), errors="coerce"))]
        except Exception as e:
            log("WARN wind", code, e)
        start = stop + dt.timedelta(1)
    jsave(f, c)
    return c


def fetch_asos_hourly(stn, today):
    f = f"asos_hourly_{stn}.json"
    c = jload(f, {})
    a = dt.date(YEAR - 1, 12, 25) if not c else dt.date.fromisoformat(max(c)[:10]) - dt.timedelta(4)
    b = min(today, dt.date(YEAR + 1, 1, 1)) + dt.timedelta(1)
    url = (f"{IEM}/asos.py?station={stn}&data=sknt&data=drct&year1={a.year}&month1={a.month}&day1={a.day}"
           f"&year2={b.year}&month2={b.month}&day2={b.day}&tz=America/New_York&format=onlycomma&latlon=no"
           f"&missing=M&trace=T&direct=no&report_type=3&report_type=4")
    try:
        txt = get(url, "text")
        rows = [r.split(",") for r in txt.strip().splitlines()[1:]]
        tmp = {}
        for r in rows:
            if len(r) < 4 or r[2] in ("M", ""):
                continue
            t = pd.Timestamp(r[1]).round("h").strftime("%Y-%m-%d %H")
            tmp[t] = [float(r[2]), float(r[3]) if r[3] not in ("M", "") else None]
        c.update(tmp)
    except Exception as e:
        log("WARN asos hourly", stn, e)
    jsave(f, c)
    return c


def fetch_asos_daily(today):
    c = jload("asos_daily.json", {})
    for stn, net in ASOS_NET.items():
        s = c.get(stn, {})
        a = dt.date(YEAR - 1, 12, 25) if not s else dt.date.fromisoformat(max(s)) - dt.timedelta(10)
        b = min(today, dt.date(YEAR + 1, 1, 2))
        url = (f"{IEM}/daily.py?network={net}_ASOS&stations={stn}&year1={a.year}&month1={a.month}&day1={a.day}"
               f"&year2={b.year}&month2={b.month}&day2={b.day}")
        try:
            df = pd.read_csv(pd.io.common.StringIO(get(url, "text")), na_values=["None", "M"])
            for r in df.itertuples():
                p = r.precip_in if pd.notna(r.precip_in) else None
                if p is not None and p < 0.001:
                    p = 0.0
                w = r.max_wind_speed_kts if pd.notna(r.max_wind_speed_kts) else None
                s[str(r.day)] = [p, w]
        except Exception as e:
            log("WARN asos daily", stn, e)
        c[stn] = s
    jsave("asos_daily.json", c)
    return c


def fetch_lakeworth(today):
    """Daily mean sea level (m, MSL, GMT day). Seeded from NOAA verified hourly heights through 2026-09-30;
    later days from 6-min preliminary water levels."""
    c = jload("lakeworth.json", {})
    nos = json.loads((CFG / "gulfstream.json").read_text())["station"]
    a = dt.date.fromisoformat(max(c)) - dt.timedelta(5) if c else dt.date(YEAR - 1, 12, 1)
    b = min(today, dt.date(YEAR + 1, 1, 3))
    for s, e in month_ranges(a, b):
        try:
            d = get(f"{NOAA}&product=water_level&datum=MSL&units=metric&time_zone=gmt&station={nos}"
                    f"&begin_date={ymd(s)}&end_date={ymd(e)}").get("data", [])
        except Exception as ex:
            log("WARN lakeworth", ex)
            continue
        by = {}
        for x in d:
            if x.get("v") not in ("", None):
                by.setdefault(x["t"][:10], []).append(float(x["v"]))
        for k, v in by.items():
            if len(v) >= 200:
                c[k] = round(float(np.mean(v)), 4)
    jsave("lakeworth.json", c)
    return c


# ---------------------------------------------------------------- derive
def gulfstream(lw):
    g = json.loads((CFG / "gulfstream.json").read_text())
    s = pd.Series(lw, dtype=float)
    s.index = pd.to_datetime(s.index)
    idx = pd.date_range(f"{YEAR - 1}-12-01", f"{YEAR + 1}-01-03")
    s = s.reindex(idx)
    t = (idx - pd.Timestamp(g["epoch"])).days.values.astype(float)
    w = 2 * np.pi * t / 365.25
    X = np.c_[np.ones_like(t), t, np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w)]
    a = s - X @ np.array(g["harmonic"])
    a3 = a.rolling(3, center=True, min_periods=2).mean()
    an = g["slope"] * a3 + g["intercept"]
    return {d.strftime("%Y-%m-%d"): (bool(x <= g["weak_sv"]), bool(x >= g["strong_sv"]), round(float(x), 3))
            for d, x in an.items() if np.isfinite(x)}


def hourly_index(today):
    return pd.date_range(f"{YEAR - 1}-12-25 00:00", pd.Timestamp(min(today, dt.date(YEAR + 1, 1, 1))) + pd.Timedelta(hours=23), freq="h")


def to_frame(dct, idx):
    if not dct:
        return pd.DataFrame({"ws": np.nan, "wd": np.nan}, index=idx)
    t = pd.to_datetime([k + ":00" for k in dct])
    v = np.array([[x[0], np.nan if x[1] is None else x[1]] for x in dct.values()], dtype=float)
    f = pd.DataFrame(v, index=t, columns=["ws", "wd"])
    f = f[~f.index.duplicated(keep="last")]
    return f.reindex(idx)


def lookup(code):
    T = json.loads((CFG / "wind_response.json").read_text())["tables"][code]
    return {(r[0], SB[r[1]]): r[2] for r in T}


def wind_effect(T, U, V, t0, hours=12):
    s = slice(t0 - pd.Timedelta(hours=hours - 1), t0)
    u, v = U.loc[s].mean(), V.loc[s].mean()
    if not np.isfinite(u):
        return np.nan, np.nan
    sp = float(np.hypot(u, v))
    dr = float((np.degrees(np.arctan2(-u, -v)) + 360) % 360)
    sec = int((dr + 11.25) // 22.5 % 16)
    sb = int(np.digitize(sp, SPD[1:-1]))
    while (sec, sb) not in T and sb > 0:
        sb -= 1
    return T.get((sec, sb), 0.0), dr


def daily_asos(codes, asos_daily, d, k):
    for c in codes:
        v = asos_daily.get(c, {}).get(d)
        if v and v[k] is not None:
            return v[k], c
    return None, None


def classify(shaded, high, offshore, windy, onshore, rainy, gs_weak, scored, directional=True):
    if not scored:
        return ""
    if shaded and high:
        return "H"          # hit
    if shaded:
        return "X" if offshore else "F"   # commission excused by offshore wind / counted commission
    if high:
        if windy and (onshore or not directional):
            return "W"      # miss, wind
        if rainy:
            return "R"      # miss, rain
        if gs_weak:
            return "G"      # miss, weak Gulf Stream (red with yellow border)
        return "T"          # miss, tide only
    return "N"              # correct negative


def metrics(cl):
    c = pd.Series(cl).value_counts()
    n = lambda *k: int(sum(c.get(x, 0) for x in k))  # noqa: E731
    H, Fc, Fo = n("H"), n("F"), n("X")
    Mw, Mr, Mg, Mt, CN = n("W"), n("R"), n("G"), n("T"), n("N")
    F, M = Fc + Fo, Mw + Mr + Mg + Mt
    csi = lambda h, m, f: round(100 * h / (h + m + f), 1) if h + m + f else None  # noqa: E731
    return dict(days=H + F + M + CN, shaded=H + F, high_water_days=H + M, hits=H, misses=M, miss_wind=Mw, miss_rain=Mr,
                miss_gulfstream=Mg, miss_tide=Mt, commissions=Fc, commissions_excused=Fo, correct_negatives=CN,
                CSI_old=csi(H, M, F), CSI_weather=csi(H, Mt + Mg, Fc), CSI_weather_GS=csi(H, Mt, Fc),
                POD=round(100 * H / (H + M), 1) if H + M else None, FAR=round(100 * F / (H + F), 1) if H + F else None)


def grade_gauge(code, today, last, P, O, W, AH, AD, GS, dyn):
    nos, name, state, rain_codes, neigh = GAUGES[code]
    idx = hourly_index(today)
    w = to_frame(W[code], idx)
    src = pd.Series(np.where(w.ws.notna(), code, None), index=idx, dtype=object)
    for n in neigh:
        h = to_frame(AH[n[5:]], idx) if n.startswith("ASOS:") else to_frame(W[n], idx)
        m = w.ws.isna() & h.ws.notna()
        w.loc[m, ["ws", "wd"]] = h.loc[m, ["ws", "wd"]].values
        src[m] = n
    u = -(w.ws * np.sin(np.radians(w.wd)))
    v = -(w.ws * np.cos(np.radians(w.wd)))
    U, V = u.rolling(6, min_periods=4).mean(), v.rolling(6, min_periods=4).mean()
    ws3 = w.ws.rolling(3, min_periods=2).mean()
    T = lookup(code)
    hw, L = HIGH_WATER[code], dyn[code]["flood_level_ft"]
    king, amp = dyn[code]["king_ft"], dyn[code]["amp_ft"]
    st_t = static_tiers(state)
    hil = pd.DataFrame(P["hilo"], columns=["t", "v", "ty"])
    hil = hil[hil.ty == "H"]
    hil["d"] = hil.t.str[:10]
    pmax = hil.loc[hil.groupby("d").v.idxmax()].set_index("d")

    def feats(d, tref):
        tref = pd.Timestamp(tref).floor("h")
        a = tref - pd.Timedelta(hours=23)
        cov = int(w.ws.loc[a:tref].notna().sum())
        if cov >= 12:
            sust = float(ws3.loc[a:tref].max())
            s = src.loc[a:tref].dropna()
            wsrc = s.mode().iloc[0] if len(s) else ""
        else:
            prev = (dt.date.fromisoformat(d) - dt.timedelta(1)).isoformat()
            x = [daily_asos(rain_codes, AD, d, 1)[0], daily_asos(rain_codes, AD, prev, 1)[0]]
            x = [y for y in x if y is not None]
            sust = float(max(x)) if x else np.nan
            wsrc = "ASOS daily" if x else ""
        we, wdir = wind_effect(T, U, V, tref)
        return sust, wsrc, we, wdir

    recs = []
    for d in pd.date_range(Y0, Y1).strftime("%Y-%m-%d"):
        pm = pmax.loc[d] if d in pmax.index else None
        pred_max = float(pm.v) if pm is not None else None
        pred_t = pm.t[11:16] if pm is not None else None
        o = O["days"].get(d)
        graded = dt.date.fromisoformat(d) <= last
        obs_max = o["max"] if (o and o["n"] >= 200) else None
        obs_t = o["t"] if o else None
        q = o["q"] if o else ""
        ts = st_t.get(d, 0)
        td = 2 if (pred_max is not None and pred_max >= king - 1e-9) else 1 if (pred_max is not None and pred_max >= amp - 1e-9) else 0
        rec = dict(date=d, pred_max=pred_max, pred_t=pred_t, obs_max=obs_max, obs_t=obs_t, q=q, static=ts, dynamic=td)
        cls = {}
        if graded and obs_max is not None:
            prev = (dt.date.fromisoformat(d) - dt.timedelta(1)).isoformat()
            p0, rs = daily_asos(rain_codes, AD, d, 0)
            p1, _ = daily_asos(rain_codes, AD, prev, 0)
            rain = None if (p0 is None and p1 is None) else (p0 or 0) + (p1 or 0)
            g = GS.get(d)
            gw, gs_, ga = (g if g else (False, False, None))
            for yk, thr in (("fm", hw), ("L", L)):
                high = obs_max >= thr
                tref = f"{d} {obs_t}" if high and obs_t else (f"{d} {pred_t}" if pred_t else f"{d} 12:00")
                sust, wsrc, we, wdir = feats(d, tref)
                windy = bool(np.isfinite(sust) and sust > WIND_KT)
                rainy = rain is not None and rain > RAIN_IN
                offshore = bool(np.isfinite(we) and we <= W_OFF)
                onshore = bool(np.isfinite(we) and we >= W_ON)
                for vk, shaded in (("s", ts > 0), ("d", td > 0)):
                    cls[f"{vk}_{yk}"] = classify(shaded, high, offshore, windy, onshore, rainy, gw, True)
                    cls[f"{vk}_{yk}_15"] = classify(shaded, high, offshore, windy, onshore, rainy, gw, True, False)
                if yk == "fm":
                    rec.update(wind_mph=round(sust * 1.15078, 1) if np.isfinite(sust) else None, wind_src=wsrc,
                               wind_effect_ft=round(we, 2) if np.isfinite(we) else None,
                               wind_from=round(wdir) if np.isfinite(wdir) else None,
                               rain48_in=round(rain, 2) if rain is not None else None, rain_src=rs,
                               gs_anom_sv=round(ga, 2) if ga is not None else None, gs_weak=gw, gs_strong=gs_)
        rec.update(cls)
        recs.append(rec)
    return pd.DataFrame(recs)


# ---------------------------------------------------------------- outputs
FIELDS = ["pred_max", "pred_t", "obs_max", "obs_t", "q", "dynamic", "c_s", "c_d", "c_sL", "c_dL",
          "wind_mph", "wind_effect_ft", "wind_from", "rain48_in", "gs_anom_sv", "gs", "wind_src"]


def pack(df):
    out = []
    for r in df.itertuples():
        g = 1 if getattr(r, "gs_weak", False) == True else (-1 if getattr(r, "gs_strong", False) == True else 0)  # noqa: E712
        def val(k):
            x = getattr(r, k, None)
            return None if (x is None or (isinstance(x, float) and not np.isfinite(x))) else x
        out.append([val("pred_max"), val("pred_t"), val("obs_max"), val("obs_t"), r.q, int(r.dynamic),
                    val("s_fm") or "", val("d_fm") or "", val("s_L") or "", val("d_L") or "",
                    val("wind_mph"), val("wind_effect_ft"), val("wind_from"), val("rain48_in"), val("gs_anom_sv"), g,
                    val("wind_src") or ""])
    return out


def curves(df, P, O):
    pred, obs, q = [], [], ""
    for d in df.date:
        pred += P["c"].get(d, [None] * 48)
        o = O["days"].get(d)
        obs += o["c"] if o else [None] * 48
        q += (o["q"] if o else "-")
    return {"pred": pred, "obs": obs, "q": q}


def main():
    force = "--force" in sys.argv
    now = dt.datetime.now(ET)
    today = now.date()
    state_f = CACHE / "last_run.json"
    last_run = json.loads(state_f.read_text()) if state_f.exists() else {}
    if not force:
        if (now.hour, now.minute) < (12, 30):
            print("before 12:30 pm ET; nothing to do")
            return 0
        if last_run.get("date") == today.isoformat():
            print("already updated today")
            return 0
    if today > dt.date(YEAR + 1, 3, 31) and not force:
        print("2026 season closed")
        return 0
    last = min(today - dt.timedelta(1), Y1)      # grade through yesterday
    dyn = json.loads((CFG / "dynamic_2026.json").read_text())
    codes = list(GAUGES)
    with ThreadPoolExecutor(6) as ex:
        P = dict(zip(codes, ex.map(fetch_pred, codes)))
        O = dict(zip(codes, ex.map(lambda c: fetch_obs(c, today), codes)))
        W = dict(zip(codes, ex.map(lambda c: fetch_wind(c, today), codes)))
        AH = dict(zip(["NGU", "W75", "ILM", "SAV"], ex.map(lambda s: fetch_asos_hourly(s, today), ["NGU", "W75", "ILM", "SAV"])))
    AD = fetch_asos_daily(today)
    GS = gulfstream(fetch_lakeworth(today))
    moon = json.loads((CFG / "moon_2026.json").read_text())
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    allrows, score_rows = [], []
    for state in ("va", "nc", "ga"):
        out = ROOT / str(YEAR) / state / "data"
        out.mkdir(parents=True, exist_ok=True)
        gl = [c for c in codes if GAUGES[c][2] == state]
        days, stats = {}, {}
        for c in gl:
            df = grade_gauge(c, today, last, P[c], O[c], W, AH, AD, GS, dyn)
            days[c] = pack(df)
            (out / f"curves_{c}.json").write_text(json.dumps(curves(df, P[c], O[c]), separators=(",", ":")))
            df.insert(1, "gauge", c)
            df.insert(1, "state", state.upper())
            allrows.append(df)
            stats[c] = {}
            for vk, vn in (("s", "static"), ("d", "dynamic")):
                for yk in ("fm", "L"):
                    for rule in ("", "_15"):
                        col = f"{vk}_{yk}{rule}"
                        cl = [x for x in df[col] if isinstance(x, str) and x] if col in df else []
                        m = metrics(cl)
                        # share of days at each calendar tier that reached high water (calibration view)
                        tier = df["static"] if vk == "s" else df["dynamic"]
                        ok = df[col].isin(list("HFXWRGTN"))
                        for tv, tn in ((2, "king"), (1, "amplified"), (0, "unshaded")):
                            g = df[col][ok & (tier == tv)]
                            m[f"{tn}_days"] = int(len(g))
                            m[f"{tn}_reached_pct"] = round(100 * g.isin(list("HWRGT")).mean(), 1) if len(g) else None
                        stats[c][f"{vn}_{yk}{rule}"] = m
                        score_rows.append(dict(state=state.upper(), gauge=c, calendar=vn,
                                               high_water=("frequency-matched" if yk == "fm" else "flood level"),
                                               wind_rule=("15 mph" if rule else "directional"), **m))
        pooled = {}
        for vn in ("static", "dynamic"):
            for yk in ("fm", "L"):
                for rule in ("", "_15"):
                    k = f"{vn}_{yk}{rule}"
                    tot = {}
                    for c in gl:
                        for a, b in stats[c][k].items():
                            if a.startswith(("CSI", "POD", "FAR")) or a.endswith("_pct"):
                                continue
                            tot[a] = tot.get(a, 0) + b
                    H, M, Mt, Mg, Fc, F = tot["hits"], tot["misses"], tot["miss_tide"], tot["miss_gulfstream"], tot["commissions"], tot["commissions"] + tot["commissions_excused"]
                    csi = lambda h, m, f: round(100 * h / (h + m + f), 1) if h + m + f else None  # noqa: E731
                    tot.update(CSI_old=csi(H, M, F), CSI_weather=csi(H, Mt + Mg, Fc), CSI_weather_GS=csi(H, Mt, Fc),
                               POD=round(100 * H / (H + M), 1) if H + M else None, FAR=round(100 * F / (H + F), 1) if H + F else None)
                    for tn in ("king", "amplified", "unshaded"):
                        n = tot[f"{tn}_days"]
                        tot[f"{tn}_reached_pct"] = round(sum(stats[c][k][f"{tn}_reached_pct"] * stats[c][k][f"{tn}_days"] / 100
                                                             for c in gl if stats[c][k][f"{tn}_days"]) / n * 100, 1) if n else None
                    pooled[k] = tot
                    score_rows.append(dict(state=state.upper(), gauge="ALL", calendar=vn,
                                           high_water=("frequency-matched" if yk == "fm" else "flood level"),
                                           wind_rule=("15 mph" if rule else "directional"), **tot))
        gauges = [dict(id=c, noaa=GAUGES[c][0], name=GAUGES[c][1], region=REGION[c], high_water=HIGH_WATER[c],
                       flood_level=dyn[c]["flood_level_ft"], level_source=dyn[c]["level_source"],
                       nws_action=dyn[c]["nws_action_ft"], king=dyn[c]["king_ft"], amp=dyn[c]["amp_ft"],
                       lat=dyn[c]["lat"], lon=dyn[c]["lon"],
                       **{k: dyn[c][k] for k in ("static_king_ft", "static_amp_ft", "static_flood_level_ft", "amp_drop_ft") if k in dyn[c]})
                  for c in gl]
        doc = dict(state=state, year=YEAR, updated_utc=stamp, graded_through=last.isoformat(), fields=FIELDS,
                   gauges=gauges, static_tiers=static_tiers(state), moon=moon, ctk=CTK_DAYS[state],
                   days=days, stats=stats, pooled=pooled)
        (out / "calendar.json").write_text(json.dumps(doc, separators=(",", ":")))
        log(state, "graded through", last, {k: (v["CSI_old"], v["CSI_weather_GS"]) for k, v in pooled.items() if "_15" not in k})
    A = pd.concat(allrows)
    A.to_csv(ROOT / str(YEAR) / f"CTK{YEAR}_live_grading_by_day.csv", index=False)
    pd.DataFrame(score_rows).to_csv(ROOT / str(YEAR) / f"CTK{YEAR}_live_scores.csv", index=False)
    state_f.write_text(json.dumps({"date": today.isoformat(), "utc": stamp, "graded_through": last.isoformat(), "log": LOG[-40:]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
