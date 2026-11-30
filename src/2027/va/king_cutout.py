import sys,numpy as np
from PIL import Image
from scipy import ndimage as ndi
src,out=sys.argv[1],sys.argv[2]
im=np.array(Image.open(src).convert("RGBA")).astype(int)
rgb=im[...,:3]; H,W=rgb.shape[:2]
ink=(rgb.min(-1)<200)                     # line work + teal fill
lab,n=ndi.label(ink,structure=np.ones((3,3)))
sizes=ndi.sum(ink,lab,range(1,n+1))
keep=np.zeros(n+1,bool)
big=np.argmax(sizes)+1; keep[big]=True
# also keep small ink pieces that sit inside the king's bounding area (pupils, sunglass glints, phone pin, belt marks)
ys,xs=np.where(lab==big); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
for i in range(1,n+1):
    if i==big: continue
    yy,xx=np.where(lab==i)
    cy,cx=yy.mean(),xx.mean()
    inbox=(y0<=cy<=y1) and (x0<=cx<=x1)
    # exclude "wave pattern" text block, top-left crown, bottom-left swoosh, and anything touching border
    touches=(yy.min()==0) or (xx.min()==0) or (yy.max()==H-1) or (xx.max()==W-1)
    text=(170<cy<250 and cx<150)
    if inbox and not touches and not text: keep[i]=True
fig=keep[lab]
# solid silhouette: fill enclosed white areas (face, belt buckle, shirt) by closing small gaps then filling holes
closed=ndi.binary_closing(fig,structure=np.ones((5,5)),iterations=2)
solid=ndi.binary_fill_holes(closed)|fig
# remove closing growth outside the original lines: keep pixels that are ink or enclosed white
alpha=solid & (fig | (rgb.min(-1)>=200))
alpha=ndi.binary_opening(alpha,np.ones((2,2)))|fig
a=(alpha*255).astype(np.uint8)
a=np.array(Image.fromarray(a).filter(__import__("PIL.ImageFilter",fromlist=["x"]).GaussianBlur(0.6)))
im[...,3]=a
ys,xs=np.where(a>8); crop=im[max(ys.min()-4,0):ys.max()+5, max(xs.min()-4,0):xs.max()+5]
Image.fromarray(crop.astype(np.uint8)).save(out); print(crop.shape, n, keep.sum())
