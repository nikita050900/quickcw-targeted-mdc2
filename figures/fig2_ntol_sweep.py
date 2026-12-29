# Fig 2: 95% UL on Mc vs eta_tol for Run D. needs ntol_sweep.json and upper_limits.json
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from config import OUT_DIR

sweep = json.load(open(os.path.join(OUT_DIR, 'ntol_sweep.json')))['D']
UL = json.load(open(os.path.join(OUT_DIR, 'upper_limits.json')))
ent, direct1, direct10 = UL['H']['mc'], UL['L']['mc'], UL['L10']['mc']
no_mask = UL['D']['mc_no_mask']

left = [r for r in sweep if r['ntol'] <= 100]
right = [r for r in sweep if r['ntol'] >= 100]

# typical spectroscopic and photometric tolerances (Section 3.4)
ETA_SPEC, ETA_PHOT = 1.4, 30.0

C_SWEEP, C_ENT, C_DIRECT, C_SPEC, C_PHOT = '#B58FCC', '#8FBE6A', '#C77C2E', '#555555', '#555555'
plt.rcParams.update({'font.size': 9, 'axes.labelsize': 9.5, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'axes.linewidth': 0.8, 'xtick.major.width': 0.8, 'ytick.major.width': 0.8, 'xtick.major.size': 3.5, 'ytick.major.size': 3.5})
fig, (a, c) = plt.subplots(1, 2, figsize=(7.1, 2.9), sharey=True)
pct = FuncFormatter(lambda x, _: '{:g}'.format(x) if x < 1 else '{:,.0f}'.format(x))

def common(ax, xl):
    ax.fill_between(list(xl), [ent[0] - ent[1]] * 2, [ent[0] + ent[1]] * 2, color=C_ENT, alpha=0.18, lw=0)
    ax.axhline(ent[0], color=C_ENT, ls='--', lw=1.8)
    ax.axhline(no_mask, color='k', ls=':', lw=1.8)
    ax.set_xlim(*xl)

# left: 0.5% to 100%
XLa = (0.4, 130)
a.set_xscale('log')
common(a, XLa)
a.axvline(ETA_SPEC, color=C_SPEC, ls='-.', lw=1.3, zorder=1)
a.axvline(ETA_PHOT, color=C_PHOT, ls=(0, (1, 1.6)), lw=2.2, zorder=1)
a.errorbar([r['ntol'] for r in left], [r['UL'] for r in left], yerr=[r['UL_err'] for r in left],
           fmt='o-', color=C_SWEEP, ms=4.5, lw=2.4, capsize=2.5, zorder=3)
a.errorbar([1.0], [direct1[0]], yerr=[direct1[1]], fmt='D', color=C_DIRECT, mec='k', mew=0.6, ms=6, capsize=2.5, zorder=5)
a.errorbar([10.0], [direct10[0]], yerr=[direct10[1]], fmt='D', mfc='white', mec=C_DIRECT, color=C_DIRECT, mew=1.4, ms=6, capsize=2.5, zorder=5)
a.xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 5, 10, 20, 50, 100]))
a.xaxis.set_major_formatter(pct)
a.xaxis.set_minor_locator(NullLocator())
plt.setp(a.get_xticklabels(), rotation=0, ha='center')
a.set_xlabel(r'distance tolerance $\eta_{\rm tol}$ [%]')
a.set_ylabel(r'95% UL on $\log_{10}\mathcal{M}_c$')

# right: 100% to 10,000%, linear, in units of 100%
XLc = (0, 102)
common(c, XLc)
c.errorbar([r['ntol'] / 100 for r in right], [r['UL'] for r in right], yerr=[r['UL_err'] for r in right],
           fmt='o-', color=C_SWEEP, ms=4.5, lw=2.4, capsize=2.5, zorder=3)
c.xaxis.set_major_locator(FixedLocator([1] + list(range(10, 101, 10))))
c.xaxis.set_major_formatter(pct)
c.xaxis.set_minor_locator(NullLocator())
c.set_xlabel(r'distance tolerance $\eta_{\rm tol}$ [$\times 100\%$]')

h = [Line2D([],[],color=C_SWEEP,marker='o',ms=4.5,lw=2.4,label=r'QuickCW$_{\mathrm{mask}}$'),
 Line2D([],[],color='k',ls=':',lw=1.8,label='QuickCW, no mask'),
 Line2D([],[],color=C_ENT,ls='--',lw=1.8,label='Enterprise'),
 Line2D([],[],marker='D',ls='',color=C_DIRECT,mec='k',mew=0.6,ms=6,label=r'QuickCW$_{\mathrm{direct}}$, $\pm1\%$ prior'),
 Line2D([],[],marker='D',ls='',mfc='white',mec=C_DIRECT,mew=1.4,ms=6,label=r'QuickCW$_{\mathrm{direct}}$, $\pm10\%$ prior'),
 Line2D([],[],color=C_SPEC,ls='-.',lw=1.4,label='spectroscopic'),
 Line2D([],[],color=C_PHOT,ls=(0, (1, 1.6)),lw=2.2,label='photometric')]
c.legend(handles=h,loc='lower right',fontsize=8,framealpha=1,edgecolor='0.6',borderaxespad=0.6,handlelength=3.2)
a.set_ylim(9.68, 10.0)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'fig2_ntol_sweep.pdf'))
