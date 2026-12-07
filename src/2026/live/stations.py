"""Gauges, weather sources, high-water marks and calendar shading for the live 2026 VA and NC calendars."""
import datetime as dt

# code: (NOAA id, name, state calendar, ASOS stations for rain in priority order, wind fill-in chain)
# Wind fill-in: gauges with no or patchy anemometer borrow the next source's hourly wind ("ASOS:xxx" = IEM hourly).
GAUGES = {
    "SWPT": ("8638610", "Sewells Point", "va", ["NGU", "ORF"], ["ASOS:NGU", "MNPT", "CBBT"]),
    "MNPT": ("8639348", "Money Point", "va", ["CPK", "ORF"], ["CBBT"]),
    "CBBT": ("8638901", "CBBT Chesapeake Channel", "va", ["ORF", "NTU"], ["KIPT", "MNPT"]),
    "YRCG": ("8637689", "Yorktown", "va", ["PHF", "FAF"], ["WMPT", "CBBT"]),
    "WMPT": ("8636580", "Windmill Point", "va", ["W75", "XSA", "FYJ", "PHF"], ["ASOS:W75", "LEWI", "YRCG"]),
    "LEWI": ("8635750", "Lewisetta", "va", ["NUI", "NHK"], ["WMPT", "SLIM"]),
    "DAHL": ("8635027", "Dahlgren", "va", ["NYG", "EZF", "2W6"], ["WADC", "LEWI"]),
    "WADC": ("8594900", "Washington DC", "va", ["DCA"], ["DAHL"]),
    "KIPT": ("8632200", "Kiptopeke", "va", ["ORF", "LFI"], ["CBBT"]),
    "WACH": ("8631044", "Wachapreague", "va", ["MFV", "WAL"], ["KIPT"]),
    "BISH": ("8571421", "Bishops Head MD", "va", ["NHK", "CGE", "TGI"], ["SLIM"]),
    "SLIM": ("8577330", "Solomons Island MD", "va", ["NHK", "2W6"], ["BISH", "LEWI"]),
    "BFT": ("8656483", "Beaufort (Duke Marine Lab)", "nc", ["MRH", "NKT"], ["HATT", "WILM"]),
    "DUCK": ("8651370", "Duck", "nc", ["FFA", "MQI"], ["ORIN"]),
    "ORIN": ("8652587", "Oregon Inlet Marina", "nc", ["MQI", "FFA"], ["DUCK"]),
    "HATT": ("8654467", "USCG Hatteras", "nc", ["HSE"], ["ORIN"]),
    "WRBB": ("8658163", "Wrightsville Beach", "nc", ["ILM"], ["WILM"]),
    "WILM": ("8658120", "Wilmington", "nc", ["ILM"], ["ASOS:ILM", "WRBB"]),
    # Georgia: the 2026 Skidaway Island page is graded at Fort Pulaski, the only NOAA water level gauge near Skidaway.
    "FTPU": ("8670870", "Fort Pulaski", "ga", ["SAV"], ["ASOS:SAV"]),
}
ASOS_NET = {"NGU": "VA", "ORF": "VA", "NHK": "MD", "CGE": "MD", "TGI": "VA", "NTU": "VA", "NYG": "VA", "EZF": "VA", "2W6": "MD",
            "LFI": "VA", "NUI": "MD", "CPK": "VA", "MFV": "VA", "WAL": "VA", "DCA": "VA", "W75": "VA", "XSA": "VA", "FYJ": "VA",
            "PHF": "VA", "FAF": "VA", "SAV": "GA", "MRH": "NC", "NKT": "NC", "FFA": "NC", "MQI": "NC", "HSE": "NC", "ILM": "NC"}
REGION = {"SWPT": "Hampton Roads", "MNPT": "Hampton Roads", "CBBT": "Hampton Roads", "YRCG": "Middle Peninsula",
          "WMPT": "Middle Peninsula", "LEWI": "Northern Neck & Potomac", "DAHL": "Northern Neck & Potomac",
          "WADC": "Northern Neck & Potomac", "KIPT": "Eastern Shore", "WACH": "Eastern Shore", "BISH": "Eastern Shore",
          "SLIM": "Western Shore MD", "BFT": "Southern Outer Banks & Crystal Coast", "DUCK": "Northern Outer Banks",
          "ORIN": "Northern Outer Banks", "HATT": "Hatteras Island", "WRBB": "Cape Fear", "WILM": "Cape Fear",
          "FTPU": "Skidaway Island & Savannah"}

