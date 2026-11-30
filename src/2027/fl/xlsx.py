import pandas as pd,numpy as np,json,sys
from openpyxl import load_workbook
from openpyxl.styles import PatternFill,Font,Alignment
S=sys.argv[1]; OUT=sys.argv[2]
t=pd.read_pickle(f"{S}/data/cal2027_final.pkl"); m=json.load(open(f"{S}/data/meta_all.json")); G=json.load(open(f"{S}/data/meta.json")); SUBT=json.load(open(f"{S}/data/subties.json")); mn=pd.read_pickle(f"{S}/data/moon2027.pkl")
d=pd.read_pickle(f"{S}/data/daily.pkl"); d["r"]=d.obs_max-d.pred_max; d["y"]=d.date.dt.year
h=pd.read_pickle(f"{S}/data/hindcast.pkl")
order=list(m); gorder=[k for k in order if k in G]
moon=mn.groupby("date").event.agg(lambda x:", ".join(sorted(x)))
t["moon"]=t.date.map(moon).fillna("")
t["tier_label"]=t.tier.map({2:"King",1:"Amplified",0:""})
t["station"]=t.st.map(lambda k:m[k]["short"])
daily=t.assign(date=t.date.dt.date,pred_time=t.pred_time.dt.strftime("%H:%M"),day_high_time=t.day_high_time.dt.strftime("%H:%M"),
    sunrise=t.sunrise.dt.strftime("%H:%M"),sunset=t.sunset.dt.strftime("%H:%M"),p_action=(t.p_action*100).round(0),p_minor=(t.p_minor*100).round(0),
    p_action_daylight=(t.p_action_daylight*100).round(0),expected=t.expected.round(2),offset=t.offset.round(2))
daily=daily[["date","st","station","region","pred_max","pred_time","day_high","day_high_time","sunrise","sunset","offset","expected","action","minor","p_action","p_minor","p_action_daylight","rank","tier_label","best_window","moon"]]
daily.columns=["Date","Gauge","Gauge name","Region","Highest predicted tide (ft MLLW)","Time (local)","Highest daylight tide (ft MLLW)","Daylight tide time","Sunrise","Sunset","Recent offset obs-pred (ft)","Likely peak = pred + offset (ft)","Flood level used (ft MLLW)","NWS minor (ft MLLW)","Chance reach flood level (%)","Chance reach minor (%)","Chance reach flood level, daylight tide (%)","Rank by chance (1 = likeliest)","Tier","Month's highest-tide window","Moon"]
wide=t.pivot(index="date",columns="st",values="tier")[gorder]
pw=t.pivot(index="date",columns="st",values="p_action")[gorder]
_reg=pd.DataFrame({r:(wide[[k for k in gorder if G[k]["region"]==r]]==2).any(axis=1) for r in dict.fromkeys(G[k]["region"] for k in gorder)}).sum(axis=1)
sw=pd.DataFrame({"Date":wide.index.date,"Gauges at King":(wide==2).sum(axis=1).values,"Gauges at Amplified":(wide==1).sum(axis=1).values,
    "Regions with a King gauge":_reg.values,
    "All-FL shade":np.where((wide==2).sum(axis=1)>=12,"King (12+ of 23 gauges)",np.where(_reg.values>=2,"Regional (King in 2+ regions)","")),"Moon":wide.index.map(moon).fillna("")})
for k in gorder: sw[k]=(pw[k].values*100).round(0)
st=pd.DataFrame([dict(Gauge=k,Name=v["short"],Type=("Predicted only, tied to "+m[v["tie"]]["short"]) if v.get("pred_only") else "Water level gauge (scored)",Region=v["region"],Time_zone=v["tz"],NOAA=v["nos"],NWPS=v["lid"],Lat=v["lat"],Lon=v["lon"],MHHW_ft_MLLW=round(v["mhhw_mllw"],2) if v.get("mhhw_mllw") else None,
    NWS_action_ft_MHHW=G[v.get("tie",k)]["cats_mhhw"]["action"] if (G[v.get("tie",k)]["cats_mhhw"]["action"] or -9999)>-9000 else None,
    NWS_action=v["cats"]["action"] or None,Flood_level_used=float(t[t.st==k].action.iloc[0]),NWS_forecast="https://water.noaa.gov/gauges/"+v["lid"].lower(),Minor=v["cats"]["minor"],Moderate=v["cats"]["moderate"],Major=v["cats"]["major"],
    Offset_2027=round(float(t[t.st==k].offset.iloc[0]),2),Max_pred_2027=t[t.st==k].pred_max.max(),
    Tie_fit_scatter_ft=SUBT["kept"][k]["rmse"] if k in SUBT["kept"] else None,High_tide_vs_tie_gauge_min=SUBT["kept"][k]["lag_min"] if k in SUBT["kept"] else None,
    King_tide_pred_ft=float(t[t.st==k].king_ft.iloc[0]),Amplified_pred_ft=float(t[t.st==k].amp_ft.iloc[0]),
    King_days_2027=int((t[(t.st==k)].tier==2).sum()),Amplified_days_2027=int((t[(t.st==k)].tier==1).sum())) for k,v in m.items()])
