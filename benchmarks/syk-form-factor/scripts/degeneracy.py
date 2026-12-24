"""data/degeneracy.csv: both blocks of some samples, diagonalized as complex matrices without any symmetry.

`levels.py` uses the symmetry: it diagonalizes one block for N mod 8 = 2 and 6, and keeps one level of each pair for
N mod 8 = 4. This checks it, at every N where it is cheap and with one sample at N = 26 and 30.

    python degeneracy.py [--large]
"""

import sys

import jax
import numpy as np
import solver
from levels import RUNS, load
from random_matrices import DATA

from sykx import SYK, spectrum, symmetry_class


def check(n, samples):
    model = SYK(n)
    between, pairs, gaps, saved = 0.0, 0.0, np.inf, 0.0
    for k in range(samples):
        couplings = spectrum.draw(model, [k])[0]
        both = [solver.eigvalsh(spectrum.blocks(model, couplings, p), overwrite=True) for p in (0, 1)]
        between = max(between, np.abs(both[0] - both[1]).max())
        pairs = max(pairs, max(np.abs(x[1::2] - x[::2]).max() for x in both))
        distinct = np.concatenate([x[::2] if symmetry_class(n) == "GSE" else x for x in both])
        kept = load(n, k + 1)[k]
        gaps = min(gaps, np.diff(kept, axis=-1).min())
        saved = max(saved, np.abs(np.sort(distinct[: kept.size]) - np.sort(kept.ravel())).max())
    return n, symmetry_class(n), samples, between, pairs, gaps, saved


def check_large(n):
    """For N mod 8 = 2 or 6: the odd block of sample 0 against the saved levels of the even block."""
    model = SYK(n)
    odd = solver.eigvalsh(spectrum.blocks(model, spectrum.draw(model, [0])[0], 1), overwrite=True)
    even = np.load(RUNS / "levels" / f"N{n}" / "0000000.npy")[0, 0]
    between = np.abs(odd - even).max()
    return n, symmetry_class(n), 1, between, np.abs(odd[1::2] - odd[::2]).max(), np.diff(even).min(), between


if __name__ == "__main__":
    path, large = DATA / "degeneracy.csv", "--large" in sys.argv
    header = (
        "N,class,samples,largest_even_minus_odd,largest_split_of_pairs,smallest_gap,largest_difference_from_saved\n"
    )
    with jax.enable_x64(), open(path, "a" if large else "w") as f:
        if not large:
            f.write(header)
        for n in (26, 30) if large else range(10, 26, 2):
            row = check_large(n) if large else check(n, 20)
            f.write(",".join(x if isinstance(x, str) else f"{x:.3g}" for x in row) + "\n")
            print(row, flush=True)
