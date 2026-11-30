import sys,os; S='.'
sys.argv=['x','.']
exec(open('model.py').read())
def thrL(st,y,L,excl):
    pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()]
    pool=pool[pool.y!=excl]; off=offset(st,y)
    return r05(L-off-pool.e.quantile(.5)), r05(L-off-pool.e.quantile(.667))
def frac(st,L,years=range(2019,2026)):
    n=s=0
    for y in years:
        k,a=thrL(st,y,L,y); g=d[(d.st==st)&(d.y==y)]
        n+=len(g); s+=(g.pred_max>=a-1e-9).sum()
    return s/n
fb=frac('BFT',4.5); print('BFT frac',round(fb,3))
for st in ['WILM','ORIN','HATT','DUCK','WRBB']:
    best=min(((abs(frac(st,L)-fb),L) for L in np.arange(1.0,7.0,0.1)),key=lambda x:x[0])
    print(st,'action',m[st]['cats'],'frac at action',round(frac(st,m[st]['cats']['action']),3),'-> L',round(best[1],1),'frac',round(frac(st,best[1]),3))
