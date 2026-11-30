"""Write 2026/va-stations/index.html: the live 2026 page template (web_template_base.html, a copy of
src/2026/live/web_template.html) with prediction-only stations and CTK high water marks added.
Each edit is an exact replacement and fails loudly if the base template changes. Run after build_data.py."""
import json,pathlib,html
HERE=pathlib.Path(__file__).resolve().parent; ROOT=HERE.parents[2]
T=(HERE/'web_template_base.html').read_text(encoding='utf-8')
A=json.load(open(ROOT/'2026/va-stations/data/analysis.json')); C=json.load(open(ROOT/'2026/va-stations/data/calendar.json'))
npred=sum(g['kind']=='pred' for g in C['gauges']); ngauge=len(C['gauges'])-npred
def rep(old,new,count=1):
    global T
    n=T.count(old); assert n==count,(n,old[:90]); T=T.replace(old,new)
P=dict(TITLE="2026 Virginia Tidal Flooding Calendar With Prediction-Only Stations",
       DESC=f"Test version of the 2026 Virginia tidal flooding calendar with {npred} NOAA prediction-only stations added to the 12 tide gauges, graded against the gauges and against fall 2026 Catch the King high water marks.",
       H1="2026 Virginia <span>Tidal Flooding</span> Calendar With Prediction-Only Stations",
       SUB=f"A test version of the 2026 calendar. It adds {npred} NOAA tide prediction stations (no water level sensor) to the 12 NOAA tide gauges, ties each to its nearest gauge's measured water, and grades fall 2026 days where volunteers mapped with their Catch the King high water marks.",
       STATIC_LABEL="Original 2026 Calendar",NEXT="2026 Virginia Calendar (12 Gauges)",NEXT_HREF="../va/",STATE="va")
for k,v in P.items(): T=T.replace(f"__{k}__",v)
rep('<a href="../CTK2026_live_scores.csv">Scores (CSV)</a> | <a href="../CTK2026_live_grading_by_day.csv">Every Graded Day (CSV)</a>',
    '<a href="data/scores_calendar_stations.csv">Mark Scores (CSV)</a> | <a href="data/mark_days.csv">Mark Days (CSV)</a> | <a href="data/subs_kept.csv">Prediction-Only Stations (CSV)</a>')
rep('<label for="gSel">Gauge <select id="gSel"></select></label>','<label for="gSel">Station <select id="gSel"></select></label>')
rep('Dynamic 2026 Calendar (Per Gauge)','Dynamic 2026 Calendar (Per Station)')
rep('<option value="L">The Gauge\'s Flood Level</option>','<option value="L">The Station\'s Flood Level</option>')
rep('<h4 style="margin-top:0">Nearest-Gauge Regions</h4>','<h4 style="margin-top:0">Gauges, Prediction-Only Stations and Regions</h4>')
# css
rep('.loading{','.day .mk{position:absolute;bottom:2px;right:2px;width:8px;height:8px;transform:rotate(45deg);background:var(--mark);border:1px solid var(--paper);z-index:3}\n'
    '.map .ps{cursor:pointer}\n:root{--mark:#7b2fa8}\n.mtab td,.mtab th{white-space:nowrap}\n.loading{')
# station helpers
rep('function G(){return D.gauges.find(x=>x.id==st.g)}',
    'function G(){return D.gauges.find(x=>x.id==st.g)}\n'
    'const isP=id=>{const g=D.gauges.find(x=>x.id==id);return g&&g.kind=="pred"};\n'
    'const regOf=id=>{const g=D.gauges.find(x=>x.id==id);return g&&g.kind=="pred"?g.ref:id};\n'
    'const MK=(g,ds)=>(D.marks[g]||{})[ds];\n'
    'const MV={"hit":"H","miss":"T","false alarm":"F","correct negative":"N"};')
# calendar cell: mark diamond
rep("const mg=moonGlyph(ds); if(mg) inner+='<span class=\"mg\">'+mg+'</span>';",
    "const mg=moonGlyph(ds); if(mg) inner+='<span class=\"mg\">'+mg+'</span>';\n      if(MK(st.g,ds)) inner+='<span class=\"mk\" title=\"Catch the King marks this day\"></span>';")
