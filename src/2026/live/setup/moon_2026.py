"""config/moon_2026.json: full moon, new moon and lunar perigee dates (America/New_York) for 2026. pip install ephem."""
import ephem, json, sys, datetime as dt
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York")
def local(x): return ephem.Date(x).datetime().replace(tzinfo=dt.timezone.utc).astimezone(ET).date()
ev={}
for fn,lab in ((ephem.next_full_moon,"full"),(ephem.next_new_moon,"new")):
    x=ephem.Date("2025/12/15")
    while True:
        x=fn(x); d=local(x)
        if d.year>2026: break
        if d.year==2026: ev.setdefault(d.isoformat(),[]).append(lab)
        x=ephem.Date(x+1)
mo=ephem.Moon(); t=ephem.Date("2025/12/20"); dist=[]
while t<ephem.Date("2027/01/10"):
    mo.compute(t); dist.append((t,mo.earth_distance)); t=ephem.Date(t+ephem.hour)
for i in range(1,len(dist)-1):
    if dist[i][1]<dist[i-1][1] and dist[i][1]<=dist[i+1][1]:
        d=local(dist[i][0])
        if d.year==2026: ev.setdefault(d.isoformat(),[]).append("perigee")
json.dump(dict(sorted(ev.items())),open(sys.argv[1],"w"),indent=0)
print(len(ev))
