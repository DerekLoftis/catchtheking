"""Nearest station ALONG WATER (same method as va_calendar_2027/code/regions_water.py): 90 m grid from the CTK 2025
water-path grid (Tidewatch water mask + CoNED < -0.3 m), rivers west of the grid burned in, least-cost spread over water."""
import numpy as np
from pyproj import Transformer
from skimage.graph import MCP_Geometric
from scipy import ndimage as ndi
from skimage.draw import line as _line
WP='/mnt/project-files/ctk2025_portfolio/filtering/code/tidewatch_sensors'
X0,Y1,R0=310000.0,4306003.77,30.0; F=3; R=R0*F
PW,PE,PN,PS=650,60,150,170
tf=Transformer.from_crs(4326,26918,always_xy=True)
RIV=[[(-76.99,38.36),(-77.12,38.33),(-77.25,38.36),(-77.29,38.44),(-77.27,38.53),(-77.20,38.60),(-77.10,38.69),(-77.04,38.75),(-77.03,38.82),(-77.021,38.873),(-77.068,38.903)],
     [(-77.05,38.10),(-77.15,38.15),(-77.19,38.17),(-77.25,38.21),(-77.32,38.23),(-77.40,38.27),(-77.455,38.30)],
     [(-77.00,37.23),(-77.10,37.26),(-77.23,37.31),(-77.27,37.32),(-77.32,37.38),(-77.42,37.45),(-77.43,37.53)],
     [(-77.27,37.32),(-77.34,37.31),(-77.40,37.23)]]
_W=None
def water():
    global _W
    if _W is not None: return _W
    w=np.load(f"{WP}/wp_water_A.npy"); H0,W0=w.shape
    w=w[:H0//F*F,:W0//F*F].reshape(H0//F,F,W0//F,F).any(axis=(1,3))
    w=np.pad(w,((PN,PS),(PW,PE)))
    burn=np.zeros_like(w)
    for rv in RIV:
        r,c=rc([p[0] for p in rv],[p[1] for p in rv])
        for i in range(len(rv)-1):
            a,b=_line(r[i],c[i],r[i+1],c[i+1]); burn[a,b]=True
    w=w|ndi.binary_dilation(burn,iterations=2)
    lab,_=ndi.label(w,structure=np.ones((3,3))); s=np.bincount(lab.ravel()); s[0]=0
    _W=lab==np.argmax(s); return _W
X0p=X0-PW*R; Y1p=Y1+PN*R
def rc(lon,lat):
    x,y=tf.transform(np.asarray(lon,float),np.asarray(lat,float))
    return ((Y1p-np.asarray(y))/R).astype(int),((np.asarray(x)-X0p)/R).astype(int)
def label(lon,lat):
    """returns (label grid over water, cost grid in m) for stations at lon/lat"""
    wm=water(); r,c=rc(lon,lat); H,W=wm.shape
    r=np.clip(r,0,H-1); c=np.clip(c,0,W-1)
    _,(ia,ja)=ndi.distance_transform_edt(~wm,return_indices=True); sr,sc=ia[r,c],ja[r,c]
    mcp=MCP_Geometric(np.where(wm,1.0,np.inf),fully_connected=True); cum,tb=mcp.find_costs(list(zip(sr,sc)))
    lab=np.full(wm.shape,-1,np.int16)
    for k,(a,b) in enumerate(zip(sr,sc)): lab[a,b]=k
    offs=np.array(mcp.offsets); fin=np.isfinite(cum)&wm; idx=np.flatnonzero(fin)
    order=idx[np.argsort(cum.ravel()[idx],kind="stable")]; rr,cc=np.unravel_index(order,wm.shape); t=tb.ravel()[order]
    for a,b,q in zip(rr,cc,t):
        if lab[a,b]>=0 or q<0: continue
        o=offs[q]; lab[a,b]=lab[a-o[0],b-o[1]]
    return lab,cum*R
def assign(lab,cum,lon,lat):
    """label + along-water distance (km) for points: snap to nearest labelled water cell"""
    r,c=rc(lon,lat); H,W=lab.shape; ok=(r>=0)&(r<H)&(c>=0)&(c<W)
    _,(ib,jb)=ndi.distance_transform_edt(lab<0,return_indices=True)
    out=np.full(len(r),-1); dist=np.full(len(r),np.nan); snap=np.full(len(r),np.nan)
    rr,cc=np.clip(r,0,H-1),np.clip(c,0,W-1); a,b=ib[rr,cc],jb[rr,cc]
    out[ok]=lab[a,b][ok]; dist[ok]=(cum[a,b][ok])/1000; snap[ok]=(np.hypot(a-rr,b-cc)*R/1000)[ok]
    return out,dist,snap