# day detail
rep("let h='<h2>'+fmtDate(i)+'</h2><p class=\"note\" style=\"margin:4px 0 0\">'+g.name+' (NOAA '+g.noaa+')'+(ds==TODAY?' | today':'')+'</p>';",
    "let h='<h2>'+fmtDate(i)+'</h2><p class=\"note\" style=\"margin:4px 0 0\">'+g.name+' (NOAA '+g.noaa+(g.kind==\"pred\"?', predicted only, tied to '+g.ref_name:'')+')'+(ds==TODAY?' | today':'')+'</p>';")
rep("'<dt>Observed high</dt><dd>'+(r[F.obs_max]!=null?r[F.obs_max].toFixed(2)+' ft at '+t12(r[F.obs_t])+' <span class=\"note\">('+(r[F.q]==\"v\"?\"NOAA verified\":\"preliminary\")+')</span>':'—')+'</dd>'+",
    "(g.kind==\"pred\"?'<dt>Estimated high</dt><dd>'+(r[F.obs_max]!=null?r[F.obs_max].toFixed(2)+' ft <span class=\"note\">(prediction here + '+g.ref_name+'\\'s measured surge)</span>':'—')+'</dd>':"
    "'<dt>Observed high</dt><dd>'+(r[F.obs_max]!=null?r[F.obs_max].toFixed(2)+' ft at '+t12(r[F.obs_t])+' <span class=\"note\">('+(r[F.q]==\"v\"?\"NOAA verified\":\"preliminary\")+')</span>':'—')+'</dd>')+"
    "(MK(g.id,ds)?(()=>{const m=MK(g.id,ds), v=MV[st.ver==\"static\"?m[4]:m[5]]; return '<dt>CTK marks</dt><dd>'+m[0]+' marks by '+m[1]+' volunteer'+(m[1]>1?'s':'')+' ('+m[6]+'), median '+m[2].toFixed(2)+' ft MLLW: '+(m[3]?'reached':'below')+' the flood level <span class=\"note\">(grade by marks: '+GRADE[v][0].replace(', tide only','')+')</span></dd>'})():'')+")
rep("const lines=[[g.high_water,","const lines=g.kind==\"pred\"&&false?[]:[[g.high_water,")
# score card: marks block
rep('document.getElementById("score").innerHTML=h;',
    'h+=markScore(g); document.getElementById("score").innerHTML=h;')
rep('function pool(){',
    'function markScore(g){const M=D.marks[g.id]; if(!M)return \'<p class="note">No fall 2026 day here had 10 or more Catch the King marks near high tide.</p>\';\n'
    '  const c={m:{H:0,T:0,F:0,N:0},s:{H:0,T:0,F:0,N:0}}; const key=st.ver=="static"?4:5;\n'
    '  for(const [ds,m] of Object.entries(M)){c.m[MV[m[key]]]++; const i=days.findIndex(d=>iso(d)==ds); let k=R(g.id,i)[F[st.ver=="static"?"c_sL":"c_dL"]]; if(!k)continue; k=k=="X"?"F":("TGWR".includes(k)?"T":k); c.s[k]++}\n'
    '  const n=o=>o.H+o.T+o.F+o.N, rt=o=>n(o)?Math.round(100*(o.H+o.N)/n(o))+"%":"—";\n'
    '  const src=g.kind=="pred"?"Estimate from "+g.ref_name:"Gauge";\n'
    '  return \'<h4>Fall 2026 Days With CTK Marks</h4><div class="tablewrap"><table><thead><tr><th></th><th>By Marks</th><th>\'+src+\'</th></tr></thead><tbody>\'+\n'
    '   [["Days","n"],["Calendar right","r"],["Hits","H"],["Misses","T"],["Commissions","F"],["Correct unshaded","N"]].map(([l,k])=>"<tr><td>"+l+"</td><td>"+(k=="n"?n(c.m):k=="r"?rt(c.m):c.m[k])+"</td><td>"+(k=="n"?n(c.s):k=="r"?rt(c.s):c.s[k])+"</td></tr>").join("")+\n'
    '   \'</tbody></table></div><p class="note">Graded against the flood level, for the \'+(st.ver=="static"?"original":"dynamic")+\' calendar. A purple diamond marks these days on the calendar.</p>\'}\n'
    'function pool(){')
