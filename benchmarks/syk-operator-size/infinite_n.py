"""Sizes at infinite N for q = 4, 6, 8, 32, 64 and 128, from the large-N equations on the contour with e^(-mu n) inserted.

python infinite_n.py run Q       computes the missing points, one saved file for each (resumes)
python infinite_n.py sizes       computes P_n at infinite temperature for q = 4 and 8
python infinite_n.py collect     extrapolates the spacing to zero and writes the tables in data/
python infinite_n.py check Q B   computes the added size again on finer grids and compares it with the table
"""

import sys
from time import perf_counter

import jax
import numpy as np
from gaussianx.experiment import Config, Run, read_rows, sweep, write_rows
from scipy.interpolate import CubicSpline
from settings import BETAS, DATA, FIGURE_8_TIMES, MU_HATS, RUNS, THERMAL_BETAS, TIMES, scale

from sykx import large_n
from sykx.operator_size import large_q_angles, large_q_delta, solve_growth

ROOT = RUNS / "infinite_n"
LAST_TIME = {0.0: 4.0, 1.0: 4.0, 2.0: 4.0, 4.0: 5.0, 8.0: 8.0, 16.0: 10.0}
SPACING = 0.07  # on the coarse grid, in units of 1/curly J
GRID = {4: (BETAS, MU_HATS), 6: (BETAS[:5], (1.0,)), 8: (BETAS[:5], (1.0,)), 32: ((0.0, 2.0, 8.0), (1.0, 2.0))}
GRID[64] = GRID[128] = GRID[32]
SIZES = 128  # number of sizes in the discrete Fourier transform for P_n
RADIUS = 1e-7 ** (1 / SIZES)  # P_(k + SIZES) enters P_k with the factor 1e-7


class Point(Config):
    q: int
    beta: float
    fine: bool
    small_mu: float


def small_mu(q, beta):
    """The step for the derivative at mu = 0.

    The relative error of the central difference is (step * q * S)^2 / 3 if the added sizes are of the order of q S, as
    in Eq. 5.10 with S = (sinh(alpha t) / alpha)^2. The step keeps step * q * S below 0.02 at the last time.
    """
    alpha = large_q_angles(beta)[0]
    return min(1e-5, float(0.02 / (q * (np.sinh(alpha * LAST_TIME[beta]) / alpha) ** 2)))


def point(q, beta, fine):
    return Point(q=q, beta=beta, fine=fine, small_mu=small_mu(q, beta))


def grids(beta, factor):
    """Numbers of points on a quarter of the circle and on a branch in real time.

    `factor` is 2 on the coarse grid and 3 on the fine grid.
    """
    return [max(1, int(np.ceil(x / SPACING / 2))) * factor for x in (beta / 4, LAST_TIME[beta])]


def compute(config, run):
    start, unit = perf_counter(), scale(config.q)
    points, steps = grids(config.beta, 3 if config.fine else 2)
    mus = [mu_hat / (config.q * large_q_delta(config.beta, config.q)) for mu_hat in GRID[config.q][1]]
    mus = np.array([0.0, config.small_mu, -config.small_mu, *mus])
    results, g = [], None
    with jax.enable_x64():
        for mu in mus:
            beta, last = unit * config.beta, unit * LAST_TIME[config.beta]
            out = solve_growth(beta, last, mu, config.q, points=points, steps=steps, start=g, tolerance=1e-12)
            g = out.g if g is None else g
            results.append(out)
        arrays = {name: np.stack([getattr(r, name) for r in results]) for name in ("growth", "delta", "change")}
        run.save_arrays({"mu": mus, "times": np.asarray(results[0].times) / unit, **arrays})
    return {"seconds": perf_counter() - start, "matrix": 4 * (points + steps)}


