import pandas as pd,numpy as np,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from variant import FP_LEVEL
S=sys.argv[1]; OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
t=pd.read_pickle(f"{S}/data/cal2027.pkl"); mn=pd.read_pickle(f"{S}/data/moon2027.pkl"); m=json.load(open(f"{S}/data/meta.json"))
K,AMP=18,55
t["rank"]=t.groupby("st").p_action.rank(ascending=False,method="first").astype(int)
TH=pd.read_pickle(f"{S}/data/thresholds.pkl"); TH=TH[TH.y==2027].set_index("st")
t["king_ft"]=t.st.map(TH.king).round(2); t["amp_ft"]=t.st.map(TH.amp).round(2)
t["tier"]=np.where(t.pred_max>=t.king_ft-1e-9,2,np.where(t.pred_max>=t.amp_ft-1e-9,1,0))
t["month"]=t.date.dt.month
t["best_window"]=False
for (st,mo),g in t.groupby(["st","month"]):
    v=g.pred_max.rolling(3,center=True).mean()
    c=v.idxmax(); i=g.index.get_loc(c)
    t.loc[g.index[max(i-1,0):i+2],"best_window"]=True
t["daylight_peak"]=(t.pred_time>=t.sunrise)&(t.pred_time<=t.sunset)
t.to_pickle(f"{S}/data/cal2027_final.pkl")
# --- JSON for web prototype
order=list(m.keys())
stations=[dict(id=k,name=v["short"],region=v["region"],lat=v["lat"],lon=v["lon"],nos=v["nos"],nwps=v["lid"],
  king_ft=float(TH.king[k].round(2)),amp_ft=float(TH.amp[k].round(2)),action=float(TH.action[k]),nws_action=FP_LEVEL,tw="https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id="+v["nos"],fc="https://water.noaa.gov/gauges/fpkg1",how=v["how"],lag=v["lag_min"],observed=v["observed"],minor=v["cats"]["minor"],moderate=v["cats"]["moderate"],offset=round(float(t[t.st==k].offset.iloc[0]),2)) for k,v in m.items()]
days=pd.date_range("2027-01-01","2027-12-31")
def hm(x): return "" if pd.isna(x) else x.strftime("%H:%M")
data={}
for k in order:
    g=t[t.st==k].set_index("date").reindex(days)
    data[k]=[[round(r.pred_max,2),hm(r.pred_time),round(r.day_high,2) if r.day_high==r.day_high else None,hm(r.day_high_time),
              int(round(r.p_action*100)),int(round(r.p_minor*100)),int(r.tier),int(r.best_window),hm(r.sunrise),hm(r.sunset),int(round(r.p_action_daylight*100))] for r in g.itertuples()]
moon={d.strftime("%Y-%m-%d"):[] for d in mn.date}
for r in mn.itertuples(): moon[r.date.strftime("%Y-%m-%d")].append(r.event)
json.dump(dict(stations=stations,fields="pred_max pred_time day_high day_high_time p_action p_minor tier best_window sunrise sunset p_action_daylight".split(),data=data,moon=moon),
          open(f"{S}/data/cal2027.json","w"),separators=(",",":"))
print(os.path.getsize(f"{S}/data/cal2027.json"))
# --- ICS per station + Google Calendar links
import urllib.parse
HOST="https://derekloftis.github.io/catchtheking/2027/ga-skidaway-105/ics/"   # GitHub Pages (tools/site_config.py)
ics_dir=f"{OUT}/ics"; os.makedirs(ics_dir,exist_ok=True)
links=[]
def ev(k,r):
    use_day=pd.notna(r.day_high_time) and r.day_high>=r.pred_max-0.15
    st=r.day_high_time if use_day else r.pred_time; ht=r.day_high if use_day else r.pred_max
    lab={2:"King tide",1:"Amplified tide",0:"Highest tides of the month"}[r.tier]
    s_=st-pd.Timedelta("1h"); e_=st+pd.Timedelta("1h")
    title=f"{lab} near {m[k]['short']} ({int(round(r.p_action*100))}% chance of flooding)"
    desc=(f"Predicted high tide {ht:.2f} ft MLLW at {st:%-I:%M %p} at NOAA tide station {m[k]['short']} ({m[k]['nos']}). "
          f"Water at Fort Pulaski has been running about {r.offset:.2f} ft above predictions. Flood level used {r.action:.1f} ft MLLW here (The Landings nuisance flooding level: 10.5 ft at Isle of Hope = 9.4 ft at Fort Pulaski). "
          f"Check the National Weather Service water level forecast for Fort Pulaski before you go: https://water.noaa.gov/gauges/fpkg1 . "
          f"Map flooding with the Sea Level Rise app for Catch the King: https://www.vims.edu/kingtide/")
    return lab,title,desc,s_,e_
