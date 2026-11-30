import sys
import json,sys,base64
from shapely.geometry import shape,box
from PIL import Image
import io
S=sys.argv[1]; L=f"{S}/logos"
def uri(p,maxw=None):
    if p.endswith(".svg"): return "data:image/svg+xml;base64,"+base64.b64encode(open(p,"rb").read()).decode()
    im=Image.open(p)
    if maxw and im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,"PNG",optimize=True); return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
logos=dict(king=uri(f"{L}/ctk2027_king.png",360),vims=uri(f"{L}/vims_ccrm.png",700),crown=uri(f"{L}/crown.png"))
r=json.load(open(f"{S}/geo/regions.json"))
import math
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); from cfg import LON0,LON1,LAT0,LAT1,C
mer=lambda y:math.asinh(math.tan(math.radians(y)))
W=300; H=round(W*(mer(LAT1)-mer(LAT0))/math.radians(LON1-LON0))
X=lambda x:(x-LON0)/(LON1-LON0)*W; Y=lambda y:(mer(LAT1)-mer(y))/(mer(LAT1)-mer(LAT0))*H
import numpy as np
bm=np.array(Image.open(f"{S}/geo/basemap.png").convert("RGB")).astype(float); Lm=bm.mean(-1)
t=np.clip((Lm-210)/(232-210),0,1)[...,None]
water=np.array([214,229,240.]); land=np.array([246,244,240.])
rgb=(water*(1-t)+land*t)
# keep faint roads/boundaries texture
rgb=np.clip(rgb-(np.abs(Lm-np.median(Lm))[...,None]*0.0),0,255).astype(np.uint8)
Image.fromarray(rgb).save(f"{S}/geo/basemap_tinted.png")
# detailed water + shoreline overlay from zoom-10 tiles (run basemap.py at z=10, saved as basemap_detail.png); drawn above the region fills
from scipy import ndimage as ndi
z=np.array(Image.open(f"{S}/geo/basemap_detail.png").convert("RGB")).astype(int)
wm=((z[...,2]-z[...,0])>=2)&(z.mean(-1)<226)          # water is slightly blue; boundary lines and labels are neutral gray
wm=ndi.binary_closing(wm,iterations=1)
lab,n=ndi.label(wm); sz=ndi.sum(wm,lab,range(1,n+1)); wm=np.isin(lab,1+np.nonzero(sz>=250)[0])
WO=960
wa=np.array(Image.fromarray((wm*255).astype(np.uint8)).resize((WO,round(WO*z.shape[0]/z.shape[1])),Image.LANCZOS)).astype(float)/255
wb=wa>0.45
edge=ndi.gaussian_filter((wb^ndi.binary_erosion(wb)|(ndi.binary_dilation(wb)^wb)).astype(float),0.7); edge=np.clip(edge*1.6,0,1)  # ~2 px shoreline
shore=np.array([58,88,118.]); wc=np.array([205,224,238.])
col=wc*(1-edge[...,None])+shore*edge[...,None]
alpha=np.clip(np.maximum(wa,edge),0,1)
ov=np.dstack([col,alpha*255]).astype(np.uint8)
Image.fromarray(ov,"RGBA").quantize(48,method=2).save(f"{S}/geo/water_overlay.png",optimize=True)
def path(geo):
    g=shape(geo).intersection(box(LON0,LAT0,LON1,LAT1)); out=[]
    for p in getattr(g,"geoms",[g]):
        if p.is_empty or p.geom_type!="Polygon": continue
        for ring in [p.exterior,*p.interiors]:
            c=list(ring.coords); out.append("M"+"L".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in c)+"Z")
    return "".join(out)
mp=dict(base=uri(f"{S}/geo/basemap_tinted.png",600),water="data:image/png;base64,"+base64.b64encode(open(f"{S}/geo/water_overlay.png","rb").read()).decode(),W=W,H=H,LON0=LON0,LON1=LON1,LAT0=LAT0,LAT1=LAT1,state="",regions={k:path(v) for k,v in r["regions"].items()})
json.dump(dict(logos=logos,map=mp),open(f"{S}/data/assets.json","w"))
print({k:len(v) for k,v in logos.items()}, W,H, len(mp["state"]))
