"""Claims that need the levels of many samples at once (Sections 3 and 8, and Appendix F).

- data/autocorrelation.csv: the connected correlation of |Z(beta, t)|^2 at two late times (Eq. 59) against
  <Z(2 beta)>^2 g(dt; 2 beta) (Eq. 62), for the smallest N mod 8 = 0 where no level is degenerate, and for N mod 8 = 2.
- data/ramp.csv: the connected form factor against Eq. 44 for each ensemble, with the density of separate samples.
- data/quenched.csv: the average of |Z(beta, t)|^2 / Z(beta)^2 against the ratio of averages (footnote 7).
- data/trace_pairs.csv: F(2,2) - 1 (Eq. 122) against 2 f_2 = 2 / binomial(N, 4), and f_k from its two forms.

    python correlation_tests.py
"""

from itertools import combinations, pairwise, product
from math import comb

import jax
import numpy as np
from levels import load
from reduce import TIMES, jackknife, write_csv

from sykx import symmetry_class
from sykx.form_factor import Moments, form_factor, moments, partition_function, ramp_and_plateau
from sykx.spectrum import DYSON, sectors


def autocorrelation(n, samples, beta, groups=20):
    degeneracy = sectors(n)[1]
    levels = load(n, samples).reshape(samples, -1)
    # 200 times on the plateau, far beyond the inverse of the smallest gaps, and each of them shifted by dt.
    late = np.geomspace(1e6, 1e8, 200)
    shifts = np.array([0, 0.5, 1, 2, 3, 4, 6, 8, 12, 20, 40])
    square = np.empty((groups, len(shifts), len(late)))
    product_mean = np.empty_like(square)
    double = np.empty((groups, len(shifts)))
    for k, part in enumerate(np.split(levels, groups)):
        z = np.abs(partition_function(part, np.array([beta]), (late + shifts[:, None]).ravel(), degeneracy)[:, 0]) ** 2
        z = np.asarray(z).reshape(len(part), len(shifts), len(late))
        square[k], product_mean[k] = z.mean(0), (z * z[:, :1]).mean(0)
        exact = np.asarray(partition_function(part, np.array([2 * beta]), shifts, degeneracy))[:, 0]
        double[k] = np.mean(np.abs(exact) ** 2, 0)

    def statistic(a, b, c):
        left = np.mean(b - a * a[:1], axis=1)  # Eq. 59, averaged over the late times
        return np.stack([left, c, left / c])

    best, error = jackknife([square, product_mean, double], statistic)
    return [(n, samples, beta, dt, *best[:, i], error[2, i]) for i, dt in enumerate(shifts)]


