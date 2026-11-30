import pandas as pd,numpy as np,json,sys
S=sys.argv[1]
d=pd.read_pickle(f"{S}/data/daily.pkl"); m=json.load(open(f"{S}/data/meta.json"))
d["r"]=d.obs_max-d.pred_max; d["y"]=d.date.dt.year; d["mo"]=d.date.dt.month
_g=d.groupby(["st","y"]).r; ann=_g.mean().where(_g.count()>=200)   # a year needs 200+ observed days to count toward the offset
def offset(st,y,k=3):
    v=[ann.get((st,yy)) for yy in range(y-k,y)]; v=[x for x in v if x==x and x is not None]
    return float(np.mean(v))
d["off"]=[offset(s,y) if y>=2019 else np.nan for s,y in zip(d.st,d.y)]
d["e"]=d.r-d.off
def prob(st,y,mo,thr_minus_pred,exclude=None):
    pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()]
    if exclude: pool=pool[pool.y!=exclude]
    mm=((pool.mo-mo)%12); pool=pool[(mm<=1)|(mm==11)]
    e=np.sort(pool.e.values)
    return e
def P(e,need):  # need = T - pred - off
    return 1-np.searchsorted(e,need,side='left')/len(e)

# Flood level each gauge's calendar is keyed to (ft MLLW). NWS action level everywhere except where NWS action is set
# well above the lowest ground volunteers map (Derek, 2026-11-11): Yorktown / Gloucester Point (bluffs; VIMS boat basin
# and beach flood below action) and CBBT (man-made island). There the level is chosen so King/Amplified days occur about
# as often as at Sewells Point (matching exceedance frequency of predicted daily highs, 2019-2027).
# Maryland/Delaware 2027: NWS action level where NWPS lists one and it works as a flood line for a calendar. Local level
# (rounded to 0.1 ft) chosen by the VA Yorktown/CBBT rule (King days as often as at Sewells Point: same share of 2019-2027
# predicted daily highs at King height; see freqmatch.py) where:
#  - NWPS lists no action level: Tolchester Beach, Lewes, Delaware City
#  - action is reached on most days: Annapolis (2.0 ft, observed daily high at/above it on 54% of 2019-2026 days)
#  - predicted tides cannot reach action: Chesapeake City (action 5.0, highest 2019-2027 prediction 3.72)
LEVEL_OVERRIDE={"TOLC":2.8,"CHCY":4.3,"ANNA":2.5,"LEWE":6.0,"DELC":7.5,"BALT":2.7}   # LEWE: 6.0 = NWS minor, same as the DE calendar (Derek 2026-11-30: one level everywhere Lewes appears). BALT: Derek 2026-11-29 chose local 2.7 over action 2.5 (107 King days)
def level(st):
    if st in LEVEL_OVERRIDE: return LEVEL_OVERRIDE[st]
    a=m[st]["cats"]["action"]
    return a if a is not None and a>0 else round(m[st]["cats"]["minor"]-0.5,2)
r05=lambda x: float(np.round(np.round(x/0.05)*0.05,2))   # heights published to the nearest 0.05 ft