for k in order:
    g=t[(t.st==k)&((t.tier>=1)|t.best_window)]
    L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//VIMS CCRM//CTK Skidaway Island 10.5 ft Tidal Flooding Calendar 2027//EN","CALSCALE:GREGORIAN","METHOD:PUBLISH",
       "X-WR-CALNAME:2027 high tides (Skidaway 10.5 ft) - "+m[k]["short"],"X-WR-TIMEZONE:America/New_York","REFRESH-INTERVAL;VALUE=DURATION:P7D",
       "BEGIN:VTIMEZONE","TZID:America/New_York","BEGIN:DAYLIGHT","TZOFFSETFROM:-0500","TZOFFSETTO:-0400","TZNAME:EDT","DTSTART:19700308T020000","RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU","END:DAYLIGHT",
       "BEGIN:STANDARD","TZOFFSETFROM:-0400","TZOFFSETTO:-0500","TZNAME:EST","DTSTART:19701101T020000","RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU","END:STANDARD","END:VTIMEZONE"]
    for r in g.itertuples():
        lab,title,desc,s_,e_=ev(k,r)
        esc=lambda x:x.replace("\\","\\\\").replace(",","\\,").replace(";","\\;")
        L+=["BEGIN:VEVENT",f"UID:ctk2027-ga105-{k}-{r.date:%Y%m%d}@vims.edu","DTSTAMP:20261207T000000Z",
            f"DTSTART;TZID=America/New_York:{s_:%Y%m%dT%H%M%S}",f"DTEND;TZID=America/New_York:{e_:%Y%m%dT%H%M%S}",
            "SUMMARY:"+esc(title),"DESCRIPTION:"+esc(desc),"TRANSP:TRANSPARENT","END:VEVENT"]
        gcal="https://calendar.google.com/calendar/render?"+urllib.parse.urlencode(dict(action="TEMPLATE",text=title,
              dates=f"{s_:%Y%m%dT%H%M%S}/{e_:%Y%m%dT%H%M%S}",ctz="America/New_York",details=desc,location=f"Near NOAA tide station {m[k]['short']}, {m[k]['region']}, Chatham County GA"))
        links.append(dict(Gauge=k,Name=m[k]["short"],Date=r.date.date(),Type=lab,Start=s_.strftime("%Y-%m-%d %H:%M"),Chance=int(round(r.p_action*100)),Google_Calendar_link=gcal))
    L.append("END:VCALENDAR")
    # fold long lines (RFC 5545, 75 octets)
    out=[]
    for ln in L:
        while len(ln.encode())>75: out.append(ln[:73]); ln=" "+ln[73:]
        out.append(ln)
    open(f"{ics_dir}/CTK2027_GA105_{k}_high_tides.ics","w").write("\r\n".join(out)+"\r\n")
subs=[dict(Gauge=k,Name=m[k]["short"],ics_url=HOST+f"CTK2027_GA105_{k}_high_tides.ics",
      google_subscribe="https://calendar.google.com/calendar/r?cid="+urllib.parse.quote("webcal://"+HOST.split("://")[1]+f"CTK2027_GA105_{k}_high_tides.ics",safe=""),
      apple_subscribe="webcal://"+HOST.split("://")[1]+f"CTK2027_GA105_{k}_high_tides.ics") for k in order]
pd.DataFrame(links).to_pickle(f"{S}/data/gcal_links.pkl"); pd.DataFrame(subs).to_pickle(f"{S}/data/subs.pkl")
json.dump(subs,open(f"{S}/data/subs.json","w"))
print("ics ok",len(links))