# pool: all stations + two pooled rows
rep('<h2 id="poolTitle">Every Gauge, January 1 to Date</h2>','<h2 id="poolTitle">Every Station, January 1 to Date</h2>')
rep('for(const g of D.gauges) h+=row(g.id,g.name,g.region,D.stats[g.id]["static_"+y],D.stats[g.id]["dynamic_"+y],g.id==st.g);',
    'for(const g of D.gauges) h+=row(g.id,g.name+(g.kind=="pred"?" (Predicted Only)":""),g.region,D.stats[g.id]["static_"+y],D.stats[g.id]["dynamic_"+y],g.id==st.g);')
rep('h+=\'</tbody><tfoot>\'+row("","All "+D.gauges.length+" gauges pooled","",ps,pd,false).replace("<tr>",\'<tr style="font-weight:700">\')+\'</tfoot>\';',
    'const PG=D.pooled_gauges; h+=\'</tbody><tfoot>\'+row("","12 Gauges Pooled","",PG["static_"+y],PG["dynamic_"+y],false).replace("<tr>",\'<tr style="font-weight:700">\')+row("","All "+D.gauges.length+" Stations Pooled","",ps,pd,false).replace("<tr>",\'<tr style="font-weight:700">\')+\'</tfoot>\';')
# map: regions only for gauges; prediction-only stations as small diamonds, labelled when selected
rep('h+=D.gauges.map(g=>\'<path class="reg\'+(st.g==g.id?\' on\':\'\')+\'" data-g="\'+g.id+\'" d="\'+(M.regions[g.id]||"")+\'"><title>\'+g.name+\' region</title></path>\').join("");',
    'h+=D.gauges.filter(g=>g.kind!="pred").map(g=>\'<path class="reg\'+(regOf(st.g)==g.id?\' on\':\'\')+\'" data-g="\'+g.id+\'" d="\'+(M.regions[g.id]||"")+\'"><title>\'+g.name+\' region</title></path>\').join("");')
rep('if(M.regions[st.g])h+=\'<path class="reg on" style="fill:none;pointer-events:none" d="\'+M.regions[st.g]+\'"/>\';',
    'if(M.regions[regOf(st.g)])h+=\'<path class="reg on" style="fill:none;pointer-events:none" d="\'+M.regions[regOf(st.g)]+\'"/>\';\n'
    '  h+=D.gauges.filter(g=>g.kind=="pred").map(g=>{const t=tier(g.id,i), k=cls(g.id,i), on=st.g==g.id, x=X(g.lon), y=Y(g.lat), s=on?6:3.6;\n'
    '    const f=t==2?"var(--king)":t==1?"var(--amp)":"var(--paper)";\n'
    '    return \'<g class="ps" data-g="\'+g.id+\'" tabindex="0" role="button" aria-label="\'+g.name+\' (predicted only)"><rect x="\'+(x-s)+\'" y="\'+(y-s)+\'" width="\'+2*s+\'" height="\'+2*s+\'" transform="rotate(45 \'+x+\' \'+y+\')" fill="\'+f+\'" stroke="\'+(k&&k!="N"?GRADE[k][1]:on?"var(--tide)":"var(--navy)")+\'" stroke-width="\'+(on?2.5:1.2)+\'"/>\'+(on?\'<text x="\'+(x>M.W*0.55?x-9:x+9)+\'" y="\'+(y+4)+\'" font-size="11" font-weight="700" text-anchor="\'+(x>M.W*0.55?"end":"start")+\'">\'+g.name+\'</text>\':\'\')+\'<title>\'+g.name+\' (predicted only)</title></g>\'}).join("");')
