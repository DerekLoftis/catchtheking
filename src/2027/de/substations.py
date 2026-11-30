# NOAA tide prediction stations offered to the calendar as "predicted only" (no water level sensor, so they cannot be scored).
# Candidates (cfg.py) were chosen by hand from NOAA's prediction stations in the state: one per coastal community or water body
# not served by a scored gauge. subties.py keeps a candidate only if its tide differs materially from its tie gauge
# (King height off by 0.25 ft or more, or high tide 1 h or more earlier/later) and a gauge tracks it within 0.25 ft.
# code, NOS id, short name, region, time zone
from cfg import C,ET
SUB=[(k,nos,name,C["REG"][r],ET) for k,nos,name,r in C["SUB"]]
