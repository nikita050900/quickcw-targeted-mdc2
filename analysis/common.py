# readers and estimators shared by everything in analysis/ and figures/
import os

import emcee
import h5py
import numpy as np
from scipy.stats import gaussian_kde

from config import H5_DIR, CHAINS

D_EM = 75.4               # luminosity distance of the target, Mpc
F_EM = 3.7e-9             # EM informed GW frequency, Hz
TOL = 0.01                # distance tolerance of the mask
MC_MAX = 10.0             # upper edge of the log10 Mc prior
Q = 0.95
BURN_ENTERPRISE = 3000    # stored samples
BURN_DIRECT = 5_000_000   # stored samples
BROAD = ("A", "C", "E", "G", "I", "K", "M")

c = 299792458.0
Tsun = 1.327124400e20 / c**3
mpc = 3.086e22
# log10 dL[Mpc] = CONST + 5/3 log10 Mc + 2/3 log10 fGW - log10 h0   (Equation 2)
CONST = np.log10(2 * Tsun**(5 / 3) * np.pi**(2 / 3) * c / mpc)


def log10_dl(mc, h, logf):
    return CONST + (5 / 3) * mc + (2 / 3) * logf - h


def log10_h0(mc, logf, log10_dl_mpc):
    return CONST + (5 / 3) * mc + (2 / 3) * logf - log10_dl_mpc


def read_quickcw(run, names, burn=0, chunk=5_000_000):
    """Cold chain columns of a QuickCW run, as float64 arrays keyed by name.
    A name that is not in the file (a fixed parameter) is skipped."""
    with h5py.File(os.path.join(H5_DIR, CHAINS[run]), "r") as f:
        pn = [p.decode() if isinstance(p, bytes) else str(p) for p in f["par_names"][:]]
        ds = f["samples_cold"]
        N = ds.shape[1]
        idx = np.array(sorted(pn.index(n) for n in names if n in pn))
        # columns that sit close together are read in one block
        groups = np.split(idx, np.flatnonzero(np.diff(idx) > 12) + 1)
        out = {pn[i]: np.empty(N, np.float64) for i in idx}
        for a in range(0, N, chunk):
            b = min(a + chunk, N)
            for g in groups:
                blk = ds[0, a:b, g[0]:g[-1] + 1]
                for i in g:
                    out[pn[i]][a:b] = blk[:, i - g[0]]
    return {n: v[burn:] for n, v in out.items()}


def read_enterprise(run, names):
    """Columns of an Enterprise chain after burn in."""
    with h5py.File(os.path.join(H5_DIR, CHAINS[run]), "r") as f:
        pn = [p.decode() if isinstance(p, bytes) else str(p) for p in f["params"][:]]
        ch = f["chain"][BURN_ENTERPRISE:, :]
    return {n: np.asarray(ch[:, pn.index(n)], np.float64) for n in names if n in pn}


def par_names(run):
    with h5py.File(os.path.join(H5_DIR, CHAINS[run]), "r") as f:
        key = "par_names" if "par_names" in f else "params"
        return [p.decode() if isinstance(p, bytes) else str(p) for p in f[key][:]]


def mask_indices(mc, h, logf, tol=TOL):
    """Indices of the samples whose implied distance is within tol of D_EM."""
    dl = 10**log10_dl(mc, h, logf)
    return np.flatnonzero(np.abs(dl - D_EM) < tol * D_EM)


def autocorr_time(x):
    """Integrated autocorrelation time in stored samples. Long chains are
    thinned by 10 first to keep the FFT small."""
    thin = 10 if len(x) > 5_000_000 else 1
    return thin * float(emcee.autocorr.integrated_time(x[::thin], quiet=True)[0])


def q95(v):
    return np.quantile(v, Q)


def block_bootstrap(vals, pos, block, stat, rng, nboot=300):
    """Block bootstrap in chain time (Section 3.2).

    vals are the surviving samples and pos their indices in the original
    chain. Survivors that fall in the same block of the chain are resampled
    together. Returns the statistic, its bootstrap error and the number of
    blocks that hold at least one survivor.
    """
    bid = pos // max(int(block), 1)
    o = np.argsort(bid, kind="stable")
    bs, vs = bid[o], vals[o]
    groups = np.split(vs, np.searchsorted(bs, np.unique(bs))[1:])
    res = np.empty(nboot)
    for k in range(nboot):
        pick = rng.integers(0, len(groups), len(groups))
        res[k] = stat(np.concatenate([groups[i] for i in pick]))
    return float(stat(vals)), float(res.std(ddof=1)), len(groups)


def limit_with_binomial_error(logv, n_eff):
    """95% limit on a log10 quantity and its Eq 5 error.
    The limit is taken on the linear quantity; the posterior density at the
    limit comes from a Gaussian KDE."""
    v = 10**logv
    ul = np.quantile(v, Q)
    sub = v if len(v) < 500_000 else v[::max(1, len(v) // 500_000)]
    dens = gaussian_kde(sub).evaluate([ul])[0]
    err = np.sqrt(Q * (1 - Q)) / (dens * np.sqrt(max(n_eff, 1.0)))
    return float(np.log10(ul)), float(err / (ul * np.log(10)))
