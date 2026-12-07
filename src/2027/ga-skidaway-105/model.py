import pandas as pd,numpy as np,json,sys
S=sys.argv[1]
d=pd.read_pickle(f"{S}/data/daily.pkl"); m=json.load(open(f"{S}/data/meta.json"))
d["r"]=d.obs_max-d.pred_max; d["y"]=d.date.dt.year; d["mo"]=d.date.dt.month
ann=d.groupby(["st","y"]).r.mean()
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

# Georgia: flood level = Fort Pulaski NWS action level (9.2 ft MLLW) carried to each station (see ga_prep.py).
import os as _os; sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__))); from variant import FP_LEVEL,FP_ACTION,AMP_DROP as _AD,IOHP_SHIFT as _IS
assert abs(m['IOHP']['shift']-_IS)<0.01, ('update IOHP_SHIFT in variant.py', m['IOHP']['shift'])
# Skidaway 10.5 variant: flood level = 10.5 ft at Isle of Hope = FP_LEVEL at Fort Pulaski, carried to each station with the same shift as the action level.
LEVEL_OVERRIDE={}
def level(st): return LEVEL_OVERRIDE.get(st,m[st]["cats"]["action"]-FP_ACTION+FP_LEVEL)
r05=lambda x: float(np.round(np.round(x/0.05)*0.05,2))   # heights published to the nearest 0.05 ft, as in the Virginia calendar
