# per-bin 95% UL on Mc for the broad UL runs C and K (Fig 8), bins of 1/Tspan,
# block bootstrap error per bin
import json
import os

import numpy as np

from config import OUT_DIR
from analysis.common import (BURN_DIRECT, read_quickcw, mask_indices, autocorr_time,
                             q95, block_bootstrap)

DF = 1 / (14.962 * 365.25 * 86400.0)    # 1/Tspan in Hz


def per_bin(logf, mc, pos, block, rng):
    f = 10**logf
    edges = np.arange(f.min(), f.max() + DF, DF)
    k = np.digitize(f, edges) - 1
    rows = []
    for b in range(len(edges) - 1):
        m = k == b
        if m.sum() < 2:
            continue
        ul, err, nblocks = block_bootstrap(mc[m], pos[m], block, q95, rng)
        rows.append({"f_lo": edges[b] * 1e9, "f_hi": edges[b + 1] * 1e9, "n": int(m.sum()),
                     "blocks": nblocks, "UL": ul, "UL_err": err})
    return rows


out = {}

c = read_quickcw("C", ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
tau = autocorr_time(c["0_log10_mc"])
idx = mask_indices(c["0_log10_mc"], c["0_log10_h"], c["0_log10_fgw"])
rng = np.random.default_rng(11)
out["C"] = per_bin(c["0_log10_fgw"][idx], c["0_log10_mc"][idx], idx, 20 * tau, rng)
print("C", len(out["C"]), "bins", flush=True)
del c

# Run K holds every sample, so the bootstrap runs on every 100th one
THIN = 100
c = read_quickcw("K", ["0_log10_fgw", "0_log10_mc"], burn=BURN_DIRECT)
tau = autocorr_time(c["0_log10_mc"])
pos = (BURN_DIRECT + np.arange(len(c["0_log10_mc"])))[::THIN]
mc, logf = c["0_log10_mc"][::THIN], c["0_log10_fgw"][::THIN]
rng = np.random.default_rng(11)
out["K"] = per_bin(logf, mc, pos, 20 * tau, rng)
print("K", len(out["K"]), "bins", flush=True)

with open(os.path.join(OUT_DIR, "freq_segmented.json"), "w") as f:
    json.dump(out, f, indent=1)
