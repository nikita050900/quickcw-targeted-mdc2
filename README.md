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
dataset/           pulsar objects and single pulsar noise runs; noise_files/ has the two json files we used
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

1. Get the MDC2 data from https://github.com/ipta/mdc2 (group2/dataset_1 is
   G2D1, group2/dataset_2 is G2D2). Install QuickCW with the modules of
   `quickcw_patches/`, then `pip install -r requirements.txt`.
2. Set the paths in `env.sh` and source it.
3. `dataset/make_pulsar_objects.py` builds the pickled Pulsar objects for
   each dataset (tempo2). The fixed white noise values come from
   `dataset/noise_files/fit_psr_noise_dataset{1,2}.json`, which are the
   posterior means of the single pulsar runs in
   `dataset/single_pulsar_noise.py`. The run scripts read these json files
   directly, so step 3 only needs the pulsar pickles.
4. Submit Runs A to F with `runs/submit_A.sh` to `runs/submit_F.sh`. Each run
   stores 1e8 samples (1e9 iterations, thinned by 10) and took 9.4 to 9.7 hours
   on four cores (Table 2) with a peak memory of about 1.4 GB.
5. Put the Enterprise and QuickCW direct chains in the same directory under
   the names listed in `config.py`. Those runs come from the two repositories
   above, with the setup of Table 1 and Table 2 of the paper.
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
up to about 5 GB of memory.

## Data

The dL masked posteriors of Runs A to F are at
https://doi.org/10.5281/zenodo.21813180, in the format written by
`postproc/dl_mask.py`. The full chains (about 141 GB for all runs) are
available on request.

## Citing

Please cite the paper and QuickCW (Bécsy, Cornish and Digman 2022, Phys.
Rev. D 105, 122003), whose modified modules this repository builds on. If you
use the Enterprise or QuickCW direct chains, also cite the NANOGrav 15 yr
targeted search paper (Agarwal et al. 2026, ApJL 998, L11) for the Enterprise
code and Dey et al. (2026, arXiv:2607.26051) for the targeted branch of
QuickCW.

Released under the MIT license.
