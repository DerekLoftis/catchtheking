import json,glob,os,sys,pandas as pd
sys.path.insert(0,os.path.dirname(__file__)); from stations import ST
R=sys.argv[1]; OUT=sys.argv[2]
rows=[]
for tw,*_ in ST:
    for kind,key in (("pred","predictions"),("obs","data")):
        for f in sorted(glob.glob(f"{R}/{tw}_{kind}_*.json")):
            d=json.load(open(f)).get(key,[])
            for x in d:
                if x.get("v") in ("",None): continue
                if kind=="pred" and x["type"]!="H": continue
                if kind=="obs" and x["ty"].strip() not in ("H","HH"): continue
                rows.append((tw,kind,pd.Timestamp(x["t"]),float(x["v"])))
df=pd.DataFrame(rows,columns=["st","kind","t","v"])
df["date"]=df.t.dt.normalize()
pred=df[df.kind=="pred"]; obs=df[df.kind=="obs"]
pi=pred.loc[pred.groupby(["st","date"]).v.idxmax()].rename(columns={"v":"pred_max","t":"pred_t"})[["st","date","pred_max","pred_t"]]
oi=obs.loc[obs.groupby(["st","date"]).v.idxmax()].rename(columns={"v":"obs_max","t":"obs_t"})[["st","date","obs_max","obs_t"]]
d=pi.merge(oi,on=["st","date"],how="left")
d.to_pickle(OUT); pred.to_pickle(OUT.replace(".pkl","_predhighs.pkl"))
print(d.groupby("st").agg(n=("pred_max","size"),nobs=("obs_max","count")))
