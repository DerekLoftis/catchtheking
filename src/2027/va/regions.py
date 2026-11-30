import json,sys,numpy as np
from shapely.geometry import shape,Point,MultiPoint,mapping
from shapely.ops import unary_union,voronoi_diagram
from shapely import affinity
S=sys.argv[1]
m=json.load(open(f"{S}/data/meta.json"))
cz=["Accomack","Arlington","Caroline","Charles City","Chesterfield","Essex","Fairfax","Gloucester","Hanover","Henrico","Isle of Wight","James City","King and Queen","King George","King William","Lancaster","Mathews","Middlesex","New Kent","Northampton","Northumberland","Prince George","Prince William","Richmond","Spotsylvania","Stafford","Surry","Westmoreland","York",
    "Alexandria city","Chesapeake city","Colonial Heights city","Fairfax city","Falls Church city","Fredericksburg city","Hampton city","Hopewell city","Newport News city","Norfolk city","Petersburg city","Poquoson city","Portsmouth city","Richmond city","Suffolk city","Virginia Beach city","Williamsburg city"]
g=json.load(open(f"{S}/geo/va_counties.geojson"))
cz=[c if c.endswith(" city") else c+" County" for c in cz]
names={f["properties"]["NAME"].split("\r")[0] for f in g["features"]}
miss=[c for c in cz if c not in names]; print("missing",miss)
k=0.8  # cos(37.5) x-scale so distances are roughly isotropic
sc=lambda geom: affinity.scale(geom,xfact=k,yfact=1,origin=(0,0))
us=lambda geom: affinity.scale(geom,xfact=1/k,yfact=1,origin=(0,0))
zone=unary_union([shape(f["geometry"]).buffer(0) for f in g["features"] if f["properties"]["NAME"].split("\r")[0] in cz])
va=unary_union([shape(f["geometry"]).buffer(0) for f in g["features"]])
st=json.load(open(f"{S}/geo/states.geojson"))
other=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"] if f["properties"]["STUSPS"] in ("MD","DC","DE")])
land_all=unary_union([shape(f["geometry"]).buffer(0) for f in st["features"]])
pts={s:Point(v["lon"],v["lat"]) for s,v in m.items()}
vor=voronoi_diagram(sc(MultiPoint(list(pts.values()))),envelope=sc(zone.envelope.buffer(2)))
cells={}
for c in vor.geoms:
    cu=us(c)
    for s,p in pts.items():
        if cu.contains(p):
            near=us(sc(p).buffer(0.3))
            land=cu.intersection(zone) if cu.intersection(zone).area>0.01 else cu.intersection(near)
            cells[s]=land.simplify(0.004)
for s,c in cells.items(): print(s, round(c.area,4), c.geom_type)
json.dump(dict(regions={s:mapping(c) for s,c in cells.items()},state=mapping(land_all.simplify(0.004)),zone=mapping(zone.simplify(0.004))),open(f"{S}/geo/regions.json","w"))