# High water (ft MLLW) used in every earlier grading: the gauge's observed daily max is at or above this on the same
# share of days as the design gauge's prediction reaches the static calendar's trigger (VA: Sewells >= 3.0 ft, 19.86%
# of days 2019-2026; NC: Beaufort >= 3.8 ft, 26.64% of days 2017-2026). Frozen at the 2026-11-29 rescoring values.
HIGH_WATER = {"SWPT": 3.83, "BISH": 3.04, "CBBT": 3.98, "DAHL": 3.03, "KIPT": 3.91, "LEWI": 2.65, "MNPT": 4.24, "WACH": 5.61,
              "WADC": 4.17, "WMPT": 2.49, "YRCG": 3.63, "SLIM": 2.52, "BFT": 4.45, "DUCK": 4.62, "ORIN": 2.0, "HATT": 1.41,
              "WRBB": 5.5, "WILM": 5.58,
              # GA: not frequency-matched. The Skidaway page grades its original calendar against the NWS action level at
              # Fort Pulaski (9.2 ft) in these "fm" columns, and its 10.5 ft version (10.5 ft at Isle of Hope = 9.39 ft at Fort Pulaski)
              # against that level in the "L" columns.
              "FTPU": 9.2}

# Weather rules (same as calendar_rescoring_weather/code/score.py)
WIND_KT = 15 / 1.15078      # 15 mph sustained (highest 3-h mean in the 24 h up to the peak)
RAIN_IN = 0.5               # day + previous day
W_OFF = -0.20               # wind-expected set-down that excuses a commission
W_ON = 0.20                 # wind-expected set-up needed to blame a miss on wind (directional rule)


def _days(y, spec):
    out = []
    for s in spec.split(","):
        a, b = (s.strip().split("-") + [None])[:2]
        m1, d1 = map(int, a.split("/"))
        if b is None:
            m2, d2 = m1, d1
        elif "/" in b:
            m2, d2 = map(int, b.split("/"))
        else:
            m2, d2 = m1, int(b)
        x = dt.date(y, m1, d1)
        while x <= dt.date(y, m2, d2):
            out.append(x)
            x += dt.timedelta(1)
    return out


# Published static 2026 calendars, transcribed from the PDFs (checked by eye against both on 2026-11-30).
# VA: King = Sewells Point predicted > 3.5 ft MLLW, Amplified 3.0-3.5 ft (one shading for the whole state).
# NC: King Tide (orange) and "Expected Higher & Lower Water Events" (blue), keyed to Beaufort Duke Marine Lab.
STATIC_2026 = {
    "va": dict(K="5/15-19,6/12-17,7/12-15,9/26-30,10/1-13,10/25-31,11/22-28",
               A="4/16-21,5/13-14,5/20-21,7/10-11,7/16-17,8/9-14,9/2-12,9/24-25,10/14-15,11/6-12,12/21-26"),
    "nc": dict(K="4/17-19,5/15-21,6/13-16,7/12-15,8/10-13,10/25-31,11/23-27,12/24-25",
               A="4/16,4/20-21,5/14,6/12,6/17,7/11,7/16,8/8-9,8/14,9/1-15,9/25-30,10/1-14,10/24,11/1,11/6-11,11/22,11/28,12/22-23,12/26"),
}


def static_tiers(state):
    if state == "ga":   # computed, not transcribed: config/ga_static_2026.json (setup/ga_2026.py)
        import json, pathlib
        g = json.loads((pathlib.Path(__file__).resolve().parent / "config" / "ga_static_2026.json").read_text())
        return dict(g["tiers"])
    t = {}
    for k, v in (("A", 1), ("K", 2)):
        for d in _days(2026, STATIC_2026[state][k]):
            t[d.isoformat()] = v
    return t


CTK_DAYS = {"va": ["2026-10-09", "2026-10-10", "2026-10-11"], "nc": [], "ga": []}
