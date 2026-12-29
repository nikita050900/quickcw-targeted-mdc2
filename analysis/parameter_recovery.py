# median and 90% interval of the CW params for the detection runs on G2D2 (Sec 5.2)
import json
import os

import numpy as np

from config import OUT_DIR
from analysis.common import (D_EM, F_EM, BROAD, BURN_DIRECT, read_quickcw, read_enterprise,
                             mask_indices, log10_h0)


def interval(x):
    return [float(v) for v in np.quantile(x, [0.05, 0.5, 0.95])]


out = {}
for run in ("E", "F", "I", "J", "M", "N"):
    if run in "EF":
        c = read_quickcw(run, ["0_cos_inc", "0_log10_fgw", "0_log10_h", "0_log10_mc"])
        logf = c["0_log10_fgw"] if run in BROAD else np.full(len(c["0_log10_mc"]), np.log10(F_EM))
        idx = mask_indices(c["0_log10_mc"], c["0_log10_h"], logf)
        mc, h, cosi, logf = c["0_log10_mc"][idx], c["0_log10_h"][idx], c["0_cos_inc"][idx], logf[idx]
    elif run in "IJ":
        c = read_enterprise(run, ["cos_inc", "log10_fgw", "log10_mc"])
        mc, cosi = c["log10_mc"], c["cos_inc"]
        logf = c["log10_fgw"] if run in BROAD else np.full(len(mc), np.log10(F_EM))
        h = log10_h0(mc, logf, np.log10(D_EM))
    else:
        c = read_quickcw(run, ["0_cos_inc", "0_log10_dist", "0_log10_fgw", "0_log10_mc"], burn=BURN_DIRECT)
        mc, cosi = c["0_log10_mc"], c["0_cos_inc"]
        logf = c["0_log10_fgw"] if run in BROAD else np.full(len(mc), np.log10(F_EM))
        h = log10_h0(mc, logf, c["0_log10_dist"])
    out[run] = {"log10_mc": interval(mc), "log10_h0": interval(h), "cos_inc": interval(cosi)}
    if run in BROAD:
        out[run]["fgw_nHz"] = interval(10**logf * 1e9)
    print(run, out[run], flush=True)
    del c

with open(os.path.join(OUT_DIR, "parameter_recovery.json"), "w") as f:
    json.dump(out, f, indent=1)
