"""Compute the data of every figure. Points that are already saved are skipped.

Curves in time are tables in data/. Scans over the region or over samples keep one file per point in data/points/, which
is not committed, and collect them in one table.

python run.py otoc            # Figs. 5 to 7, q = 4
python run.py entropy         # Figs. 8 to 10, q = 4
python run.py quadratic       # Figs. 11 to 13, q = 2
python run.py trajectories    # sampled couplings at small N
python run.py convergence     # smaller time steps
"""

import sys
from math import comb
from time import perf_counter

import jax
import numpy as np
from common import DATA, read_csv, write_csv
from scipy.linalg import eigvalsh_tridiagonal

from sykx.brownian import BrownianSYK, SizeChain, otoc, renyi2

TIMES = np.arange(0, 241) / 10
COSTS = DATA / "costs.csv"


def point(name, header, compute):
    """Save compute() as a table, and its wall time in costs.csv, unless the table exists."""
    if (DATA / name).exists():
        return
    start = perf_counter()
    with jax.enable_x64():
        rows = compute()
    write_csv(name, header, rows)
    seconds = perf_counter() - start
    new = not COSTS.exists()
    with COSTS.open("a") as file:
        file.write("file,wall_seconds\n" * new + f"{name},{seconds:.1f}\n")
    print(f"{name}: {seconds:.1f} s", flush=True)


def collect(name, column, points):
    """One table from the saved points, with the parameter of each point in front."""
    rows, header = [], None
    for value, file in points:
        header, *lines = (DATA / file).read_text().splitlines()
        rows += [[value, *line.split(",")] for line in lines]
    write_csv(name, [column, *header.split(",")], rows)


def curve(name, n, times, *, max_dt=None, q=4, strings):
    """Correlators of the strings (p, n, m) as columns."""

    def compute():
        columns = [otoc(n, times, shared=p, left=a, right=b, q=q, max_dt=max_dt) for p, a, b in strings]
        return zip(times, *map(np.asarray, columns), strict=True)

    point(name, ["t", *(f"F_{p}_{a}_{b}" for p, a, b in strings)], compute)


def implicit(n):
    return 0.05 if n > 20000 else None


def run_otoc():
    # Figs. 5 and 6: (1,0,0) is F_xx and (0,1,1) is F_xy.
    for n in (100, 200, 400, 800, 1000, 10**4, 10**5, 10**6):
        curve(f"otoc/n{n}.csv", n, TIMES, strings=[(1, 0, 0), (0, 1, 1)], max_dt=implicit(n))
    # Fig. 6(c): one or two operators at time t, two at time 0.
    for n in (800, 10**4, 10**5):
        curve(f"otoc_pairs/n{n}.csv", n, TIMES[:201], strings=[(0, 1, 2), (0, 2, 2)], max_dt=implicit(n))
    # Fig. 7(a): strings of equal length p + n = p + m.
    strings = [(3, 0, 0), (2, 1, 1), (1, 2, 2), (0, 3, 3), (2, 0, 0), (1, 1, 1), (0, 2, 2)]
    for n in (1000, 10**4):
        curve(f"otoc_equal/n{n}.csv", n, TIMES[:201], strings=strings)
    # Fig. 7(b): long times.
    for n in (10**3, 10**4, 10**5):
        curve(f"otoc_late/n{n}.csv", n, np.arange(0, 81) / 2, strings=[(0, 1, 1), (1, 0, 0)], max_dt=0.05)
    point("decay_rates.csv", ["N", "total_1", "total_2", "marked_1", "marked_2"], decay_rates)


def decay_rates():
    """The slowest decay rates of odd products, for q = 4.

    A correlator of one fermion with another depends on the size s of the product and on whether it contains one marked
    fermion x. Write P(s, x in) = (s/N) P(s) + D(s). Then P(s) and D(s) obey separate equations with three terms.
    Both generators are symmetric after a change of scale, so their rates are eigenvalues of symmetric matrices.
    """

    def slowest(diagonal, up, down, count):
        off = np.sqrt(up[:-1] * down[1:])
        size = len(diagonal)
        return -eigvalsh_tridiagonal(diagonal, off, select="i", select_range=(size - count, size - 1))[::-1]

    rows = []
    for n in (20, 100, 1000, 10**4, 10**5, 10**6):
        s = np.arange(1, n, 2, dtype=float)
        o = n - s
        unit = 4 / n**3
        grow, shrink = s * o * (o - 1) * (o - 2) / 6, s * (s - 1) * (s - 2) / 6 * o
        total = slowest(-unit * (grow + shrink), unit * grow, unit * shrink, 3)
        assert abs(total[0]) < 1e-12 * n  # the uniform distribution is stationary
        # Weight that moves together with x, minus the weight that the terms containing x put back.
        d_grow = (s - 1) * o * (o - 1) * (o - 2) / 6 - s * (o - 1) * (o - 2) / 2
        d_shrink = (s - 1) * (s - 2) * (s - 3) / 6 * o - s * (s - 1) * (s - 2) / 6
        marked = slowest(-unit * (grow + shrink), unit * d_grow, unit * d_shrink, 2)
        if n == 20:  # against the full matrix for the groups {x} and the rest
            full = np.sort(-np.linalg.eigvals(SizeChain((1, n - 1)).matrix().toarray()).real)
            for rate in (total[1], total[2], marked[0], marked[1]):
                assert np.abs(full - rate).min() < 1e-10
        rows.append([n, total[1], total[2], marked[0], marked[1]])
    return rows


