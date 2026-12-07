import pandas as pd,numpy as np,json,sys
from openpyxl import load_workbook
from openpyxl.styles import PatternFill,Font,Alignment
S=sys.argv[1]; OUT=sys.argv[2]
t=pd.read_pickle(f"{S}/data/cal2027_final.pkl"); m=json.load(open(f"{S}/data/meta.json")); mn=pd.read_pickle(f"{S}/data/moon2027.pkl")
d=pd.read_pickle(f"{S}/data/daily.pkl"); d["r"]=d.obs_max-d.pred_max; d["y"]=d.date.dt.year
h=pd.read_pickle(f"{S}/data/hindcast.pkl"); h=h[h.st=="FTPU"].copy()   # only Fort Pulaski has observations
order=list(m)
moon=mn.groupby("date").event.agg(lambda x:", ".join(sorted(x)))
t["moon"]=t.date.map(moon).fillna("")
t["tier_label"]=t.tier.map({2:"King",1:"Amplified",0:""})
t["station"]=t.st.map(lambda k:m[k]["short"])
daily=t.assign(date=t.date.dt.date,pred_time=t.pred_time.dt.strftime("%H:%M"),day_high_time=t.day_high_time.dt.strftime("%H:%M"),
    sunrise=t.sunrise.dt.strftime("%H:%M"),sunset=t.sunset.dt.strftime("%H:%M"),p_action=(t.p_action*100).round(0),p_minor=(t.p_minor*100).round(0),
    p_action_daylight=(t.p_action_daylight*100).round(0),expected=t.expected.round(2),offset=t.offset.round(2))
daily=daily[["date","st","station","region","pred_max","pred_time","day_high","day_high_time","sunrise","sunset","offset","expected","action","minor","p_action","p_minor","p_action_daylight","rank","tier_label","best_window","moon"]]
daily.columns=["Date","Station","Station name","Water body","Highest predicted tide (ft MLLW)","Time (local)","Highest daylight tide (ft MLLW)","Daylight tide time","Sunrise","Sunset","Recent offset obs-pred (ft)","Likely peak = pred + offset (ft)","Flood level used (ft MLLW)","NWS minor equivalent (ft MLLW)","Chance reach flood level (%)","Chance reach minor (%)","Chance reach flood level, daylight tide (%)","Rank by chance (1 = likeliest)","Tier","Month's highest-tide window","Moon"]
wide=t.pivot(index="date",columns="st",values="tier")[order]
pw=t.pivot(index="date",columns="st",values="p_action")[order]
sw=pd.DataFrame({"Date":wide.index.date,"Stations at King":(wide==2).sum(axis=1).values,"Stations at Amplified":(wide==1).sum(axis=1).values,
    "All-stations shade":np.where((wide==2).sum(axis=1)>=4,"King (4+ of 6 stations)",np.where(((wide==2).sum(axis=1)>0)|((wide==1).sum(axis=1)>=4),"Some stations","")),"Moon":wide.index.map(moon).fillna("")})
for k in order: sw[k]=(pw[k].values*100).round(0)
st=pd.DataFrame([dict(Gauge=k,Name=v["short"],NOAA=v["nos"],NWPS=v["lid"],Lat=v["lat"],Lon=v["lon"],Water_body=v["region"],Tie_to_Fort_Pulaski=v["how"],Height_factor_a=round(v["a"],3),Height_intercept_b_ft=round(v["b"],3),Fit_scatter_ft=round(v["fit_rmse"],2),High_tide_lag_after_Fort_Pulaski_min=v["lag_min"],Has_water_level_sensor=v["observed"],
    Fort_Pulaski_NWS_action=v["ref_cats"]["action"],Flood_level_used=float(t[t.st==k].action.iloc[0]),NOAA_predictions="https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id="+v["nos"],NWS_forecast="https://water.noaa.gov/gauges/fpkg1",Minor=v["cats"]["minor"],Moderate=v["cats"]["moderate"],Major=v["cats"]["major"],
    Offset_2027=round(float(t[t.st==k].offset.iloc[0]),2),Max_pred_2027=t[t.st==k].pred_max.max(),
    King_tide_pred_ft=float(t[t.st==k].king_ft.iloc[0]),Amplified_pred_ft=float(t[t.st==k].amp_ft.iloc[0]),
    King_days_2027=int((t[(t.st==k)].tier==2).sum()),Amplified_days_2027=int((t[(t.st==k)].tier==1).sum())) for k,v in m.items()])
res=d[d.st=="FTPU"].pivot_table(index="st",columns="y",values="r",aggfunc="mean").round(3).reset_index()
h["rk"]=h.groupby(["st","y"]).pa.rank(ascending=False,method="first"); h["tier"]=np.where(h.rk<=18,"King",np.where(h.rk<=55,"Amplified","Unshaded"))
TH=pd.read_pickle(f"{S}/data/thresholds.pkl")
TH.loc[TH.st!="FTPU",["hitK","hitA","hitU","pod","n_act","csi","csiK"]]=np.nan   # skill is only measurable at Fort Pulaski
thr_hist=TH.rename(columns=dict(st="Gauge",y="Year",nws_action="Flood level, unrounded (ft MLLW)",action="Flood level used (ft MLLW)",offset="Offset used (ft)",e50="Weather median (ft)",e75="Weather 67th pct (ft)",king="King tide height (ft MLLW)",amp="Amplified height (ft MLLW)",
    n_king="King days",n_amp="Amplified days",hitK="Share of King days reaching flood level",hitA="Share of Amplified days reaching flood level",hitU="Share of unshaded days reaching flood level",pod="Share of flood-level days shaded",n_act="Observed flood-level days",csi="CSI (King+Amplified)",csiK="CSI (King only)")).round(3)
