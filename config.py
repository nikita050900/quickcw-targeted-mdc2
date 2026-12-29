"""Paths and file names used by every script in this repository.

Set the three directories as environment variables, or edit the defaults.

    export MDC2_DATA_DIR=/path/to/pulsar/objects/and/noise/files
    export MDC2_H5_DIR=/path/to/chains
    export MDC2_OUT_DIR=/path/to/write/figures/and/numbers
"""
import os

PROJECT_DIR = os.environ.get("MDC2_PROJECT_DIR", os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("MDC2_DATA_DIR", os.path.join(PROJECT_DIR, "data"))
H5_DIR = os.environ.get("MDC2_H5_DIR", os.path.join(PROJECT_DIR, "chains"))
OUT_DIR = os.environ.get("MDC2_OUT_DIR", os.path.join(PROJECT_DIR, "output"))

for _d in (DATA_DIR, H5_DIR, OUT_DIR):
    os.makedirs(_d, exist_ok=True)

# Chain file of each run in Table 2 of the paper.
# A to F are written by the submit scripts in runs/. G to J are the Enterprise
# chains and K to N the QuickCW direct chains, which come from the codes
# linked in the README. L10 is Run L repeated with a 10 percent dL prior.
CHAINS = {
    "A": "G2D1_broad_detect_4core.h5",
    "B": "G2D1_narrow_detect_4core.h5",
    "C": "G2D1_broad_UL_4core.h5",
    "D": "G2D1_narrow_UL_4core.h5",
    "E": "G2D2_broad_detect_tref_4core.h5",
    "F": "G2D2_narrow_detect_tref_4core.h5",
    "G": "core_single_MDC2_DS1_varyfgw.h5",
    "H": "core_single_MDC2_DS1.h5",
    "I": "G2D2_varyfgw_core_new.h5",
    "J": "G2D2_core_fixed_new.h5",
    "K": "G2D2_broad_UL_loki_100M_lastTOA_4core.h5",
    "L": "G2D2_fixed_UL_loki_100M_lastTOA_ntol_10_4core.h5",
    "M": "G2D2_broad_detect_loki_100M_lastTOA_4core.h5",
    "N": "G2D2_fixed_detect_loki_100M_lastTOA_4core.h5",
    "L10": "G2D1_fixed_UL_loki_100M_lastTOA_ntol_10_15_Jul_2026.h5",
}

# Wall clock run times in seconds (Table 2)
T_WALL = {"A": 34612, "B": 34950, "C": 34860, "D": 34947, "E": 34091, "F": 33744,
          "G": 16656, "H": 19143, "I": 10679, "J": 11784,
          "K": 34701, "L": 35622, "M": 34058, "N": 34305}
