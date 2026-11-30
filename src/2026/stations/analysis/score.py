"""Calendar scores, Sept 1 - Nov 28 2026: sensor truth on every day, mark truth on observed days (>= 10 QC'd marks
within +-2 h of the station's predicted high), and the cross-check where both exist."""
import json,sys,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import waterlabel as WL
import os
FT=3.28084; MIN=10; CAL=float(os.environ.get('CAL','0'))   # ft added to the mark median (sensor-calibrated variant)
CS=pd.DataFrame(json.load(open('calendar_stations.json'))['stations']).set_index('id'); dly=pd.read_pickle('daily.pkl')
M=pd.read_pickle('marks_sensor.pkl'); Q=M[M.in_window&M.qc_ok]
static={d:t for d,t in zip(next(iter(dly.values())).index,next(iter(dly.values())).static)}
def cls(shaded,hw): return np.where(shaded&hw,'hit',np.where(shaded&~hw,'false alarm',np.where(~shaded&hw,'miss','correct negative')))
def summ(c):
    c=pd.Series(c); n=len(c); h=(c=='hit').sum(); m=(c=='miss').sum(); f=(c=='false alarm').sum(); cn=(c=='correct negative').sum()
    return dict(days=n,hits=h,misses=m,false_alarms=f,correct_neg=cn,right_pct=round(100*(h+cn)/n,1) if n else np.nan,CSI=round(100*h/(h+m+f),1) if h+m+f else np.nan,
                shaded_pct=round(100*(h+f)/n,1) if n else np.nan,hw_pct=round(100*(h+m)/n,1) if n else np.nan)
# ---- calendar stations
md=Q.groupby(['st','date']).agg(n=('Id','size'),vols=('Created By','nunique'),wse=('wse_mllw','median'),event=('event',lambda x:x.mode().iat[0])).reset_index()
md=md[md.n>=MIN]; md['wse']+=CAL
rows=[];days=[]
for sid,r in CS.iterrows():
    d=dly[sid].copy(); d['hw_sensor']=d.obs>=r.L
    m=md[md.st==sid].set_index('date'); d=d.join(m[['n','vols','wse','event']])
    d['observed']=d.n.notna(); d['hw_marks']=np.where(d.observed,d.wse>=r.L,np.nan)
    for cal in ('static','dynamic'):
        sh=d[cal]>0
        d[f'{cal}_sensor']=cls(sh,d.hw_sensor)
        d[f'{cal}_marks']=np.where(d.observed,cls(sh,d.hw_marks.fillna(0).astype(bool)),'')
    d['station']=sid; days.append(d.reset_index().rename(columns={'index':'date'}))
    o=d[d.observed]
    for cal in ('static','dynamic'):
        for truth,frame in (('sensor, all days',d),('sensor, observed days',o),('marks, observed days',o)):
            col=f'{cal}_marks' if truth.startswith('marks') else f'{cal}_sensor'
            rows.append(dict(station=sid,name=r['name'],kind=r.kind,gauge=r.gauge,calendar=cal,truth=truth,flood_level=r.L,**summ(frame[col])))
D=pd.concat(days); T=pd.DataFrame(rows)
# ---- Tidewatch sensors (not calendar gauges): flood level carried from the nearest gauge by typical-high difference
S=pd.read_csv('sensors_used.csv'); gauges=CS[CS.kind=='gauge']
lab,cum=WL.label(gauges.lon.values,gauges.lat.values); gi,_,_=WL.assign(lab,cum,S.lon.values,S.lat.values)
def dmax(id):
    s=pd.read_csv(f'sens/{id}.csv',parse_dates=['t']).set_index('t').wl_ft; s=s['2026-09-01':'2026-11-28 23:59']
    c=s.groupby(s.index.date.astype(str)).agg(['max','count']); return c[c['count']>=48]['max']   # >= 12 h of 15-min data
srows=[]; sdays=[]; xc=[]
for r,g in zip(S.itertuples(),gi):
    gid=gauges.index[g]; gr=gauges.loc[gid]
    sm=dmax(r.id)
    if len(sm)<60: continue
    if r.id==gid: L=gr.L-gr.navd; how='gauge flood level'
    else:
        gm=dmax(gid)
        if gid in ('CBBT','MNPT'): gm=gm-gr.navd     # MLLW-only series to NAVD88 (estimated tie)
        L=round(gr.L-gr.navd+(sm.median()-gm.median()),2); how=f'{gid} flood level + typical-high difference'
    q=Q[(Q.sens==r.id)&(Q.s_km<=10)]
    m=q.groupby('date').agg(n=('Id','size'),wse=('wse_navd','median'),sen=('sensor_ft','median'),event=('event',lambda x:x.mode().iat[0]))
    m=m[m.n>=MIN]; m['wse']+=CAL
    d=pd.DataFrame({'obs':sm}); d['static']=[static.get(x,0) for x in d.index]; d=d.join(m)
    d['observed']=d.n.notna(); d['hw_sensor']=d.obs>=L; d['hw_marks']=d.wse>=L
    d['static_sensor']=cls(d.static>0,d.hw_sensor); d['static_marks']=np.where(d.observed,cls(d.static>0,d.hw_marks),'')
    d['sensor']=r.id; d['gauge']=gid; d['L_navd']=L; sdays.append(d.reset_index().rename(columns={'index':'date'}))
    o=d[d.observed]
    for truth,frame,col in (('sensor, all days',d,'static_sensor'),('sensor, observed days',o,'static_sensor'),('marks, observed days',o,'static_marks')):
        srows.append(dict(sensor=r.id,name=r.name,operator=r.operator,gauge=gid,flood_level_navd=L,level_how=how,truth=truth,**summ(frame[col])))
    if len(o): xc.append(dict(sensor=r.id,name=r.name,days=len(o),agree=int((o.hw_sensor==o.hw_marks).sum()),both_hw=int((o.hw_sensor&o.hw_marks).sum()),
                              sensor_only=int((o.hw_sensor&~o.hw_marks).sum()),marks_only=int((~o.hw_sensor&o.hw_marks).sum()),
                              mae_ft=round((o.wse-o.obs).abs().median(),2),bias_vs_daymax_ft=round((o.wse-o.obs).median(),2),bias_vs_marktime_ft=round((o.wse-o.sen).median(),2)))
SD=pd.concat(sdays); ST=pd.DataFrame(srows); XC=pd.DataFrame(xc)
sfx='' if CAL==0 else '_cal'
T.to_csv(f'scores_calendar_stations{sfx}.csv',index=False); D.to_csv(f'days_calendar_stations{sfx}.csv',index=False)
ST.to_csv(f'scores_sensors{sfx}.csv',index=False); SD.to_csv(f'days_sensors{sfx}.csv',index=False); XC.to_csv(f'crosscheck_sensors{sfx}.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',300)
print(XC.to_string(index=False)); print(XC[['days','agree','both_hw','sensor_only','marks_only']].sum())