rep('h+=D.gauges.map(g=>{const t=tier(g.id,i), k=cls(g.id,i), r=R(g.id,i), on=st.g==g.id, L=M.labels[g.id]||[10,4,"start"];',
    'h+=D.gauges.filter(g=>g.kind!="pred").map(g=>{const t=tier(g.id,i), k=cls(g.id,i), r=R(g.id,i), on=st.g==g.id, L=M.labels[g.id]||[10,4,"start"];')
rep('" Regions go to the nearest gauge along the water. Tap a gauge to open its calendar.";',
    '" Circles are NOAA tide gauges; small diamonds are prediction-only stations. Regions go to the nearest gauge along the water. Tap a station to open its calendar.";')
# selector: gauges first, then prediction-only stations, within each region
rep("sel.innerHTML=regs.map(rg=>'<optgroup label=\"'+rg+'\">'+D.gauges.filter(g=>g.region==rg).map(g=>'<option value=\"'+g.id+'\">'+g.name+'</option>').join(\"\")+'</optgroup>').join(\"\");",
    "sel.innerHTML=regs.map(rg=>'<optgroup label=\"'+rg+'\">'+D.gauges.filter(g=>g.region==rg).map(g=>'<option value=\"'+g.id+'\">'+g.name+(g.kind==\"pred\"?\" (Predicted Only)\":\"\")+'</option>').join(\"\")+'</optgroup>').join(\"\");")
rep('localStorage.setItem("ctk26"+STATE,','localStorage.setItem("ctk26st"+STATE,'); rep('localStorage.getItem("ctk26"+STATE)','localStorage.getItem("ctk26st"+STATE)')
rep("\"<b>Dynamic</b>: each gauge gets its own shading",
    "\"<b>Prediction-only stations</b>: "+str(npred)+" NOAA tide prediction stations in Virginia whose high tides come at least 30 minutes earlier or later, or run at least 0.4 ft higher or lower, than at the nearest gauge along the water (top 10% of 2026 high tides), keeping one where several are near copies and leaving out lighthouses. Each carries its gauge's flood level and King and Amplified heights through a line fit of its high tides to the gauge's, and borrows the gauge's measured surge, wind, rain and Gulf Stream, so its grades are estimates. \"+\"<b>Dynamic</b>: each gauge gets its own shading")
rep('D.gauges.filter(g=>g.level_source!="NWS action")','D.gauges.filter(g=>g.kind!="pred"&&g.level_source!="NWS action")')
rep('The page updates every day at 12:30 pm Eastern and grades the day before.','The page updates every day at 12:30 pm Eastern and grades the day before; the Catch the King mark scores cover fall 2026 and change only when the mark analysis is rerun. Prediction-only stations use NOAA high and low tide predictions; their 30-minute curves are the gauge\'s, shifted and rescaled, so treat them as a sketch.')
# analysis card
def pct(x): return '—' if x!=x else f'{x:.0f}%'
def row(r,lab): return f"<tr><td>{lab}</td><td>{r['days']}</td><td>{pct(r['right_pct'])}</td><td>{r['hits']}</td><td>{r['misses']}</td><td>{r['false_alarms']}</td><td>{r['correct_neg']}</td><td>{pct(r['shaded_pct'])}</td><td>{pct(r['hw_pct'])}</td></tr>"
bk={(r['kind'],r['calendar'],r['truth']):r for r in A['by_kind']}; sn={r['truth']:r for r in A['sensors']}
hdr='<thead><tr><th></th><th>Days</th><th>Calendar Right</th><th>Hits</th><th>Misses</th><th>Commissions</th><th>Correct Unshaded</th><th>Shaded</th><th>Reached Flood Level</th></tr></thead>'
tb=''
for lab,key,src in ((f'12 NOAA gauges','gauge','sensor'),(f'{npred} prediction-only stations','pred','estimate')):
    tb+=f'<tr><th colspan="9" style="text-align:left;padding-top:10px">{lab}</th></tr>'
    tb+=row(bk[(key,'static','sensor, all days')],f'{"Gauge" if key=="gauge" else "Estimated water"}, every day Sept 1–Nov 28')
    tb+=row(bk[(key,'static','sensor, observed days')],f'{"Gauge" if key=="gauge" else "Estimated water"}, days with marks')
    tb+=row(bk[(key,'static','marks, observed days')],'CTK marks, days with marks')
