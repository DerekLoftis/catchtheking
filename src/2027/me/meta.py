import json,sys,urllib.request
sys.path.insert(0,sys.argv[1]); from stations import ST
out={}
def get(u):
    return json.load(urllib.request.urlopen(u,timeout=30))
for tw,lid,nos,name,reg,tz in ST:
    g=get(f"https://api.water.noaa.gov/nwps/v1/gauges/{lid}") if lid else {"name":"(no NWS forecast point)","flood":{"categories":{c:{"stage":None} for c in ("action","minor","moderate","major")}}}
    m=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}.json")["stations"][0]
    dat=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}/datums.json")
    d={x["name"]:x["value"] for x in dat["datums"]}
    mhhw=d["MHHW"]-d["MLLW"]
    units=g["name"].upper()
    # Florida NWPS stages are ft above MHHW ("(in MHHW)" in the gauge name); convert to MLLW. -9999 = not set.
    conv=mhhw if "MHHW" in units else 0.0
    raw={k:v["stage"] for k,v in g["flood"]["categories"].items()}
    cats={k:(round(v+conv,2) if v is not None and v>-9000 else None) for k,v in raw.items()}
    out[tw]=dict(lid=lid,nos=nos,nws_name=g["name"],nos_name=m["name"],lat=m["lat"],lon=m["lng"],cats=cats,cats_mhhw=raw,mhhw_mllw=mhhw,region=reg,short=name,tz=tz)
    print(tw,lid,nos,'|',m["name"],'MHHW',round(mhhw,2),'cats MLLW',cats)
from cfg import LOCAL_LEVEL
for k,v in out.items():   # no NWS forecast point (Ship John Shoal, Turkey Point): "minor" is shown 0.5 ft above the local flood level, marked as an estimate
    if v["cats"]["minor"] is None: v["cats"]["minor"]=round(LOCAL_LEVEL[k]+0.5,2); v["cats"]["moderate"]=round(LOCAL_LEVEL[k]+1.5,2); v["minor_est"]=True
json.dump(out,open(sys.argv[2],'w'),indent=1)
