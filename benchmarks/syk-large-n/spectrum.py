r"""All energies of single random Hamiltonians with q = 4, for Fig. 13 (N = 32) and the counts of levels in Section 5.

python spectrum.py run N [SECONDS]   computes the missing blocks for N; saves its state and stops after SECONDS (default 480)
python spectrum.py check             compares with SYK.levels for N from 8 to 26
python spectrum.py collect           writes data/levels.nc and tests the moments of every spectrum

For N mod 8 = 0 the Majorana operators can be real matrices. Then H is real and symmetric, and a block with N = 32 fits
in 4.3 GB in single precision. Its eigenvalues have an error of the order of 1e-6 J.
"""

import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

import jax
import numpy as np
import scipy.linalg
import xarray
from gaussianx.experiment import write_arrays, write_rows
from settings import DATA, RUNS

from sykx import SYK, chords
from sykx.model import majorana, product, symmetry_class

ROOT = RUNS / "spectrum"
SAMPLES = {24: 16, 26: 8, 28: 2, 30: 1, 32: 1}
BAND, CHUNK = 64, 1024


def real_majoranas(n):
    r"""N Majorana operators $\sqrt{2}\psi_i$, N divisible by 8, as real matrices, and the mask of the parity $\pm Z^{mask}$.

    An operator (phase, flip, sign) is $i^{phase} X^{flip} Z^{sign}$, as in `sykx.model`. A product of X, Y and Z is real if
    it has an even number of factors Y. Seven imaginary strings on three qubits anticommute with each other. Times Y on
    a fourth qubit they are real, X on that qubit is the eighth operator, and Z on it anticommutes with all eight.
    """
    seven = [((f & s).bit_count(), f, s) for f, s in ((1, 1), (2, 3), (3, 6), (4, 7), (5, 4), (6, 5), (7, 2))]
    eight = [(p + 1, f | 8, s | 8) for p, f, s in seven] + [(0, 8, 0)]
    out, parity = [], 0
    for k in range(n // 8):
        out += [(p % 4, f << 4 * k, s << 4 * k | parity) for p, f, s in eight]
        parity |= 8 << 4 * k
    return out, parity


def build(n, couplings, block, dtype):
    """One block of H as a dense matrix. For N mod 8 = 0 it is real."""
    if n % 8:
        strings, mask = [majorana(i) for i in range(n)], 2 ** (n // 2) - 1
    else:
        strings, mask = real_majoranas(n)
    states = np.arange(2 ** (n // 2), dtype=np.uint32)
    basis = states[np.bitwise_count(states & np.uint32(mask)) % 2 == block]
    index = np.zeros(len(states), dtype=np.int64)
    index[basis] = np.arange(len(basis))
    h = np.zeros((len(basis), len(basis)), dtype)
    column = np.arange(len(basis))
    for four, coupling in zip(combinations(strings, 4), couplings, strict=True):
        phase, flip, sign = product(four)
        value = -coupling / 4 * 1j**phase  # i^(q/2) = -1, and 1/sqrt(2) for each operator
        if n % 8 == 0:
            assert value.imag == 0
            value = value.real
        signs = 1 - 2 * (np.bitwise_count(basis & np.uint32(sign)) % 2).astype(np.float32)
        h[index[basis ^ np.uint32(flip)], column] += dtype(value) * signs
    return h


def multiply(a, v):
    """A times v, from the entries on and below the diagonal."""
    out = np.zeros_like(v)
    for j in range(0, len(a), CHUNK):
        k = j + CHUNK
        lower = np.tril(a[j:k, j:k])
        out[j:k] += lower @ v[j:k] + np.tril(lower, -1).conj().T @ v[j:k]
        if k < len(a):
            out[k:] += a[k:, j:k] @ v[j:k]
            out[j:k] += a[k:, j:k].conj().T @ v[k:]
    return out


def reduce_to_band(a, first, seconds):
    """Householder reduction to BAND diagonals below the main one, in place, from column `first`.

    Only the entries on and below the diagonal are kept up to date. Returns the column where it stopped.
    """
    begin, n = perf_counter(), len(a)
    for k in range(first, n - BAND - 1, BAND):
        if perf_counter() - begin > seconds:
            return k
        m = k + BAND
        width = min(BAND, n - m)
        (factors, tau), r = scipy.linalg.qr(a[m:, k:m], mode="raw", check_finite=False)
        v = np.tril(np.asarray(factors)[:, :width], -1)
        v[np.arange(width), np.arange(width)] = 1
        a[m:, k:m] = 0
        a[m : m + width, k:m] = np.triu(r)[:width]
        # Q = 1 - V T V^+, with 1/T + 1/T^+ = V^+ V
        overlap = v.conj().T @ v
        inverse = np.triu(overlap, 1) + np.diag(1 / np.where(tau == 0, 1, tau))
        t = scipy.linalg.solve_triangular(inverse, np.eye(width, dtype=a.dtype))
        t[:, tau == 0] = 0
        trailing = a[m:, m:]
        w = multiply(trailing, v @ t)
        w -= v @ (t.conj().T @ (v.conj().T @ w)) / 2
        for j in range(0, n - m, CHUNK):
            trailing[j:, j : j + CHUNK] -= v[j:] @ w[j : j + CHUNK].conj().T + w[j:] @ v[j : j + CHUNK].conj().T
    return n


def eigenvalues(a):
    """From the lower band, in double precision."""
    n = len(a)
    band = np.zeros((BAND + 1, n), np.result_type(a.dtype, np.float64))
    for d in range(BAND + 1):
        band[d, : n - d] = np.diagonal(a, -d)
    return scipy.linalg.eig_banded(band, lower=True, eigvals_only=True, check_finite=False)


def path(n, sample, block):
    return ROOT / f"n{n}_s{sample}_b{block}.npy"


def blocks(n):
    """N mod 8 = 2 and 6: both blocks have the same levels."""
    return (0,) if symmetry_class(n) == "GUE" else (0, 1)


def couplings(n, sample):
    with jax.enable_x64():
        return np.asarray(SYK(n).sample(jax.random.fold_in(jax.random.key(n), sample)))


def run(n, seconds):
    begin = perf_counter()
    ROOT.mkdir(parents=True, exist_ok=True)
    dtype = np.float32 if n % 8 == 0 else np.complex64
    state, position = ROOT / f"n{n}_matrix.npy", ROOT / f"n{n}_position.txt"
    log = ROOT / f"n{n}_seconds.txt"
    for sample in range(SAMPLES[n]):
        for block in blocks(n):
            if path(n, sample, block).exists():
                continue
            if perf_counter() - begin > seconds:
                return
            here = f"{sample} {block}"
            first = 0
            if position.exists() and position.read_text().rsplit(" ", 1)[0] == here:
                first, a = int(position.read_text().rsplit(" ", 1)[1]), np.load(state)
            else:
                a = build(n, couplings(n, sample), block, dtype)
            stop = reduce_to_band(a, first, seconds - (perf_counter() - begin))
            print(n, sample, block, "column", stop, f"{perf_counter() - begin:.0f} s", flush=True)
            if stop < len(a):
                position.unlink(missing_ok=True)
                np.save(state, a)
                position.write_text(f"{here} {stop}")
            else:
                np.save(path(n, sample, block), eigenvalues(a))
                position.unlink(missing_ok=True)
                state.unlink(missing_ok=True)
                print(n, sample, block, "done", f"{perf_counter() - begin:.0f} s", flush=True)
            del a  # two matrices do not fit in memory for N = 32
            with log.open("a") as f:
                f.write(f"{here} {stop} {perf_counter() - begin:.0f}\n")


def check():
    """N = 24 and 26 have blocks larger than CHUNK, so they test every part of the reduction."""
    rows = []
    for n in (8, 10, 12, 16, 20, 24, 26):
        j = couplings(n, 0)
        with jax.enable_x64():
            exact = np.sort(np.asarray(SYK(n).levels(j)).ravel())
        ours = []
        for block in blocks(n):
            a = build(n, j, block, np.float32 if n % 8 == 0 else np.complex64)
            reduce_to_band(a, 0, np.inf)
            ours.append(eigenvalues(a) if len(a) > BAND + 1 else np.linalg.eigvalsh(a))
        levels = np.sort(np.ravel(ours * (2 // len(ours))))
        rows.append({"n": n, "largest_difference": np.abs(levels - exact).max()})
        print(rows[-1], flush=True)
    write_rows(DATA / "levels_check.csv", rows)


def collect():
    moments = []
    data = xarray.Dataset(attrs={"q": 4, "units": "J", "seed": "jax.random.fold_in(jax.random.key(N), sample)"})
    for n, samples in SAMPLES.items():
        found = [[path(n, s, b) for b in blocks(n)] for s in range(samples)]
        if not all(Path(p).exists() for row in found for p in row):
            print("missing: N =", n)
            continue
        values = np.stack([[np.load(p) for p in row] for row in found]).astype(np.float32)
        for sample in range(samples):
            # Tr H^2/2^(N/2) is the sum of the squares of the couplings times 2^(-q), exactly.
            e = values[sample].astype(float)
            exact, second = np.sum(couplings(n, sample) ** 2) / 16, np.mean(e**2)
            moments.append(
                {
                    "n": n,
                    "sample": sample,
                    "mean": e.mean(),
                    "second_moment": second,
                    "exact": exact,
                    "relative_difference": second / exact - 1,
                    "kurtosis": np.mean(e**4) / second**2,
                    "expected_kurtosis": 2 + chords.crossing(n, 4),
                }
            )
            assert abs(second / exact - 1) < 1e-4, (n, sample)
        note = "both blocks" if len(blocks(n)) == 2 else "one block; the other has the same levels"
        data[f"n{n}"] = ((f"sample_{n}", f"block_{len(blocks(n))}", f"level_{n}"), values, {"note": note})
    write_arrays(DATA / "levels.nc", data)
    write_rows(DATA / "levels_moments.csv", moments)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 480)
    else:
        {"check": check, "collect": collect}[sys.argv[1]]()
