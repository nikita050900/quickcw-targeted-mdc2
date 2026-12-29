# Fig 8: frequency segmented 95% ULs, Run C (left) and Run K (right).
# needs freq_segmented.json and upper_limits.json
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import colors

from config import OUT_DIR
from analysis.common import F_EM, BURN_DIRECT, read_quickcw, mask_indices

MIN_BLOCKS = 20
BINS = json.load(open(os.path.join(OUT_DIR, "freq_segmented.json")))
UL = json.load(open(os.path.join(OUT_DIR, "upper_limits.json")))

c = read_quickcw("C", ["0_log10_fgw", "0_log10_h", "0_log10_mc"])
idx = mask_indices(c["0_log10_mc"], c["0_log10_h"], c["0_log10_fgw"])
mask_f, mask_mc = c["0_log10_fgw"][idx], c["0_log10_mc"][idx]
c = read_quickcw("K", ["0_log10_fgw", "0_log10_mc"], burn=BURN_DIRECT)
direct_f, direct_mc = c["0_log10_fgw"], c["0_log10_mc"]
del c


def points(rows):
    rows = [r for r in rows if r["blocks"] >= MIN_BLOCKS]
    x = np.log10([0.5 * (r["f_lo"] + r["f_hi"]) * 1e-9 for r in rows])
    return x, np.array([r["UL"] for r in rows]), np.array([r["UL_err"] for r in rows])


plt.rcParams.update({"font.size": 16})
fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
stroke = [pe.withStroke(linewidth=5, foreground="white")]
panels = [(axes[0], mask_f, mask_mc, "C", "D", "Purples", "#5E3A80"),
          (axes[1], direct_f, direct_mc, "K", "L", "Oranges", "#5A2D0C")]
for ax, f, mc, run, fixed_run, cmap, col in panels:
    x, y, ye = points(BINS[run])
    im = ax.hist2d(f, mc, bins=50, norm=colors.LogNorm(), cmap=cmap)[3]
    ax.step(x, y, where="mid", color=col, lw=3.0, zorder=3, path_effects=stroke)
    ax.fill_between(x, y - ye, y + ye, step="mid", color=col, alpha=0.30, lw=0, zorder=2)
    ax.errorbar(x, y, yerr=ye, fmt="o", color=col, ecolor=col, elinewidth=1.6, capsize=3, lw=0,
                zorder=4, path_effects=stroke)
    star, star_err = UL[fixed_run]["mc"]
    ax.errorbar([np.log10(F_EM)], [star], yerr=[star_err], fmt="*", ms=22, color="#FFE600", mec="black",
                mew=1.4, ecolor="black", elinewidth=1.6, capsize=4, zorder=5)
    cb = fig.colorbar(im, ax=ax, orientation="horizontal", pad=0.15)
    cb.set_label("Number of Samples", fontsize=13)
    ax.tick_params(direction="in", top=True, right=True, which="both")
    ax.set_xlabel(r"$\log_{10}(f_{\rm GW}\,[{\rm Hz}])$", fontsize=20)
axes[0].set_ylabel(r"$\log_{10}(\mathcal{M}_c\,/\,M_\odot)$", fontsize=20)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig8_freq_segmented.pdf"), bbox_inches="tight")
