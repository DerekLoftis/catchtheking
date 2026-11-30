"""Build 2026/va-stations/data/ (calendar.json, curves_*.json, chance.json, map.json, scores) from the live 2026 VA
data plus the analysis outputs in WORK (see analysis/README.md). Prediction-only stations borrow their gauge's measured
surge (observed minus predicted daily high) and weather; their 30-min curves are the gauge's, shifted by the median
high-tide lag and rescaled by the high-tide line fit. Runs every day in .github/workflows/update-2026.yml after update.py.
Inputs: src/2026/stations/inputs/ (stations, 2026 hi/lo predictions, CTK mark station-days) and 2026/va/data/.
The fall 2026 mark analysis tables (analysis.json, *.csv in the data folder) only change when WORK=<analysis dir> is set.
Usage: python src/2026/stations/build_data.py"""
import json,os,pathlib,sys,numpy as np,pandas as pd
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parents[2]; IN=HERE/'inputs'; W=pathlib.Path(os.environ['WORK']) if os.environ.get('WORK') else None
sys.path.insert(0,str(ROOT/'src/2026/live')); import update as U; import stations as LS
OUT=ROOT/'2026/va-stations/data'; OUT.mkdir(parents=True,exist_ok=True)
live=json.load(open(ROOT/'2026/va/data/calendar.json')); F={k:j for j,k in enumerate(live['fields'])}
CS=pd.DataFrame(json.load(open(IN/'calendar_stations.json'))['stations']).set_index('id')
days=pd.date_range('2026-01-01','2026-12-31').strftime('%Y-%m-%d'); last=live['graded_through']
def clean(n): return n.replace(', Va.','').replace(' (Coast Guard Station)','').strip()
def hilo(noaa):
    p=pd.read_csv(IN/f'pred/{noaa}.csv',skipinitialspace=True); p.columns=[c.strip() for c in p.columns]
    p=p[p.Type.str.strip()=='H']; p['d']=p['Date Time'].str[:10]; i=p.groupby('d').Prediction.idxmax(); return p.loc[i].set_index('d')
gauges=[]; D=dict(live['days']); stats=dict(live['stats'])
for g in live['gauges']: gauges.append(dict(g,kind='gauge',ref='',lag_min=0))
for sid,r in CS[CS.kind=='pred'].iterrows():
    gg=next(x for x in live['gauges'] if x['id']==r.gauge); k,c=float(r.k),float(r.c)
    hw=round(k*gg['high_water']+c,2)
    gauges.append(dict(id=sid,noaa=r.noaa,name=clean(r['name']),region=gg['region'],high_water=hw,flood_level=round(float(r.L),2),
                       level_source='carried from '+gg['name'],nws_action=None,king=float(r.king),amp=float(r.amp),lat=r.lat,lon=r.lon,
                       kind='pred',ref=r.gauge,ref_name=gg['name'],lag_min=int(r.lag),fit_k=round(k,3),fit_c=round(c,3)))
    p=hilo(r.noaa); rows=[]; cl={'s_fm':[],'d_fm':[],'s_L':[],'d_L':[]}
    for i,d in enumerate(days):
        gr=live['days'][r.gauge][i]
        pm=float(p.Prediction[d]) if d in p.index else None; pt=p['Date Time'][d][11:16] if d in p.index else None
        go,gp=gr[F['obs_max']],gr[F['pred_max']]
        om=round(pm+(go-gp),3) if (pm is not None and go is not None and gp is not None) else None
        td=2 if (pm is not None and pm>=r.king-1e-9) else 1 if (pm is not None and pm>=r.amp-1e-9) else 0
        ts=live['static_tiers'].get(d,0)
        we,wm,rn,gs=gr[F['wind_effect_ft']],gr[F['wind_mph']],gr[F['rain48_in']],gr[F['gs']]
        scored=d<=last and om is not None
        rec=[pm,pt,om,None,gr[F['q']],td]
        for yk,thr in (('fm',hw),('L',float(r.L))):
            hi=scored and om>=thr
            args=dict(offshore=we is not None and we<=U.W_OFF,windy=wm is not None and wm>15,onshore=we is not None and we>=U.W_ON,
                      rainy=rn is not None and rn>U.RAIN_IN,gs_weak=gs==1,scored=scored)
            for vk,sh in (('s',ts>0),('d',td>0)): cl[f'{vk}_{yk}'].append(U.classify(sh,hi,**args))
        rec+=[cl['s_fm'][-1],cl['d_fm'][-1],cl['s_L'][-1],cl['d_L'][-1]]+gr[F['wind_mph']:]
        rows.append(rec)
    D[sid]=rows
    def st(key,tiers):
        m=U.metrics([x for x in cl[key] if x])
        t=np.array(tiers); sc=np.array([bool(x) for x in cl[key]]); hit=np.array([x in 'HTWRG' and x!='' for x in cl[key]])
        for nm,v in (('king',2),('amplified',1),('unshaded',0)):
            sel=sc&(t==v); m[f'{nm}_days']=int(sel.sum()); m[f'{nm}_reached_pct']=round(100*hit[sel].mean(),1) if sel.sum() else None
        return m
    ts=[live['static_tiers'].get(d,0) for d in days]; tdl=[x[5] for x in rows]
    stats[sid]={'static_fm':st('s_fm',ts),'dynamic_fm':st('d_fm',tdl),'static_L':st('s_L',ts),'dynamic_L':st('d_L',tdl)}
    # curves: gauge's 30-min curves shifted by the lag and rescaled
    cg=json.load(open(ROOT/f'2026/va/data/curves_{r.gauge}.json')); sh=int(round(r.lag/30))
    def tr(a):
        a=[None]*max(sh,0)+a[:len(a)-max(sh,0)] if sh>=0 else a[-sh:]+[None]*(-sh)
        return [None if v is None else int(round(k*v+100*c)) for v in a]
    json.dump({'pred':tr(cg['pred']),'obs':tr(cg['obs']),'q':cg['q'],'estimated':True},open(OUT/f'curves_{sid}.json','w'),separators=(',',':'))
