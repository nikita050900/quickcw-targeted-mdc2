# Fig 5: recovered log10 Mc vs eta_tol for runs E and F. needs ntol_sweep.json
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, NullLocator

from config import OUT_DIR

J = json.load(open(os.path.join(OUT_DIR, 'ntol_sweep.json')))
TRUTH = np.log10(4.3e9)

plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9.5, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5,
                     'axes.linewidth': 0.8, 'xtick.major.width': 0.8, 'ytick.major.width': 0.8,
                     'xtick.major.size': 3, 'ytick.major.size': 3})
C_QCW, C_GRAY = '#B58FCC', '#555555'
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.1, 2.9), sharey=True,
                             gridspec_kw={'width_ratios': [1.5, 1], 'wspace': 0.05})


def arr(run, sel):
    rows = [r for r in J[run] if sel(r['ntol'])]
    return np.array([r['ntol'] for r in rows]), np.array([r['q'] for r in rows])


# left panel in %, right panel in units of 100%
for ax, sel, scale in ((a1, lambda n: n <= 100, 1.0), (a2, lambda n: n >= 100, 0.01)):
    x, q = arr('F', sel)
    x = x * scale
    ax.fill_between(x, q[:, 0], q[:, 4], color=C_QCW, alpha=0.35, lw=0)
    ax.plot(x, q[:, 2], color=C_QCW, lw=2.4, marker='o', ms=3.5, zorder=4)
    x, q = arr('E', sel)
    x = x * scale
    ax.plot(x, q[:, 0], color=C_GRAY, lw=1.0, ls='--')
    ax.plot(x, q[:, 4], color=C_GRAY, lw=1.0, ls='--')
    ax.plot(x, q[:, 2], color=C_GRAY, lw=1.6, ls='--', marker='s', mfc='white', ms=3.2, zorder=3)
    ax.axhline(TRUTH, color='k', lw=1.3, zorder=1)
    ax.tick_params(direction='in', top=True, right=True, which='both')

# typical spectroscopic and photometric tolerances (Section 3.4)
a1.axvline(1.4, color=C_GRAY, ls='-.', lw=1.3, zorder=1)
a1.axvline(30, color=C_GRAY, ls=(0, (1, 1.6)), lw=2.2, zorder=1)
a1.set_xscale('log')
a1.set_xlim(0.4, 150)
tk = [0.5, 1, 2, 5, 10, 20, 50, 100]
a1.xaxis.set_major_locator(FixedLocator(tk))
a1.set_xticklabels(['%g' % t for t in tk])
a1.xaxis.set_minor_locator(NullLocator())
a2.set_xlim(0, 102)
a2.xaxis.set_major_locator(FixedLocator([1] + list(range(10, 101, 10))))
a2.xaxis.set_minor_locator(NullLocator())
a1.set_xlabel(r'distance tolerance $\eta_{\rm tol}$ [%]')
a2.set_xlabel(r'distance tolerance $\eta_{\rm tol}$ [$\times100\%$]')
a1.set_ylabel(r'$\log_{10}(\mathcal{M}_{\rm c}/M_\odot)$')
a1.set_ylim(7.0, 10.05)

h = [Line2D([], [], color=C_QCW, lw=2.4, marker='o', ms=3.5, label=r'fixed $f_{\rm GW}$ (Run F), median'),
     Patch(color=C_QCW, alpha=0.35, lw=0, label=r'fixed $f_{\rm GW}$, 90% interval'),
     Line2D([], [], color=C_GRAY, lw=1.6, ls='--', marker='s', mfc='white', ms=3.2, label=r'broad $f_{\rm GW}$ (Run E), median'),
     Line2D([], [], color=C_GRAY, lw=1.0, ls='--', label=r'broad $f_{\rm GW}$, 90% interval'),
     Line2D([], [], color='k', lw=1.3, label='injected'),
     Line2D([], [], color=C_GRAY, ls='-.', lw=1.4, label='spectroscopic'),
     Line2D([], [], color=C_GRAY, ls=(0, (1, 1.6)), lw=2.2, label='photometric')]
a1.legend(handles=h, loc='lower left', fontsize=7.8, framealpha=1, edgecolor='0.6', borderaxespad=0.6, handlelength=3.2)
fig.savefig(os.path.join(OUT_DIR, 'fig5_mc_vs_ntol.pdf'), bbox_inches='tight')
