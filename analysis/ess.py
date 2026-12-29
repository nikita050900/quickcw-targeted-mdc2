# ESS and time per effective sample, Table 8.
# N_E = N/tau_max over the CW and GWB params (after burn-in where there is one).
# For the masked runs N_E,mask comes from a block bootstrap of the mean, worst of Mc and A_GWB.
import json
import os

import numpy as np

from config import OUT_DIR, T_WALL
from analysis.common import (F_EM, BROAD, BURN_DIRECT, par_names, read_quickcw,
                             read_enterprise, mask_indices, autocorr_time, block_bootstrap)

CW = ("cos_gwtheta", "gwphi", "cos_inc", "phase0", "psi", "log10_fgw", "log10_h",
      "log10_mc", "log10_dist")


def wanted(name):
    return name.startswith("0_") or "gwb" in name or name in CW


def taus_of(cols):
    taus = {}
    for name, x in cols.items():
        if np.all(x == x[0]):
            continue
        taus[name] = autocorr_time(x)
    return taus


out = {}
for run in "ABCDEFGHIJKLMN":
    names = [n for n in par_names(run) if wanted(n)]
    if run in "GHIJ":
        cols = read_enterprise(run, names)
    else:
        cols = read_quickcw(run, names, burn=BURN_DIRECT if run in "KLMN" else 0)
    N = len(next(iter(cols.values())))
    taus = taus_of(cols)
    tau = max(taus.values())
    r = {"N": N, "tau": taus, "tau_max": tau, "N_E": N / tau, "t_eff": T_WALL[run] / (N / tau)}

    if run in "ABCDEF":
        logf = cols["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
        idx = mask_indices(cols["0_log10_mc"], cols["0_log10_h"], logf)
        rng = np.random.default_rng(11)
        ne = []
        for p in ("0_log10_mc", "gwb_log10_A"):
            v = cols[p][idx]
            _, se, _ = block_bootstrap(v, idx, 20 * taus[p], np.mean, rng)
            ne.append((v.std(ddof=1) / se)**2)
        r.update(N_mask=int(idx.size), N_E_mask=min(ne), t_eff_mask=T_WALL[run] / min(ne))

    out[run] = r
    print(run, {k: v for k, v in r.items() if k != "tau"}, flush=True)
    print("   tau", {k: round(v) for k, v in taus.items()}, flush=True)
    del cols
    with open(os.path.join(OUT_DIR, "ess.json"), "w") as f:
        json.dump(out, f, indent=1)
