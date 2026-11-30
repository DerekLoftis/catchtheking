# code, NWPS lid, NOS id, short name, region, time zone (all Eastern). Built from cfg.py for the state in CTK_STATE.
from cfg import C,G,ET,CT
REG=C["REG"]
ST=[(k,G[k][0],G[k][1],C.get("RENAME",{}).get(k,G[k][2]),REG[r],ET) for k,r in C["GAUGES"]]   # RENAME: per-state display name (e.g. Marcus Hook is "Chester area" on the PA calendar)