res=d.pivot_table(index="st",columns="y",values="r",aggfunc="mean").round(3).loc[gorder].reset_index()
cand=pd.DataFrame([dict(Code=k,Station=u["name"],NOAA=u["nos"],Region=u["region"],Decision="Kept",Tie_gauge=G[u["tie"]]["short"],Fit_scatter_ft=u["rmse"],High_tide_vs_gauge_min=u["lag_min"],Mean_high_vs_gauge=u["ratio_mean_high"],King_ft=u["king_ft"],Amplified_ft=u["amp_ft"],NOAA_type=("subordinate to "+str(u["noaa_ref"])) if u["noaa_type"]=="S" else "harmonic") for k,u in SUBT["kept"].items()]
   +[dict(Code=k,Station=u["name"],NOAA=u["nos"],Decision="Left out: "+u["why"]) for k,u in SUBT["dropped"].items()])
h["rk"]=h.groupby(["st","y"]).pa.rank(ascending=False,method="first"); h["tier"]=np.where(h.rk<=18,"King",np.where(h.rk<=55,"Amplified","Unshaded"))
TH=pd.read_pickle(f"{S}/data/thresholds.pkl")
thr_hist=TH.rename(columns=dict(st="Gauge",y="Year",nws_action="NWS action (ft MLLW)",action="Flood level used (ft MLLW)",offset="Offset used (ft)",e50="Weather median (ft)",e75="Weather 67th pct (ft)",king="King tide height (ft MLLW)",amp="Amplified height (ft MLLW)",
    n_king="King days",n_amp="Amplified days",hitK="Share of King days reaching flood level",hitA="Share of Amplified days reaching flood level",hitU="Share of unshaded days reaching flood level",pod="Share of flood-level days shaded",n_act="Observed flood-level days",csi="CSI (King+Amplified)",csiK="CSI (King only)")).round(3)
