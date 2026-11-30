import sys,os; sys.path.insert(0,os.path.dirname(__file__))
exec(open(os.path.join(os.path.dirname(__file__),'model.py')).read())
# Site-specific King / Amplified predicted-tide heights.
# King: expected peak (pred + offset) reaches action level on a median-weather day -> P(action) >= 50%
# Amplified: reaches action level with upper-quartile weather -> P(action) >= 25%
AQ=float(os.environ.get("AQ","0.667"))
AMP_RULE=os.environ.get('AMP','drop')   # 'drop' = King - 0.25 ft (SC); 'q' = 1-in-3 weather (NC/VA)
AMP_DROP=0.25
def thr(st,y,excl=None):
    pool=d[(d.st==st)&(d.y>=2019)&d.e.notna()]
    if excl: pool=pool[pool.y!=excl]
    A=level(st); off=offset(st,y)
    return dict(st=st,y=y,nws_action=m[st]["cats"]["action"],action=A,offset=off,e50=pool.e.quantile(.5),e75=pool.e.quantile(AQ),
                king=A-off-pool.e.quantile(.5),amp=(A-off-pool.e.quantile(.5)-AMP_DROP) if AMP_RULE=='drop' else (A-off-pool.e.quantile(AQ)))
rows=[]
for st in m:
    for y in range(2019,2028):
        t=thr(st,y,excl=y if y<2027 else None)
        if t["offset"]!=t["offset"]: continue
        t["king"]=r05(t["king"]); t["amp"]=r05(t["amp"])   # published to 0.05 ft; count against the published heights
        g=d[(d.st==st)&(d.y==y)]
        t["n_king"]=int((g.pred_max>=t["king"]-1e-9).sum()); t["n_amp"]=int(((g.pred_max>=t["amp"]-1e-9)&(g.pred_max<t["king"]-1e-9)).sum())
        o=g[g.obs_max.notna()]
        if y<2027 and len(o):
            K=o.pred_max>=t["king"]-1e-9; Am=(o.pred_max>=t["amp"]-1e-9)&~K; act=o.obs_max>=t["action"]
            t.update(hitK=act[K].mean() if K.any() else np.nan,hitA=act[Am].mean() if Am.any() else np.nan,hitU=act[~(K|Am)].mean(),
                     pod=(act&(K|Am)).sum()/max(act.sum(),1),n_act=int(act.sum()),
                     csi=(act&(K|Am)).sum()/max(((K|Am)|act).sum(),1), csiK=(act&K).sum()/max((K|act).sum(),1))
        rows.append(t)
T=pd.DataFrame(rows); T.to_pickle(f"{S}/data/thresholds.pkl")
pd.set_option("display.width",250)
print(T[T.y==2027][["st","action","offset","e50","e75","king","amp","n_king","n_amp"]].round(2).to_string())
print(T.pivot(index="st",columns="y",values="n_king").to_string())
print(T.pivot(index="st",columns="y",values="n_amp").to_string())
h=T[(T.y<2027)&T.st.isin(GAUGES)]   # scored only at the 3 NOAA gauges (prediction-only stations borrow measured water)
print("pooled hit K/A/U:",(h.hitK*h.n_king).sum()/h.n_king.sum(), (h.hitA*h.n_amp).sum()/h.n_amp.sum(), h.hitU.mean(), "POD",h.pod.mean(),"CSI",h.csi.mean())
print(h.groupby("st")[["hitK","hitA","hitU","pod","csi"]].mean().round(2))
