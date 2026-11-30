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

# Flood level each gauge's calendar is keyed to (ft MLLW): NWS action level where NWS sets one and predicted tides can reach it,
# otherwise the local level in cfg.py LOCAL_LEVEL (Sewells-matched frequency, freqmatch.py; same rule as the VA and MD calendars).
from cfg import LOCAL_LEVEL as LEVEL_OVERRIDE
def level(st):
    if st in LEVEL_OVERRIDE: return LEVEL_OVERRIDE[st]
    a=m[st]["cats"]["action"]
    return a if a is not None and a>0 else round(m[st]["cats"]["minor"]-0.5,2)
r05=lambda x: float(np.round(np.round(x/0.05)*0.05,2))   # heights published to the nearest 0.05 ft
