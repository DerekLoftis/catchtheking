"""Chunked NOAA download (2026-11-30: whole-year hilo prediction requests time out at NOAA's 10 s gateway for many stations,
quarter or month requests do not). Writes the same <code>_<kind>_<year>.json files fetch.py and fetch_sub.py write.
usage: fetch_chunked.py gauges|subs OUT"""
import json,sys,os,urllib.request,time,calendar
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
mode,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True)
B="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?datum=MLLW&units=english&time_zone=lst_ldt&format=json&application=ctk_calendar"
jobs=[]
if mode=="gauges":
    from stations import ST
    for tw,lid,nos,*_ in ST:
        for y in range(2016,2028):
            jobs.append((tw,nos,"pred",y))
            if y<=2026: jobs.append((tw,nos,"obs",y))
else:
    from substations import SUB
    for k,nos,*_ in SUB:
        for y in range(2019,2028): jobs.append((k,nos,"pred",y))
def get(u):
    for a in range(5):
        try:
            return json.load(urllib.request.urlopen(u,timeout=40))
        except Exception as e: err=e; time.sleep(1+a*2)
    raise err
def chunks(y,n):
    out=[]; ms=list(range(1,13)); step=12//n
    for i in range(0,12,step):
        m0,m1=ms[i],ms[i+step-1]; out.append((f"{y}{m0:02d}01",f"{y}{m1:02d}{calendar.monthrange(y,m1)[1]:02d}"))
    return out
def run(j):
    k,nos,kind,y=j; p=f"{OUT}/{k}_{kind}_{y}.json"
    if os.path.exists(p): return k,'cached'
    prod="predictions&interval=hilo" if kind=="pred" else "high_low"; key="predictions" if kind=="pred" else "data"
    for n in (4,12):
        try:
            rows=[]; errs=[]
            for b,e in chunks(y,n):
                d=get(f"{B}&product={prod}&station={nos}&begin_date={b}&end_date={e}")
                if "error" in d: errs.append(d["error"].get("message","")[:60])
                rows+=d.get(key,[])
            res={key:rows}
            if not rows: res["error"]={"message":"; ".join(sorted(set(errs)))}
            json.dump(res,open(p,'w')); return k,f"{kind} {y} {len(rows)}"+(" ERR "+res["error"]["message"] if not rows else "")
        except Exception as ex: last=str(ex)
    return k,f"{kind} {y} FAIL {last}"
with ThreadPoolExecutor(3) as ex:
    for k,s in ex.map(run,jobs):
        if s!='cached' and (" 0" in s[-3:] or "ERR" in s or "FAIL" in s): print(k,s,flush=True)
print('done',len(jobs),flush=True)