def sizes():
    """P_n at size n = 1 + (q - 2) k from G_mu at complex mu, with y = exp(-(q - 2) mu) on a circle of radius RADIUS."""
    cost = []
    for q in (4, 8):
        start, unit, tables, changes = perf_counter(), scale(q), [], []
        y = RADIUS * np.exp(2j * np.pi * np.arange(SIZES // 2 + 1) / SIZES)
        mus = -np.log(y) / (q - 2)
        for factor in (2, 3):
            points, steps = 1, grids(0.0, factor)[1]
            with jax.enable_x64():
                runs = [solve_growth(0.0, unit * 4.0, mu, q, points=points, steps=steps, tolerance=1e-12) for mu in mus]
            times = np.asarray(runs[0].times) / unit
            ratio = np.stack([np.asarray(r.growth) for r in runs]) * np.exp(mus)[:, None]
            p = np.fft.irfft(ratio.conj(), SIZES, axis=0) / RADIUS ** np.arange(SIZES)[:, None]
            tables.append(np.stack([at_times(times, row, FIGURE_8_TIMES) for row in p]))
            changes.append(max(float(r.change) for r in runs))
        p, change, seconds = extrapolate(*tables)[: SIZES // 2], max(changes), perf_counter() - start
        rows = [
            {"q": q, "time": t, "k": k, "size": 1 + (q - 2) * k, "p": p[k, i], "error": abs(p[k, i] - tables[1][k, i])}
            | {"change": change}
            for i, t in enumerate(FIGURE_8_TIMES)
            for k in range(len(p))
        ]
        write_rows(DATA / f"infinite_n_sizes_q{q}.csv", rows)
        cost.append({"q": q, "solutions": 2 * len(mus), "largest_change": change, "seconds": seconds})
    write_rows(DATA / "infinite_n_sizes_cost.csv", cost)


def at_times(times, values, targets):
    """Interpolate a function that is even in time."""
    return CubicSpline(np.concatenate([-times[::-1], times]), np.concatenate([values[::-1], values]))(targets)


def extrapolate(coarse, fine, ratio=1.5):
    """Remove the error of second order in the spacing. `ratio` is the coarse spacing divided by the fine one."""
    return fine + (fine - coarse) / (ratio**2 - 1)


def half_way(beta, q, points=2**14):
    """G(beta/2) in the paper's normalization from the equations without the twist, and the last change of the solver."""
    if beta == 0:
        return 1.0, 0.0
    with jax.enable_x64():
        solution = large_n.solve(scale(q) * beta, q, points=points)
        middle = len(solution.g) // 2  # beta/2 is between two points, and G has its minimum there
        return float(2 * solution.g[middle] - (solution.g[middle + 1] - solution.g[middle]) / 4), float(solution.change)


def collect():
    growth, generating, thermal, cost = [], [], [], []
    for q, (betas, mu_hats) in GRID.items():
        for beta in betas:
            runs = [Run.of(point(q, beta, fine), ROOT) for fine in (False, True)]
            if not all(run.complete for run in runs):
                print("missing", q, beta)
                continue
            data = [run.load_arrays() for run in runs]
            times = [t for t in TIMES if t <= LAST_TIME[beta]]
            logs = [np.stack([at_times(d["times"], np.log(row.real), times) for row in d["growth"]]) for d in data]
            change = max(d["change"].max() for d in data)
            step = data[0]["mu"][1]
            for run, d in zip(runs, data, strict=True):
                cost.append(
                    {"q": q, "beta": beta, "small_mu": step, "largest_change": d["change"].max(), **run.metrics}
                )

            slopes = [(row[2] - row[1]) / (2 * step) for row in logs]
            best = extrapolate(*slopes)
            for t, value, error in zip(times, best, np.abs(best - slopes[1]), strict=True):
                growth.append({"q": q, "beta": beta, "time": t, "size_change": value, "error": error, "change": change})
            best = extrapolate(*logs)
            for i, mu_hat in enumerate(mu_hats, start=3):
                for t, value, error in zip(times, best[i], np.abs(best[i] - logs[1][i]), strict=True):
                    row = {"q": q, "beta": beta, "mu_hat": mu_hat, "mu": data[0]["mu"][i], "time": t}
                    generating.append(row | {"log_growth": value, "error": error, "change": change})
            deltas = [d["delta"] for d in data]
            slopes = [(d[1] - d[2]) / (4 * step) for d in deltas]
            exact, _ = half_way(beta, q)
            thermal.append(
                {
                    "q": q,
                    "beta": beta,
                    "delta": exact,
                    "delta_from_contour": extrapolate(*[d[0] for d in deltas]),
                    "variance_per_n": extrapolate(*slopes),
                    "variance_error": abs(extrapolate(*slopes) - slopes[1]),
                }
            )
    write_rows(DATA / "infinite_n_growth.csv", growth)
    write_rows(DATA / "infinite_n_generating.csv", generating)
    write_rows(DATA / "infinite_n_thermal.csv", thermal)
    write_rows(DATA / "infinite_n_cost.csv", cost)
    curve = [(q, beta, *half_way(beta, q)) for q in (4, 6, 8) for beta in THERMAL_BETAS]
    write_rows(DATA / "infinite_n_figure7.csv", curve, ["q", "beta", "delta", "change"])
    rows = []
    for beta in (100.0, 200.0, 400.0, 800.0):  # the coefficient c(4) of Eq. 5.3 and the error of Eq. 5.2 for q = 4
        delta, change = half_way(beta, 4, 2**16)
        row = {"q": 4, "beta": beta, "delta": delta, "coefficient": delta * (beta / np.pi) ** 0.5}
        rows.append(row | {"relative_difference": delta / large_q_delta(beta, 4) - 1, "change": change})
    write_rows(DATA / "low_temperature.csv", rows)


def check(q, beta):
    """Compute the added size on two finer grids, extrapolate, and compare with the saved table."""
    unit, step, slopes = scale(q), small_mu(q, beta), []
    saved = [r for r in read_rows(DATA / "infinite_n_growth.csv", default=float) if (r["q"], r["beta"]) == (q, beta)]
    for factor in (3, 4):
        points, steps = grids(beta, factor)
        with jax.enable_x64():
            arguments = {"points": points, "steps": steps, "tolerance": 1e-12}
            runs = [solve_growth(unit * beta, unit * LAST_TIME[beta], mu, q, **arguments) for mu in (step, -step)]
        times, logs = np.asarray(runs[0].times) / unit, [np.log(np.asarray(r.growth).real) for r in runs]
        slopes.append(at_times(times, (logs[1] - logs[0]) / (2 * step), [r["time"] for r in saved]))
    for row, value in zip(saved, extrapolate(*slopes, ratio=4 / 3), strict=True):
        difference = row["size_change"] - value
        print(
            f"t = {row['time']:g}: saved {row['size_change']:.6f}, saved minus new {difference:+.1e}, error {row['error']:.1e}"
        )


if __name__ == "__main__":
    command, *numbers = sys.argv[1:]
    if command == "sizes":
        sizes()
    elif command == "collect":
        collect()
    elif command == "check":
        check(int(numbers[0]), float(numbers[1]))
    else:
        q = int(numbers[0])
        sweep([point(q, beta, fine) for fine in (False, True) for beta in GRID[q][0]], compute, root=ROOT)
