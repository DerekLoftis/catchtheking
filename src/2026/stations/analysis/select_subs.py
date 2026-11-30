import json,sys,numpy as np,pandas as pd
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import waterlabel as WL
G={"SWPT":"8638610","MNPT":"8639348","CBBT":"8638901","YRCG":"8637689","WMPT":"8636580","LEWI":"8635750","DAHL":"8635027","WADC":"8594900","KIPT":"8632200","WACH":"8631044","BISH":"8571421","SLIM":"8577330"}
inv={v:k for k,v in G.items()}
st={s['id']:s for s in json.load(open('pred_stations.json'))}
def hi(i):
    p=pd.read_csv(f'pred/{i}.csv',skipinitialspace=True); p.columns=[c.strip() for c in p.columns]
    p=p[p.Type.str.strip()=='H']; return pd.DataFrame({'t':pd.to_datetime(p['Date Time']),'v':p.Prediction.astype(float)}).sort_values('t')
gl=[st[G[k]] for k in G]
lab,cum=WL.label([s['lng'] for s in gl],[s['lat'] for s in gl])
np.save('lab_gauges.npy',lab); np.save('cum_gauges.npy',cum)
cand=[s for i,s in st.items() if i not in inv and s['state']=='VA']
L,D,SN=WL.assign(lab,cum,[s['lng'] for s in cand],[s['lat'] for s in cand])
rows=[]; H={k:hi(G[k]) for k in G}
for s,l,dk,sn in zip(cand,L,D,SN):
    if l<0: continue
    g=list(G)[l]; a=hi(s['id']); b=H[g].rename(columns={'t':'tb','v':'vb'})
    j=pd.merge_asof(a,b,left_on='t',right_on='tb',direction='nearest',tolerance=pd.Timedelta('4h')).dropna()
    top=j[j.vb>=j.vb.quantile(.9)]
    if len(top)<10:   # far up-river: highs come 4-7 h after the gauge's
        j=pd.merge_asof(a,b,left_on='t',right_on='tb',direction='backward',tolerance=pd.Timedelta('8h')).dropna(); top=j[j.vb>=j.vb.quantile(.9)]
    if len(top)<10: print("skip",s["id"],s["name"],len(a)); continue
    k,c=np.polyfit(top.vb,top.v,1)
    rows.append(dict(id=s['id'],name=s['name'],lat=s['lat'],lon=s['lng'],type=s['type'],ref=s.get('reference_id',''),gauge=g,water_km=round(dk,1),snap_km=round(sn,2),
        lag_min=int(round((j.t-j.tb).dt.total_seconds().median()/60)),dh_ft=round(top.v.mean()-top.vb.mean(),2),ratio=round(top.v.mean()/top.vb.mean(),3),fit_k=round(k,3),fit_c=round(c,3),scatter=round(float((top.v-(k*top.vb+c)).std()),3)))
R=pd.DataFrame(rows).sort_values(['gauge','lag_min']); R.to_csv('sub_candidates.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',200); print(R.drop(columns=['lat','lon','fit_k','fit_c']).to_string(index=False))
