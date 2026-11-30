import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
import datetime as dt, ephem
from astral import LocationInfo
from astral.sun import sun
from zoneinfo import ZoneInfo
TZ=ZoneInfo("America/New_York")
ph=pd.read_pickle(f"{S}/data/daily_predhighs.pkl"); ph=ph[ph.t.dt.year==2027]
rows=[]
for st,mm in m.items():
    A=level(st); Mi=mm["cats"]["minor"]; off=offset(st,2027)
    loc=LocationInfo(st,"VA","America/New_York",mm["lat"],mm["lon"])
    _pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()]
    _e=np.sort(_pool.e.values); E={mo:_e for mo in range(1,13)}  # annual pool: same chance-height relation all year
    for date,g in ph[ph.st==st].groupby("date"):
        s=sun(loc.observer,date=date.date(),tzinfo=TZ)
        sr=s["sunrise"].replace(tzinfo=None); ss=s["sunset"].replace(tzinfo=None)
        top=g.loc[g.v.idxmax()]
        dl=g[(g.t>=sr-pd.Timedelta("30min"))&(g.t<=ss+pd.Timedelta("30min"))]
        dtop=dl.loc[dl.v.idxmax()] if len(dl) else None
        e=E[date.month]
        rec=dict(st=st,date=date,pred_max=top.v,pred_time=top.t,sunrise=sr,sunset=ss,
            day_high=dtop.v if dtop is not None else np.nan, day_high_time=dtop.t if dtop is not None else pd.NaT,
            offset=off, expected=top.v+off,
            p_action=float(P(e,A-top.v-off)), p_minor=float(P(e,Mi-top.v-off)),
            p_action_daylight=float(P(e,A-dtop.v-off)) if dtop is not None else 0.0,
            action=A, nws_action=mm["cats"]["action"], minor=Mi, region=mm["region"])
        rows.append(rec)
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