gl=pd.read_pickle(f"{S}/data/gcal_links.pkl"); sb=pd.read_pickle(f"{S}/data/subs.pkl")
sk=h.groupby(["st","tier"]).agg(days=("act","size"),forecast_chance=("pa","mean"),observed_action_rate=("act","mean"),observed_minor_rate=("minr","mean")).round(3).reset_index()
h["bin"]=pd.cut(h.pa,[-.01,.05,.1,.2,.35,.5,.65,.8,1]).astype(str)
rel=h.groupby("bin",observed=True).agg(days=("act","size"),forecast=("pa","mean"),observed=("act","mean")).round(3).reset_index()
readme=pd.DataFrame({"About this workbook":[
"2027 Skidaway Island 10.5 ft Tidal Flooding Calendar (The Landings nuisance flooding level, 10.5 ft MLLW at Fort Pulaski = MHHW 7.50 + 3 ft; NWS major flood level): data behind the interactive page and printable PDF in the same folder.",
"Built 2026-12-07 at the request of The Landings Association, from NOAA CO-OPS 2027 high/low tide predictions (MLLW, ft, local time) for Priest Landing 8671315, Romerly Marsh Creek TEC3403, Vernon View 8671642, Little Wassaw Island 8671946, Isle of Hope TEC3411, and Fort Pulaski 8670870, plus Fort Pulaski observed high waters 2016-2026 and NOAA NWPS flood categories for Fort Pulaski (FPKG1: action 9.2, minor 9.5, moderate 10.0, major 10.5 ft MLLW).",
"Only Fort Pulaski has a water level sensor and NWS flood levels. The five Skidaway stations are prediction-only. Three (Romerly Marsh Creek, Vernon View, Isle of Hope) are NOAA subordinate stations: Fort Pulaski heights times a fixed factor. Two (Priest Landing, Little Wassaw Island) have their own harmonic predictions; their heights are tied to Fort Pulaski with a straight-line fit of paired high tides (Fort Pulaski 8 ft or higher, 2019-2027).",
"Chance reach flood level = P(Fort Pulaski observed daily max >= 10.5 ft MLLW, or the matching level at the station). Model: predicted daily max + recent offset (mean observed-minus-predicted daily max at Fort Pulaski over the 3 prior years) + empirical spread of Fort Pulaski daily residuals, 2019-2026. The Skidaway stations borrow Fort Pulaski's offset and spread; that assumption cannot be tested without local water level readings.",
"Tiers per station (see 'Stations & thresholds'), rounded to the nearest 0.05 ft: King tide = predicted daily high at or above (flood level - offset - median weather residual), about a 50% chance; Amplified = King height - 0.45 ft (the standard calendar's 0.25 ft scaled by 3.0/1.7, the level's height above MHHW). Result: no King or Amplified days in 2027 and none in the 2019-2026 hindcast. Station flood level = 10.5 ft shifted by (station King height - Fort Pulaski King height). All-stations shading: King if 4 or more of the 6 stations are at King.",
"Month's highest-tide window = the 3 consecutive days with the highest mean predicted tide in each month.",
"Hindcast and skill columns are for Fort Pulaski only: each year 2019-2026 predicted using the 3 prior years for the offset and the other years for the spread (leave-one-year-out). Calendar links: the .ics subscribe links work once the files in ics/ are posted at the path shown; the per-day Google Calendar links work now.",
"Caveat: chances come from astronomical tide plus typical weather. Wind and storms decide many flood days; check the NWS water level forecast for Fort Pulaski (water.noaa.gov/gauges/fpkg1) before mapping."]})
with pd.ExcelWriter(OUT,engine="openpyxl") as w:
    readme.to_excel(w,sheet_name="README",index=False)
    sw.to_excel(w,sheet_name="All stations 2027",index=False)
    daily.to_excel(w,sheet_name="Daily by station 2027",index=False)
    st.to_excel(w,sheet_name="Stations & thresholds",index=False)
    res.to_excel(w,sheet_name="Fort Pulaski obs minus pred",index=False)
    thr_hist.to_excel(w,sheet_name="Thresholds & skill by year",index=False)
    sb.rename(columns=dict(ics_url="ics file (proposed path)",google_subscribe="Google Calendar subscribe link (Android)",apple_subscribe="Apple / Outlook subscribe link")).to_excel(w,sheet_name="Calendar subscriptions",index=False)
    gl.to_excel(w,sheet_name="Google Calendar day links",index=False)
    rel.to_excel(w,sheet_name="Fort Pulaski hindcast",index=False)
wb=load_workbook(OUT); K=PatternFill("solid",fgColor="1F6FA8"); A=PatternFill("solid",fgColor="A9D3EC"); hdr=PatternFill("solid",fgColor="3B608D")
ws=wb["All stations 2027"]
for j,k in enumerate(order):
    col=6+j
    for i in range(len(sw)):
        tr=int(wide.iloc[i][k]); c=ws.cell(i+2,col)
        if tr==2: c.fill=K; c.font=Font(color="FFFFFF",bold=True)
        elif tr==1: c.fill=A
for i in range(len(sw)):
    v=sw["All-stations shade"].iloc[i]; c=ws.cell(i+2,4)
    if v.startswith("King"): c.fill=K; c.font=Font(color="FFFFFF",bold=True)
    elif v: c.fill=A
ws2=wb["Daily by station 2027"]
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
