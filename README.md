# Targeted continuous wave searches on the IPTA MDC2 datasets

Code for "Validation and Benchmarking of Targeted Continuous Wave Search
Pipelines for Pulsar Timing Arrays", N. Agarwal, B. Larsen, S. Burke-Spolaor,
L. Dey, B. Bécsy, W. Fiore and C. A. Witt (in preparation).

The paper compares three pipelines on the IPTA MDC2 datasets G2D1 (GWB only)
and G2D2 (CW and GWB):

| Runs | Pipeline | Code |
|---|---|---|
| A to F | QuickCW mask: QuickCW with Mc clipping and a dL mask applied after sampling | this repository |
| G to J | Enterprise | https://github.com/blarsen10/targeted_cws_ng15_public |
| K to N | QuickCW direct: QuickCW sampling dL instead of h0 | https://github.com/lanky441/QuickCW/tree/targeted |

This repository holds the QuickCW mask runs and the analysis that produces
the numbers and figures of the paper from the chains of all three pipelines.
QuickCW itself (Bécsy, Cornish and Digman 2022) is not redistributed. The
modified modules and their differences from upstream are listed in
`quickcw_patches/README.md`.

## Layout

```
config.py          paths and the chain file of each run
env.sh             the same paths for the submit scripts
quickcw_patches/   modified QuickCW modules (priors of Table 1, reference epoch)
dataset/           pulsar objects and noise models from the MDC2 par and tim files
runs/              drivers and submit scripts for Runs A to F
postproc/          Mc clipping value (Equation 8) and the dL mask
analysis/          tables
figures/           figures
```

## Where each result comes from

| Paper | Script |
|---|---|
| Table 3, Table 4, B10 of Runs A and B | `analysis/bayes_factors.py` |
| Section 5.2, recovered parameters | `analysis/parameter_recovery.py` |
| Table 5 and the values in Figure 6 | `analysis/gwb.py` |
| Table 6 | `analysis/upper_limits.py` |
| Table 8 | `analysis/ess.py` |
| Figure 1 | `figures/fig1_mask_effect.py` |
| Figure 2 | `analysis/ntol_sweep.py`, `figures/fig2_ntol_sweep.py` |
| Figure 3 | `figures/fig3_dl_mc_plane.py` |
| Figure 4 | `figures/fig4_corner.py broad`, `figures/fig4_corner.py fixed` |
| Figure 5 | `analysis/ntol_sweep.py`, `figures/fig5_mc_vs_ntol.py` |
| Figure 6 | `figures/fig6_gwb_bf_vs_ul.py` |
| Figure 7 | `figures/fig7_mc_posteriors.py` |
| Figure 8 | `analysis/freq_segmented.py`, `figures/fig8_freq_segmented.py` |

The block bootstrap of Section 3.2 is `block_bootstrap` in
`analysis/common.py`.

## Running

1. Get the MDC2 data from https://github.com/ipta/mdc2. Install QuickCW with
   the modules of `quickcw_patches/` and then `pip install -r requirements.txt`.
2. Set the paths in `env.sh` and source it.
3. Build the pulsar objects and noise files with the scripts in `dataset/`.
4. Submit Runs A to F with `runs/submit_A.sh` to `runs/submit_F.sh`. Each run
   stores 1e8 samples (1e9 iterations, thinned by 10) and took about 9.5 hours
   on four cores with a peak memory of 1.4 GB.
5. Put the Enterprise and QuickCW direct chains in the same directory under
   the names listed in `config.py`.
6. From the top of the repository run the analysis scripts and then the
   figure scripts as modules, for example

```
python -m analysis.upper_limits
python -m analysis.ntol_sweep
python -m figures.fig2_ntol_sweep
python -m figures.fig4_corner broad
```

The analysis scripts read the full chains and apply the mask themselves.
They write small json files to the output directory, and the figure scripts
that need them say so in their header. Scripts that read a full chain need
a few GB of memory.

## Data

The dL masked posteriors of Runs A to F are at
https://doi.org/10.5281/zenodo.21813180. `postproc/dl_mask.py` writes these
files from the full chains. The full chains are about 20 GB per run and are
available on request.

## Citing

Please cite the paper and QuickCW (Bécsy, Cornish and Digman 2022, Phys.
Rev. D 105, 122003).

Released under the MIT license.
