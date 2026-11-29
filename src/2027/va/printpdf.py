import json,sys,datetime as dt,calendar
S=sys.argv[1]; OUT=sys.argv[2]
A=json.load(open(f"{S}/data/assets.json"))["logos"]
D=json.load(open(f"{S}/data/cal2027.json")); F={f:i for i,f in enumerate(D["fields"])}
REG=["Hampton Roads","Middle Peninsula","Northern Neck & Potomac","Eastern Shore","Western Shore MD"]
days=[dt.date(2027,1,1)+dt.timedelta(i) for i in range(365)]
def glyph(ds):
    e=D["moon"].get(ds,[]); g=""
    if "full" in e: g="○"
    if "new" in e: g="●"
    if "perigee" in e: g=("☆" if g=="○" else "★") if g else "◦"
    return g
def t12(hm):
    if not hm: return ""
    h,m=map(int,hm.split(":")); return f"{h%12 or 12}:{m:02d}{'a' if h<12 else 'p'}"
def cell(i,st):
    d=days[i]; ds=d.isoformat(); cls="d"; inner=f'<b>{d.day}</b>'
    if st=="VA":
        reg=[0]*5; k=0
        for s in D["stations"]:
            t=D["data"][s["id"]][i][F["tier"]]; k+=t==2; j=REG.index(s["region"]); reg[j]=max(reg[j],t)
        a=sum(D["data"][s["id"]][i][F["tier"]]==1 for s in D["stations"])
        if k>=6: cls+=" t2"
        elif k>0 or a>=6: cls+=" t1"
        if k: inner+=f'<s>{k} of 12</s>'
        inner+='<u>'+"".join(f'<i class="r{t}"></i>' for t in reg)+'</u>'
    else:
        r=D["data"][st][i]; t=r[F["tier"]]
        if t: cls+=f" t{t}"; inner+=f'<s>{r[F["p_action"]]}% · {r[F["pred_max"]]:.1f}</s><em>{t12(r[F["pred_time"]])}</em>'
        if r[F["best_window"]]: cls+=" best"
    me=D["moon"].get(ds,[])
    if "2027-10-01"<=ds<="2027-10-03": inner=f'<img class="bg cr" src="{A["crown"]}">'+inner; cls+=" ctk"
    elif me:
        ph="full" if "full" in me else "new" if "new" in me else ""
        inner=f'<i class="bg {ph or "peri"}{" super" if ph and "perigee" in me else ""}"></i>'+inner
        if ph: cls+=" moon"
    return f'<div class="{cls}">{inner}</div>'
