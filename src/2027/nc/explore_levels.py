import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
# Sewells Point VA 2027 reference: King 10 / Amp 21 days. Find the level at each gauge that gives the same share of
# predicted 2019-2027 daily highs at King as Sewells' calendar (VA thread rule for Yorktown/CBBT).
rows=[]
for st in m:
    pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()].e
    off=offset(st,2027); g=d[(d.st==st)&(d.y==2027)]
    def cnt(L):
        k=r05(L-off-pool.quantile(.5)); a=r05(L-off-pool.quantile(.667))
        return int((g.pred_max>=k-1e-9).sum()), int(((g.pred_max>=a-1e-9)&(g.pred_max<k-1e-9)).sum())
    c=m[st]["cats"]
    # obs frequency of reaching each level 2019-2026
    o=d[(d.st==st)&(d.y.between(2019,2026))&d.obs_max.notna()].obs_max
    rows.append(dict(st=st,action=c["action"],minor=c["minor"],lvl=level(st),
        KA_level=cnt(level(st)),KA_minor=cnt(c["minor"]),obs_pct_action=round((o>=level(st)).mean()*100,1),obs_pct_minor=round((o>=c["minor"]).mean()*100,1)))
import pandas as pd; print(pd.DataFrame(rows).to_string())
