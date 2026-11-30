"""Test the 'tied to the gauge's measured water' assumption where a Tidewatch sensor sits near a prediction-only station:
borrowed daily high (station prediction + gauge's observed-minus-predicted) vs the sensor's measured daily high."""
import json,numpy as np,pandas as pd
from pyproj import Transformer
CS=pd.DataFrame(json.load(open('calendar_stations.json'))['stations']).set_index('id'); dly=pd.read_pickle('daily.pkl')
S=pd.read_csv('sensors_used.csv'); tf=Transformer.from_crs(4326,26918,always_xy=True)
sx,sy=tf.transform(S.lon.values,S.lat.values); rows=[]
for sid,r in CS[CS.kind=='pred'].iterrows():
    x,y=tf.transform(r.lon,r.lat); d=np.hypot(sx-x,sy-y)/1000; j=int(np.argmin(d))
    if d[j]>6: continue
    s=pd.read_csv(f'sens/{S.id[j]}.csv',parse_dates=['t']).set_index('t').wl_ft['2026-09-01':'2026-11-28 23:59']
    c=s.groupby(s.index.date.astype(str)).agg(['max','count']); sm=c[c['count']>=48]['max']+r.navd   # to station MLLW (estimated tie)
    b=dly[sid].obs; g=dly[r.gauge].obs; j2=pd.concat([b.rename('borrowed'),sm.rename('sensor'),g.rename('gauge')],axis=1).dropna()
    e=j2.borrowed-j2.sensor; hwb=j2.borrowed>=r.L; hws=j2.sensor>=r.L
    rows.append(dict(station=sid,name=r['name'],sensor=S.id[j],sensor_name=S.name[j],km=round(d[j],1),days=len(j2),bias_ft=round(e.median(),2),mae_ft=round(e.abs().median(),2),
                     r=round(np.corrcoef(j2.borrowed-j2.borrowed.mean(),j2.sensor-j2.sensor.mean())[0,1],2),flag_agree_pct=round(100*(hwb==hws).mean(),1),
                     hw_days_borrowed=int(hwb.sum()),hw_days_sensor=int(hws.sum())))
R=pd.DataFrame(rows); R.to_csv('sub_vs_sensor.csv',index=False); pd.set_option('display.width',250); print(R.to_string(index=False))
