# Fig 4: corner plot of the CW params, three pipelines.
#   python -m figures.fig4_corner broad   (E, I, M)
#   python -m figures.fig4_corner fixed   (F, J, N)
# the two QuickCW chains are subsampled to the Enterprise chain length
import os
import sys

import corner
import h5py
import matplotlib
matplotlib.use('Agg')
import numpy as np
from matplotlib.ticker import FixedFormatter, MaxNLocator, NullFormatter

from config import H5_DIR, OUT_DIR, CHAINS
from analysis.common import (D_EM, F_EM, BURN_DIRECT, BURN_ENTERPRISE, read_quickcw, log10_h0,
                             mask_indices)

MODE = sys.argv[1] if len(sys.argv) > 1 else 'broad'
FIXED = MODE == 'fixed'
RUN_MASK, RUN_ENT, RUN_DIRECT = ('F', 'J', 'N') if FIXED else ('E', 'I', 'M')
np.random.seed(42)

NAMES = ['0_log10_mc', '0_log10_h', '0_log10_fgw', '0_cos_inc', '0_phase0', '0_psi']

with h5py.File(os.path.join(H5_DIR, CHAINS[RUN_ENT]), 'r') as f:
    pn = [p.decode() for p in f['params'][:]]
    en = f['chain'][BURN_ENTERPRISE:, :]
n_target = len(en)
ent = {n: en[:, pn.index(n[2:])] for n in NAMES if n[2:] in pn}
ent['0_log10_fgw'] = ent.get('0_log10_fgw', np.full(n_target, np.log10(F_EM)))
ent['0_log10_h'] = log10_h0(ent['0_log10_mc'], ent['0_log10_fgw'], np.log10(D_EM))


def rows(run, idx, chunk=5_000_000):
    """Rows idx of the cold chain of a run, CW parameters only."""
    idx = np.sort(idx)
    out = []
    with h5py.File(os.path.join(H5_DIR, CHAINS[run]), 'r') as f:
        pn = [p.decode() for p in f['par_names'][:8]]
        ds = f['samples_cold']
        for a in range(0, ds.shape[1], chunk):
            sel = idx[(idx >= a) & (idx < a + chunk)] - a
            if sel.size:
                out.append(ds[0, a:a + chunk, :8][sel])
    blk = np.concatenate(out)
    return {n: blk[:, i] for i, n in enumerate(pn)}


# masked samples of the QuickCW mask run
cols = read_quickcw(RUN_MASK, ['0_log10_fgw', '0_log10_h', '0_log10_mc'])
logf = np.log10(F_EM) if FIXED else cols['0_log10_fgw']
kept = mask_indices(cols['0_log10_mc'], cols['0_log10_h'], logf)
del cols
qcw = rows(RUN_MASK, np.random.choice(kept, min(n_target, len(kept)), replace=False))

with h5py.File(os.path.join(H5_DIR, CHAINS[RUN_DIRECT]), 'r') as f:
    n_direct = f['samples_cold'].shape[1]
direct = rows(RUN_DIRECT, BURN_DIRECT + np.random.choice(n_direct - BURN_DIRECT, n_target, replace=False))
if FIXED:
    qcw['0_log10_fgw'] = np.full(len(qcw['0_log10_mc']), np.log10(F_EM))
    direct['0_log10_fgw'] = np.full(n_target, np.log10(F_EM))
direct['0_log10_h'] = log10_h0(direct['0_log10_mc'], direct['0_log10_fgw'], direct['0_log10_dist'])

# injected values
truths = {'0_log10_mc': np.log10(4.3e9), '0_log10_h': -13.668773493298787, '0_log10_fgw': np.log10(F_EM),
          '0_cos_inc': np.cos(0.8412486994612669), '0_phase0': 0.24434609527920614, '0_psi': 1.1187560505283651}
labels = {'0_log10_mc': r'$\log_{10}\mathcal{M}_c$', '0_log10_h': r'$\log_{10} h_0$',
          '0_log10_fgw': r'$\log_{10} f_{\rm GW}$', '0_cos_inc': r'$\cos\iota$',
          '0_phase0': r'$\Phi_0$', '0_psi': r'$\psi$'}
ranges = {'0_log10_mc': (8.5, 10.0), '0_log10_h': (-15.0, -12.0), '0_log10_fgw': (-9.0, -7.0),
          '0_cos_inc': (-1, 1), '0_phase0': (0, 2 * np.pi), '0_psi': (0, np.pi)}
show = [n for n in NAMES if not (FIXED and n == '0_log10_fgw')]
stack = lambda d: np.column_stack([d[n] for n in show])

# sizes are set for a 3.4 inch wide figure
K = len(show)
SC = (1.0 + 2.0 * K + 2.0 * (K - 1) * 0.05 + 0.4) / 3.4
LW = 0.9 * SC
sig = np.array([0.5, 1.0, 1.5, 2.0])
kw = dict(labels=[labels[n] for n in show], range=[ranges[n] for n in show], bins=30, smooth=1.0,
          levels=1.0 - np.exp(-0.5 * sig**2), plot_datapoints=False, plot_density=False,
          no_fill_contours=True, fill_contours=False, max_n_ticks=2, labelpad=0.12)
C_QCW, C_ENT, C_DIRECT = '#B58FCC', '#8FBE6A', '#C77C2E'
fig = corner.corner(stack(qcw), color=C_QCW, contour_kwargs={'linewidths': LW * 1.5, 'colors': C_QCW},
                    hist_kwargs={'density': True, 'color': C_QCW, 'lw': LW * 1.5}, **kw)
corner.corner(stack(ent), fig=fig, color=C_ENT, contour_kwargs={'linewidths': LW, 'colors': C_ENT, 'linestyles': '--'},
              hist_kwargs={'density': True, 'color': C_ENT, 'lw': LW, 'ls': '--'}, **kw)
corner.corner(stack(direct), fig=fig, color=C_DIRECT,
              contour_kwargs={'linewidths': LW * 1.15, 'colors': C_DIRECT, 'linestyles': ':'},
              hist_kwargs={'density': True, 'color': C_DIRECT, 'lw': LW * 1.15, 'ls': ':'}, **kw)
corner.overplot_lines(fig, [truths[n] for n in show], color='k', lw=LW)

for ax in fig.axes:
    ax.tick_params(axis='both', which='major', labelsize=6.5 * SC, length=2.5 * SC, width=0.7 * SC, pad=1.5 * SC)
    ax.xaxis.label.set_size(8 * SC)
    ax.yaxis.label.set_size(8 * SC)
    for sp in ax.spines.values():
        sp.set_linewidth(0.7 * SC)
    if ax.get_frame_on():
        for axis in (ax.xaxis, ax.yaxis):
            if len(axis.get_majorticklocs()) == 0:
                continue
            hidden = isinstance(axis.get_major_formatter(), (FixedFormatter, NullFormatter))
            axis.set_major_locator(MaxNLocator(4, prune='both'))
            if hidden:
                axis.set_major_formatter(NullFormatter())
    for l in ax.get_xticklabels():
        l.set_rotation(45); l.set_ha('right'); l.set_rotation_mode('anchor')
    for l in ax.get_yticklabels():
        l.set_rotation(0); l.set_va('center')
    ax.xaxis.set_label_coords(0.5, -0.60)
    ax.yaxis.set_label_coords(-0.62, 0.5)
fig.savefig(os.path.join(OUT_DIR, 'fig4_corner_%s.pdf' % MODE), bbox_inches='tight')
