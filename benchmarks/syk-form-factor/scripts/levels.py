"""Levels of many samples, saved in runs/levels. A sample is fixed by N and its integer label.

    python levels.py N SAMPLES [--seconds 540]

A run that is stopped continues from the saved files.
"""

import argparse
import time
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import solver

from sykx import SYK, spectrum

RUNS = Path(__file__).parents[1] / "runs"
BATCH = {4: 5000, 6: 5000, 8: 5000, 10: 5000, 12: 5000, 14: 1000, 16: 500, 18: 200, 20: 50, 22: 20, 24: 10}


def folder(n):
    return RUNS / "levels" / f"N{n}"


def load(n, samples=None):
    """Levels with shape (samples, blocks, levels), in the order of the labels."""
    files = sorted(folder(n).glob("*.npy"))
    if samples is not None:
        files = files[: -(-samples // BATCH.get(n, 1))]
    return np.concatenate([np.load(f) for f in files])[:samples]


def compute(n, samples, seconds):
    model, size, start = SYK(n), BATCH.get(n, 1), time.time()
    folder(n).mkdir(parents=True, exist_ok=True)
    slowest = 0.0
    for first in range(0, samples, size):
        path = folder(n) / f"{first:07d}.npy"
        if path.exists():
            continue
        if time.time() - start + slowest > seconds:
            print(f"N = {n}: stopped before sample {first}", flush=True)
            return
        begin = time.time()
        couplings = spectrum.draw(model, jnp.arange(first, first + size))
        if size == 1:
            levels = spectrum.distinct_levels(model, couplings[0], lambda h: solver.eigvalsh(h, overwrite=True))[None]
        else:
            levels = spectrum.distinct_levels(model, couplings, solver.eigvalsh)
        # Tr H = 0 and Tr H^2 = 2^(N/2 - 4) sum J^2 hold for every sample, so they check each diagonalization.
        square = 2 * np.mean(levels**2, axis=(1, 2)) * 8 / np.sum(np.asarray(couplings) ** 2, axis=1)
        if np.abs(levels.mean(axis=(1, 2))).max() > 1e-11 or np.abs(square - 1).max() > 1e-11:
            raise RuntimeError(f"wrong levels for N = {n}, sample {first}")
        partial = path.with_suffix(".tmp")
        with open(partial, "wb") as f:
            np.save(f, levels)
        partial.rename(path)
        slowest = max(slowest, time.time() - begin)
        with open(RUNS / "levels" / "times.csv", "a") as f:
            f.write(f"{n},{first},{size},{time.time() - begin:.3f},{solver.NAME}\n")
    print(f"N = {n}: {samples} samples are saved, {time.time() - start:.0f} s in this run", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int)
    parser.add_argument("samples", type=int)
    parser.add_argument("--seconds", type=float, default=540)
    args = parser.parse_args()
    with jax.enable_x64():
        compute(args.n, args.samples, args.seconds)
