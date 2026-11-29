"""Logos + station map (Esri World_Light_Gray_Base zoom-13 tiles, water tinted, shoreline outlined) -> data/assets.json. Usage: assets.py <G>"""
import json,sys,base64,io,math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S=sys.argv[1]; L=f"{S}/logos"
def uri(p,maxw=None):
    im=Image.open(p)
    if maxw and im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,"PNG",optimize=True); return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
logos=dict(king=uri(f"{L}/ctk2027_king.png",360),vims=uri(f"{L}/vims_ccrm.png",700),crown=uri(f"{L}/crown.png"))
LON0,LON1,LAT0,LAT1=-81.165,-80.845,31.845,32.075
mer=lambda y:math.asinh(math.tan(math.radians(y)))
W=300; H=round(W*(mer(LAT1)-mer(LAT0))/math.radians(LON1-LON0))
z=np.array(Image.open(f"{S}/geo/basemap_z13.png").convert("RGB")).astype(int); Lm=z.mean(-1)
t=np.clip((Lm-210)/(232-210),0,1)[...,None]
rgb=(np.array([214,229,240.])*(1-t)+np.array([246,244,240.])*t).astype(np.uint8)
Image.fromarray(rgb).save(f"{S}/geo/basemap_tinted.png")
wm=((z[...,2]-z[...,0])>=2)&(Lm<226); wm=ndi.binary_closing(wm,iterations=1)
lab,n=ndi.label(wm); sz=ndi.sum(wm,lab,range(1,n+1)); wm=np.isin(lab,1+np.nonzero(sz>=250)[0])
WO=960
wa=np.array(Image.fromarray((wm*255).astype(np.uint8)).resize((WO,round(WO*z.shape[0]/z.shape[1])),Image.LANCZOS)).astype(float)/255
wb=wa>0.45
edge=ndi.gaussian_filter((wb^ndi.binary_erosion(wb)|(ndi.binary_dilation(wb)^wb)).astype(float),0.7); edge=np.clip(edge*1.15,0,1)
shore=np.array([84,112,140.]); wc=np.array([205,224,238.])
col=wc*(1-edge[...,None])+shore*edge[...,None]; alpha=np.clip(np.maximum(wa,edge),0,1)
Image.fromarray(np.dstack([col,alpha*255]).astype(np.uint8),"RGBA").quantize(48,method=2).save(f"{S}/geo/water_overlay.png",optimize=True)
mp=dict(base=uri(f"{S}/geo/basemap_tinted.png",600),water="data:image/png;base64,"+base64.b64encode(open(f"{S}/geo/water_overlay.png","rb").read()).decode(),
        W=W,H=H,LON0=LON0,LON1=LON1,LAT0=LAT0,LAT1=LAT1,state="",regions={})
json.dump(dict(logos=logos,map=mp),open(f"{S}/data/assets.json","w")); print({k:len(v) for k,v in logos.items()},W,H)
