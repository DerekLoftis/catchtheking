"""Tie each predicted-only station to one scored gauge: candidates are the two nearest scored gauges plus NOAA's own reference
station when it is a scored gauge; fit a straight line to paired daily predicted highs (2019-2027, days in the gauge's top 30%) and take
the nearest candidate whose fit is about as tight as the best (rmse <= max(0.10 ft, 1.5 x best)). A station with no tie tighter than
0.25 ft is left out, and so is one whose King height and high-tide time are within 0.25 ft and 1 hour of its tie gauge
(nothing to add: use the gauge). King/Amplified heights and daily chances come from quantile matching of the two sets of predicted highs (see below), to 0.05 ft.
Writes data/subties.json and data/sub_daily.pkl."""
import sys,os,json,glob,math; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
from substations import SUB
from cfg import TIE_OVERRIDE,C as _C
TM=_C.get("TIE_MAX",0.25); KEEP=_C.get("KEEP",())   # ME/NH/MA/RI/PA: tide ranges of 6-20 ft, so ties up to 0.35 ft scatter are kept (Scituate, Marshfield, Plymouth, Great Bay); NH keeps Hampton though its tide is close to Seavey Island's
TH=pd.read_pickle(f"{S}/data/thresholds.pkl"); TH=TH[TH.y==2027].set_index("st")
nos2g={v["nos"]:k for k,v in m.items()}
km=lambda a,b,c,e:6371*math.hypot(math.radians(c-a),math.radians(e-b)*math.cos(math.radians(a)))
meta=json.load(open(f"{S}/../tp.json")) if os.path.exists(f"{S}/../tp.json") else None
TP={s["id"]:s for s in meta["stations"]} if meta else {}
out={}; rows=[]; dropped={}
for k,nos,name,reg,tz in SUB:
    v=[]
    for f in sorted(glob.glob(f"{S}/data/sub_raw/{k}_pred_*.json")):
        for x in json.load(open(f))["predictions"]:
            if x["type"]=="H": v.append((pd.Timestamp(x["t"]),float(x["v"])))
    p=pd.DataFrame(v,columns=["t","v"]); p["date"]=p.t.dt.normalize()
    dm=p.loc[p.groupby("date").v.idxmax()].rename(columns={"v":"pred_max","t":"pred_t"})
    info=TP[nos]; o={"refStationId":info.get("reference_id")} if info.get("reference_id") else {}
    lat,lon=info["lat"],info["lng"]
    near=sorted(m,key=lambda g:km(lat,lon,m[g]["lat"],m[g]["lon"]))
    cands=list(dict.fromkeys(near[:2]+([nos2g[o["refStationId"]]] if o.get("refStationId") in nos2g else [])+[g for g in near if m[g]["region"]==reg][:1]+([TIE_OVERRIDE[k]] if TIE_OVERRIDE.get(k) in m else [])))   # + nearest gauge in the same region (Hudson stations reach Turkey Point)
    fits=[]
    for g in cands:
        gd=d[(d.st==g)&(d.y>=2019)][["date","pred_max","pred_t"]]
        j=dm.merge(gd,on="date",suffixes=("","_g")); j=j[j.pred_max_g>=j.pred_max_g.quantile(.7)]
        a,b=np.polyfit(j.pred_max_g,j.pred_max,1); rmse=float(np.sqrt(((a*j.pred_max_g+b-j.pred_max)**2).mean()))
        lag=float(((j.pred_t-j.pred_t_g).dt.total_seconds()/60).median())
        fits.append((km(lat,lon,m[g]["lat"],m[g]["lon"]),g,a,b,rmse,lag,len(j)))
    lo=min(f[4] for f in fits); ok=sorted(f for f in fits if f[4]<=max(0.10,1.5*lo))   # nearest gauge whose fit is about as tight as the best
    # DE/NJ/NY/CT: score = fit scatter + 0.1 ft per 50 km, so a much nearer gauge wins unless its fit is clearly looser (keeps Absecon on Atlantic City)
    okk=[f for f in fits if f[4]<=TM+1e-9]
    if okk: ok=sorted(okk,key=lambda f:f[4]+0.002*f[0]+(0.05 if m[f[1]]["region"]!=reg else 0))   # +0.05 ft for a gauge in another region (keeps Hudson towns on the Hudson)
    if TIE_OVERRIDE.get(k) in m: ok=[f for f in fits if f[1]==TIE_OVERRIDE[k]]   # hand choice, see cfg.py
    _,g,a,b,rmse,lag,n=ok[0]
    rr=float(dm.pred_max.mean()/d[(d.st==g)&(d.y>=2019)].pred_max.mean())
    if rr<0.45 and dm.pred_max.mean()<2.0:   # back-bay station (Barnegat Bay, Little Assawoman Bay): highs under 45% of the gauge's, so wind and inlet flow, not the tide, set flood days
        print("DROP",k,name,"(back bay: highs %.0f%% of %s's)"%(rr*100,g)); dropped[k]=dict(name=name,nos=nos,why="back bay: predicted highs only %.0f%% of %s's, so wind and inlet flow set its flood days, not the tide"%(rr*100,m[g]["short"])); continue
    if rmse>TM+1e-9: print("DROP",k,name,"(no tight tie: rmse %.2f ft)"%rmse,[(f[1],round(f[4],2)) for f in fits]); dropped[k]=dict(name=name,nos=nos,why="no tight tie to a gauge (best fit scatter %.2f ft); tide too small, wind-driven"%rmse); continue
    # Heights and chances by QUANTILE matching (2019-2027 predicted daily highs): the station's King height is the height its own highs
    # reach as often as the gauge's highs reach the gauge's King height, so King days come as often as at the gauge. The straight-line
    # fit above only picks the tie gauge and screens out loose ties; mapping through it would let its scatter inflate King days.
    gs=np.sort(d[(d.st==g)&(d.y>=2019)].pred_max.values); ss=np.sort(dm[dm.date.dt.year>=2019].pred_max.values)
    qg=lambda h:np.searchsorted(gs,h-1e-9)/len(gs)   # share of gauge highs below h
    qq=np.linspace(0,1,401); QS=np.quantile(ss,qq); QG=np.quantile(gs,qq)
    K=r05(np.quantile(ss,qg(TH.king[g]))); A_=min(r05(np.quantile(ss,qg(TH.amp[g]))),round(K-0.05,2))
    if abs(K-TH.king[g])<0.25-1e-9 and abs(lag)<60 and k not in KEEP:   # not materially different from its gauge: use the gauge's own calendar
        print("DROP",k,name,"(same as %s: King %.2f vs %.2f ft, high tide %+.0f min)"%(g,K,TH.king[g],lag)); dropped[k]=dict(name=name,nos=nos,why="same tide as %s (King %.2f vs %.2f ft, %+.0f min)"%(m[g]["short"],K,TH.king[g],lag)); continue
    rng_ratio=float(dm.pred_max.mean()/d[(d.st==g)&(d.y>=2019)].pred_max.mean())
    out[k]=dict(id=k,nos=nos,name=name,region=reg,tz=tz,lat=lat,lon=lon,tie=g,a=round(float(a),4),b=round(float(b),3),rmse=round(rmse,3),lag_min=round(lag),
                n=n,king_ft=K,amp_ft=A_,noaa_type=info["type"],noaa_ref=o.get("refStationId"),km_to_tie=round(km(lat,lon,m[g]["lat"],m[g]["lon"])),ratio_mean_high=round(rng_ratio,2),
                q_station=[round(float(x),3) for x in QS],q_gauge=[round(float(x),3) for x in QG])
    dm["st"]=k; rows.append(dm)
    print(f"{k} {name[:34]:34s} {info['type']} ref={o.get('refStationId','-'):8s} tie={g} {out[k]['km_to_tie']:4d}km a={a:.3f} b={b:+.2f} rmse={rmse:.2f} lag={lag:+.0f}m highs x{rng_ratio:.2f} King {K:.2f} Amp {A_:.2f} (gauge {TH.king[g]:.2f}/{TH.amp[g]:.2f})")
json.dump(dict(kept=out,dropped=dropped),open(f"{S}/data/subties.json","w"),indent=1)
pd.concat(rows).to_pickle(f"{S}/data/sub_daily.pkl")
