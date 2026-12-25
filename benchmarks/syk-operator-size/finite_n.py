"""Size distributions at finite N by exact diagonalization, averaged over the couplings.

python finite_n.py run Q N SAMPLES   computes the missing samples, one saved file for each (resumes)
python finite_n.py collect           merges every sample into data/finite_n_qQ_nN.nc
python finite_n.py check Q N INDEX   recomputes one sample and compares it with the merged file
"""

import json
import sys
from time import perf_counter

import jax
import jax.numpy as jnp
import numpy as np
import xarray as xr
from gaussianx.experiment import Config, read_arrays, sweep, write_arrays
from settings import BETAS, DATA, RUNS, THERMAL_BETAS, TIMES, scale

from sykx import SYK
from sykx.operator_size import thermal_sizes


class Sample(Config):
    q: int
    n: int
    index: int


def one_sample(q, n, index):
    with jax.enable_x64():
        model, unit = SYK(n, q), scale(q, n)
        couplings = model.sample(jax.random.fold_in(jax.random.key(1000 * q + n), index))
        root, evolved = thermal_sizes(model, couplings, unit * jnp.array(BETAS), unit * jnp.array(TIMES))
        fine, _ = thermal_sizes(model, couplings, unit * jnp.array(THERMAL_BETAS), jnp.zeros(0))
        return {"root": np.asarray(root), "evolved": np.asarray(evolved), "fine": np.asarray(fine)}


def compute(config: Sample, run):
    start = perf_counter()
    run.save_arrays(one_sample(config.q, config.n, config.index))
    return {"seconds": perf_counter() - start}


def collect():
    groups = {}
    for path in RUNS.glob("*/metrics.json"):
        config = json.loads((path.parent / "config.json").read_text())
        seconds = json.loads(path.read_text())["seconds"]
        arrays = read_arrays(path.parent / "arrays.nc", as_dict=True)
        groups.setdefault((config["q"], config["n"]), []).append((config["index"], seconds, arrays))
    for (q, n), samples in sorted(groups.items()):
        samples.sort(key=lambda sample: sample[0])
        index, seconds, arrays = zip(*samples, strict=True)
        data = xr.Dataset(
            {
                "root": (("sample", "beta", "size"), np.stack([a["root"] for a in arrays])),
                "evolved": (("sample", "beta", "time", "size"), np.stack([a["evolved"] for a in arrays])),
                "fine": (("sample", "thermal_beta", "size"), np.stack([a["fine"] for a in arrays])),
                "seconds": (("sample",), np.array(seconds)),
            },
            {
                "sample": list(index),
                "beta": list(BETAS),
                "time": list(TIMES),
                "thermal_beta": list(THERMAL_BETAS),
                "size": np.arange(n + 1),
            },
            {
                "description": "P_n of rho^(1/2) (root, fine) and of psi(t) rho^(1/2) (evolved), one row per sample",
                "units": "beta and time in 1/curly J of arXiv:1810.11958",
                "q": q,
                "n": n,
                "library_units_per_paper_unit": scale(q, n),
                "couplings": f"jax.random.fold_in(jax.random.key({1000 * q + n}), sample); Majorana operator 0",
            },
        )
        single = {name: data[name].astype(np.float32) for name in ("root", "evolved", "fine")}  # half the size
        write_arrays(DATA / f"finite_n_q{q}_n{n}.nc", data.assign(single))
        print(f"q = {q}, N = {n}: {len(index)} samples, {sum(seconds):.0f} s")


def check(q, n, index):
    saved, new = read_arrays(DATA / f"finite_n_q{q}_n{n}.nc").sel(sample=index), one_sample(q, n, index)
    for name, values in new.items():
        print(
            name,
            "largest difference from the saved sample, in single precision:",
            np.abs(saved[name].values - values).max(),
        )


if __name__ == "__main__":
    command, *numbers = sys.argv[1:]
    numbers = [int(x) for x in numbers]
    if command == "collect":
        collect()
    elif command == "check":
        check(*numbers)
    else:
        q, n, samples = numbers
        sweep([Sample(q=q, n=n, index=i) for i in range(samples)], compute, root=RUNS)
