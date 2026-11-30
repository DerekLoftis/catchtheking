# Per-state setup for the 2027 Delaware, New Jersey, New York and Connecticut tidal flooding calendars.
# One code base for all four: the state comes from CTK_STATE (de, nj, ny, ct) or, by default, from the name of the folder
# holding this file (src/2027/<state>/ in the site repo).
# Gauges: active NOAA CO-OPS water level gauges with NWS (NWPS) flood categories in ft MLLW. Predicted-only candidates: NOAA tide
# prediction stations, filtered in subties.py (kept only where the tide differs from the tie gauge by 0.25 ft+ at King or 1 h+).
import os
STATE=os.environ.get("CTK_STATE",os.path.basename(os.path.dirname(os.path.abspath(__file__)))).lower()
ET="America/New_York"; CT="America/Chicago"
G={  # code: (NWPS lid, NOS id, short name)
 "LEWE":("LWSD1","8557380","Lewes"),
 "DELC":("DELD1","8551762","Delaware City"),
 "SHJS":("","8537121","Ship John Shoal (Delaware Bay)"),
 "MRCH":("MRCP1","8540433","Marcus Hook (Wilmington area)"),
 "OCIN":("OCIM2","8570283","Ocean City Inlet, MD"),
 "PHIL":("PHBP1","8545240","Philadelphia (Penn's Landing)"),
 "BURL":("BDRN4","8539094","Burlington (Delaware River)"),
 "NWBD":("NBLP1","8548989","Newbold (Delaware River, Trenton area)"),
 "CMAY":("CMAN4","8536110","Cape May (ferry terminal)"),
 "ACYN":("ACYN4","8534720","Atlantic City"),
 "SDHK":("SDHN4","8531680","Sandy Hook"),
 "BATT":("BATN6","8518750","The Battery (New York Harbor)"),
 "KNGP":("KPTN6","8516945","Kings Point (western Long Island Sound)"),
 "MTK": ("MTKN6","8510560","Montauk"),
 "TKPT":("TKPN6","8518962","Turkey Point (Hudson River, Saugerties)"),
 "CXSK":("CXHN6","8518979","Coxsackie (Hudson River)"),
 "BRGP":("BRHC3","8467150","Bridgeport"),
 "NHVN":("NWHC3","8465705","New Haven"),
 "NLON":("NLHC3","8461490","New London"),
}
STATES={
 "de":dict(abbr="DE",name="Delaware",COAST="the Delaware coast",SPAN="in and around Delaware, from Wilmington and Delaware City down the bay to Lewes and the inland bays",
   INTRO="It follows the NOAA water level gauges on and around the Delaware coast: Marcus Hook for Wilmington and the upper river, Delaware City, Ship John Shoal in the middle of Delaware Bay, Lewes at the mouth of the bay, and Ocean City Inlet for the inland bays and Fenwick Island.",
   REG=["Upper Bay and River","Delaware Bay","Atlantic Coast and Inland Bays"],REGS=["UP","BAY","ATL"],
   GAUGES=[("MRCH",0),("DELC",0),("SHJS",1),("LEWE",1),("OCIN",2)],
   SUB=[("WILM","8550714","Wilmington (Christina River)",0),("WDLB","8553501","Woodland Beach",1),("LEIP","8554038","Leipsic",1),
        ("MAHN","8554399","Port Mahon (Mahon River)",1),("BOWR","8555388","Bowers Beach (Murderkill River)",1),("MISP","8556198","Slaughter Beach (Mispillion River)",1),
        ("REHO","8557863","Rehoboth Beach",2),("IRIN","8558690","Indian River Inlet",2),("ROSE","8558814","Rosedale Beach (Indian River, Millsboro)",2),
        ("LASB","8559957","Fenwick Island (Little Assawoman Bay)",2)],
   BBOX=(-76.05,-74.55,38.25,39.95),CLIP=("DE",),NEAR=("DE","MD","NJ","PA"),LABEL_WEST=-75.30),
 "nj":dict(abbr="NJ",name="New Jersey",COAST="the New Jersey coast",SPAN="around New Jersey, from New York Harbor and Sandy Hook down the Shore to Cape May and up Delaware Bay and the Delaware River to Trenton",
   INTRO="It follows the NOAA water level gauges around New Jersey: The Battery and Sandy Hook for the Hudson waterfront and Raritan Bay, Atlantic City for the Shore, Cape May and Ship John Shoal for Delaware Bay, and Marcus Hook, Philadelphia, Burlington and Newbold up the Delaware River.",
   REG=["New York Harbor and Raritan Bay","Atlantic Coast","Cape May and Delaware Bay","Delaware River"],REGS=["NYH","ATL","CMB","DR"],
   GAUGES=[("BATT",0),("SDHK",0),("ACYN",1),("CMAY",2),("SHJS",2),("MRCH",3),("PHIL",3),("BURL",3),("NWBD",3)],
   SUB=[("HACK","8530278","Hackensack",0),("PELZ","8530882","Port Elizabeth (Newark Bay)",0),("SAMB","8531232","South Amboy",0),("KEYP","8531545","Keyport",0),
        ("NBRU","8531463","New Brunswick (Raritan River)",0),
        ("RDBK","8531833","Red Bank (Navesink River)",1),("SBRT","8531804","Sea Bright",1),("BLMR","8532337","Belmar",1),("MANQ","8532591","Manasquan Inlet",1),
        ("MANT","8532786","Mantoloking (Barnegat Bay)",1),("TOMS","8533051","Toms River",1),("BGIN","8533615","Barnegat Inlet",1),("WARE","8533541","Waretown",1),
        ("MANA","8533935","Manahawkin Drawbridge (Ship Bottom)",1),("BHCG","8534208","Beach Haven",1),("TUCK","8534080","Tuckerton",1),
        ("ABSC","8534540","Absecon",1),("LONG","8534836","Longport (Great Egg Harbor Inlet)",1),("MAYS","8534468","Mays Landing (Great Egg Harbor River)",1),
        ("BEES","8534975","Beesleys Point (Ocean City)",1),("STHB","8535581","Stone Harbor",1),("WWSL","8535838","Wildwood Crest (Sunset Lake)",1),
        ("CMHB","8535901","Cape May Harbor",2),("BIDW","8536581","Bidwell Creek (Reeds Beach)",2),("BIVL","8535055","Bivalve (Maurice River)",2),
        ("FORT","8536931","Fortescue",2),("GRWC","8537374","Greenwich (Cohansey River)",2),("SALM","8537979","Salem",3),
        ("PAUL","8538512","Paulsboro",3),("TREN","8539993","Trenton",3)],
   BBOX=(-75.65,-73.85,38.85,41.05),CLIP=("NJ",),NEAR=("NJ","NY","PA","DE"),LABEL_WEST=-74.75),
 "ny":dict(abbr="NY",name="New York",COAST="New York's tidal shores",SPAN="around New York City, Long Island and the Hudson River",
   INTRO="It follows the NOAA water level gauges around New York's tidal waters: The Battery and Sandy Hook for New York Harbor, Kings Point, Bridgeport and New London across Long Island Sound, Montauk for the East End, and Turkey Point on the Hudson.",
   REG=["New York City and Harbor","Long Island Sound","South Shore and East End","Hudson River"],REGS=["NYC","LIS","SSE","HUD"],
   GAUGES=[("BATT",0),("SDHK",0),("KNGP",1),("BRGP",1),("NLON",1),("MTK",2),("TKPT",3)],
   SUB=[("FLSH","8517251","Flushing Bay (Worlds Fair Marina)",0),("CONY","8517741","Coney Island",0),("SHPB","8517756","Sheepshead Bay",0),
        ("JFK","8516999","Jamaica Bay (JFK Airport)",0),("CANR","8517381","Canarsie",0),("STGR","8519112","St. George, Staten Island",0),("GKIL","8519436","Great Kills Harbor",0),
        ("NROC","8518490","New Rochelle",1),("RYE","8518091","Rye Beach",1),("PWSH","8516761","Port Washington",1),("GLCV","8516614","Glen Cove",1),
        ("OYBY","8516201","Oyster Bay",1),("NRPT","8515586","Northport",1),("PJEF","8514560","Port Jefferson",1),("MATT","8512668","Mattituck Inlet",1),
        ("GRNP","8511907","Greenport",2),("ORNT","8511671","Orient",2),("SAGH","8511629","Sag Harbor",2),("FISH","8510719","Fishers Island",2),
        ("MTKH","8510502","Montauk Harbor",2),("SHYC","8512769","Shinnecock Bay (Hampton Bays)",2),("MORI","8513388","Moriches Bay",2),
        ("PATC","8514322","Patchogue",2),("BAYS","8515102","Bay Shore",2),("BABY","8515421","Babylon",2),("AMTY","8515864","Amityville",2),
        ("FREE","8516411","Freeport",2),("PTLK","8516402","Point Lookout",2),("LBCH","8516601","Long Beach (bay side)",2),
        ("TARR","8518919","Tarrytown",3),("HAVR","8518924","Haverstraw",3),("NEWB","8518935","Newburgh",3),("POUG","8518945","Poughkeepsie",3),
        ("KING","8518993","Kingston",3),("HUDS","8518974","Hudson",3),("ALBY","8518995","Albany",3)],
   BBOX=(-74.35,-71.75,40.45,42.80),CLIP=("NY",),NEAR=("NY","NJ","CT","RI","MA","VT","PA"),LABEL_WEST=-73.6),
 "ct":dict(abbr="CT",name="Connecticut",COAST="the Connecticut shore",SPAN="along the Connecticut shore of Long Island Sound, from Greenwich to Stonington",
   INTRO="It follows the NOAA water level gauges along Long Island Sound: Kings Point for Greenwich and the western Sound, Bridgeport, New Haven, and New London for the eastern shore and the lower Connecticut River.",
   REG=["Western Connecticut","Central Connecticut","Eastern Connecticut and the Connecticut River"],REGS=["W","C","E"],
   GAUGES=[("KNGP",0),("BRGP",0),("NHVN",1),("NLON",2)],
   SUB=[("COSC","8469549","Greenwich (Cos Cob Harbor)",0),("STAM","8469198","Stamford",0),("SNWK","8468448","South Norwalk",0),("WSTP","8468191","Westport (Saugatuck River)",0),
        ("SPRT","8467726","Southport (Fairfield)",0),("MILF","8466442","Milford Harbor",1),("BRAN","8465233","Branford",1),("GUIL","8464445","Guilford Harbor",1),
        ("MADI","8464041","Madison",1),("CLIN","8463701","Clinton Harbor",1),("WBRK","8463409","Westbrook",2),("SAYB","8462752","Old Saybrook (Saybrook Point)",2),
        ("ESSX","8462925","Essex (Connecticut River)",2),("MIDL","8464336","Middletown (Connecticut River)",2),("HART","8464464","Hartford (Connecticut River)",2),
        ("NIAN","8461925","Niantic",2),("MYST","8460751","Mystic",2),("NORW","8461392","Norwich",2)],
   BBOX=(-73.85,-71.70,40.75,42.10),CLIP=("CT",),NEAR=("CT","NY","RI","MA"),LABEL_WEST=-72.9),
}
C=STATES[STATE]; ABBR=C["abbr"]; NAME=C["name"]
LON0,LON1,LAT0,LAT1=C["BBOX"]

