"""Pick prediction-only stations (GA-coast rule): keep a station only where its timing or range differs materially from the
nearest gauge along water (|lag| >= 30 min or |high-tide height difference| >= 0.4 ft, top 10% of the gauge's 2026 highs),
then drop near copies of a station already kept on the same gauge (within 60 min and 0.4 ft, within 40 km; lighthouses left out). Order of picking: stations
with the most fall-2026 CTK marks within 3 km first, so the set favours places volunteers map."""
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
C=pd.read_csv('sub_candidates.csv'); M=pd.read_pickle('marks_dem.pkl')
from pyproj import Transformer
tf=Transformer.from_crs(4326,26918,always_xy=True); cx,cy=tf.transform(C.lon.values,C.lat.values)
t=cKDTree(np.c_[M.x,M.y]); C['marks3km']=[len(t.query_ball_point(p,3000)) for p in np.c_[cx,cy]]
C['material']=(C.lag_min.abs()>=30)|(C.dh_ft.abs()>=0.4)
C=C[(C.scatter<=0.25)&~C.name.str.contains(" Light")]   # ocean-side stations NOAA ties to Ocean City with poor fit are left out
keep=[]
for r in C[C.material].sort_values(['marks3km','water_km'],ascending=[False,True]).itertuples():
    dup=[k for k in keep if k.gauge==r.gauge and abs(k.lag_min-r.lag_min)<60 and abs(k.dh_ft-r.dh_ft)<0.4 and np.hypot(*(np.subtract(tf.transform(k.lon,k.lat),tf.transform(r.lon,r.lat))))<40000]
    if dup: continue
    keep.append(r)
K=pd.DataFrame(keep).drop(columns=['Index']); K.to_csv('subs_kept.csv',index=False)
pd.set_option('display.width',250)
print(len(K)); print(K[['id','name','gauge','lag_min','dh_ft','ratio','scatter','marks3km','water_km']].sort_values(['gauge','lag_min']).to_string(index=False))
