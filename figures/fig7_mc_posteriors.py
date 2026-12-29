# Fig 7: Mc posteriors (linear axis) and 95% ULs for the GWB-only UL runs
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from config import OUT_DIR
from analysis.common import F_EM, BROAD, BURN_DIRECT, read_quickcw, read_enterprise, mask_indices


def mc_samples(run):
    """Mc in solar masses behind the limit of each run."""
    if run in "CD":
        c = read_quickcw(run, ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
        logf = c["0_log10_fgw"] if run in BROAD else np.log10(F_EM)
        return 10**c["0_log10_mc"][mask_indices(c["0_log10_mc"], c["0_log10_h"], logf)]
    if run in "GH":
        return 10**read_enterprise(run, ["log10_mc"])["log10_mc"]
    return 10**read_quickcw(run, ["0_log10_mc"], burn=BURN_DIRECT)["0_log10_mc"]


C_QCW, C_ENT, C_DIRECT = "#B58FCC", "#8FBE6A", "#C77C2E"
style = [(C_QCW, "-", 2.4), (C_ENT, "--", 1.8), (C_DIRECT, ":", 1.8)]
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9.5, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
                     "axes.linewidth": 0.8, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
                     "xtick.major.size": 3.5, "ytick.major.size": 3.5})
bins = np.linspace(0, 10, 51)     # units of 1e9 Msun
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9), sharex=True, sharey=True)
for ax, runs in zip(axes, ("CGK", "DHL")):
    for run, (col, ls, lw) in zip(runs, style):
        x = mc_samples(run) / 1e9
        ax.hist(x, bins=bins, density=True, histtype="stepfilled", color=col, alpha=0.18, lw=0)
        ax.hist(x, bins=bins, density=True, histtype="step", color=col, lw=lw, ls=ls)
        ax.axvline(np.quantile(x, 0.95), color=col, lw=lw, ls=ls)
        del x
    ax.set_xlim(0, 10)
    ax.set_xlabel(r"$\mathcal{M}_c$ [$10^9\,M_\odot$]")
axes[0].set_ylabel("posterior density")
axes[0].set_ylim(0, 0.4)
h = [Line2D([], [], color=C_QCW, lw=2.4, ls="-", label=r"QuickCW$_{\mathrm{mask}}$"),
     Line2D([], [], color=C_ENT, lw=1.8, ls="--", label="Enterprise"),
     Line2D([], [], color=C_DIRECT, lw=1.8, ls=":", label=r"QuickCW$_{\mathrm{direct}}$")]
axes[0].legend(handles=h, loc="upper left", frameon=False, fontsize=8.5, handlelength=2.6)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig7_mc_posteriors.pdf"))
