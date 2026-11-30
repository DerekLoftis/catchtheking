# NOAA tide prediction stations added to the Florida calendar as "predicted only" (no water level sensor, so they cannot be scored).
# Chosen by hand from NOAA's 586 Florida prediction stations with three tests (Derek / coordinator rule 2026-11-30):
#   1. a coastal community 20+ km from the nearest scored gauge, or in a different water body,
#   2. its predicted tide differs materially from that gauge (high-tide height ratio off by 25%+ or timing by 1 h+),
#   3. one station per community.
# code, NOS id, short name, region, time zone, how NOAA predicts it
from stations import ET,CT
SUB = [
 ("STAU","8720576","St. Augustine (city dock)","Northeast Florida",ET),
 ("PONC","8721138","Ponce Inlet (Halifax River, Daytona)","East Central Florida",ET),
 ("MELB","8721843","Melbourne Causeway (Indian River Lagoon)","East Central Florida",ET),
 ("FTPR","8722213","Fort Pierce Inlet (Binney Dock)","East Central Florida",ET),
 ("STUA","8722357","Stuart (St. Lucie River)","East Central Florida",ET),
 ("KLGO","8723689","Key Largo (Rock Harbor)","Florida Keys",ET),
 ("ISLA","8723808","Islamorada (Florida Bay side)","Florida Keys",ET),
 ("CHOK","8724919","Chokoloskee (Everglades City)","Southwest Florida",ET),
 ("FMBH","8725366","Fort Myers Beach (Matanzas Pass)","Southwest Florida",ET),
 ("PGOR","8725744","Punta Gorda (Charlotte Harbor)","Southwest Florida",ET),
 ("SRQB","8726083","Sarasota (Sarasota Bay)","Tampa Bay",ET),
 ("TARP","8726905","Tarpon Springs (Anclote River)","Tampa Bay",ET),
 ("CRYS","8727333","Crystal River (Mangrove Point, Crystal Bay)","Big Bend",ET),
 ("STMK","8728142","St. Marks (St. Marks River)","Big Bend",ET),
 ("CARR","8728464","Carrabelle (Carrabelle River)","Big Bend",ET),
 ("PSJO","8728912","Port St. Joe (St. Joseph Bay)","Panhandle",ET),
 ("DEST","8729511","Destin (East Pass)","Panhandle",CT),
]
