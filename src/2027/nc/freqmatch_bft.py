"""Local flood level matched to Beaufort (Derek 2026-11-30): where the NWS action level cannot work as a King line, the King height at
gauge X is set so the share of X's 2019-2027 predicted daily highs at or above it equals Beaufort's share at or above its action-level
King height; level = King + offset + median(e), rounded to 0.1 ft. Prints levels; model.py LEVEL_OVERRIDE holds the chosen ones."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
BFT_KING=float(sys.argv[2]) if len(sys.argv)>2 else 3.90
ref=d[(d.st=="BFT")&(d.y>=2019)].pred_max; share=(ref>=BFT_KING-1e-9).mean(); print("Beaufort share at King %.2f ft: %.4f"%(BFT_KING,share))
for st in m:
    p=d[(d.st==st)&(d.y>=2019)].pred_max; pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    k=p.quantile(1-share); L=k+offset(st,2027)+pool.quantile(.5)
    print(st,"king@freq %.2f -> level %.2f (NWS action %s, minor %s)"%(k,L,m[st]["cats"]["action"],m[st]["cats"]["minor"]))
