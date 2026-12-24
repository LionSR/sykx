"""The two-point function of many samples, saved in runs/correlators as averages over groups of samples.

    python correlators.py N SAMPLES [--group 100] [--fermions 26] [--seconds 540]

A group is fixed by N and the labels of its samples, which are those of levels.py. A stopped run continues.
"""

import argparse
import time

import jax
import jax.numpy as jnp
import numpy as np
import solver
from levels import RUNS

from sykx import SYK, spectrum
from sykx.form_factor import matrix_elements, partition_function, two_point, two_point_plateau

BETAS = np.array([0.0, 5.0])
TIMES = np.geomspace(0.1, 1e6, 225)  # 32 per decade


def compute(n, samples, group, fermions, seconds):
    model, start, slowest = SYK(n), time.time(), 0.0
    folder = RUNS / "correlators" / f"N{n}"
    folder.mkdir(parents=True, exist_ok=True)
    for first in range(0, samples, group):
        path = folder / f"{first:06d}.npz"
        if path.exists():
            continue
        if time.time() - start + slowest > seconds:
            print(f"N = {n}: stopped before sample {first}", flush=True)
            return
        begin = time.time()
        norm, plateau, values = np.zeros(2), np.zeros(2), np.zeros((2, len(TIMES)), complex)
        for couplings in spectrum.draw(model, jnp.arange(first, first + group)):
            elements = matrix_elements(model, couplings, range(fermions), solver.eigh)
            # Tr psi_i psi_i = 1/2 per state fixes the sum over all matrix elements.
            if abs(elements.square.sum() / model.block_dim - 0.5) > 1e-10:
                raise RuntimeError("the matrix elements do not add up to 1/2 per state")
            both = np.concatenate([elements.even, elements.odd])
            norm += np.asarray(partition_function(both, BETAS, np.zeros(1))[:, 0].real) / group
            values += np.asarray(two_point(elements, BETAS, TIMES)) / group
            plateau += two_point_plateau(elements, BETAS) / group
        np.savez(path, norm=norm, plateau=plateau, values=values, samples=group, fermions=fermions)
        slowest = max(slowest, time.time() - begin)
        with open(RUNS / "correlators" / "times.csv", "a") as f:
            f.write(f"{n},{first},{group},{time.time() - begin:.3f},{solver.NAME}\n")
    print(f"N = {n}: {samples} samples are saved, {time.time() - start:.0f} s in this run", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int)
    parser.add_argument("samples", type=int)
    parser.add_argument("--group", type=int, default=100)
    parser.add_argument("--fermions", type=int)
    parser.add_argument("--seconds", type=float, default=540)
    args = parser.parse_args()
    with jax.enable_x64():
        compute(args.n, args.samples, args.group, args.fermions or args.n, args.seconds)
