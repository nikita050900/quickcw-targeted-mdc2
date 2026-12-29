# Fig 3: Run D in the (log10 dL, log10 Mc) plane for four tolerances. dashed/dotted lines are
# Eq 2 at the 95% UL on h0 (1% mask) and at the h0 prior floor
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from config import OUT_DIR
from analysis.common import D_EM, F_EM, MC_MAX, CONST, read_quickcw, log10_dl

NTOLS = [0.10, 0.50, 1.00, 10.0]
LOG_H0_MIN = -18.0
XMAX = 7

c = read_quickcw("D", ["0_log10_h", "0_log10_mc"])
keep = c["0_log10_mc"] <= MC_MAX
lmc, lh0 = c["0_log10_mc"][keep], c["0_log10_h"][keep]
ldl = log10_dl(lmc, lh0, np.log10(F_EM))
dl = 10**ldl


def mask(nt):
    return np.abs(dl - D_EM) < nt * D_EM


def mc_at_fixed_h0(ldl_, lh0_):
    """log10 Mc along a line of constant h0 (Equation 2)."""
    return 0.6 * (lh0_ + ldl_ - CONST - (2 / 3) * np.log10(F_EM))


log_h0_ul = np.quantile(lh0[mask(0.01)], 0.95)

plt.rcParams.update({"font.size": 16, "pdf.fonttype": 42, "ps.fonttype": 42})
BAND, LINE = "#B58FCC", "#5E3A80"
xg = np.linspace(-1, XMAX, 400)
fig, axes = plt.subplots(2, 2, figsize=(7.6, 6.2), sharex=True, sharey=True)
for ax, nt in zip(axes.ravel(), NTOLS):
    ax.hexbin(ldl, lmc, gridsize=(160, 60), extent=(-1, XMAX, 6.9, MC_MAX + 0.05),
              bins="log", cmap="Greys", mincnt=1, linewidths=0, rasterized=True)
    lo, hi = max(D_EM * (1 - nt), 0.1), D_EM * (1 + nt)
    ax.axvspan(np.log10(lo), np.log10(hi), color=BAND, alpha=0.35, lw=0)
    ax.axvline(np.log10(D_EM), color="k", lw=1.5)
    ax.axhline(np.quantile(lmc[mask(nt)], 0.95), color=LINE, lw=2.5)
    ax.plot(xg, mc_at_fixed_h0(xg, log_h0_ul), color="k", lw=2.2, ls="--")
    ax.plot(xg, mc_at_fixed_h0(xg, LOG_H0_MIN), color="k", lw=2.2, ls=":")
    ax.text(0.96, 0.06, rf"$\eta_{{\rm tol}} = {nt*100:.0f}\%$", transform=ax.transAxes, ha="right")
    ax.set_xlim(-1, XMAX)
    ax.set_ylim(6.9, MC_MAX + 0.05)
    ax.set_xticks(range(-1, XMAX + 1, 2))
    ax.tick_params(direction="in", top=True, right=True, which="both")
for ax in axes[1]:
    ax.set_xlabel(r"$\log_{10}(d_L\,[{\rm Mpc}])$", fontsize=20)
for ax in axes[:, 0]:
    ax.set_ylabel(r"$\log_{10}(\mathcal{M}_{\rm c}\,/\,M_\odot)$", fontsize=20)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig3_dl_mc_plane.pdf"))
