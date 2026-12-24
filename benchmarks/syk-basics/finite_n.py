r"""The four-point function at finite N, by exact diagonalization, for Eqs. 166 and 167 of arXiv:1711.08482v6.

For each configuration of times this saves the averages over the couplings of the four-point function, $G(\tau_{12})$ and
$G(\tau_{34})$ (`sykx.four_point.thermal_average`), and N times the connected part, which should tend to the ladder sum.

At finite N the average self-energy of a free fermion is smaller by (1 - 1/N)(1 - 2/N)(1 - 3/N). With `--rescale`, beta is
divided by the square root of this factor. The limit is the same, and the corrections in 1/N are smaller.

    python benchmarks/syk-basics/finite_n.py --beta 1 --rescale --n 8 10 12 --samples 40000 20000 8000
"""

import argparse
import csv
import time
from pathlib import Path

import jax
import numpy as np

from sykx import SYK
from sykx.four_point import thermal_average

DATA = Path(__file__).parent / "data"
# (tau_1, tau_2, tau_3, tau_4)/beta. The first two are in the order 1 > 2 > 3 > 4, the last two 1 > 3 > 2 > 4.
TIMES = [(0.75, 0.5, 0.25, 0.0), (0.875, 0.5, 0.25, 0.0), (0.75, 0.25, 0.5, 0.0), (0.5, 0.125, 0.25, 0.0)]
AVERAGES = ["four", "g12", "g34", "connected", "error", "seconds"]
COLUMNS = ["beta", "rescaled", "n", "samples", "seed", "tau1", "tau2", "tau3", "tau4", *AVERAGES]
GROUPS = 20


def averages(n: int, beta: float, samples: int, seed: int, times) -> np.ndarray:
    """The three averages for each of GROUPS groups of samples."""
    model = SYK(n)
    keys = jax.random.split(jax.random.fold_in(jax.random.key(seed), n), samples)
    values = jax.lax.map(lambda key: thermal_average(model, model.sample(key), beta, times), keys, batch_size=8)
    return np.asarray(values).reshape(GROUPS, -1, 3).mean(1)


def connected(average, n: int):
    return n * (average[..., 0] - average[..., 1] * average[..., 2])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--beta", type=float, required=True)
    parser.add_argument("--n", type=int, nargs="+", required=True)
    parser.add_argument("--samples", type=int, nargs="+", required=True, help=f"multiples of {GROUPS}")
    parser.add_argument("--rescale", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--out", type=Path, default=DATA / "four_point_finite_n.csv", help="rows are added to this file"
    )
    args = parser.parse_args()
    new = not args.out.exists()
    with jax.enable_x64(), args.out.open("a", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        if new:
            writer.writerow(COLUMNS)
        for n, samples in zip(args.n, args.samples, strict=True):
            beta = args.beta * (((1 - 1 / n) * (1 - 2 / n) * (1 - 3 / n)) ** -0.5 if args.rescale else 1.0)
            for times in TIMES:
                start = time.time()
                groups = averages(n, beta, samples, args.seed, times)
                # Leave one group out at a time (jackknife), because the connected part is not linear in the averages.
                rest = connected((GROUPS * groups.mean(0) - groups) / (GROUPS - 1), n)
                error = np.sqrt((GROUPS - 1) * rest.var())
                mean = groups.mean(0)
                row = [args.beta, int(args.rescale), n, samples, args.seed, *times, *(f"{x:.9f}" for x in mean)]
                writer.writerow([*row, f"{connected(mean, n):.8f}", f"{error:.2e}", f"{time.time() - start:.1f}"])
                file.flush()
                print(*row, connected(mean, n), error, f"{time.time() - start:.1f} s", flush=True)


if __name__ == "__main__":
    main()
