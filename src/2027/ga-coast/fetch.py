import json,sys,os,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from stations import ST
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
B="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?datum=MLLW&units=english&time_zone=lst_ldt&format=json&application=ctk_calendar"
jobs=[]
for tw,lid,nos,name,reg,kind,ref in ST:
    for y in range(2016,2028):
        jobs.append((f"{tw}_pred_{y}",f"{B}&product=predictions&interval=hilo&station={nos}&begin_date={y}0101&end_date={y}1231"))
        if y<=2026 and kind=="gauge":
            jobs.append((f"{tw}_obs_{y}",f"{B}&product=high_low&station={nos}&begin_date={y}0101&end_date={y}1231"))
def run(j):
    k,u=j; p=f"{OUT}/{k}.json"
    if os.path.exists(p): return k,'cached'
    for a in range(4):
        try:
            d=json.load(urllib.request.urlopen(u,timeout=60)); json.dump(d,open(p,'w'))
            return k,('err:'+str(d.get('error'))[:80]) if 'error' in d else 'ok'
        except Exception as e: time.sleep(2**a); err=str(e)
    return k,'fail '+err
with ThreadPoolExecutor(2) as ex:   # NOAA API returns 403 when hit with 8 threads
    for k,s in ex.map(run,jobs):
        if s!='ok' and s!='cached': print(k,s)
print('done',len(jobs))
