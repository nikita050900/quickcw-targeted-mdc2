# 95% UL on Mc and h0 from the GWB-only runs (Table 6).
# C, D: masked samples + block bootstrap. G, H, K, L, L10: full chain, Eq 5 with N/tau.
import json
import os

import numpy as np

from config import OUT_DIR
from analysis.common import (D_EM, F_EM, MC_MAX, BROAD, BURN_DIRECT, read_quickcw,
                             read_enterprise, mask_indices, autocorr_time, q95,
                             block_bootstrap, limit_with_binomial_error, log10_h0)

out = {}

# QuickCW mask
for run in ("D", "C"):
    c = read_quickcw(run, ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
    mc, h = c["0_log10_mc"], c["0_log10_h"]
    logf = c["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
    tau = autocorr_time(mc)
    idx = mask_indices(mc, h, logf)
    rng = np.random.default_rng(11)
    r = {"N": len(mc), "N_mask": int(idx.size), "tau_mc": tau}
    r["mc"] = block_bootstrap(mc[idx], idx, 20 * tau, q95, rng)[:2]
    r["h0"] = block_bootstrap(h[idx], idx, 20 * tau, q95, rng)[:2]
    if run == "D":
        # limit with no distance information, the dotted line of Figure 2
        r["mc_no_mask"] = float(q95(mc[mc <= MC_MAX]))
    out[run] = r
    print(run, r, flush=True)
    del c, mc, h

# Enterprise
for run in ("G", "H"):
    c = read_enterprise(run, ["log10_mc", "log10_fgw"])
    mc = c["log10_mc"]
    logf = c["log10_fgw"] if "log10_fgw" in c else np.full_like(mc, np.log10(F_EM))
    h = log10_h0(mc, logf, np.log10(D_EM))
    tau = autocorr_time(mc)
    n_eff = len(mc) / tau
    out[run] = {"N": len(mc), "tau_mc": tau,
                "mc": limit_with_binomial_error(mc, n_eff),
                "h0": limit_with_binomial_error(h, n_eff)}
    print(run, out[run], flush=True)

# QuickCW direct
for run in ("K", "L", "L10"):
    c = read_quickcw(run, ["0_log10_dist", "0_log10_fgw", "0_log10_mc"], burn=BURN_DIRECT)
    mc = c["0_log10_mc"]
    logf = c["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
    h = log10_h0(mc, logf, c["0_log10_dist"])
    tau = autocorr_time(mc)
    n_eff = len(mc) / tau
    out[run] = {"N": len(mc), "tau_mc": tau,
                "mc": limit_with_binomial_error(mc, n_eff),
                "h0": limit_with_binomial_error(h, n_eff)}
    print(run, out[run], flush=True)
    del c, mc, h

with open(os.path.join(OUT_DIR, "upper_limits.json"), "w") as f:
    json.dump(out, f, indent=1)
