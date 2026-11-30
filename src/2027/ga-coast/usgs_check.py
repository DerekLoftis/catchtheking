"""Validation only (not used to build the calendar): test the 'predicted only' stations against USGS water level gauges that
NWS uses for its flood levels at the same spots. USGS stage there is in the NWS gauge datum, so NWS action applies directly.
Usage: usgs_check.py <G>"""
import pandas as pd,numpy as np,glob,sys,json,os
G=sys.argv[1]
PAIR={"STSI":("02226180","BRNG1"),"HUDS":("022035975","MERG1"),"BRUN":("022261794","SBNG1"),"SEAC":("02228295","CSAG1")}
d=pd.read_pickle(f"{G}/data/daily.pkl"); raw=pd.read_pickle(f"{G}/data/daily_raw.pkl"); m=json.load(open(f"{G}/data/meta.json"))
TH=pd.read_pickle(f"{G}/data/thresholds.pkl")
rows=[]
for st,(site,lid) in PAIR.items():
    fs=sorted(glob.glob(f"{G}/data/usgs/{site}_*.rdb"))
    if not fs or st not in m: continue
    parts=[]
    for f in fs:
        x=pd.read_csv(f,sep="\t",comment="#",dtype=str)
        x=x.iloc[1:]; col=[c for c in x.columns if c.endswith("_00065") or c.endswith("_62620") or c.endswith("_72279")]
        if not col: continue
        x=x[["datetime",col[0]]].rename(columns={col[0]:"h"}); x["h"]=pd.to_numeric(x.h,errors="coerce"); parts.append(x.dropna())
    u=pd.concat(parts); u["t"]=pd.to_datetime(u.datetime); u["date"]=u.t.dt.normalize()
    # USGS is in local standard/daylight time per row tz_cd; daily max is insensitive to the 1 h shift at the day boundary
    um=u.groupby("date").h.max().rename("usgs_max")
    g=d[d.st==st].set_index("date").join(um,how="inner"); g=g[(g.index.year>=2019)&g.obs_max.notna()]
    g["y"]=g.index.year
    rl=g.usgs_max-g.pred_max; rb=g.obs_max-g.pred_max     # local measured anomaly (+ datum constant) vs borrowed
    a=rl.groupby(g.y).transform("mean"); b=rb.groupby(g.y).transform("mean")
    el=rl-a; eb=rb-b
    nw=json.load(open(f"../nw_{lid}.json")); cat=nw["flood"]["categories"]; act=cat["action"]["stage"]
    # USGS stage at these sites is NAVD88; NWPS lists each datum as minus its height in the NWS gauge datum
    dv=nw.get("datums") or {}; dv=dv.get("vertical",{}).get("value",[]) if isinstance(dv,dict) else []
    nv=[x["value"] for x in dv if x["abbrev"].startswith("NAVD")]
    if nv: act=act+nv[0]   # NWS action in NAVD88
    # calendar's predicted-tide King/Amp heights for that year (leave-one-year-out) scored against USGS water at NWS action
    sc=[]
    for y,gy in g.groupby("y"):
        t=TH[(TH.st==st)&(TH.y==y)]
        if t.empty or y>2026: continue
        K=gy.pred_max>=t.king.iloc[0]-1e-9; A=(gy.pred_max>=t.amp.iloc[0]-1e-9)&~K; hit=gy.usgs_max>=act
        sc.append(dict(y=y,nK=int(K.sum()),hK=int((hit&K).sum()),nA=int(A.sum()),hA=int((hit&A).sum()),nU=int((~(K|A)).sum()),hU=int((hit&~(K|A)).sum()),n_act=int(hit.sum()),
                       csi=(hit&(K|A)).sum()/max(((K|A)|hit).sum(),1)))
    s=pd.DataFrame(sc); tot=s.sum()
    print(st,"NWS action in NAVD88 %.2f"%act); print(s.to_string())
    rows.append(dict(st=st,act_navd=act,usgs=site,nws=lid,days=len(g),corr=round(float(np.corrcoef(el,eb)[0,1]),3),rms_ft=round(float(np.sqrt(((el-eb)**2).mean())),3),
                     p90_absdiff=round(float((el-eb).abs().quantile(.9)),2),hitK=round(tot.hK/max(tot.nK,1),2),hitA=round(tot.hA/max(tot.nA,1),2),hitU=round(tot.hU/max(tot.nU,1),3),
                     nK=int(tot.nK),nA=int(tot.nA),n_act=int(tot.n_act),csi=round(float(s.csi.mean()),2),datum_const=round(float(a.mean()-b.mean()),2)))
r=pd.DataFrame(rows); print(r.to_string()); r.to_csv(f"{G}/data/usgs_check.csv",index=False)
