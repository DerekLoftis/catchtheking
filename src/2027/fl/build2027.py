import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
import datetime as dt, ephem, json, os
from astral import LocationInfo
from astral.sun import sun
from zoneinfo import ZoneInfo
ph_all=pd.read_pickle(f"{S}/data/daily_predhighs.pkl"); ph_all=ph_all[ph_all.t.dt.year.between(2026,2028)]
rows=[]
ALL=pd.date_range("2027-01-01","2027-12-31")
SUBT=json.load(open(f"{S}/data/subties.json"))["kept"]
def sub_highs(k):
    v=[]
    for y in (2026,2027,2028):
        f=f"{S}/data/sub_raw/{k}_pred_{y}.json"
        if os.path.exists(f): v+=[(pd.Timestamp(x["t"]),float(x["v"])) for x in json.load(open(f))["predictions"] if x["type"]=="H"]
    p=pd.DataFrame(v,columns=["t","v"]); p["date"]=p.t.dt.normalize(); return p
def gauge_rows(st,g_all,lat,lon,tz,region,A,Mi,nws_action,off,e,qs=None,qg=None):
    # qs,qg: predicted-only station tied to a gauge by quantile matching of predicted daily highs; chances use the gauge's weather and offset
    TZ=ZoneInfo(tz); loc=LocationInfo(st,"FL",tz,lat,lon)   # Panhandle west of the Apalachicola River is Central time
    byd=dict(tuple(g_all[g_all.t.dt.year==2027].groupby("date")))
    for date in ALL:
        g=byd.get(date)
        s=sun(loc.observer,date=date.date(),tzinfo=TZ)
        sr=s["sunrise"].replace(tzinfo=None); ss=s["sunset"].replace(tzinfo=None)
        if g is None:   # diurnal Gulf tides: on a few days the one high tide falls just before midnight and the next just after, so the
            # calendar day has no high tide at all. Shown as "no high tide"; the high is counted on the day it actually occurs.
            rows.append(dict(st=st,date=date,pred_max=np.nan,pred_time=pd.NaT,sunrise=sr,sunset=ss,day_high=np.nan,day_high_time=pd.NaT,offset=off,expected=np.nan,
                p_action=0.0,p_minor=0.0,p_action_daylight=0.0,action=A,nws_action=nws_action,minor=Mi,region=region)); continue
        top=g.loc[g.v.idxmax()]
        dl=g[(g.t>=sr-pd.Timedelta("30min"))&(g.t<=ss+pd.Timedelta("30min"))]
        dtop=dl.loc[dl.v.idxmax()] if len(dl) else None
        eq=(lambda h:h) if qs is None else (lambda h:float(np.interp(h,qs,qg)))   # station high -> gauge high of the same rank
        rows.append(dict(st=st,date=date,pred_max=top.v,pred_time=top.t,sunrise=sr,sunset=ss,
            day_high=dtop.v if dtop is not None else np.nan, day_high_time=dtop.t if dtop is not None else pd.NaT,
            offset=off, expected=top.v+off,
            p_action=float(P(e,A-eq(top.v)-off)), p_minor=float(P(e,Mi-eq(top.v)-off)),
            p_action_daylight=float(P(e,A-eq(dtop.v)-off)) if dtop is not None else 0.0,
            action=A, nws_action=nws_action, minor=Mi, region=region))
for st,mm in m.items():
    A=level(st); Mi=mm["cats"]["minor"]; off=offset(st,2027)
    _pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()]; e=np.sort(_pool.e.values)   # annual pool: same chance-height relation all year
    gauge_rows(st,ph_all[ph_all.st==st],mm["lat"],mm["lon"],mm["tz"],mm["region"],A,Mi,mm["cats"]["action"],off,e)
for k,u in SUBT.items():
    g=u["tie"]; mm=m[g]; A=level(g); Mi=mm["cats"]["minor"]; off=offset(g,2027)
    e=np.sort(d[(d.st==g)&(d.y>=2019)&d.e.notna()].e.values)
    gauge_rows(k,sub_highs(k),u["lat"],u["lon"],u["tz"],u["region"],A,Mi,mm["cats"]["action"],off,e,u["q_station"],u["q_gauge"])
t=pd.DataFrame(rows)
def tier(p): return 3 if p>=.40 else 2 if p>=.20 else 1 if p>=.10 else 0
t["tier"]=t.p_action.map(tier)
# moon
moon=[]
d0=ephem.Date("2026/12/15")
for fn,lab in ((ephem.next_full_moon,"full"),(ephem.next_new_moon,"new")):
    x=d0
    while True:
        x=fn(x); 
        lt=ephem.localtime(x)
        if lt.year>2027: break
        if lt.year==2027: moon.append((pd.Timestamp(lt.date()),lab))
        x=ephem.Date(x+1)
# perigee: local minima of distance, hourly
mo=ephem.Moon(); prev=[]
t0=dt.datetime(2026,12,20); 
dist=[]
for h in range(0,24*400):
    tt=t0+dt.timedelta(hours=h); mo.compute(tt); dist.append((tt,mo.earth_distance))
for i in range(1,len(dist)-1):
    if dist[i][1]<dist[i-1][1] and dist[i][1]<dist[i+1][1]:
        lt=ephem.localtime(ephem.Date(dist[i][0]))
        if lt.year==2027: moon.append((pd.Timestamp(lt.date()),"perigee"))
mn=pd.DataFrame(moon,columns=["date","event"])
t.to_pickle(f"{S}/data/cal2027.pkl"); mn.to_pickle(f"{S}/data/moon2027.pkl")
print(mn.sort_values("date").to_string())
print(t.pivot_table(index="st",columns="tier",values="date",aggfunc="count").fillna(0))
print(t.groupby("st")[["offset"]].first().round(2).T)
