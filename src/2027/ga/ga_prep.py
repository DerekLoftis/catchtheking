"""Georgia (Skidaway Island) set-up. Only Fort Pulaski (8670870) has observed water levels and NWS flood levels.
The five Skidaway stations are NOAA prediction-only stations: three are subordinate to Fort Pulaski (height ratio),
two (Priest Landing, Little Wassaw) have their own harmonic predictions.
1. Each station borrows Fort Pulaski's observed-minus-predicted anomaly for the same day (they are 7-17 km apart, same sound system).
2. Each station's flood level = Fort Pulaski NWS level shifted by (station King height - Fort Pulaski King height), where the station King
   height is the predicted height there that goes with Fort Pulaski's King height: ratio x height for subordinate stations, and a
   straight-line fit of paired high tides (Fort Pulaski >= 8 ft, 2019-2027) for the two harmonic stations.
Usage: ga_prep.py <G>"""
import pandas as pd,numpy as np,json,sys,urllib.request
G=sys.argv[1]; sys.path.insert(0,f"{G}/code"); from stations import ST,REF
get=lambda u: json.load(urllib.request.urlopen(u,timeout=30))
d=pd.read_pickle(f"{G}/data/daily_raw.pkl"); d["y"]=d.date.dt.year
f=d[d.st==REF].set_index("date"); rF=(f.obs_max-f.pred_max)
ann=rF.groupby(f.y).mean(); off=float(np.mean([ann[y] for y in (2024,2025,2026)]))
e=(f.obs_max-f.pred_max-f.y.map(lambda y: np.mean([ann.get(yy,np.nan) for yy in range(y-3,y)])))[f.y>=2019].dropna()
g=get("https://api.water.noaa.gov/nwps/v1/gauges/FPKG1"); cats={k:v["stage"] for k,v in g["flood"]["categories"].items()}
Kf=cats["action"]-off-e.quantile(.5)
p=pd.read_pickle(f"{G}/data/daily_raw_predhighs.pkl"); p=p[p.t.dt.year>=2019].sort_values("t")
pf=p[p.st==REF][["t","v"]].rename(columns={"v":"vf","t":"tf"})
meta={}; d["obs_max"]=d.date.map(rF)+d.pred_max     # borrowed anomaly (equals the real observation at Fort Pulaski)
d.loc[d.st==REF,"obs_max"]=d[d.st==REF].date.map(f.obs_max)
for tw,lid,nos,name,wb in ST:
    s=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}.json?type=tidepredictions")["stations"][0]
    o=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}/tidepredoffsets.json")
    if tw==REF: a,b,how,rm,dt=1.0,0.0,"reference gauge",0.0,0
    else:
        j=pd.merge_asof(p[p.st==tw][["t","v"]],pf,left_on="t",right_on="tf",direction="nearest",tolerance=pd.Timedelta("3h")).dropna()
        dt=int(round((j.t-j.tf).dt.total_seconds().median()/60))
        if o.get("type")=="S": a,b,how,rm=float(o["heightOffsetHighTide"]),0.0,"NOAA subordinate station: Fort Pulaski height x %.2f"%o["heightOffsetHighTide"],0.0
        else:
            hi=j[j.vf>=8.0]; a,b=np.polyfit(hi.vf,hi.v,1); rm=float((hi.v-(a*hi.vf+b)).std()); how="NOAA harmonic station: fit to Fort Pulaski high tides >= 8 ft"
    shift=float(a*Kf+b-Kf)
    meta[tw]=dict(lid=lid or "",nos=nos,nws_name=g["name"] if lid else "",nos_name=s["name"],lat=s["lat"],lon=s["lng"],
                  cats={k:round(v+shift,3) for k,v in cats.items()},ref_cats=cats,mhhw_mllw=None,region=wb,short=name,
                  a=float(a),b=float(b),how=how,fit_rmse=rm,lag_min=dt,shift=shift,observed=bool(lid))
    print(tw,name,"a %.3f b %.3f shift %.2f lag %d min"%(a,b,shift,dt),meta[tw]["cats"])
d.drop(columns="y").to_pickle(f"{G}/data/daily.pkl"); pd.read_pickle(f"{G}/data/daily_raw_predhighs.pkl").to_pickle(f"{G}/data/daily_predhighs.pkl")
json.dump(meta,open(f"{G}/data/meta.json","w"),indent=1); print("FP offset %.3f e50 %.3f King raw %.3f"%(off,e.quantile(.5),Kf))