for g in live['gauges']:
    (OUT/f"curves_{g['id']}.json").write_bytes((ROOT/f"2026/va/data/curves_{g['id']}.json").read_bytes())
# CTK marks on observed station-days (counts only; no volunteer names)
MD=pd.read_csv(IN/'mark_station_days.csv')
marks={}
for r in MD.itertuples():
    marks.setdefault(r.station,{})[r.date]=[int(r.n),int(r.vols),round(float(r.wse),2),int(bool(r.hw_marks)),r.static_marks,r.dynamic_marks,r.event]
out=dict(live,gauges=gauges,days=D,stats=stats,marks=marks,marks_fields=['n','volunteers','wse_median_ft','high_water','static','dynamic','event'],
         marks_note='CTK high water marks, Sept 1 - Nov 28 2026: CoNED 2016 1 m DEM elevation at each mark (NAVD88, to MLLW at the station), marks within 2 h of the station\'s predicted high, QC: between MSL and MHHW + 4 ft; a day is observed with 10 or more marks; high water = median mark elevation at or above the flood level.')
# pooled: gauges only (as on the live page) plus all stations
def pool(ids,key):
    a={}
    for i in ids:
        for k,v in stats[i][key].items():
            if isinstance(v,(int,float)) and not k.endswith('pct') and not k.startswith(('CSI','POD','FAR')): a[k]=a.get(k,0)+v
    H,M,Fc,Fx,Mt,Mg=a['hits'],a['misses'],a['commissions'],a['commissions_excused'],a['miss_tide'],a['miss_gulfstream']
    csi=lambda h,m,f: round(100*h/(h+m+f),1) if h+m+f else None
    a.update(CSI_old=csi(H,M,Fc+Fx),CSI_weather=csi(H,Mt+Mg,Fc),CSI_weather_GS=csi(H,Mt,Fc),POD=round(100*H/(H+M),1) if H+M else None,FAR=round(100*(Fc+Fx)/(H+Fc+Fx),1) if H+Fc+Fx else None)
    return a
gid=[g['id'] for g in live['gauges']]; aid=[g['id'] for g in gauges]
out['pooled']={k:pool(aid,k) for k in ('static_fm','dynamic_fm','static_L','dynamic_L')}
out['pooled_gauges']=live['pooled']
json.dump(out,open(OUT/'calendar.json','w'),separators=(',',':'))
# chance: prediction-only stations use the gauge's anomaly quantiles scaled by the line-fit slope
ch=json.load(open(ROOT/'2026/va/data/chance.json'))
for g in gauges:
    if g['kind']!='pred': continue
    c=ch['gauges'][g['ref']]; k=g['fit_k']
    ch['gauges'][g['id']]=dict(c,offset=round(k*c['offset'],3),flood_level=g['flood_level'],q=[[round(k*v,3) for v in m] for m in c['q']])
json.dump(ch,open(OUT/'chance.json','w'),separators=(',',':'))
(OUT/'map.json').write_bytes((ROOT/'2026/va/data/map.json').read_bytes())
# analysis tables for the page (only rebuilt from an analysis folder)
if W is None:
    print('wrote',OUT,len(gauges),'stations (analysis tables unchanged)'); sys.exit(0)
A={}
T=pd.read_csv(W/'scores_calendar_stations.csv'); S=pd.read_csv(W/'scores_sensors.csv'); X=pd.read_csv(W/'crosscheck_sensors.csv'); B=pd.read_csv(W/'sub_vs_sensor.csv')
num=['days','hits','misses','false_alarms','correct_neg']
def agg(df,keys):
    g=df.groupby(keys)[num].sum().reset_index()
    g['right_pct']=(100*(g.hits+g.correct_neg)/g.days).round(1); g['CSI']=(100*g.hits/(g.hits+g.misses+g.false_alarms)).round(1)
    g['shaded_pct']=(100*(g.hits+g.false_alarms)/g.days).round(1); g['hw_pct']=(100*(g.hits+g.misses)/g.days).round(1); return g
A['by_kind']=agg(T,['kind','calendar','truth']).to_dict('records')
A['sensors']=agg(S,['truth']).to_dict('records')
A['crosscheck']=X.to_dict('records'); A['borrowed_vs_sensor']=B.to_dict('records')
A['per_station']=T[T.truth=='marks, observed days'][T.days>0].to_dict('records')
json.dump(A,open(OUT/'analysis.json','w'),indent=0)
for f in ('scores_calendar_stations.csv','scores_sensors.csv','crosscheck_sensors.csv','sub_vs_sensor.csv','mark_days.csv','sub_candidates.csv','subs_kept.csv'):
    (OUT/f).write_bytes((W/f).read_bytes())
print('wrote',OUT,len(gauges),'stations')
