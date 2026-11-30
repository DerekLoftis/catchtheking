import pandas as pd,numpy as np,json,sys
S=sys.argv[1]
d=pd.read_pickle(f"{S}/data/daily.pkl"); m=json.load(open(f"{S}/data/meta.json"))
d["r"]=d.obs_max-d.pred_max; d["y"]=d.date.dt.year; d["mo"]=d.date.dt.month
_g=d.groupby(["st","y"]).r; ann=_g.mean().where(_g.count()>=200)   # a year needs 200+ observed days to count toward the offset
def offset(st,y,k=3):
    v=[ann.get((st,yy)) for yy in range(y-k,y)]; v=[x for x in v if x is not None and x==x]
    return float(np.mean(v)) if v else float("nan")   # Kings Bay record starts Sept 2022: years without a prior full year are skipped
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

# Georgia full coast 2027: flood level = NWS action level at each point, carried to NOAA MLLW (ga_coast_prep.py);
# Savannah, Sunbury, Darien and St. Marys have no NWS levels and take the nearest gauge's, carried by NOAA's height relation.
LEVEL_OVERRIDE={}
def level(st): return LEVEL_OVERRIDE.get(st,m[st]["cats"]["action"])
GAUGES=[k for k,v in m.items() if v.get("kind")=="gauge"]
r05=lambda x: float(np.round(np.round(x/0.05)*0.05,2))   # heights published to the nearest 0.05 ft
