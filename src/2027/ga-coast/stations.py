# Georgia full-coast 2027 calendar, Tybee to St. Marys.
# (code, NWPS lid with NWS flood levels or None, NOAA id, name, county/region, kind, level tie)
# kind "gauge" = NOAA water level gauge (measured water; the calendar is scored here).
# kind "pred"  = NOAA tide prediction station only (no sensor): "predicted only" on the calendar.
# Prediction-only stations kept where NOAA timing or range differs materially from the nearest gauge (2019-2027 paired highs):
#   Savannah +44 min / +1.2 ft vs Fort Pulaski; Sunbury +45 min / +0.5 ft; Hudson Creek +37 min / +0.4 ft (NWS levels);
#   Darien +68 min / +0.5 ft; St. Simons (NWS levels); Brunswick +24 min / +0.6 ft vs St. Simons (NWS levels); St. Marys -0.6 ft vs Kings Bay.
# Left out as near copies of a kept station: Tybee Light (-10 min, -0.1 ft vs Fort Pulaski), Old Tower Sapelo (+15 min, -0.1 ft),
#   Jekyll Island Marina (= St. Simons +0.1 ft), Sea Camp Cumberland (= Kings Bay -0.1 ft); Richmond Hill (poor fit, 0.28 ft scatter).
# level tie: ("nws", lid, datum) = NWS flood levels at that point; ("ref", code) = carried from a gauge by NOAA's height relation.
ST = [
 ("FTPU","FPKG1","8670870","Fort Pulaski, Tybee Island","Chatham","gauge",("nws","FPKG1","MLLW")),
 ("SAVH",None,"8670681","Savannah, downtown","Chatham","pred",("ref","FTPU")),
 ("SUNB",None,"8672875","Sunbury, Medway River","Liberty","pred",("ref","FTPU")),
 ("HUDS","MERG1","8675245","Meridian, Sapelo ferry dock","McIntosh","pred",("nws","MERG1","MLLW")),
 ("DARN",None,"8675779","Darien","McIntosh","pred",("ref","FTPU")),
 ("STSI","BRNG1","8677344","St. Simons Island","Glynn","pred",("nws","BRNG1","MHHW")),
 ("BRUN","SBNG1","8677406","Brunswick","Glynn","pred",("nws","SBNG1","NAVD88")),
 ("KBAY","KBMG1","8679598","Kings Bay","Camden","gauge",("nws","KBMG1","MHHW")),
 ("STMR",None,"8679964","St. Marys","Camden","pred",("ref","KBAY")),
 ("FRDB","FRDF1","8720030","Fernandina Beach FL","Camden","gauge",("nws","FRDF1","MHHW")),
]
# Measured surge (observed minus predicted daily high) borrowed by prediction-only stations: blend of Fort Pulaski and
# Fernandina Beach, weighted by latitude between them (Kings Bay's record starts Sept 2022, too short for 2019-2026).
NORTH,SOUTH="FTPU","FRDB"
# Brunswick NWS levels are in NAVD88. MHHW at Howe Street Pier in NAVD88 = MHHW-MSL there (3.71 ft, NOAA 1983-2001)
# + MSL-NAVD88 at St. Simons (-0.66 ft, NOAA): 3.05 ft. Approximate (no NOAA NAVD88 tie at Howe Street).
BRUN_MHHW_NAVD=3.05
