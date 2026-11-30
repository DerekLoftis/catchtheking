import json,sys,os,urllib.request,time
sys.path.insert(0,os.path.dirname(__file__)); from substations import SUB
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
B="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?datum=MLLW&units=english&time_zone=lst_ldt&format=json&application=ctk_calendar"
for k,nos,*_ in SUB:
    for y in range(2019,2028):
        p=f"{OUT}/{k}_pred_{y}.json"
        if os.path.exists(p): continue
        u=f"{B}&product=predictions&interval=hilo&station={nos}&begin_date={y}0101&end_date={y}1231"
        for a in range(4):
            try: d=json.load(urllib.request.urlopen(u,timeout=60)); json.dump(d,open(p,'w')); break
            except Exception as e: time.sleep(2**a)
        if 'error' in d: print(k,y,d['error'])
print('done')