def page(st):
    va=st=="VA"; s=None if va else next(x for x in D["stations"] if x["id"]==st)
    title="Virginia statewide" if va else f'{s["name"]} <small>NOAA {s["nos"]} · {s["region"]}</small>'
    thr="" if va else f' <b>At this gauge:</b> King tide = predicted high of {s["king_ft"]:.2f} ft MLLW or more · Amplified = {s["amp_ft"]:.2f} ft up to {s["king_ft"]:.2f} ft · flood level {s["action"]:.1f} ft'+(f' (local; NWS action is {s["nws_action"]:.1f} ft)' if s["action"]!=s["nws_action"] else ' (NWS action)')
    h=(f'<section class="pg"><header><div><h1>2027 Virginia Tidal Flooding Calendar</h1><h2>{title}</h2></div>'
       f'<div class="brand"><img class="k" src="{A["king"]}"><img class="c" src="{A["ccrfr"]}"><img class="v" src="{A["vims"]}"></div></header>'
       '<div class="intro"><p><b>Catch the King</b> is an annual king tide flood mapping event in Virginia that invites community volunteers to use Wetlands Watch\'s "Sea Level Rise" mobile app to collect inundation data in their neighborhoods. '
       f'This calendar shows when the highest tides of 2027 are most likely to put water over low ground, to plan flood mapping all year and for this year\'s Catch the King, <b><img class="cri" src="{A["crown"]}"> October 1–3, 2027</b>.</p>'
       '<p><b>12 NOAA tide gauges.</b> Each gauge has its own King and Amplified tide heights, set from the water level where flooding starts on the lowest ground near it (the National Weather Service action level at most gauges): '
       '<b>King tide</b> = about a 50% or better chance the day\'s high water reaches that level; <b>Amplified</b> = about 1 in 3. Chances add how far water has run above NOAA predictions (2024–2026) and the gauge\'s weather spread (2019–2026).'
       f'{thr}</p></div><div class="yr">')
    for mo in range(1,13):
        h+=f'<div class="mo"><h3>{calendar.month_name[mo]}</h3><div class="g">'+"".join(f'<div class="w">{x}</div>' for x in "SMTWTFS")
        first=dt.date(2027,mo,1); h+='<div></div>'*((first.weekday()+1)%7)
        for i,d in enumerate(days):
            if d.month==mo: h+=cell(i,st)
        h+='</div></div>'
    h+='</div><footer>'
    if va:
        h+=('<span><i class="sw k"></i>King tide at 6+ of 12 gauges</span><span><i class="sw a"></i>King tide at 1–5 gauges</span>'
            '<span>Strip under each day, left to right: Hampton Roads · Middle Peninsula · Northern Neck &amp; Potomac · Eastern Shore · Western Shore MD (dark = king, light = amplified)</span>'
            f'<span><i class="lm" style="background:#f7e96e;border:1px solid #3c4248"></i>full moon <i class="lm" style="background:#a7adb3;border:1px solid #3c4248"></i>new moon <i class="lm" style="border:1.6px solid #1b8a8f"></i>perigee <i class="lm" style="background:#f7e96e;border:1px solid #1b8a8f;outline:1.5px dotted #1b8a8f"></i>supermoon</span><span><img class="cri" src="{A["crown"]}"> Catch the King 2027</span>'
            '<p>Gauges: Sewells Point, Money Point, CBBT, Yorktown, Windmill Point, Lewisetta, Dahlgren, Washington DC, Kiptopeke, Wachapreague, Bishops Head MD, Solomons Island MD. Each gauge has its own page with times and chances. Always check the VIMS Tidewatch 36-hour forecast before you go: vims.edu/tidewatch</p>')
    else:
        h+=(f'<span><i class="sw k"></i>King tide (about 50%+)</span><span><i class="sw a"></i>Amplified tide (about 1 in 3)</span><span><i class="sw b"></i>Month\'s highest tides</span>'
            f'<span>% = chance water reaches the flood level ({s["action"]:.1f} ft MLLW); second number = predicted peak tide, ft above MLLW; time = that tide (local). Forecast: {s["tw"].replace("https://www.","")}</span><span><img class="cri" src="{A["crown"]}"> Catch the King 2027</span>'
            f'<span><i class="lm" style="background:#f7e96e;border:1px solid #3c4248"></i>full moon <i class="lm" style="background:#a7adb3;border:1px solid #3c4248"></i>new moon <i class="lm" style="border:1.6px solid #1b8a8f"></i>perigee <i class="lm" style="background:#f7e96e;border:1px solid #1b8a8f;outline:1.5px dotted #1b8a8f"></i>supermoon</span>'
            f'<p>Water at this gauge has been running {s["offset"]:.2f} ft above NOAA predictions (2024–2026 average); chances include that and the gauge\'s day-to-day weather spread from 2019–2026. Map from an hour before to an hour after high tide, and check the VIMS Tidewatch 36-hour forecast before you go: vims.edu/tidewatch · Catch the King: vims.edu/kingtide · Phone calendar: derekloftis.github.io/catchtheking/2027/va/ics/</p>')
    h+='</footer><div class="spon"><span>Catch the King 2027 Community Partners</span><img class="s26" src="'+A["partners"]+'"></div>'
    return h+'</section>'