ntw=len({r['sensor'] for r in A['crosscheck']})
tb+=f'<tr><th colspan="9" style="text-align:left;padding-top:10px">Tidewatch water level sensors (NOAA and USGS, NAVD88)</th></tr>'
tb+=row(sn['sensor, all days'],'Sensor, every day Sept 1–Nov 28')+row(sn['sensor, observed days'],'Sensor, days with marks')+row(sn['marks, observed days'],'CTK marks, days with marks')
X=A['crosscheck']; xd=sum(r['days'] for r in X); xa=sum(r['agree'] for r in X); so=sum(r['sensor_only'] for r in X); mo=sum(r['marks_only'] for r in X)
B=A['borrowed_vs_sensor']
brow=''.join(f"<tr><td>{html.escape(b['name'])}</td><td>{html.escape(b['sensor_name'])}</td><td>{b['km']}</td><td>{b['bias_ft']:+.2f}</td><td>{b['r']:.2f}</td><td>{b['flag_agree_pct']:.0f}%</td></tr>" for b in B)
W='style="max-width:none"'
card=f'''<div class="card" style="margin-top:20px" id="marksCard">
  <h2>Original 2026 Tidal Flooding Calendar Performance at Places Where Volunteers Mapped</h2>
  <p class="note" {W}>Fall 2026 (Sept 1 to Nov 28): the Wet Run, both full moon events, Catch the King weekend and the Fall Storm Tides. A station-day counts as observed when 10 or more Catch the King high water marks, within 2 hours of that station's predicted high tide, fall nearest to it along the water. Each mark's water level is the 2016 USGS CoNED 1 m topobathymetric DEM elevation at the mark; marks below the station's mean sea level or more than 4 ft above its mean higher high water are dropped. The day reached the flood level when the median mark did. Graded against the original statewide calendar and each station's flood level.</p>
  <div class="tablewrap"><table class="mtab">{hdr}<tbody>{tb}</tbody></table></div>
  <p class="note" {W}><b>Cross-Check.</b> At the {ntw} Tidewatch sensors with fall 2026 high water marks within 10 km along the water, the marks and sensor agreed on whether the flood level was reached on {xa} of {xd} observed days ({100*xa/xd:.0f}%); the sensor alone said yes on {so}, the marks alone on {mo}. High water mark elevations ran a median 0.15 ft below the sensor's daily peak (0.07 ft below the sensor at the moment each mark was taken), with a typical day-to-day scatter of 0.4 ft.</p>
  <p class="note" {W}><b>Circular by Design.</b> Volunteers are sent out on shaded king tide and amplified tide days, so about 4 in 5 observed days were shaded. Marks can confirm hits and catch commissions, but they rarely observe a miss, and the calendar being correct on observed days mostly measures how often shaded days really flooded.</p>
</div>
<div class="card" style="margin-top:20px" id="borrowedCard">
  <h2>Borrowed Gauge Water vs a Nearby Sensor</h2>
  <div class="tablewrap"><table class="mtab"><thead><tr><th>Prediction-Only Station</th><th>Sensor</th><th>km</th><th>Bias (ft)</th><th>Correlation</th><th>Same Flood Call</th></tr></thead><tbody>{brow}</tbody></table></div>
  <p class="note" {W}>Where a Tidewatch sensor sits within 6 km, the estimated daily high (prediction here plus the gauge's measured surge) is compared with the sensor's measured high over Sept 1–Nov 28. Datum ties at prediction-only stations are approximate.</p>
</div>'''
rep('<div class="legend" id="legend"></div>\n  </div>','<div class="legend" id="legend"></div>\n'+card+'\n  </div>')
(ROOT/'2026/va-stations/index.html').write_text(T,encoding='utf-8'); print('wrote 2026/va-stations/index.html',len(T))
