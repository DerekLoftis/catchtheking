"""Page, print and workbook wording for the state in CTK_STATE, built from the results (meta.json, thresholds.pkl, hindcast.pkl,
subties.json) so the numbers in the text always match the data. Writes S/data/texts.json. Run after subties.py and hindcast.py."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'model.py')).read())
from cfg import C,NAME,ABBR,STATE,LOCAL_LEVEL
TH=pd.read_pickle(f"{S}/data/thresholds.pkl"); h=pd.read_pickle(f"{S}/data/hindcast.pkl"); SUBT=json.load(open(f"{S}/data/subties.json"))
T7=TH[TH.y==2027].set_index("st"); H=TH[TH.y<2027]
ids=list(m); NG=len(ids); NS=len(SUBT["kept"]); NREG=len(C["REG"])
act=[k for k in ids if k not in LOCAL_LEVEL]; loc=[k for k in ids if k in LOCAL_LEVEL]
sh=lambda k:m[k]["short"].split(" (")[0]
def lst(xs):
    xs=list(xs); return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" and "+xs[-1]
hitK=(H.hitK*H.n_king).sum()/H.n_king.sum(); hitA=(H.hitA*H.n_amp).sum()/H.n_amp.sum(); hitU=H.hitU.mean(); csi=H.csi.mean()
bs=((h.pa-h.act)**2).mean(); clim=h.groupby("st").act.transform("mean"); bss=1-bs/((clim-h.act)**2).mean()
hi=h[h.pa>=.5]; hi_f=hi.pa.mean(); hi_o=hi.act.mean()
over_mhhw=[LOCAL_LEVEL[k]-m[k]["mhhw_mllw"] for k in loc]
rng=sorted(ids,key=lambda k:m[k]["mhhw_mllw"])
P=lambda x:f"{round(x*100)}%"
TX=dict(NAME=NAME,ST=STATE,ABBR=ABBR,REG=json.dumps(C["REG"]),REGS=json.dumps(C["REGS"]),LABELWEST=str(C["LABEL_WEST"]),COASTNAME=C["COAST"],
 SUB=f"Chance of tidal flooding by day at {NG} NOAA tide gauges {C['SPAN']}, plus {NS} predicted-only NOAA tide stations in the gaps between them")
lvl_act=(f"the National Weather Service action level at {lst(sh(k) for k in act)}" if act else "")
lvl_loc="" if not loc else (f"a local level {min(over_mhhw):.1f}–{max(over_mhhw):.1f} ft above MHHW at the {'other ' if act else ''}{len(loc)} gauge{'s' if len(loc)>1 else ''}, " + C.get("LOCALWHY","where NWS lists no action level" +
         (" or it sits above every predicted tide" if "BATT" in loc else "")))
from cfg import C as _C
_ampneg=_C.get("AMP_DROP",0.25)<0
AMPTXT=("The Amplified height is where the chance drops to about 1 in 3 (the 67th percentile of the gauge's weather spread), a little below King." if _ampneg else "The Amplified height is 0.25 ft below King.")
TX["INTRO2"]=(f"<b>{NG} NOAA Tide Gauges in One Dynamic Calendar.</b> {C['INTRO']} Each gauge has its own King and Amplified tide heights, set from the water level where "
  f"inundation of low-lying areas nearby begins ({lvl_act}{'; ' if (act and loc) else ''}{lvl_loc}). {AMPTXT} "
  f"<b>Predicted-only stations</b> (marked ◇) are NOAA tide prediction sites with no sensor, added where the tide runs materially higher, lower or later than at the nearest gauge; "
  f"each borrows the chance from one gauge. Subscribe to the gauge or station nearest you, or pick a whole region.")
TX["AMPSENT"]=("<b>Amplified tide</b> (light blue): a predicted high just below the King height, where the chance of reaching the flood level is about 1 in 3 or more." if _ampneg else "<b>Amplified tide</b> (light blue): a predicted high within 0.25 ft below the King height, so water reaches the flood level less often.")
TX["LEVELSENT"]=(f"The flood level is the NWS <b>action</b> level at {lst(sh(k) for k in act)}." if (act and not loc) else f"The flood level is the NWS <b>action</b> level at {lst(sh(k) for k in act)}; elsewhere a local level is used (see the table below)." if act else
  "NWS lists no action level at these gauges, so each uses a local level"+C.get("LEVELSENTX","")+" (see the table below).")
_good=hitK>=0.5
TX["HIND"]=(f"Hindcast 2019–2026 {('at all '+str(NG)+' gauges') if NG>1 else 'at '+sh(ids[0])}, each year predicted without seeing itself: on King tide days water reached the flood level <b>{P(hitK)}</b> of the time, "
  f"on Amplified days <b>{P(hitA)}</b>, and on unshaded days <b>{P(hitU)}</b>. "
  +(f"King days beat the 50% they aim for {'mainly at gauges where the NWS action level sits close to MHHW' if NG>1 else 'because the NWS action level here sits only '+format(level(ids[0])-m[ids[0]]['mhhw_mllw'],'.1f')+' ft above MHHW'}, so even an ordinary spring tide reaches it. Days given 50% or more flooded {P(hi_o)} of the time (Brier skill {bss:.2f} against each gauge's own flood frequency). "
    if _good else
    f"That is well short of the 50% a King day aims for: {C.get('HINDWHY','here the yearly average water level swings 0.1–0.3 ft from one year to the next (2023–2024 ran high, 2025 low), more than an annual calendar can foresee, and storm surge decides most flood days')}. "
    f"So read the chances as a ranking of days rather than exact odds: days given 50% or more flooded {P(hi_o)} of the time. ")
  +f"Predicted-only stations cannot be scored, since they have no sensor; "
  f"they inherit their gauge's record. Check the <a href=\"https://water.noaa.gov/\" target=\"_blank\" rel=\"noopener\">National Weather Service water level forecast</a> for your gauge before heading out.")
TX["UNITS"]=(f"Heights are feet above MLLW at that gauge or station, the datum NWS uses for these flood levels. "+(f"Each place has its own tide range, so the same height means different things at "
  f"{sh(rng[-1])} (MHHW {m[rng[-1]]['mhhw_mllw']:.1f} ft) and {sh(rng[0])} ({m[rng[0]]['mhhw_mllw']:.1f} ft). " if NG>1 else "Each station has its own tide range, so compare a station's heights only with its own King and Amplified heights. ")+f"Times are Eastern. Predictions from NOAA CO-OPS; flood levels from NOAA NWPS.")
loc_txt=", ".join(f"{sh(k)} {LOCAL_LEVEL[k]:.1f}" for k in loc)
TX["GTABNOTE"]=("A predicted high tide at or above the King height is shaded dark; at or above the Amplified height, light. "
  +(f"{lst(sh(k) for k in act)} use{'s' if len(act)==1 else ''} the NWS action level. " if act else "")
  +("" if not loc else f"{'The rest use' if act else 'All use'} a local level, set the way the Virginia and Maryland calendars set theirs where NWS action cannot work: King days come about as often as at Sewells Point, Norfolk "
  f"(the same share of 2019–2027 predicted daily highs), rounded to 0.1 ft: {loc_txt} ft MLLW. "+C.get("LEVELNOTE","Most land within 0.3 ft of the NWS minor flood level."))
  +(" The Battery's NWS action level (7.0 ft, the same as minor) sits above every predicted tide once recent sea level is added, so it would give no King days." if "BATT" in loc else "")
  +(" Lewes and Delaware City match the Maryland 2027 calendar." if ("LEWE" in ids or "DELC" in ids) else "")
  +(" Ship John Shoal and Turkey Point have no NWS forecast point; their \"minor\" line is an estimate 0.5 ft above the local level." if ("SHJS" in ids or "TKPT" in ids) else "")
  +f" Calendar feeds are posted at derekloftis.github.io/catchtheking/2027/{STATE}/ics/. Subscribe once and your calendar picks up any updates.")
kept=SUBT["kept"]; dr=SUBT["dropped"]
same=[u for u in dr.values() if u["why"].startswith("same tide")]; bay=[u for u in dr.values() if u["why"].startswith("back bay")]; notie=[u for u in dr.values() if u["why"].startswith("no tight")]
TX["PTABNOTE"]=("Each station is tied to the nearest gauge whose predicted high tides track it closely (a straight-line fit of paired daily highs, 2019–2027; scatter shown). "
  "Its King and Amplified heights are set by rank: the height this station's own predicted highs reach as often as the gauge's highs reach the gauge's King and Amplified heights, "
  f"so King days come about as often here as at the gauge, on this station's own dates and times. Of {len(kept)+len(dr)} candidates, {len(dr) if dr else 'none'} {'were' if len(dr)!=1 else 'was'} left out"
  +(f": {lst(u['name'].split(' (')[0] for u in same)} because the tide there matches the nearest gauge to within 0.25 ft and 1 hour" if same else "")
  +(f"{'; ' if same else ': '}{lst(u['name'].split(' (')[0] for u in notie)} because no gauge tracks its predicted tide within 0.25 ft" if notie else "")
  +(f"{'; ' if (same or notie) else ': '}{lst(u['name'].split(' (')[0] for u in bay)} because the tide there is less than half the nearest gauge's, so wind and inlet flow, not the tide, decide flood days" if bay else "")
  +("." if dr else ""))+("" if dr else " All were kept.")
TX["PRINT_INTRO2"]=(f"<b>{NG} NOAA tide gauges, {NREG} regions, plus {NS} predicted-only stations (◇).</b> Each gauge has its own King and Amplified tide heights, set from the water level where "
  f"inundation of low-lying areas nearby begins ({lvl_act}{'; ' if (act and loc) else ''}{lvl_loc}): <b>King tide</b> = about a 50% chance the day's high water reaches that level by the model; "
  f"<b>Amplified</b> = {"about a 1 in 3 chance, just below King" if _ampneg else "within 0.25 ft below King"}. In the 2019–2026 hindcast King days reached it {P(hitK)} of the time. Chances add how far water has run above NOAA predictions (2024–2026) and the gauge's weather spread (2019–2026).")
TX["XLSX"]=dict(
 head=f"2027 {NAME} Tidal Flooding Calendar: data behind the interactive page and printable PDF in the same folder.",
 built=f"Built 2026-11-30 from NOAA CO-OPS 2027 high/low tide predictions (MLLW, ft, Eastern time) and NOAA NWPS flood categories (ft MLLW) for {NG} active NOAA water level gauges ({lst(sh(k) for k in ids)}) in {NREG} regions: {', '.join(C['REG'])}.",
 tiers=(f"Tiers per gauge, rounded to the nearest 0.05 ft: King tide = predicted daily high at or above (flood level - offset - median weather residual), about a 50% chance by the model; Amplified = "+("67th-percentile weather residual (about 1 in 3) " if _ampneg else "King - 0.25 ft ")
        +(f"(hindcast CSI {csi:.3f}; the 67th-percentile rule scored lower in all four DE/NJ/NY/CT calendars). " if not C.get("AMPNOTE") else C["AMPNOTE"]+f" (hindcast CSI {csi:.3f}). ")+f"Flood level = NWS action level at {lst(sh(k) for k in act) if act else 'none'}; local level elsewhere "
        f"(Sewells Point-matched frequency, freqmatch.py, as in the VA and MD calendars): {loc_txt} ft MLLW."),
 shade=f"All-{ABBR} shading: King if {-(-NG//2)}+ of {NG} gauges are at King; Regional if a King gauge is in 2+ of the {NREG} regions. Predicted-only stations do not vote.",
 hind=(f"Hindcast sheets: each year 2019-2026 predicted using only the 3 prior years for the offset and the other years for the spread (leave-one-year-out). Pooled over {NG} gauges: King days reached the flood level "
       f"{P(hitK)} of the time, Amplified {P(hitA)}, unshaded {P(hitU)}; days given 50%+ reached it {P(hi_o)} of the time (stated {P(hi_f)}); Brier skill {bss:.2f} vs climatology. "
       +("" if hitK>=0.5 else "Stated chances run high in this region because the yearly mean water level swings 0.1-0.3 ft between years. ")+f"Calendar links: .ics feeds at https://derekloftis.github.io/catchtheking/2027/{STATE}/ics/ ."),
)
TX["STATS"]=dict(hitK=hitK,hitA=hitA,hitU=hitU,csi=csi,bss=bss,hi_f=hi_f,hi_o=hi_o,NG=NG,NS=NS)
json.dump(TX,open(f"{S}/data/texts.json","w"),indent=1)
print({k:(v if not isinstance(v,str) or len(v)<120 else v[:120]+"…") for k,v in TX.items() if k in ("SUB","STATS")})
