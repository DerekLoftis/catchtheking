"""Score the 2026 VA calendar (static, statewide) and the dynamic per-station version against (a) water level sensors
and (b) fall-2026 CTK high water marks (CoNED 2016 1 m DEM elevation at each mark), at NOAA gauges, VIMS Tidewatch
sensors (USGS/NOAA, NAVD88) and NOAA prediction-only stations."""
import json,sys,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import waterlabel as WL
FT=3.28084
REPO='/home/user/catchtheking'
cal=json.load(open(f'{REPO}/2026/va/data/calendar.json')); dyn=json.load(open(f'{REPO}/src/2026/live/config/dynamic_2026.json'))
sys.path.insert(0,f'{REPO}/src/2026/live'); import stations as LS
static=LS.static_tiers('va')
G={g['id']:g for g in cal['gauges']}
MHHW={'8638610':2.76,'8639348':3.20,'8638901':3.01,'8637689':2.58,'8636580':1.39,'8635750':1.51,'8635027':1.91,'8594900':3.17,'8632200':2.94,'8631044':4.48,'8571421':2.06,'8577330':1.48}
DAT={'8638610':(1.36,1.61),'8639348':(1.57,1.82),'8638901':(1.47,1.79),'8637689':(1.24,1.53),'8636580':(0.70,1.18),'8635750':(0.76,0.83),
     '8635027':(0.94,1.04),'8594900':(1.55,1.40),'8632200':(1.42,1.90),'8631044':(2.26,2.61),'8571421':(1.02,1.21),'8577330':(0.76,0.85)}  # (MSL, NAVD88) ft above MLLW; MNPT/CBBT NAVD estimated
SEAS=('2026-09-01','2026-11-28')
def hilo(i):
    p=pd.read_csv(f'pred/{i}.csv',skipinitialspace=True); p.columns=[c.strip() for c in p.columns]
    p=p[p.Type.str.strip()=='H']; return pd.DataFrame({'t':pd.to_datetime(p['Date Time']),'v':p.Prediction.astype(float)}).sort_values('t').reset_index(drop=True)
# ---------- calendar stations: 12 gauges + prediction-only stations
K=pd.read_csv('subs_kept.csv')
cs=[]
for g in G.values():
    ms,nv=DAT[g['noaa']]
    cs.append(dict(id=g['id'],noaa=g['noaa'],name=g['name'],kind='gauge',gauge=g['id'],lat=g['lat'],lon=g['lon'],L=g['flood_level'],king=g['king'],amp=g['amp'],navd=nv,msl=ms,mhhw=MHHW[g['noaa']],k=1.0,c=0.0,lag=0))
for r in K.itertuples():
    g=G[r.gauge]; ms,nv=DAT[g['noaa']]
    f=lambda h: round(r.fit_k*h+r.fit_c,2)
    cs.append(dict(id='P'+str(r.id),noaa=str(r.id),name=r.name,kind='pred',gauge=r.gauge,lat=r.lat,lon=r.lon,L=f(g['flood_level']),king=round(f(g['king'])*20)/20,amp=round(f(g['amp'])*20)/20,
                   navd=round(r.ratio*ms+(nv-ms),2),msl=round(r.ratio*ms,2),mhhw=round(r.ratio*MHHW[g['noaa']],2),k=r.fit_k,c=r.fit_c,lag=r.lag_min))
CS=pd.DataFrame(cs)
# ---------- daily predicted/observed highs
def daily_pred(noaa):
    h=hilo(noaa); h['date']=h.t.dt.date.astype(str); i=h.groupby('date').v.idxmax(); return h.loc[i].set_index('date')
def load_sensor(id):
    try: s=pd.read_csv(f'sens/{id}.csv',parse_dates=['t']).set_index('t').wl_ft
    except FileNotFoundError: return None
    return s
