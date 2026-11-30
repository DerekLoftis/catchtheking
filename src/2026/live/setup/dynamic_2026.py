"""Write config/dynamic_2026.json: 2026 King/Amplified heights per gauge, as the 2027 rules would have set them
at the end of 2025 (offset = mean of 2023-2025, residual pool 2019-2025, i.e. 2026 left out).
Run after meta.py, fetch.py, daily.py and thresholds.py (all in this folder) with the same scratch dir S."""
import sys,os,json,pandas as pd
S=sys.argv[1]; OUT=sys.argv[2]
sys.argv=[sys.argv[0],S]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'model.py')).read())
T=pd.read_pickle(f"{S}/data/thresholds.pkl"); T=T[T.y==2026].set_index('st')
out={st:dict(king_ft=float(T.king[st]),amp_ft=float(T.amp[st]),flood_level_ft=float(level(st)),nws_action_ft=float(m[st]['cats']['action']),
             level_source=('local level (see model.py)' if st in LEVEL_OVERRIDE else 'NWS action'),offset_ft=round(float(T.offset[st]),3),
             nws=m[st]['cats'],mhhw_mllw=m[st]['mhhw_mllw'],lat=m[st]['lat'],lon=m[st]['lon'],nwps=m[st]['lid'],nws_name=m[st]['nws_name'])
     for st in T.index}
# NC (Derek, 2026-11-30): King = expected peak reaches the flood level (NWS action, or local level where action fails);
# Amplified = 0.25 ft below the King height, instead of the 1-in-3 quantile used in VA.
for st in out:
    if st in ("BFT","DUCK","ORIN","HATT","WRBB","WILM"):
        out[st]["amp_ft"]=r05(out[st]["king_ft"]-0.25); out[st]["amp_rule"]="King - 0.25 ft"
json.dump(out,open(OUT,'w'),indent=1); print(pd.DataFrame(out).T[['king_ft','amp_ft','flood_level_ft','level_source']])