css='''@page{size:11in 8.5in;margin:0.3in}
*{box-sizing:border-box}body{margin:0;font-family:"Source Sans 3","Segoe UI",Arial,sans-serif;color:#14263a}
.pg{page-break-after:always;height:7.88in;display:flex;flex-direction:column;gap:4px;overflow:hidden}
header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid #3b608d;padding-bottom:3px}.brand{display:flex;align-items:flex-end;gap:10px}.brand .k{height:.62in}.brand .c{height:.42in}.brand .v{height:.42in}.intro{display:grid;grid-template-columns:1fr 1.15fr;gap:14px;font-size:8.2px;line-height:1.3}.intro p{margin:0}.lm{display:inline-block;width:9px;height:9px;border-radius:50%;vertical-align:-1px;margin:0 2px 0 6px;box-sizing:border-box}.cri{height:10px;vertical-align:-2px}.d>b,.d>s,.d>em{position:relative;z-index:1}.bg{position:absolute;z-index:0;left:50%;top:50%;height:92%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;box-sizing:border-box}.bg.full{background:#f7e96e;border:1px solid #3c4248}.bg.new{background:#a7adb3;border:1px solid #3c4248}.bg.peri{border:1.6px solid #1b8a8f}.bg.super{border:1px solid #1b8a8f;outline:2px dotted #1b8a8f}.d.moon{color:#14263a}img.bg.cr{border-radius:0;aspect-ratio:auto;height:88%;filter:drop-shadow(0 0 1px #fff)}.d.ctk b,.d.ctk s,.d.ctk em{color:#fff;text-shadow:0 0 2px #06202f,0 0 2px #06202f}.spon{display:flex;align-items:center;gap:10px;border-top:1.5px solid #3b608d;padding-top:3px}.spon span{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:11px;color:#3b608d;text-transform:uppercase;letter-spacing:.05em;width:.9in;line-height:1.05}.spon .s26{height:.36in}
h1{font-family:"Barlow Condensed",Arial Narrow,sans-serif;font-size:26px;margin:0}h2{font-family:"Barlow Condensed",sans-serif;font-size:22px;margin:0;color:#3b608d}h2 small{font-size:13px;color:#5b6b7c;font-family:"Source Sans 3",sans-serif}
.yr{display:grid;grid-template-columns:repeat(4,1fr);gap:3px 10px;flex:1}
.mo h3{font-family:"Barlow Condensed",sans-serif;margin:0;font-size:14px;color:#3b608d;text-transform:uppercase;letter-spacing:.06em}
.g{display:grid;grid-template-columns:repeat(7,1fr);gap:1.5px}.w{font-size:8px;text-align:center;color:#5b6b7c}
.d{position:relative;height:0.235in;border-radius:2px;font-size:8.5px;text-align:center;line-height:1;padding-top:1px;font-variant-numeric:tabular-nums}
.d b{display:block;font-size:9px}.d s{text-decoration:none;display:block;font-size:6.3px;font-weight:700;white-space:nowrap}.d em{font-style:normal;display:block;font-size:6px}
.d q{position:absolute;top:0;right:1px;font-size:6px}.d q:before,.d q:after{content:none}
.t2{background:#1f6fa8;color:#fff}.t1{background:#a9d3ec;color:#0f3550}.best{box-shadow:inset 0 -2.5px 0 #d99a1e}
.d u{position:absolute;left:2px;right:2px;bottom:1px;display:grid;grid-template-columns:repeat(5,1fr);gap:1px;height:3px}
.d u i{background:#d5dee6}.d u i.r1{background:#a9d3ec}.d u i.r2{background:#1f6fa8;outline:.5px solid #fff}
footer{font-size:9px;color:#5b6b7c;display:flex;flex-wrap:wrap;gap:3px 14px;align-items:center}footer p{margin:0;width:100%}
.sw{display:inline-block;width:12px;height:9px;margin-right:4px;vertical-align:-1px}.sw.k{background:#1f6fa8}.sw.a{background:#a9d3ec}.sw.b{box-shadow:inset 0 -3px 0 #d99a1e;border:1px solid #d5dee6}'''
html='<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Source+Sans+3:wght@400;700&display=swap"><style>'+css+'</style>'+page("VA")+"".join(page(s["id"]) for s in D["stations"])
open(OUT,"w").write(html)