# Local flood levels (ft MLLW), used wherever NWS lists no action level or it cannot work as a King line. Filled from freqmatch.py.
# Sewells-matched frequency (freqmatch.py, 2026-11-30), rounded to 0.1 ft. NWS lists no action level at any of these except The Battery,
# where action (7.0 = minor) sits above every 2019-2027 predicted high once the offset is added (0 King days a year). Lewes and Delaware City
# match the Maryland 2027 calendar. Kings Point (action 9.5) and Ocean City Inlet (action 3.5) use the NWS action level.
LOCAL_LEVEL={"BATT":6.6,"SDHK":6.7,"ACYN":6.0,"CMAY":6.7,"SHJS":8.0,"MRCH":7.7,"PHIL":8.2,"BURL":9.3,"NWBD":10.0,
             "BRGP":8.7,"NHVN":8.3,"NLON":4.2,"MTK":3.7,"TKPT":5.6,"LEWE":6.0,"DELC":7.5}
# Derek 2026-11-30: where the Sewells-matched level came out above the NWS minor flood level, use NWS minor instead
# (Sandy Hook 6.9->6.7, Atlantic City 6.2->6.0, Cape May 7.2->6.7, Marcus Hook 7.8->7.7, Burlington 9.4->9.3, Bridgeport 9.0->8.7, Lewes 6.2->6.0).
MINOR_USED={"SDHK","ACYN","CMAY","MRCH","BURL","BRGP","LEWE"}

# Hand-picked ties (subties.py otherwise picks by fit scatter + distance): Haverstraw's predicted highs track Kings Point, The Battery and
# Turkey Point about equally loosely (0.23-0.25 ft); it sits on the lower Hudson, which NOAA references to The Battery.
TIE_OVERRIDE={"HAVR":"BATT"}
