"""Local flood level by frequency matching (the rule the VA calendar used at Yorktown/CBBT and the MD calendar at Lewes and
Delaware City): the King height at gauge X is set so the share of X's predicted daily highs (2019-2027) at or above it equals
the share at Sewells Point at or above its 2027 King height (3.35 ft); then level = King + offset + median(e), rounded to 0.1 ft.
Prints the levels next to the NWS categories; cfg.py LOCAL_LEVEL holds the chosen ones. Needs S/../common/swpt/<year>.json
(NOAA 8638610 hilo predictions 2019-2027)."""
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
v=[]
for f in sorted(glob.glob(f"{S}/../common/swpt/*.json")):
    for x in json.load(open(f))["predictions"]:
        if x["type"]=="H": v.append((pd.Timestamp(x["t"]).normalize(),float(x["v"])))
sw=pd.DataFrame(v,columns=["date","v"]).groupby("date").v.max()
SWK=3.35
fK=(sw>=SWK).mean(); print("Sewells share King %.4f (%.1f days a year)"%(fK,fK*365.25))
for st in m:
    p=d[(d.st==st)&(d.y>=2019)].pred_max; pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    k=p.quantile(1-fK); L=k+offset(st,2027)+pool.quantile(.5); c=m[st]["cats"]
    a=c["action"]
    if a: K=r05(a-offset(st,2027)-pool.quantile(.5)); na=(p>=K-1e-9).mean()*365.25
    print(st,"king@freq %.2f -> level %.2f = MHHW+%.2f | NWS action %s minor %s (MHHW+%s)%s | offset %.2f e50 %.2f"%(k,L,L-m[st]["mhhw_mllw"],a,c["minor"],
          None if c["minor"] is None else round(c["minor"]-m[st]["mhhw_mllw"],2),(" action King %.2f -> %.1f King days/yr"%(K,na)) if a else "",offset(st,2027),pool.quantile(.5)))
