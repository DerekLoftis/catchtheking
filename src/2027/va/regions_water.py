"""Nearest gauge ALONG WATER for the 12 NOAA gauges, then each land cell takes the label of its nearest water cell.
Peninsulas are thereby split down the middle by water body (Bay side vs Atlantic side, Rappahannock vs Potomac)."""
import sys,json,numpy as np
from pyproj import Transformer
from skimage.graph import MCP_Geometric
from scipy import ndimage as ndi
from shapely.geometry import shape,box,mapping,Point
from shapely.ops import unary_union,transform
S,WP=sys.argv[1],sys.argv[2]
m=json.load(open(f"{S}/data/meta.json")); ids=list(m)
X0,Y1,R0=310000.0,4306003.77,30.0; F=3; R=R0*F
w=np.load(f"{WP}/wp_water_A.npy")
H0,W0=w.shape; w=w[:H0//F*F,:W0//F*F].reshape(H0//F,F,W0//F,F).any(axis=(1,3))
# pad so the grid covers the whole map window
PW,PE,PN,PS=650,60,150,170
w=np.pad(w,((PN,PS),(PW,PE))); X0p=X0-PW*R; Y1p=Y1+PN*R
H,W=w.shape
tf=Transformer.from_crs(4326,26918,always_xy=True); ti=Transformer.from_crs(26918,4326,always_xy=True)
gx,gy=tf.transform([m[k]["lon"] for k in ids],[m[k]["lat"] for k in ids])
gr=((Y1p-np.array(gy))/R).astype(int); gc=((np.array(gx)-X0p)/R).astype(int)
# rivers that leave the west edge of the 30 m water grid (Potomac to DC, Rappahannock to Fredericksburg, James/Appomattox to Richmond/Petersburg)
from skimage.draw import line as _line
RIV=[[(-76.99,38.36),(-77.12,38.33),(-77.25,38.36),(-77.29,38.44),(-77.27,38.53),(-77.20,38.60),(-77.10,38.69),(-77.04,38.75),(-77.03,38.82),(-77.021,38.873)],
     [(-77.05,38.10),(-77.15,38.15),(-77.19,38.17),(-77.25,38.21),(-77.32,38.23),(-77.40,38.27),(-77.455,38.30)],
     [(-77.00,37.23),(-77.10,37.26),(-77.23,37.31),(-77.27,37.32),(-77.32,37.38),(-77.42,37.45),(-77.43,37.53)],
     [(-77.27,37.32),(-77.34,37.31),(-77.40,37.23)]]
burn=np.zeros_like(w)
for rv in RIV:
    xs,ys=tf.transform([p[0] for p in rv],[p[1] for p in rv]); rr_=((Y1p-np.array(ys))/R).astype(int); cc_=((np.array(xs)-X0p)/R).astype(int)
    for i in range(len(rv)-1):
        a_,b_=_line(rr_[i],cc_[i],rr_[i+1],cc_[i+1]); burn[a_,b_]=True
w=w|ndi.binary_dilation(burn,iterations=2)
lab_cc,_=ndi.label(w,structure=np.ones((3,3))); sizes=np.bincount(lab_cc.ravel()); main=np.argmax(sizes[1:])+1
wm=lab_cc==main
d,(ia,ja)=ndi.distance_transform_edt(~wm,return_indices=True)
sr,sc=ia[gr,gc],ja[gr,gc]
for k,a in zip(ids,d[gr,gc]*R): print(k,"snap m",round(a))
mcp=MCP_Geometric(np.where(wm,1.0,np.inf),fully_connected=True)
cum,tb=mcp.find_costs(list(zip(sr,sc)))
lab=np.full(w.shape,-1,np.int16)
for k,(r_,c_) in enumerate(zip(sr,sc)): lab[r_,c_]=k
offs=np.array(mcp.offsets); fin=np.isfinite(cum)&wm; idx=np.flatnonzero(fin)
order=idx[np.argsort(cum.ravel()[idx],kind="stable")]; rr,cc=np.unravel_index(order,w.shape); t=tb.ravel()[order]
for r_,c_,q in zip(rr,cc,t):
    if lab[r_,c_]>=0 or q<0: continue
    o=offs[q]; lab[r_,c_]=lab[r_-o[0],c_-o[1]]
# land cells: label of nearest labelled water cell
_,(ib,jb)=ndi.distance_transform_edt(lab<0,return_indices=True)
full=lab[ib,jb]
full=ndi.median_filter(full,size=5)   # tidy single-cell speckle along creeks
np.save(f"{S}/geo/label_full.npy",full)
# polygonise per gauge from row runs
st=json.load(open(f"{S}/geo/states.geojson")); g=json.load(open(f"{S}/geo/va_counties.geojson"))
cz=["Accomack","Arlington","Caroline","Charles City","Chesterfield","Essex","Fairfax","Gloucester","Hanover","Henrico","Isle of Wight","James City","King and Queen","King George","King William","Lancaster","Mathews","Middlesex","New Kent","Northampton","Northumberland","Prince George","Prince William","Richmond","Spotsylvania","Stafford","Surry","Westmoreland","York",
    "Alexandria city","Chesapeake city","Colonial Heights city","Fairfax city","Falls Church city","Fredericksburg city","Hampton city","Hopewell city","Newport News city","Norfolk city","Petersburg city","Poquoson city","Portsmouth city","Richmond city","Suffolk city","Virginia Beach city","Williamsburg city"]
cz=[c if c.endswith(" city") else c+" County" for c in cz]
zone=unary_union([shape(f["geometry"]).buffer(0) for f in g["features"] if f["properties"]["NAME"].split("\r")[0] in cz])
md=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"] if f["properties"]["STUSPS"] in ("MD","DC")])
dc=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"] if f["properties"]["STUSPS"]=="DC"])
def circle(k,km):
    c=Point(*tf.transform(m[k]["lon"],m[k]["lat"])).buffer(km*1000); return transform(lambda x,y:ti.transform(x,y),c)
clip=unary_union([zone,dc,md.intersection(unary_union([circle("SLIM",30),circle("BISH",30)]))])
out={}
for k,idn in enumerate(ids):
    mk=full==k; rects=[]
    for r in np.flatnonzero(mk.any(1)):
        row=mk[r]; dd=np.diff(np.concatenate([[0],row.view(np.int8),[0]])); a=np.flatnonzero(dd==1); b=np.flatnonzero(dd==-1)
        for c0,c1 in zip(a,b): rects.append(box(X0p+c0*R,Y1p-(r+1)*R,X0p+c1*R,Y1p-r*R))
    if not rects: print(idn,"EMPTY"); continue
    poly=unary_union(rects).simplify(R*1.5)
    ll=transform(lambda x,y:ti.transform(x,y),poly).buffer(0).intersection(clip)
    ll=ll.buffer(-0.002).buffer(0.002).simplify(0.002)   # drop slivers
    from shapely.geometry import Polygon,MultiPolygon
    parts=[Polygon(q.exterior) for q in getattr(ll,"geoms",[ll]) if q.area>0.002]   # drop islets and holes
    ll=unary_union(parts).intersection(clip).buffer(0); parts=[Polygon(q.exterior) for q in getattr(ll,"geoms",[ll]) if q.area>0.002]; ll=MultiPolygon(parts) if len(parts)>1 else parts[0]
    out[idn]=mapping(ll); print(idn,round(ll.area,4),ll.geom_type)
old=json.load(open(f"{S}/geo/regions.json")); old["regions"]=out
json.dump(old,open(f"{S}/geo/regions.json","w"))
