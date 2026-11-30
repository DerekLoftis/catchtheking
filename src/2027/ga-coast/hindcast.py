import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
out=[]
for st in m:
    A=level(st); Mi=m[st]["cats"]["minor"]   # flood level used by the calendar (local level at YRCG, CBBT)
    cache={}
    for y in range(2019,2027):
        sub=d[(d.st==st)&(d.y==y)&d.obs_max.notna()]
        for mo,g in sub.groupby("mo"):
            _p=d[(d.st==st)&(d.y>=2019)&(d.y!=y)&d.e.notna()]; e=np.sort(_p.e.values); off=offset(st,y)
            if off!=off: continue   # year-round pool, as in build2027.py
            pa=P(e,(A-g.pred_max-off).values); pm=P(e,(Mi-g.pred_max-off).values)
            for i,(idx,row) in enumerate(g.iterrows()):
                out.append((st,y,row.date,row.pred_max,row.obs_max,pa[i],pm[i],row.obs_max>=A,row.obs_max>=Mi))
h=pd.DataFrame(out,columns="st y date pred obs pa pm act minr".split())
h.to_pickle(f"{S}/data/hindcast.pkl"); h=h[h.st.isin(GAUGES)]   # reliability scored at the 3 NOAA gauges only
# reliability
h["bin"]=pd.cut(h.pa,[-.01,.05,.1,.2,.35,.5,.65,.8,1])
print(h.groupby("bin",observed=True).agg(n=("act","size"),fcst=("pa","mean"),obs=("act","mean")).round(3))
bs=((h.pa-h.act)**2).mean(); clim=h.groupby("st").act.transform("mean"); bsc=((clim-h.act)**2).mean()
print("Brier action %.4f vs climatology %.4f  BSS %.3f"%(bs,bsc,1-bs/bsc))