gl=pd.read_pickle(f"{S}/data/gcal_links.pkl"); sb=pd.read_pickle(f"{S}/data/subs.pkl")
sk=h.groupby(["st","tier"]).agg(days=("act","size"),forecast_chance=("pa","mean"),observed_action_rate=("act","mean"),observed_minor_rate=("minr","mean")).round(3).reset_index()
h["bin"]=pd.cut(h.pa,[-.01,.05,.1,.2,.35,.5,.65,.8,1]).astype(str)
rel=h.groupby("bin",observed=True).agg(days=("act","size"),forecast=("pa","mean"),observed=("act","mean")).round(3).reset_index()
readme=pd.DataFrame({"About this workbook":[
"2027 Florida Tidal Flooding Calendar: data behind the prototype (interactive page and printable PDF in the same folder).",
"Built 2026-11-30 from NOAA CO-OPS 2027 high/low tide predictions (MLLW, ft, local time: Eastern, Central at Panama City, Panama City Beach, Destin, Pensacola) and NOAA NWPS flood categories for all 23 active NOAA water level gauges on the Florida coast, in 8 regions. NWPS publishes Florida flood categories in ft above MHHW; they are converted to ft MLLW with each gauge's NOS datums (column MHHW_ft_MLLW).",
"Chance reach flood level = P(observed daily max >= flood level used). Model: predicted daily max + recent offset (mean obs-minus-pred daily max over the 3 prior years) + empirical spread of that gauge's daily residuals, 2019-2026 (Naples Bay: 2024-2026, its record starts in 2024).",
"Tiers per gauge, rounded to the nearest 0.05 ft: King tide = predicted daily high at or above (flood level - offset - median weather residual), about a 50% chance; Amplified = (flood level - offset - 67th percentile residual), about 1 in 3 (hindcast CSI 0.382 vs 0.374 for King - 0.25 ft, so the 1-in-3 rule is used). Flood level = NWS action level at 14 gauges. Local level at 9 (freqmatch_fl.py): King days matched to the median share of 2019-2027 predicted daily highs at or above the action-level King height at those 14 gauges (7.6%), rounded to 0.1 ft: Trident Pier 5.2, Fort Myers 2.3, East Bay 3.7, Pensacola 2.3 (no NWS action level), Port Manatee 3.2, St. Petersburg 3.2, Old Port Tampa 3.5, Clearwater Beach 3.8, Cedar Key 4.9 (NWS action is 2 ft or 1.5 ft above MHHW and predicted tides almost never reach it). All nine are 1.0-1.25 ft above MHHW.",
"All-FL shading: King if 12+ of 23 gauges are at King; Regional if a King gauge is in 2+ of the 8 regions. Predicted-only stations do not vote.",
"Predicted-only stations (sheet 'Predicted-only candidates'): NOAA tide prediction sites with no water level sensor, added only where a community is 20+ km from a scored gauge and its tide differs from the nearest gauge's by 0.25 ft or 1 hour or more. Each is tied to the nearest gauge whose predicted daily highs track it within 0.25 ft (straight-line fit, 2019-2027). Its King/Amplified heights and daily chances come from quantile matching: a station high maps to the gauge high of the same rank, and the chance is the gauge's chance for that height. They cannot be scored (no sensor).",
"Diurnal Gulf tides: on a few days at Gulf gauges the calendar day has no high tide (the once-a-day high falls just before and just after midnight). Those days are blank (no chance shown); the high is counted on the day it occurs.",
"Month's highest-tide window = the 3 consecutive days with the highest mean predicted tide in each month, so every month has a recommended mapping window.",
"Hindcast sheets: each year 2019-2026 predicted using only the 3 prior years for the offset and the other years for the spread (leave-one-year-out). Pooled over 23 gauges: King days reached the flood level 65% of the time, Amplified 35%, unshaded 7%; Brier skill 0.29 vs climatology. Calendar links: .ics feeds at https://derekloftis.github.io/catchtheking/2027/fl/ics/ ; the per-day Google Calendar links work now.",
"Caveat: chances come from astronomical tide plus typical weather. Wind and storms decide most flood days; check the NWS water level forecast (water.noaa.gov) before mapping."]})
with pd.ExcelWriter(OUT,engine="openpyxl") as w:
    readme.to_excel(w,sheet_name="README",index=False)
    sw.to_excel(w,sheet_name="Statewide 2027",index=False)
    daily.to_excel(w,sheet_name="Daily by gauge 2027",index=False)
    st.to_excel(w,sheet_name="Gauges & thresholds",index=False)
    res.to_excel(w,sheet_name="Obs minus pred by year",index=False)
    thr_hist.to_excel(w,sheet_name="Thresholds & skill by year",index=False)
    sb.rename(columns=dict(ics_url="ics feed (GitHub Pages)",google_subscribe="Google Calendar subscribe link (Android)",apple_subscribe="Apple / Outlook subscribe link")).to_excel(w,sheet_name="Calendar subscriptions",index=False)
    gl.to_excel(w,sheet_name="Google Calendar day links",index=False)
    rel.to_excel(w,sheet_name="Hindcast reliability",index=False)
    cand.to_excel(w,sheet_name="Predicted-only candidates",index=False)
wb=load_workbook(OUT); K=PatternFill("solid",fgColor="1F6FA8"); A=PatternFill("solid",fgColor="A9D3EC"); hdr=PatternFill("solid",fgColor="3B608D")
ws=wb["Statewide 2027"]
for j,k in enumerate(gorder):
    col=7+j
    for i in range(len(sw)):
        tr=int(wide.iloc[i][k]); c=ws.cell(i+2,col)
        if tr==2: c.fill=K; c.font=Font(color="FFFFFF",bold=True)
        elif tr==1: c.fill=A
for i in range(len(sw)):
    v=sw["All-FL shade"].iloc[i]; c=ws.cell(i+2,5)
    if v.startswith("King"): c.fill=K; c.font=Font(color="FFFFFF",bold=True)
    elif v: c.fill=A
ws2=wb["Daily by gauge 2027"]
for i,tl in enumerate(daily.Tier):
    if tl=="King": ws2.cell(i+2,19).fill=K; ws2.cell(i+2,19).font=Font(color="FFFFFF",bold=True)
    elif tl=="Amplified": ws2.cell(i+2,19).fill=A
for w_ in wb.worksheets:
    w_.freeze_panes="B2" if w_.title!="README" else None
    for c in w_[1]: c.fill=hdr; c.font=Font(color="FFFFFF",bold=True); c.alignment=Alignment(wrap_text=True,vertical="top")
    for col in w_.columns:
        L=max(len(str(c.value or "")) for c in list(col)[1:50]) if w_.max_row>1 else 10
        w_.column_dimensions[col[0].column_letter].width=min(max(L+2,9),18 if w_.title!="README" else 160)
ws.auto_filter.ref=ws.dimensions; ws2.auto_filter.ref=ws2.dimensions
wb.save(OUT); print("ok")