gobs={}
for g in G:
    s=load_sensor(g)
    if s is None: continue
    nos=G[g]['noaa']; sens=pd.read_csv('sensors_2025.csv').set_index('id')
    if sens.loc[g,'datum']=='NAVD88': s=s+DAT[nos][1]   # to MLLW
    gobs[g]=s
dly={}
for r in CS.itertuples():
    p=daily_pred(r.noaa); p=p[(p.index>=SEAS[0])&(p.index<=SEAS[1])]
    gp=daily_pred(G[r.gauge]['noaa']); o=gobs.get(r.gauge)
    om=o.groupby(o.index.date.astype(str)).max() if o is not None else pd.Series(dtype=float)
    anom=(om-gp.v.reindex(om.index))
    if r.kind=='gauge': obs=om.reindex(p.index)
    else: obs=p.v+anom.reindex(p.index)          # borrowed measured anomaly from the gauge
    d=pd.DataFrame({'pred':p.v,'pred_t':p.t,'obs':obs})
    d['static']=[static.get(x,0) for x in d.index]
    d['dynamic']=np.where(d.pred>=r.king,2,np.where(d.pred>=r.amp,1,0))
    dly[r.id]=d
# ---------- marks: assign to nearest calendar station along water; keep marks within +-2 h of that station's predicted high
M=pd.read_pickle('marks_dem.pkl'); M=M[(M.Created>=SEAS[0])&(M.Created<'2026-11-29')&M.dem_m.notna()].copy()
lab,cum=WL.label(CS.lon.values,CS.lat.values)
M['st'],M['wkm'],M['snap']=WL.assign(lab,cum,M.Longitude.values,M.Latitude.values)
M=M[(M.st>=0)&(M.snap<=1.0)].copy(); M['st']=CS.id.values[M.st.values]
def near_high(st,t):
    h=hilo(CS.set_index('id').loc[st,'noaa']); j=np.searchsorted(h.t.values,t.values)
    a=h.t.values[np.clip(j-1,0,len(h)-1)]; b=h.t.values[np.clip(j,0,len(h)-1)]
    best=np.where(np.abs(t.values-a)<np.abs(t.values-b),a,b); return pd.to_datetime(best)
parts=[]
for st,m in M.groupby('st'):
    m=m.copy(); m['hw_t']=near_high(st,m.Created); m['dt_h']=(m.Created-m.hw_t).dt.total_seconds()/3600; parts.append(m)
M=pd.concat(parts); M['in_window']=M.dt_h.abs()<=2
CSi=CS.set_index('id')
M['wse_mllw']=M.dem_m*FT+CSi.navd.reindex(M.st).values
M['date']=M.hw_t.dt.date.astype(str)
# mark QC that uses no sensor: an edge-of-water mark below the station's mean sea level would sit under water at any high
# tide; one more than 4 ft above MHHW is above anything the water reached in fall 2026 (Sewells peaked 3.2 ft above MHHW)
M['qc_ok']=(M.wse_mllw>=CSi.msl.reindex(M.st).values)&(M.wse_mllw<=CSi.mhhw.reindex(M.st).values+4.0)
M.to_pickle('marks_scored.pkl')
W=M[M.in_window&M.qc_ok]
MIN_MARKS=10
agg=W.groupby(['st','date']).agg(n=('Id','size'),vols=('Created By','nunique'),wse_med=('wse_mllw','median'),wse_p25=('wse_mllw',lambda x:x.quantile(.25)),
                                  wse_p75=('wse_mllw',lambda x:x.quantile(.75)),event=('event',lambda x:x.mode().iat[0])).reset_index()
agg=agg[agg.n>=MIN_MARKS]
agg.to_csv('mark_days.csv',index=False)
json.dump(dict(stations=CS.to_dict('records')),open('calendar_stations.json','w'),indent=1)
pd.to_pickle(dly,'daily.pkl')
print(len(M),'marks assigned;',len(W),'within +-2 h;',len(agg),'observed station-days (>=%d marks)'%MIN_MARKS)
print(agg.groupby('st').size().sort_values(ascending=False).head(30))
