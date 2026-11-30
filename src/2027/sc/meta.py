import json,sys,urllib.request
sys.path.insert(0,sys.argv[1]); from stations import ST
out={}
def get(u):
    return json.load(urllib.request.urlopen(u,timeout=30))
for tw,lid,nos,name,reg in ST:
    g=get(f"https://api.water.noaa.gov/nwps/v1/gauges/{lid}")
    m=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}.json")["stations"][0]
    cats={k:v["stage"] for k,v in g["flood"]["categories"].items()}
    try:
        dat=get(f"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/{nos}/datums.json")
        d={x["name"]:x["value"] for x in dat["datums"]}
        mhhw=d.get("MHHW",0)-d.get("MLLW",0)
    except Exception as e: mhhw=None
    out[tw]=dict(lid=lid,nos=nos,nws_name=g["name"],nos_name=m["name"],lat=m["lat"],lon=m["lng"],cats=cats,mhhw_mllw=mhhw,region=reg,short=name)
    print(tw,lid,nos,'|',g["name"],'|',m["name"],cats,'MHHW',mhhw)
json.dump(out,open(sys.argv[2],'w'),indent=1)
