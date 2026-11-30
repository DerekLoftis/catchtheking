"""Hi/lo tide events for the daily tide-curve view: per gauge flat [minutes since 2027-01-01 00:00 local wall clock, height*100, ...]"""
import json,sys,pandas as pd
sys.path.insert(0,__import__("os").path.dirname(__file__)); from stations import ST
S=sys.argv[1]; out={}
t0=pd.Timestamp("2027-01-01")
SUBT=json.load(open(f"{S}/data/subties.json"))["kept"]
for tw,src in [(x[0],f"{S}/data/raw/{x[0]}") for x in ST]+[(k,f"{S}/data/sub_raw/{k}") for k in SUBT]:
    ev=[]
    for y in (2026,2027):
        for x in json.load(open(f"{src}_pred_{y}.json"))["predictions"]:
            t=pd.Timestamp(x["t"])
            if t>=t0-pd.Timedelta("1D"): ev+= [int((t-t0).total_seconds()//60), int(round(float(x["v"])*100))]
    out[tw]=ev
json.dump(out,open(f"{S}/data/events.json","w"),separators=(",",":")); print({k:len(v)//2 for k,v in out.items()})
