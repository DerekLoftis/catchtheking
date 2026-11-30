"""Georgia full-coast set-up: meta.json (flood levels, datums, ties) and daily.pkl (observed or borrowed daily highs).
Usage: ga_coast_prep.py <G>"""
import pandas as pd,numpy as np,json,sys,urllib.request
G=sys.argv[1]; sys.path.insert(0,f"{G}/code"); import stations as SS; from stations import ST
get=lambda u: json.load(urllib.request.urlopen(u,timeout=30))
d=pd.read_pickle(f"{G}/data/daily_raw.pkl")
p=pd.read_pickle(f"{G}/data/daily_raw_predhighs.pkl"); p=p[p.t.dt.year>=2019].sort_values("t")
info={tw:(lid,nos,name,reg,kind,tie) for tw,lid,nos,name,reg,kind,tie in ST}
def datums(nos):
    try: x={a["name"]:a["value"] for a in get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}/datums.json?units=english")["datums"]}
    except Exception: return {}
    return {k:round(v-x["MLLW"],3) for k,v in x.items() if k in ("MHHW","MHW","MSL","NAVD88") and "MLLW" in x}
def fit(a,b):   # predicted highs at a vs reference b, top 10% of b's highs
    A=p[p.st==a][["t","v"]]; B=p[p.st==b][["t","v"]].rename(columns={"t":"tb","v":"vb"})
    j=pd.merge_asof(A,B,left_on="t",right_on="tb",direction="nearest",tolerance=pd.Timedelta("3h")).dropna()
    hi=j[j.vb>=j.vb.quantile(.9)]; k,c=np.polyfit(hi.vb,hi.v,1)
    return float(k),float(c),float((hi.v-(k*hi.vb+c)).std()),int(round((j.t-j.tb).dt.total_seconds().median()/60)),float(hi.v.mean()-hi.vb.mean())
meta={}; nws={}
for tw,(lid,nos,name,reg,kind,tie) in info.items():
    s=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}.json?type=tidepredictions")["stations"][0]
    try: o=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}/tidepredoffsets.json")
    except Exception: o={}
    dm=datums(nos)
    if o.get("type")=="S":   # subordinate: datums follow the reference x height ratio
        dm={k:round(v*o["heightOffsetHighTide"],3) for k,v in datums(o["refStationId"]).items() if k!="NAVD88"}
    meta[tw]=dict(lid=lid or "",nos=nos,nos_name=s["name"],lat=s["lat"],lon=s["lng"],region=reg,short=name,kind=kind,observed=kind=="gauge",
                  datums=dm,pred_type="subordinate" if o.get("type")=="S" else "harmonic",
                  sub_ref=o.get("refStationId") or "",sub_ratio=o.get("heightOffsetHighTide"),sub_dt=o.get("timeOffsetHighTide"),mhhw_mllw=dm.get("MHHW"))
for tw,(lid,nos,name,reg,kind,tie) in info.items():
    mm=meta[tw]
    if tie[0]=="nws":
        g=get(f"https://api.water.noaa.gov/nwps/v1/gauges/{tie[1]}"); raw={k:v["stage"] for k,v in g["flood"]["categories"].items()}
        if tie[2]=="MLLW": cats=raw; how="NWS flood levels (ft MLLW)"
        elif tie[2]=="MHHW": cats={k:v+mm["mhhw_mllw"] for k,v in raw.items()}; how="NWS flood levels set above MHHW; NOAA MHHW %.2f ft MLLW"%mm["mhhw_mllw"]
        elif tie[2]=="MLLW_USGS":   # USGS gauge datum MLLW with its own MHHW; carried as height above MHHW
            mh=[x["value"] for x in g["datums"]["vertical"]["value"] if x["abbrev"].startswith("MHHW")][0]; mh=abs(mh)
            cats={k:v-mh+mm["mhhw_mllw"] for k,v in raw.items()}; how="NWS flood levels at the USGS Meridian gauge, %.2f ft above its MHHW, carried to NOAA MHHW %.2f ft"%(raw["action"]-mh,mm["mhhw_mllw"])
        elif tie[2]=="NAVD88":
            cats={k:v-SS.BRUN_MHHW_NAVD+mm["mhhw_mllw"] for k,v in raw.items()}; how="NWS flood levels in NAVD88; MHHW taken as %.2f ft NAVD88 (approximate)"%SS.BRUN_MHHW_NAVD
        mm.update(nws_lid=tie[1],nws_name=g["name"],nws_raw=raw,nws_datum=tie[2],cats={k:round(v,2) for k,v in cats.items()},how=how)
        if mm["kind"]=="pred":
            ref=SS.NORTH if mm["lat"]>31.3 else "KBAY"; k,c,rm,lag,dh=fit(tw,ref); mm.update(ref=ref,lag_min=lag,fit_rmse=rm,dh=dh)
        else: mm.update(ref="",lag_min=0,fit_rmse=0.0,dh=0.0)
for tw,(lid,nos,name,reg,kind,tie) in info.items():
    mm=meta[tw]
    if tie[0]=="ref":
        r=tie[1]; k,c,rm,lag,dh=fit(tw,r)
        if mm["pred_type"]=="subordinate" and mm["sub_ref"]==meta[r]["nos"]: k,c=float(mm["sub_ratio"]),0.0
        mm.update(ref=r,lag_min=lag,fit_rmse=rm,dh=dh,cats={q:round(k*v+c,2) for q,v in meta[r]["cats"].items()},
                  how=("NOAA subordinate: %s height x %.2f"%(meta[r]["short"],k)) if c==0 else "Line fit to %s high tides (top 10%%), scatter %.2f ft"%(meta[r]["short"],rm),
                  nws_name="",nws_raw={},nws_datum="")
# daily highs: gauges keep their observations; prediction-only stations get pred + blended gauge anomaly
f={g:d[d.st==g].set_index("date") for g in (SS.NORTH,SS.SOUTH)}
rN=f[SS.NORTH].obs_max-f[SS.NORTH].pred_max; rS=f[SS.SOUTH].obs_max-f[SS.SOUTH].pred_max
latN,latS=meta[SS.NORTH]["lat"],meta[SS.SOUTH]["lat"]
for tw,mm in meta.items():
    if mm["kind"]!="pred": continue
    w=float(np.clip((mm["lat"]-latS)/(latN-latS),0,1)); mm["w_north"]=round(w,2)
    r=pd.concat([rN.rename("n"),rS.rename("s")],axis=1); rb=(w*r.n+(1-w)*r.s); rb=rb.fillna(r.n if w>=.5 else r.s).fillna(r.s if w>=.5 else r.n)
    i=d.st==tw; d.loc[i,"obs_max"]=d.loc[i,"pred_max"]+d.loc[i,"date"].map(rb).values; d.loc[i,"obs_t"]=pd.NaT
d.to_pickle(f"{G}/data/daily.pkl"); pd.read_pickle(f"{G}/data/daily_raw_predhighs.pkl").to_pickle(f"{G}/data/daily_predhighs.pkl")
json.dump(meta,open(f"{G}/data/meta.json","w"),indent=1)
for tw,mm in meta.items(): print(tw,mm["short"],mm["kind"],"MHHW",mm["mhhw_mllw"],"act/min %.2f/%.2f"%(mm["cats"]["action"],mm["cats"]["minor"]),"| ref",mm.get("ref"),"lag",mm.get("lag_min"),"w",mm.get("w_north",""),"|",mm["how"])
