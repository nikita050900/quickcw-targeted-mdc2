# eta_tol sweep (Figs 2 and 5). Run D: 95% UL on Mc vs eta_tol with block bootstrap errors.
# Runs E, F: quantiles of log10 Mc vs eta_tol. Mask is reapplied to the stored chain each time.
import json
import os

import numpy as np

from config import OUT_DIR
from analysis.common import (D_EM, F_EM, MC_MAX, BROAD, read_quickcw, log10_dl,
                             autocorr_time, q95, block_bootstrap)

# tolerances in %
TOL_UL = [0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100, 200, 300, 500] + list(range(1000, 10001, 1000))
TOL_MC = [0.5, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70] + list(range(100, 1001, 100)) + list(range(2000, 10001, 1000))
QS = [0.05, 0.16, 0.5, 0.84, 0.95]

out = {}

c = read_quickcw("D", ["0_log10_h", "0_log10_mc"])
mc, h = c["0_log10_mc"], c["0_log10_h"]
keep = mc <= MC_MAX          # prior bound of Table 1
pos = np.flatnonzero(keep)
mc, h = mc[keep], h[keep]
tau = autocorr_time(c["0_log10_mc"])
dl = 10**log10_dl(mc, h, np.log10(F_EM))
rng = np.random.default_rng(11)
rows = []
for t in TOL_UL:
    m = np.abs(dl - D_EM) < 0.01 * t * D_EM
    ul, err, nblocks = block_bootstrap(mc[m], pos[m], 20 * tau, q95, rng)
    rows.append({"ntol": t, "N_mask": int(m.sum()), "UL": ul, "UL_err": err})
    print("D", rows[-1], flush=True)
out["D"] = rows
del c, mc, h, dl

for run in ("F", "E"):
    c = read_quickcw(run, ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
    mc = c["0_log10_mc"]
    logf = c["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
    dl = 10**log10_dl(mc, c["0_log10_h"], logf)
    rows = []
    for t in TOL_MC:
        v = mc[np.abs(dl - D_EM) < 0.01 * t * D_EM]
        rows.append({"ntol": t, "N_mask": int(v.size), "q": [float(x) for x in np.quantile(v, QS)]})
        print(run, rows[-1], flush=True)
    out[run] = rows
    del c, mc, dl

with open(os.path.join(OUT_DIR, "ntol_sweep.json"), "w") as f:
    json.dump(out, f, indent=1)
