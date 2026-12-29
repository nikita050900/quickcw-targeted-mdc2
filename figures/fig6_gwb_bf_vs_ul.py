# Fig 6: B_GWB vs 95% UL on log10 A_GWB, G2D2 detection runs, broken x axis. needs gwb.json
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from config import OUT_DIR

G = json.load(open(os.path.join(OUT_DIR, "gwb.json")))
INJECTED, BAKER_UL = -15.07, -14.43

plt.rcParams.update({"font.size": 14, "pdf.fonttype": 42, "ps.fonttype": 42})
C_QCW, C_ENT, C_DIRECT = "#9A6BB8", "#6FA348", "#C77C2E"
# colour, marker, marker size, (broad run, fixed run)
series = [(C_QCW, "o", 11, ("E", "F")), (C_QCW, "^", 11, ("E_no_mask", "F_no_mask")),
          (C_ENT, "s", 10, ("I", "J")), (C_DIRECT, "D", 9, ("M", "N"))]

fig, (axl, ax) = plt.subplots(1, 2, sharey=True, figsize=(7.6, 3.6),
                              gridspec_kw={"width_ratios": [0.75, 1.9], "wspace": 0.06})
axl.axvline(INJECTED, color="k", ls="--", lw=2.2)
axl.axvline(BAKER_UL, color="k", ls="-.", lw=2.2)
axl.set_xlim(-15.13, -14.37)
axl.set_xticks([-15.0, -14.5])
for c, m, ms, runs in series:
    for run, mfc in zip(runs, ("white", c)):
        r = G[run]
        ax.errorbar(r["q05_50_95"][2], r["B"], xerr=r["UL_err"], yerr=r["B_err"], fmt=m, ms=ms,
                    color=c, mec=c, mew=2.4, mfc=mfc, elinewidth=2.0, capsize=4, capthick=2.0, zorder=3)
ax.set_xlim(-14.06, -13.74)
ax.set_xticks([-14.0, -13.9, -13.8])
ax.set_ylim(0.38, 1.16)
axl.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
axl.tick_params(direction="in", top=True, right=False, which="both", length=6, width=1.2)
ax.tick_params(direction="in", top=True, right=True, left=False, which="both", length=6, width=1.2)
# break marks
d = 0.014
for a, xs in ((axl, (1 - d * 1.9, 1 + d * 1.9)), (ax, (-d, d))):
    for y0 in (0, 1):
        a.plot(xs, (y0 - 1.8 * d, y0 + 1.8 * d), transform=a.transAxes, color="k", clip_on=False, lw=1.3)
fig.supxlabel(r"95% upper limit on $\log_{10}A_{\rm GWB}$", fontsize=18, y=0.005)
axl.set_ylabel(r"$\mathcal{B}_{\rm GWB}$", fontsize=18)
h = [Line2D([], [], marker="o", ls="", color=C_QCW, ms=10, label=r"QuickCW$_{\mathrm{mask}}$"),
     Line2D([], [], marker="^", ls="", color=C_QCW, ms=10, label="QuickCW, no mask"),
     Line2D([], [], marker="s", ls="", color=C_ENT, ms=9, label="Enterprise"),
     Line2D([], [], marker="D", ls="", color=C_DIRECT, ms=8, label=r"QuickCW$_{\mathrm{direct}}$"),
     Line2D([], [], marker="o", ls="", color="0.35", ms=10, label=r"fixed $f_{\rm GW}$"),
     Line2D([], [], marker="o", ls="", mfc="white", mec="0.35", mew=2.2, ms=10, label=r"broad $f_{\rm GW}$"),
     Line2D([], [], color="k", ls="--", lw=2.2, label="injected"),
     Line2D([], [], color="k", ls="-.", lw=2.2, label="Baker et al.")]
ax.legend(handles=h, ncol=2, loc="upper right", fontsize=12, frameon=False, handletextpad=0.3,
          labelspacing=0.3, handlelength=1.6, columnspacing=1.0, borderaxespad=0.4)
fig.subplots_adjust(left=0.105, right=0.985, top=0.97, bottom=0.215)
fig.savefig(os.path.join(OUT_DIR, "fig6_gwb_bf_vs_ul.pdf"))
