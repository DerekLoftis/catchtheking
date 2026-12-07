"""Write 2026/<state>/data/map.json for the live pages' right-side map, copied from the 2027 page of the same
state (2027/va/ and 2027/nc/ have the same gauges): basemap and water-mask images, nearest-gauge-along-water
regions and label offsets. Rerun only if the 2027 VA or NC map changes.  Usage: python setup/map_2026.py"""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[4]
for st in ("va", "nc", "ga"):   # ga = Skidaway Island map (2027/ga), Fort Pulaski is the only graded gauge
    h = (ROOT / "2027" / st / "index.html").read_text(encoding="utf-8")
    i = h.index("const A=") + 8
    A = json.loads(h[i:h.index("; const SUBS=", i)])
    js = lambda name: re.search(r"const %s=(\{.*?\});" % name, h).group(1)
    lab = json.loads(re.sub(r"(\w+):\[", r'"\1":[', js("LAB")))
    names = json.loads(re.sub(r"(\w+):\"", r'"\1":"', js("MAPNAME")))
    out = dict(A["map"], labels=lab, names=names)
    p = ROOT / "2026" / st / "data" / "map.json"
    p.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", p.relative_to(ROOT), p.stat().st_size)