def run_entropy():
    # Fig. 8: lbar = 10. The entropies of a region and of its complement agree, so the smaller one is used.
    def entropies(n, bar, times):
        return np.column_stack([times, *map(np.asarray, renyi2(n, min(bar, n - bar), times))])

    header = ["t", "S_AC", "S_AD", "I3"]
    for n in (50, 100, 200, 400, 1000, 10**4):
        point(f"entropy_time/n{n}.csv", header, lambda n=n: entropies(n, 10, TIMES[:151]))
    # Figs. 9 and 10: every lbar up to N/2, at the times of the captions.
    times = np.array([0, 0.2, 0.4, 1, 2, 4, 6, 15])
    for n in (50, 100, 200, 400):
        files = {bar: f"points/region/n{n}/lbar{bar}.csv" for bar in range(n // 2 + 1)}
        for bar, name in files.items():
            point(name, header, lambda n=n, bar=bar: entropies(n, bar, times))
        collect(f"entropy_region/n{n}.csv", "lbar", files.items())
    # The same with the region and its complement exchanged.
    files = {bar: f"points/region/n200/lbar{bar}.csv" for bar in (120, 160, 190)}
    for bar, name in files.items():
        point(name, header, lambda bar=bar: complement(200, bar, times))
    collect("entropy_region/n200_complement.csv", "lbar", files.items())
    # Later than the last time of the paper.
    late = np.array([15, 20, 30, 60])
    files = {bar: f"points/region/n200_late/lbar{bar}.csv" for bar in (1, 10, 50, 100)}
    for bar, name in files.items():
        point(name, header, lambda bar=bar: entropies(200, bar, late))
    collect("entropy_region/n200_late.csv", "lbar", files.items())
    # Beyond the largest N of the paper, for equal regions.
    for n in (1000, 2000):
        point(f"entropy_region/n{n}_half.csv", header, lambda n=n: entropies(n, n // 2, times))


def complement(n, region, times):
    """The entropies of the larger region, from the chain itself: renyi2 would exchange it with the smaller one."""
    start = np.zeros((region + 1, n - region + 1))
    start[:, 0] = [comb(region, k) / 2**region for k in range(region + 1)]
    end = np.asarray(SizeChain((region, n - region)).evolve(start, times))
    ac = -np.log(end[:, :, 0].sum(axis=1))
    ad = (n / 2 - region) * np.log(2) - np.log(end[:, 0].sum(axis=1))
    return np.column_stack([times, ac, ad, n / 2 * np.log(2) - ac - ad])


def run_average():
    """S_AD averaged over all regions, on a fine grid in time (the text about Fig. 10)."""
    times = np.arange(81) / 10
    for n in (50, 100, 200, 400):
        files = {bar: f"points/average/n{n}/lbar{bar}.csv" for bar in range(n // 2 + 1)}
        for bar, name in files.items():

            def compute(n=n, bar=bar):
                r = renyi2(n, bar, times)
                return np.column_stack([times, np.asarray(r.ac), np.asarray(r.ad)])

            point(name, ["t", "S_AC", "S_AD"], compute)
        columns = [read_csv(name) for name in files.values()]
        weights = np.array([1 if 2 * bar == n else 2 for bar in files]) / (n + 1)  # lbar and N - lbar agree
        mean = [sum(w * c[key] for w, c in zip(weights, columns, strict=True)) for key in ("S_AC", "S_AD")]
        half = columns[-1]["S_AD"]
        write_csv(
            f"entropy_average/n{n}.csv",
            ["t", "mean_S_AC", "mean_S_AD", "S_AD_half"],
            zip(times, *mean, half, strict=True),
        )


def run_quadratic():
    header = ["t", "S_AC", "S_AD", "I3"]
    times = np.arange(0, 61) / 20
    for n in (10, 20, 50, 100):
        curve(f"quadratic/otoc_n{n}.csv", n, times, q=2, strings=[(1, 0, 0), (0, 1, 1)])

    def entropies(n, bar, times):
        return np.column_stack([times, *map(np.asarray, renyi2(n, min(bar, n - bar), times, q=2))])

    for n in (20, 50, 100, 200, 400, 1000):
        point(f"quadratic/entropy_n{n}.csv", header, lambda n=n: entropies(n, 10, times))
    few = np.array([0, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 15])
    files = {bar: f"points/quadratic/lbar{bar}.csv" for bar in range(101)}
    for bar, name in files.items():
        point(name, header, lambda bar=bar: entropies(200, bar, few))
    collect("quadratic/region_n200.csv", "lbar", files.items())


def run_trajectories():
    """Sampled couplings, without any use of the permutation symmetry. Three time steps show the error of the step."""
    times = np.array([0.5, 1.0, 2.0, 4.0])
    batches = {8: (8, 1000), 12: (8, 250)}
    header = ["t", "samples", *(f"{x}_{y}" for x in ("mean", "square") for y in QUANTITIES)]
    for n, (count, size) in batches.items():
        for max_dt in (0.08, 0.04, 0.02):
            files = {batch: f"points/trajectories/n{n}_dt{max_dt}_{batch}.csv" for batch in range(count)}
            for batch, name in files.items():
                point(name, header, lambda n=n, h=max_dt, b=batch, size=size: sample(n, times, h, b, size))
            collect(f"trajectories/n{n}_dt{max_dt}.csv", "batch", files.items())


QUANTITIES = ["F_1_0_0", "F_0_1_1", "F_0_2_1", "F_1_1_1", "purity_AC", "purity_AD"]


def sample(n, times, max_dt, batch, size):
    """Sums over trajectories, with dense matrices on all qubits."""
    brownian = BrownianSYK(n)
    keys = jax.random.split(jax.random.key(1000 * batch + round(1000 * max_dt)), size)
    blocks = np.asarray(jax.lax.map(lambda k: brownian.trajectory(k, times, max_dt), keys, batch_size=50))
    dim = 2 ** (n // 2)
    states = np.arange(dim)
    odd = np.bitwise_count(states) & 1
    u = np.zeros((size, len(times), dim, dim), complex)
    for parity in (0, 1):
        basis = states[odd == parity]
        u[..., basis[:, None], basis] = blocks[:, :, parity]
    psi = majoranas(n)
    half = n // 2
    exchange = np.eye(dim)  # moves the second half of the fermions to the first half, up to signs
    for k in range(half):
        exchange = exchange @ (psi[k] - psi[k + half]) / np.sqrt(2)
    rows = []
    for k, t in enumerate(times):
        v = u[:, k]

        def correlator(x, y, v=v):
            moved = v.conj().mT @ x @ v @ y
            return np.einsum("sij,sji->s", moved, moved).real / dim

        pair = psi[1] @ psi[2]
        values = np.stack(
            [
                correlator(psi[0], psi[0]),
                correlator(psi[0], psi[5]),
                correlator(pair, psi[7]),
                correlator(pair, psi[2] @ psi[6]),
                purity(v, half),
                purity(v @ exchange, half),
            ]
        )
        rows.append([t, size, *values.mean(axis=1), *(values**2).mean(axis=1)])
    return rows


def majoranas(n):
    """Operators with square 1 on n/2 qubits: X or Y on a qubit after Z on the qubits below. Bit k is qubit k."""
    x, y, z, one = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1]), np.eye(2)
    out = []
    for qubit in range(n // 2):
        for pauli in (x, y):
            matrix = np.eye(1)
            for k in range(n // 2):
                matrix = np.kron(z if k < qubit else pauli if k == qubit else one, matrix)
            out.append(matrix)
    return out


def purity(u, region):
    """Purity of the first `region` fermions at both times in the state |U>>, by a partial trace over the qubits."""
    a = 2 ** (region // 2)
    b = u.shape[-1] // a
    m = u.reshape(-1, b, a, b, a).transpose(0, 2, 4, 1, 3).reshape(-1, a * a, b * b)
    rho = m @ m.conj().mT / (a * b)
    return np.sum(np.abs(rho) ** 2, axis=(1, 2))


def run_convergence():
    """The implicit curves again: with steps twice as large, and at N = 10^4, where otoc/ has the positive series."""
    both = [(1, 0, 0), (0, 1, 1)]
    for n in (10**5, 10**6):
        curve(f"convergence/n{n}_dt0.1.csv", n, TIMES, strings=both, max_dt=0.1)
    curve("convergence/n10000_dt0.05.csv", 10**4, TIMES, strings=both, max_dt=0.05)


if __name__ == "__main__":
    globals()["run_" + sys.argv[1]]()
