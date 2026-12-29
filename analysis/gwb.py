# GWB recovery for the detection runs (Table 5, Fig 6): SD Bayes factor, median + 90% interval,
# mode, 95% UL. Block bootstrap errors on BF and UL. Mask runs done with and without the mask.
import json
import os

import emcee
import numpy as np

from config import OUT_DIR
from analysis.common import (F_EM, BROAD, BURN_DIRECT, read_quickcw, read_enterprise,
                             mask_indices)

A_MIN, A_MAX = -18.0, -11.0
THIN = 10       # full QuickCW chains are thinned by 10 here


def bayes_factor(x, ntol=200):
    """Prior over posterior density at the floor of the prior, averaged over
    the windows of the Enterprise calculator that hold at least ntol samples."""
    d = np.linspace(0.01, 0.1, 100)
    n = np.searchsorted(np.sort(x[x < A_MIN + 0.1]), A_MIN + d)
    keep = n >= ntol
    if not keep.any():
        return float("nan")
    return float(np.mean((1 / (A_MAX - A_MIN)) / (n[keep] / len(x) / d[keep])))


def bootstrap(x, tau, nboot):
    rng = np.random.default_rng(11)
    L = max(int(20 * tau), 1)
    nb = max(len(x) // L, 1)
    starts = np.arange(nb) * L
    bf, ul = [], []
    for _ in range(nboot):
        idx = (starts[rng.integers(0, nb, nb)][:, None] + np.arange(L)).ravel()
        xs = x[idx[idx < len(x)]]
        bf.append(bayes_factor(xs))
        ul.append(np.quantile(xs, 0.95))
    return float(np.nanstd(bf)), float(np.std(ul))


def summary(x, nboot):
    tau = float(emcee.autocorr.integrated_time(x, quiet=True)[0])
    bf_err, ul_err = bootstrap(x, tau, nboot)
    hist, edges = np.histogram(x, np.arange(A_MIN, A_MAX + 0.05, 0.1))
    k = hist.argmax()
    return {"n": len(x), "tau": tau, "B": bayes_factor(x), "B_err": bf_err,
            "q05_50_95": [float(v) for v in np.quantile(x, [0.05, 0.5, 0.95])],
            "UL_err": ul_err, "mode": float(0.5 * (edges[k] + edges[k + 1]))}


out = {}

for run in ("A", "B", "E", "F"):
    c = read_quickcw(run, ["0_log10_fgw", "0_log10_h", "0_log10_mc", "gwb_log10_A"])
    logf = c["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
    idx = mask_indices(c["0_log10_mc"], c["0_log10_h"], logf)
    a = c["gwb_log10_A"]
    out[run] = summary(a[idx], 300)
    out[run + "_no_mask"] = summary(a[::THIN], 100)
    print(run, out[run], out[run + "_no_mask"], flush=True)
    del c, a

for run in ("I", "J"):
    out[run] = summary(read_enterprise(run, ["crn_log10_A"])["crn_log10_A"], 300)
    print(run, out[run], flush=True)

for run in ("M", "N"):
    a = read_quickcw(run, ["gwb_log10_A"], burn=BURN_DIRECT)["gwb_log10_A"]
    out[run] = summary(a[::THIN], 100)
    print(run, out[run], flush=True)
    del a

with open(os.path.join(OUT_DIR, "gwb.json"), "w") as f:
    json.dump(out, f, indent=1)
