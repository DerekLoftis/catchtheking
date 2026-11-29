import math,os,sys,urllib.request,io
from PIL import Image
S=sys.argv[1]; z=int(sys.argv[2])
LON0,LON1,LAT0,LAT1=-81.165,-80.845,31.845,32.075   # Skidaway Island, Wassaw Sound, Fort Pulaski
def tile(lon,lat):
    n=2**z; x=(lon+180)/360*n; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n; return x,y
x0,y0=tile(LON0,LAT1); x1,y1=tile(LON1,LAT0)
tiles={}
W=(int(x1)-int(x0)+1)*256; H=(int(y1)-int(y0)+1)*256
img=Image.new("RGB",(W,H))
for tx in range(int(x0),int(x1)+1):
    for ty in range(int(y0),int(y1)+1):
        p=f"{S}/geo/tiles/{z}_{tx}_{ty}.png"
        if not os.path.exists(p):
            u=f"https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{ty}/{tx}"
            open(p,"wb").write(urllib.request.urlopen(u,timeout=30).read())
        img.paste(Image.open(p).convert("RGB"),((tx-int(x0))*256,(ty-int(y0))*256))
c=img.crop((round((x0-int(x0))*256),round((y0-int(y0))*256),round((x1-int(x0))*256),round((y1-int(y0))*256)))
c.save(f"{S}/geo/basemap.png"); print(c.size)
