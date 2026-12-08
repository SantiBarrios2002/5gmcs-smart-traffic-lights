"""Shared parameters for every script in this repository.

Every value has a status:
  SPEC  = taken from a standard or regulation (reference given)
  DATA  = measured or calculated by the team from public data
  ASSUM = our engineering assumption, to be justified or changed

Change values here, not inside the scripts.
"""

# ---------------------------------------------------------------- physics
K_T_DBM_HZ = -174.0          # SPEC thermal noise density at 290 K, dBm/Hz
C = 299_792_458.0            # m/s

# ---------------------------------------------------------------- corridor (Carrer Balmes)
N_JUNCTIONS = 11             # DATA team map measurement
CORRIDOR_M = 1281.0          # DATA sum of inter-junction distances
BLOCK_PITCH_M = 133.0        # DATA ~113 m Eixample block + ~20 m street
JUNCTION_GAPS_M = [141, 155, 117, 140, 133, 140, 133, 140, 140, 42]  # DATA, south to north

# ---------------------------------------------------------------- PC5 sidelink at 5.9 GHz (band n47)
PC5 = dict(
    fc_ghz=5.9,              # SPEC 5875-5925 MHz ITS band
    channel_mhz=20.0,        # ASSUM one 20 MHz channel (report section 4.3)
    scs_khz=30.0,            # ASSUM NR sidelink numerology 1
    n_prb=51,                # SPEC 20 MHz at 30 kHz SCS -> 51 PRB (TS 38.101-1 Table 5.3.2-1)
    subchannel_prb=10,       # ASSUM sidelink subchannel size (allowed: 10,12,15,20,25,50,75,100)
    slot_ms=0.5,             # SPEC numerology 1
    data_re_per_prb=108,     # ASSUM 12 subcarriers x ~9 usable symbols after AGC, guard, DMRS, PSCCH
    ue_tx_dbm=23.0,          # SPEC UE power class 3
    rsu_eirp_dbm=33.0,       # SPEC max mean EIRP in the 5.9 GHz ITS band (Decision 2008/671/EC, 2020/1426)
    ue_ant_dbi=3.0,          # ASSUM roof antenna
    rsu_ant_dbi=5.0,         # ASSUM
    misc_loss_db=3.0,        # ASSUM cable + body/vehicle loss
    ue_nf_db=9.0,            # ASSUM typical UE noise figure (3GPP evaluation value)
    rsu_nf_db=7.0,           # ASSUM RSU slightly better than a handset
    h_ue_m=1.5,              # SPEC vehicle antenna height used in TR 37.885
    h_rsu_m=5.0,             # ASSUM RSU on a traffic-light mast arm
    interference_margin_db=3.0,  # ASSUM co-channel interference at moderate load
)

# ---------------------------------------------------------------- Uu on n78 (3.5 GHz)
UU = dict(
    fc_ghz=3.5,              # SPEC band n78
    carrier_mhz=100.0,       # ASSUM generic carrier (Santi: generic, not a named operator)
    scs_khz=30.0,            # SPEC numerology 1
    n_prb=273,               # SPEC 100 MHz at 30 kHz SCS (TS 38.101-1)
    ul_fraction=0.2,         # SPEC/ASSUM DDDSU pattern: 1 of 5 slots is uplink (S slot ignored)
    dl_fraction=0.7,         # ASSUM 3 D slots + part of S
    gnb_tx_dbm=37.0,         # ASSUM small cell, 5 W over the carrier
    gnb_ant_dbi=6.0,         # ASSUM small-cell panel
    gnb_nf_db=5.0,           # ASSUM 3GPP evaluation value for BS
    ue_tx_dbm=23.0,          # SPEC power class 3
    ue_ant_dbi=0.0,          # ASSUM
    ue_nf_db=9.0,            # ASSUM
    misc_loss_db=3.0,        # ASSUM
    h_gnb_m=8.0,             # ASSUM small cell on a lamp or traffic-light pole
    h_ue_m=1.5,              # vehicle / pedestrian
    interference_margin_db=3.0,  # ASSUM
)

# ---------------------------------------------------------------- link quality model
# Attenuated Shannon bound (Mogensen et al., VTC 2007, fitted to LTE link curves):
#   SE = ALPHA * log2(1 + SNR), floored at SNR_MIN and capped at SE_MAX.
ALPHA = 0.6
SNR_MIN_DB = -10.0
SE_MAX = 4.4 * 1.5           # ASSUM NR with 256QAM is ~1.5x the LTE cap
EDGE_RELIABILITY = 0.90      # ASSUM 90% of positions at the edge get the link (shadowing margin)

# ---------------------------------------------------------------- V2X messages
MSG_BYTES = 300              # SPEC upper end of periodic message size, TS 22.185 R-5.2.2-001
SECURITY_BYTES = 100         # ASSUM signature + certificate digest (ETSI TS 103 097), ~100 B
MSG_RATE_MAX_HZ = 10         # SPEC TS 22.185 R-5.2.3-001
MSG_RATE_MIN_HZ = 1          # SPEC ETSI CAM minimum generation rate (EN 302 637-2)
REQUIRED_RANGE_S = 4.0       # SPEC TS 22.185 R-5.2.4-001 (driver response time)
URBAN_SPEED_KMH = 50.0
