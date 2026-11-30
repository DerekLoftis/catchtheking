import sys
"""Nearest gauge ALONG WATER for the state calendar (scored gauges only; predicted-only stations get no region). Same idea as the VA/FL
regions scripts: the water grid comes from Esri World_Light_Gray_Base tiles (geo/basemap_detail.png, made by basemap.py at the detail zoom).
Land in the state within 6 km of tidal water takes the label of its nearest labelled water cell."""
import sys,json,math,numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.graph import MCP_Geometric
from shapely.geometry import shape,box,mapping,Polygon,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
S=sys.argv[1]
m=json.load(open(f"{S}/data/meta.json")); ids=list(m)
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); from cfg import LON0,LON1,LAT0,LAT1,C
_im=Image.open(f"{S}/geo/basemap_detail.png").convert("RGB"); _im=_im.resize((_im.width//2,_im.height//2),Image.BILINEAR)   # half-res detail tiles
z=np.array(_im).astype(int); H,W=z.shape[:2]
mer=lambda y:math.asinh(math.tan(math.radians(y)))
col=lambda lon:(lon-LON0)/(LON1-LON0)*W; row=lambda lat:(mer(LAT1)-mer(lat))/(mer(LAT1)-mer(LAT0))*H
ilon=lambda c:LON0+c/W*(LON1-LON0); ilat=lambda r:math.degrees(math.atan(math.sinh(mer(LAT1)-r/H*(mer(LAT1)-mer(LAT0)))))
wm=((z[...,2]-z[...,0])>=2)&(z.mean(-1)<226); wm=ndi.binary_closing(wm,iterations=1)
# heads of tide: cut the Potomac above Little Falls/DC and the Susquehanna above Conowingo
rr,cc=np.mgrid[0:H,0:W]
LAT=np.array([ilat(r) for r in range(H)])[:,None]; LON=np.array([ilon(c) for c in range(W)])[None,:]
# (no head-of-tide cuts needed inside this map frame)
lab_cc,_=ndi.label(wm,structure=np.ones((3,3))); sz=np.bincount(lab_cc.ravel()); sz[0]=0
# keep the Chesapeake/Delaware/Atlantic water bodies (largest components, each > 2000 px)
keep=[i for i in np.argsort(sz)[::-1][:8] if sz[i]>800]; wmain=np.isin(lab_cc,keep); print("components",[int(sz[i]) for i in keep])
gr=np.array([int(row(m[k]["lat"])) for k in ids]); gc=np.array([int(col(m[k]["lon"])) for k in ids])
d,(ia,ja)=ndi.distance_transform_edt(~wmain,return_indices=True); sr,sc=ia[gr,gc],ja[gr,gc]
px_km=(LON1-LON0)/W*111.32*math.cos(math.radians((LAT0+LAT1)/2))
for k,a in zip(ids,d[gr,gc]*px_km): print(k,"snap km",round(a,2))
mcp=MCP_Geometric(np.where(wmain,1.0,np.inf),fully_connected=True); cum,tb=mcp.find_costs(list(zip(sr,sc)))
lab=np.full(wm.shape,-1,np.int16)
for k,(r_,c_) in enumerate(zip(sr,sc)): lab[r_,c_]=k
offs=np.array(mcp.offsets); fin=np.isfinite(cum)&wmain; idx=np.flatnonzero(fin)
order=idx[np.argsort(cum.ravel()[idx],kind="stable")]; R_,C_=np.unravel_index(order,wm.shape); t=tb.ravel()[order]
for r_,c_,q in zip(R_,C_,t):
    if lab[r_,c_]>=0 or q<0: continue
    o=offs[q]; lab[r_,c_]=lab[r_-o[0],c_-o[1]]
dist,(ib,jb)=ndi.distance_transform_edt(lab<0,return_indices=True); full=lab[ib,jb]; full[dist*px_km>6]=-1
full=ndi.median_filter(full,size=5)
st=json.load(open(f"{S}/geo/states.geojson"))
clip=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"] if f["properties"]["STUSPS"] in C["CLIP"]]).intersection(box(LON0,LAT0,LON1,LAT1))
land_all=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"]])
out={}
for k,idn in enumerate(ids):
    mk=full==k; rects=[]
    for r in np.flatnonzero(mk.any(1)):
        rw=mk[r]; dd=np.diff(np.concatenate([[0],rw.view(np.int8),[0]])); a=np.flatnonzero(dd==1); b=np.flatnonzero(dd==-1)
        for c0,c1 in zip(a,b): rects.append(box(c0,r,c1,r+1))
    poly=unary_union(rects).simplify(1.5)
    # pixel -> lon/lat
    def tr(g):
        from shapely.ops import transform
        return transform(lambda x,y:(np.vectorize(ilon)(x),np.vectorize(ilat)(y)),g)
    ll=tr(poly).buffer(0).intersection(clip).buffer(-0.001).buffer(0.001).simplify(0.001)
    parts=[Polygon(q.exterior) for q in getattr(ll,"geoms",[ll]) if q.geom_type=="Polygon" and q.area>0.0003]
    if not parts: print(idn,"EMPTY"); continue
    ll=unary_union(parts).intersection(clip).buffer(0); parts=[Polygon(q.exterior) for q in getattr(ll,"geoms",[ll]) if q.geom_type=="Polygon" and q.area>0.0003]
    ll=MultiPolygon(parts) if len(parts)>1 else parts[0]; out[idn]=mapping(ll); print(idn,round(ll.area,4),ll.geom_type)
json.dump(dict(regions=out,state=mapping(land_all.simplify(0.004)),zone=mapping(clip.simplify(0.004))),open(f"{S}/geo/regions.json","w"))
# quick look
im=Image.new("RGB",(W,H),(255,255,255)); a=np.array(im)
pal=np.array([[228,26,28],[55,126,184],[77,175,74],[152,78,163],[255,127,0],[200,200,51],[166,86,40],[247,129,191],[100,100,100],[27,158,119],[217,95,2],[117,112,179],[231,41,138]])
a[full>=0]=pal[full[full>=0]%13]; a[wmain]=(a[wmain]*0.5+np.array([0,0,120])*0.5).astype(np.uint8)
Image.fromarray(a).resize((W//2,H//2)).save(f"{S}/geo/regions_check.png")
