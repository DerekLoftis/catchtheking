"""Cross-check: CTK mark elevations (CoNED, NAVD88) against the water level measured at the nearest sensor along water
(Tidewatch sensor list, NAVD88 series only) at the time of each mark; then mark-based vs sensor-based high-water flags."""
import json,sys,glob,os,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import waterlabel as WL
FT=3.28084
S=pd.read_csv('sensors_2025.csv'); S=S[S.id.isin([os.path.basename(f)[:-4] for f in glob.glob('sens/*.csv')])]
S=S[S.datum=='NAVD88'].reset_index(drop=True)   # CBBT/MNPT (MLLW only) left out of the NAVD cross-check
ser={r.id:pd.read_csv(f'sens/{r.id}.csv',parse_dates=['t']).set_index('t').wl_ft for r in S.itertuples()}
ser={k:v for k,v in ser.items() if len(v)>1000}; S=S[S.id.isin(ser)].reset_index(drop=True)
lab,cum=WL.label(S.lon.values,S.lat.values)
M=pd.read_pickle('marks_scored.pkl')
M['sens'],M['s_km'],M['s_snap']=WL.assign(lab,cum,M.Longitude.values,M.Latitude.values)
M=M[(M.sens>=0)&(M.s_snap<=1.0)].copy(); M['sens']=S.id.values[M.sens.values]
M['wse_navd']=M.dem_m*FT
out=[]
for sid,m in M.groupby('sens'):
    s=ser[sid]; s=s[~s.index.duplicated()].sort_index()
    v=np.interp(m.Created.values.astype('int64'),s.index.values.astype('int64'),s.values,left=np.nan,right=np.nan)
    # gaps > 1 h -> NaN
    j=np.searchsorted(s.index.values,m.Created.values); gap=(s.index.values[np.clip(j,0,len(s)-1)]-s.index.values[np.clip(j-1,0,len(s)-1)])/np.timedelta64(1,'h')
    v[gap>1]=np.nan; m=m.copy(); m['sensor_ft']=v; out.append(m)
M=pd.concat(out); M['err']=M.wse_navd-M.sensor_ft
M.to_pickle('marks_sensor.pkl'); S.to_csv('sensors_used.csv',index=False)
for q in (False,True):
  W=M[M.in_window&M.sensor_ft.notna()&(M.qc_ok if q else True)]
  print('QC' if q else 'raw')
  print('marks with a sensor reading at mark time:',len(W))
  for km in (5,10,20,40):
    w=W[W.s_km<=km]; print(f'<= {km} km along water: n={len(w)} median err {w.err.median():+.2f} ft  MAE(median-day) ', end='')
    d=w.groupby(['sens','date']).agg(n=('Id','size'),wse=('wse_navd','median'),sen=('sensor_ft','median'))
    d=d[d.n>=10]; print(f'{(d.wse-d.sen).abs().median():.2f} ft over {len(d)} sensor-days, bias {(d.wse-d.sen).median():+.2f}')
