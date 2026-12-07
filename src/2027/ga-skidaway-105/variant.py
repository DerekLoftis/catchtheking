"""Skidaway Island 10.5 ft variant (requested by The Landings Association, 2026-12-06).
The Landings: nuisance flooding begins at about MHHW + 3 ft = 10.5 ft MLLW at Fort Pulaski (MHHW 7.50 ft MLLW, NOAA 1983-2001
epoch; 10.5 ft is also the NWS major flood level there). This calendar keys King and Amplified tides to that level instead of
the NWS action level (9.2 ft). Set FP_LEVEL to try another Fort Pulaski level."""
import os
FP_LEVEL=float(os.environ.get("FP_LEVEL","10.5"))   # ft MLLW at Fort Pulaski
FP_ACTION=9.2; FP_MHHW=7.5
# Amplified: the original drop (0.25 ft below King at the 9.2 ft action level, 1.7 ft above MHHW) scaled by how far the
# new level sits above MHHW (3.0 ft), rounded to 0.05 ft: 0.25 x 3.0/1.7 = 0.44 -> 0.45 ft.
AMP_DROP=round(round(0.25*(FP_LEVEL-FP_MHHW)/(FP_ACTION-FP_MHHW)/0.05)*0.05,2)
SLUG="ga-skidaway-105"; ICS="GA105"
