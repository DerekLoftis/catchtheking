"""Local flood level by frequency matching (VA rule used for Yorktown/CBBT): the King height at gauge X is set so the share of
X's predicted daily highs (2019-2027) at or above it equals the share at Sewells Point at or above its 2027 King height (3.35 ft);
then level = King + offset + median(e). Prints the levels; model.py LEVEL_OVERRIDE holds the chosen ones."""
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
v=[]
for f in sorted(glob.glob(f"{S}/data/swpt/*.json")):
    for x in json.load(open(f))["predictions"]:
        if x["type"]=="H": v.append((pd.Timestamp(x["t"]).normalize(),float(x["v"])))
sw=pd.DataFrame(v,columns=["date","v"]).groupby("date").v.max()
SWK,SWA=3.35,3.15
fK=(sw>=SWK).mean(); fA=(sw>=SWA).mean(); print("Sewells share King %.4f Amp %.4f"%(fK,fA))
for st in m:
    p=d[(d.st==st)&(d.y>=2019)].pred_max; pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    k=p.quantile(1-fK); L=k+offset(st,2027)+pool.quantile(.5)
    print(st,"king@freq %.2f -> level %.2f (NWS action %s, minor %s)"%(k,L,m[st]["cats"]["action"],m[st]["cats"]["minor"]))
