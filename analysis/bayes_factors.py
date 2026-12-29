# Savage-Dickey B10 for the CW (Tables 3 and 4, plus the Run A/B numbers in Sec 5.1).
# Pre-mask: enterprise_extensions bayes_fac on log10 h0. Post-mask: same windows, numerator
# from the masked prior. Enterprise and the direct runs are evaluated at the Mc floor.
# nan = empty lowest bins, reported as infinity in the paper.
import json
import os

import numpy as np
from enterprise_extensions import model_utils

from config import OUT_DIR
from analysis.common import (D_EM, F_EM, TOL, CONST, BROAD, BURN_DIRECT, read_quickcw,
                             read_enterprise, mask_indices)

H_MIN, H_MAX = -18.0, -11.0
WINDOWS = np.linspace(0.01, 0.1, 100)    # same windows as the Enterprise calculator
NTOL = 200                               # fewest samples a window may hold


def masked_prior_mass(mc_lo, mc_hi, logf):
    """Fraction of the masked prior that lies in each window above H_MIN.

    At a given h0 and fGW the mask admits a band of log10 Mc; the masked prior
    density of log10 h0 is the part of that band inside [mc_lo, mc_hi],
    averaged over the fGW prior.
    """
    hg = np.linspace(H_MIN, H_MAX, 70001)
    dens = np.zeros_like(hg)
    for lf in np.atleast_1d(logf):
        lo = 0.6 * (np.log10(D_EM * (1 - TOL)) + hg - (2 / 3) * lf - CONST)
        hi = 0.6 * (np.log10(D_EM * (1 + TOL)) + hg - (2 / 3) * lf - CONST)
        dens += np.clip(hi, mc_lo, mc_hi) - np.clip(lo, mc_lo, mc_hi)
    cum = np.concatenate([[0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(hg))])
    return np.interp(H_MIN + WINDOWS, hg, cum) / cum[-1]


def masked_bayes_factor(h, prior_mass):
    n = np.array([(h <= H_MIN + d).sum() for d in WINDOWS])
    keep = n > NTOL
    if not keep.any():
        return float("nan"), float("nan")
    bf = prior_mass[keep] / (n[keep] / len(h))
    return float(bf.mean()), float(bf.std())


out = {}

# QuickCW mask, detection runs
for run in ("A", "B", "E", "F"):
    c = read_quickcw(run, ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
    mc, h = c["0_log10_mc"], c["0_log10_h"]
    if run in BROAD:
        logf = c["0_log10_fgw"]
        fgrid = np.linspace(logf.min(), logf.max(), 1201)
    else:
        logf = fgrid = np.log10(F_EM)
    idx = mask_indices(mc, h, logf)
    pre = model_utils.bayes_fac(samples=h, logAmax=H_MAX)
    post = masked_bayes_factor(h[idx], masked_prior_mass(mc.min(), mc.max(), fgrid))
    out[run] = {"N_mask": int(idx.size), "pre_mask": [float(v) for v in pre], "post_mask": post}
    print(run, out[run], flush=True)
    del c, mc, h

# Enterprise and QuickCW direct, detection runs
for run in ("I", "J"):
    mc = read_enterprise(run, ["log10_mc"])["log10_mc"]
    out[run] = [float(v) for v in model_utils.bayes_fac(samples=mc, logAmin=7.0, logAmax=10.0)]
    print(run, out[run], flush=True)
for run in ("M", "N"):
    mc = read_quickcw(run, ["0_log10_mc"], burn=BURN_DIRECT)["0_log10_mc"]
    out[run] = [float(v) for v in model_utils.bayes_fac(samples=mc, logAmin=7.03, logAmax=10.0)]
    print(run, out[run], flush=True)
    del mc

with open(os.path.join(OUT_DIR, "bayes_factors.json"), "w") as f:
    json.dump(out, f, indent=1)
