# single pulsar noise runs for one MDC2 dataset: EFAC, EQUAD and power law red noise per pulsar,
# PTMCMCSampler, 1e5 iterations. The posterior means go into one json which the run scripts
# read as the fixed white noise dictionary. The two files we used are in noise_files/.
#
#   python dataset/single_pulsar_noise.py --par-dir .../group2/dataset_1/par \
#       --tim-dir .../group2/dataset_1/tim --out fit_psr_noise_dataset1.json
import argparse
import json
import os
from pathlib import Path

import numpy as np
from enterprise.pulsar import Pulsar
from enterprise.signals import gp_signals, parameter, signal_base, utils, white_signals
from PTMCMCSampler.PTMCMCSampler import PTSampler

from config import OUT_DIR

ap = argparse.ArgumentParser()
ap.add_argument("--par-dir", required=True, type=Path)
ap.add_argument("--tim-dir", required=True, type=Path)
ap.add_argument("--out", required=True, help="json name, written next to this script in noise_files/")
ap.add_argument("-N", type=int, default=100000)
args = ap.parse_args()

efac = parameter.Uniform(0.1, 7.0)
log10_tnequad = parameter.Uniform(-9, -5)
log10_A = parameter.Uniform(-18, -12)
gamma = parameter.Uniform(0, 5)

ef = white_signals.MeasurementNoise(efac=efac)
eq = white_signals.TNEquadNoise(log10_tnequad=log10_tnequad)
rn = gp_signals.FourierBasisGP(spectrum=utils.powerlaw(log10_A=log10_A, gamma=gamma), components=30)
tm = gp_signals.TimingModel()
model = ef + eq + rn + tm

noise = {}
for par in sorted(args.par_dir.glob("*.par")):
    psr = Pulsar(str(par), str(args.tim_dir / (par.stem + ".tim")), timing_package="tempo2")
    print("working on", psr.name, flush=True)
    pta = signal_base.PTA([model(psr)])
    ndim = len(pta.params)
    names = pta.param_names
    groups = [list(range(ndim)),
              [names.index(psr.name + "_efac"), names.index(psr.name + "_log10_tnequad")],
              [names.index(psr.name + "_red_noise_log10_A"), names.index(psr.name + "_red_noise_gamma")]]
    outdir = os.path.join(OUT_DIR, "noise_chains", psr.name)
    sampler = PTSampler(ndim, pta.get_lnlikelihood, pta.get_lnprior, np.diag(np.ones(ndim) * 0.01**2),
                        groups=groups, outDir=outdir)
    x0 = np.hstack([p.sample() for p in pta.params])
    sampler.sample(x0, args.N, SCAMweight=30, AMweight=15, DEweight=50)
    chain = np.loadtxt(os.path.join(outdir, "chain_1.txt"))
    for i, name in enumerate(names):
        noise[name] = float(np.mean(chain[:, i]))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "noise_files", args.out)
with open(out, "w") as f:
    json.dump(noise, f, indent=1)
print("wrote", out)
