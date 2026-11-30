import sys,json
S=sys.argv[1]; out=sys.argv[2]
t=open(f"{S}/web/template.html").read()
a=json.load(open(f"{S}/data/assets.json")); sb=json.load(open(f"{S}/data/subs.json")); TX=json.load(open(f"{S}/data/texts.json"))
for k,v in TX.items():
    if isinstance(v,str): t=t.replace("%%"+k+"%%",v)
assert "%%" not in t, t[t.index("%%")-60:t.index("%%")+60]
t=t.replace("/*DATA*/null",open(f"{S}/data/cal2027.json").read()).replace("/*ASSETS*/null",json.dumps(a,separators=(",",":"))).replace("/*SUBS*/null",json.dumps(sb)).replace("/*EVENTS*/null",open(f"{S}/data/events.json").read())
open(out,"w").write(t); print(len(t))