def ramps(n, samples, groups=20):
    """The connected form factor over Eq. 44 for the ensemble of N, and for the two other ensembles.

    The density of levels in Eq. 44 comes from the first half of the samples, and g_c from the second half.
    """
    blocks, degeneracy = sectors(n)
    levels = load(n, samples)
    first, second = levels[: samples // 2], levels[samples // 2 :].reshape(samples // 2, -1)
    edges = np.linspace(-0.12 * n, 0.12 * n, 1201)
    energy, step = (edges[1:] + edges[:-1]) / 2, edges[1] - edges[0]
    density = np.histogram(first, edges)[0] / (len(first) * blocks * step)
    betas, times = np.array([0.0, 1.0, 5.0]), TIMES[TIMES > 10]
    parts = [moments(x, betas, times, degeneracy) for x in np.split(second[: len(second) // groups * groups], groups)]
    result = form_factor(Moments(*(np.stack(x) for x in zip(*parts, strict=True))), degeneracy)
    norm = np.mean([x.norm for x in parts], axis=0)
    rows = []
    for i, beta in enumerate(betas):
        exact = {
            name: np.asarray(ramp_and_plateau(times, beta, energy, density, name, blocks, degeneracy)) / norm[i] ** 2
            for name in DYSON
        }
        # The error is the scatter over the 64 times in a bin, over the square root of 64.
        for low, high in pairwise(np.geomspace(30, 3e5, 17)):
            inside = (times >= low) & (times < high)
            connected = result.connected[i][inside]
            ratios = [float(np.mean(connected) / np.mean(exact[name][inside])) for name in DYSON]
            own = np.asarray(connected / exact[symmetry_class(n)][inside])
            rows.append((n, samples, beta, np.sqrt(low * high), *ratios, own.mean(), own.std() / np.sqrt(len(own))))
    return rows


def quenched(n, samples, groups=20):
    """The average of |Z(beta, t)|^2 / Z(beta)^2 over the average of its numerator and denominator (footnote 7)."""
    levels = load(n, samples).reshape(samples, -1)
    betas, times = np.array([1.0, 5.0]), np.array([1.0, 10.0, 100.0, 1e3, 1e5])
    z = np.abs(partition_function(levels, betas, times)) ** 2
    norm = np.asarray(partition_function(levels, betas, np.zeros(1)).real)
    z, norm = (np.asarray(x).reshape(groups, -1, 2, x.shape[-1]) for x in (z, norm))
    parts = [(z / norm**2).mean(1), z.mean(1), norm.mean(1)]
    best, error = jackknife(parts, lambda q, a, b: q / (a / b**2))
    return [(n, samples, b, t, best[i, j], error[i, j]) for i, b in enumerate(betas) for j, t in enumerate(times)]


def f_k(n, k):
    """The second form in Appendix F, a sum over the number m of negative signs."""
    values = [sum((-1) ** p * comb(m, p) * comb(n - m, 4 - p) for p in range(5)) for m in range(n + 1)]
    return sum(comb(n, m) * (v / comb(n, 4)) ** k for m, v in enumerate(values)) / 2**n


def f_k_by_sum(n, k):
    """The first form: every choice of N signs."""
    terms = list(combinations(range(n), 4))
    total = 0.0
    for signs in product((1, -1), repeat=n):
        total += (sum(signs[a] * signs[b] * signs[c] * signs[d] for a, b, c, d in terms) / len(terms)) ** k
    return total / 2**n


def trace_pairs():
    rows = []
    for n in (10, 12, 14, 16, 18, 20):
        levels = load(n)
        levels = levels.reshape(len(levels), -1)
        trace = np.mean(levels**2, axis=1)
        ratio = trace**2 / trace.mean() ** 2
        value, error = ratio.mean() - 1, np.std((trace / trace.mean() - 1) ** 2) / np.sqrt(len(trace))
        rows.append((n, len(levels), value, error, 2 * f_k(n, 2), 2 / comb(n, 4), f_k(n, 200) * 2 ** (n - 1)))
    for n, k in ((8, 2), (8, 3), (8, 6), (10, 4)):
        assert np.isclose(f_k(n, k), f_k_by_sum(n, k), rtol=1e-12)
    return rows


if __name__ == "__main__":
    with jax.enable_x64():
        rows = autocorrelation(16, 20000, 0.0) + autocorrelation(16, 20000, 2.5)
        rows += autocorrelation(18, 10000, 0.0) + autocorrelation(18, 10000, 2.5)
        header = ["N", "samples", "beta", "dt", "h_eq59", "square_2beta", "ratio", "ratio_error"]
        write_csv("autocorrelation.csv", header, rows)
        rows = [
            row
            for n, m in ((16, 20000), (18, 20000), (20, 6000), (22, 4000), (24, 800), (26, 200))
            for row in ramps(n, m)
        ]
        header = [
            "N",
            "samples",
            "beta",
            "time",
            "over_GOE",
            "over_GUE",
            "over_GSE",
            "over_own_class",
            "error",
        ]
        write_csv("ramp.csv", header, rows)
        rows = quenched(16, 20000) + quenched(18, 20000) + quenched(20, 4000) + quenched(22, 4000)
        write_csv("quenched.csv", ["N", "samples", "beta", "time", "ratio", "error"], rows)
        header = ["N", "samples", "F22_minus_1", "error", "two_f2", "two_over_binomial", "f200_over_2_to_1_minus_N"]
        write_csv("trace_pairs.csv", header, trace_pairs())
