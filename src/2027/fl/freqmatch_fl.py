"""Local flood level for Florida gauges where the NWS action level cannot work as a King line (no action level listed, or
NOAA's predicted tides almost never reach it). Same rule as NC's Beaufort match, but the reference share is the MEDIAN
over the Florida gauges whose action level does work: share of 2019-2027 predicted daily highs at or above that gauge's
2027 action-level King height. At a local gauge the King height is that quantile of its own predicted highs, and
level = King + offset + median(e), rounded to 0.1 ft. Prints levels; model.py LEVEL_OVERRIDE holds the chosen ones."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
LOCAL=sys.argv[2].split(",")
sh={}
for st in m:
    if st in LOCAL: continue
    a=m[st]["cats"]["action"]; pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    K=r05(a-offset(st,2027)-pool.quantile(.5)); p=d[(d.st==st)&(d.y>=2019)].pred_max
    sh[st]=(p>=K-1e-9).mean(); print(st,"action %.2f King %.2f share %.4f"%(a,K,sh[st]))
share=float(np.median(list(sh.values()))); print("median share %.4f"%share)
for st in LOCAL:
    p=d[(d.st==st)&(d.y>=2019)].pred_max; pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    k=p.quantile(1-share); L=k+offset(st,2027)+pool.quantile(.5)
    c=m[st]["cats"]; print(st,"king@freq %.2f -> level %.2f  (NWS action %s, minor %s ft MLLW; = %.2f ft above MHHW)"%(k,L,c["action"],c["minor"],L-m[st]["mhhw_mllw"]))
