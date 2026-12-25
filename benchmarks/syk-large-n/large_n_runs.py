"""Solves the large-N equations at every point of Figs. 9, 11, 12, 15 and 16. Finished points are kept in runs/.

python large_n_runs.py strong [SECONDS]   q from 2.5 to 20 at beta curly J from 25 to 400: Figs. 9 and 12, Eq. 3.166
python large_n_runs.py chaos [SECONDS]    Fig. 11: q = 4 from beta curly J = 0.1 to 100, and q = 32 and 64
python large_n_runs.py checks [SECONDS]   some points of Fig. 11 again on finer and on longer grids
python large_n_runs.py hot [SECONDS]      infinite temperature, for Table I of arXiv:1812.08657
python large_n_runs.py sizes [SECONDS]    q = 4 at the temperatures of the size growth in the pull request syk-operator-size
python large_n_runs.py curves             Figs. 15 and 16
python large_n_runs.py limits             cutoffs and failures of the solver in imaginary time and of the thermal kernel
python large_n_runs.py collect            writes the tables in data/

No new point starts after SECONDS (default 480). Run the command again to go on.
"""

import sys
from time import perf_counter

import jax
import numpy as np
import xarray
from gaussianx.experiment import Config, Run, sweep, write_arrays, write_rows
from settings import CHAOS_BETAS, DATA, FIGURE_15, FIGURE_16, HOT, LARGE_Q_BETAS, LARGE_QS, QS, RUNS, STRONG

from sykx import chaos, large_n, limits, real_time
from sykx.conventions import curly_j

THETA = np.pi * np.linspace(0.5, 1, 33)  # the range in which the paper fits alpha_G (Appendix G)


class Point(Config):
    """`cutoff` is omega_max in units of curly J. `length` is T times the decay rate of G_R in the large-q formula."""

    q: float
    beta_curly_j: float
    cutoff: float = 36.0
    length: float = 28.0


def size(config):
    v = limits.large_q_v(config.beta_curly_j)
    time = config.length * config.q * config.beta_curly_j / (2 * np.pi * v)  # in units of 1/curly J
    return 2 ** int(np.ceil(np.log2(2 * time * config.cutoff / np.pi)))


def compute(config, run):
    start = perf_counter()
    # An integer q gives integer powers.
    q = int(config.q) if config.q == int(config.q) else config.q
    unit, points = curly_j(q), size(config)
    beta = config.beta_curly_j / unit
    with jax.enable_x64():
        s = real_time.solve(beta, q, points=points, omega_max=config.cutoff * unit)
        row = {
            "points": points,
            "change": float(s.change),
            "rho_end": float(abs(s.rho[0]) * unit),
            "retarded_end": float(abs(s.retarded[0])),
            "energy": float(s.energy),
        }
        growth = chaos.exponent(s, q)
        row |= {
            "exponent": float(growth.exponent),
            "eigenvalue_error": float(growth.eigenvalue - 1),
            "newton_change": float(growth.change / growth.exponent),
        }
        g = np.asarray(real_time.imaginary_time(s, THETA * beta / (2 * np.pi)))
        run.save_arrays({"theta": THETA, "g": g})
        if q <= 6:  # above, the mixing of large_n.solve is too strong at strong coupling and it diverges
            e = large_n.solve(beta, q, points=2**18)
            row |= {
                "imaginary_change": float(e.change),
                "imaginary_energy": float(e.energy),
                "imaginary_entropy": float(e.entropy),
                "imaginary_log_z": float(e.log_z),
            }
            if q > 2.5 and config.beta_curly_j >= 25:
                row |= {f"k_2_{n}": chaos.thermal_eigenvalue(e.g, beta, n, q, pairs=200) for n in (2, 3)}
    return row | {"seconds": perf_counter() - start}


def run_grid(configs, seconds):
    begin, left = perf_counter(), 0
    for config in configs:
        if perf_counter() - begin > seconds and not Run.of(config, RUNS / "points").complete:
            left += 1
            continue
        (run,) = sweep([config], compute, root=RUNS / "points")
        print(config, run.metrics, flush=True)
    print(f"{left} points left")


GRIDS = {
    "strong": [Point(q=q, beta_curly_j=x) for x in STRONG for q in QS],
    "chaos": [Point(q=4, beta_curly_j=x) for x in CHAOS_BETAS]
    + [Point(q=q, beta_curly_j=x) for x in LARGE_Q_BETAS for q in LARGE_QS],
    "checks": [
        Point(q=4, beta_curly_j=x, **change)
        for x in CHAOS_BETAS[::8]
        for change in ({"cutoff": 54.0}, {"length": 56.0}, {"cutoff": 24.0, "length": 18.0})
    ],
    "hot": [Point(q=q, beta_curly_j=0.001) for q in HOT],
    "sizes": [Point(q=4, beta_curly_j=x) for x in (1.0, 2.0, 4.0, 8.0, 16.0)],
}


def curves():
    """G on the circle for Fig. 15, and G_R and G_lr for Fig. 16, for q = 4."""
    tau_over_beta = np.arange(1, 256) / 256
    with jax.enable_x64():
        solutions = [real_time.solve(beta, points=2**17, omega_max=36 * curly_j(4)) for beta in FIGURE_15]
        g = np.stack([real_time.imaginary_time(s, tau_over_beta * float(s.beta)) for s in solutions])
        check = [large_n.solve(beta, points=2**16) for beta in FIGURE_15]
        k = (tau_over_beta * 2**16).astype(int)  # the midpoints on both sides
        other = np.stack([np.asarray(e.g[k] + e.g[k - 1]) / 2 for e in check])
        s = real_time.solve(FIGURE_16, points=2**14, omega_max=36 * curly_j(4))
        last = 12.5 * FIGURE_16 / (2 * np.pi)
        keep = np.flatnonzero((np.asarray(s.t) >= 0) & (np.asarray(s.t) <= last))
        assert max(*(float(x.change) for x in (*solutions, *check, s))) < 1e-11
        data = xarray.Dataset(
            {
                "g": (("beta_j", "theta"), g, {"long_name": "G(theta) from the spectral function"}),
                "g_imaginary": (("beta_j", "theta"), other, {"long_name": "G(theta) from large_n.solve"}),
                "g_retarded": ("t", np.asarray(s.retarded)[keep], {"long_name": "G_R(t) at beta J = 10"}),
                "g_lr": ("t", np.asarray(s.wightman)[keep], {"long_name": "G_lr(t) at beta J = 10"}),
                "residual": ("beta_j", [float(x.change) for x in solutions]),
            },
            {
                "beta_j": ("beta_j", list(FIGURE_15)),
                "theta": ("theta", 2 * np.pi * tau_over_beta, {"long_name": "2 pi tau/beta"}),
                "t": ("t", np.asarray(s.t)[keep], {"units": "1/J"}),
            },
            {"q": 4, "residual_t": float(s.change), "conventions": "J = 1, {psi_i, psi_j} = delta_ij"},
        )
    write_arrays(DATA / "two_point.nc", data)


def solver_limits():
    """Other grids for the entropy and for k(2, n), and the points where large_n.solve does not converge."""
    entropy, pairs, failures = [], [], []
    with jax.enable_x64():
        for q in (4, 6):
            beta = 400 / curly_j(q)
            for points in (2**17, 2**18, 2**19):
                e = large_n.solve(beta, q, points=points)
                row = {"q": q, "beta_curly_j": 400, "points": points, "entropy": float(e.entropy)}
                entropy.append(row | {"energy": float(e.energy), "change": float(e.change)})
                if points == 2**18:
                    for count in (100, 200, 400):
                        k = [chaos.thermal_eigenvalue(e.g, beta, n, q, pairs=count) for n in (2, 3)]
                        pairs.append({"q": q, "beta_curly_j": 400, "pairs": count, "k_2_2": k[0], "k_2_3": k[1]})
        for q in (8, 10, 20):
            for x in (25, 100, 400):
                e = large_n.solve(x / curly_j(q), q, points=2**16, max_steps=1000)
                row = {"q": q, "beta_curly_j": x, "steps_at_most": 1000, "change": float(e.change)}
                failures.append(row | {"converged": bool(e.change < 1e-11)})
    write_rows(DATA / "entropy_grid.csv", entropy)
    write_rows(DATA / "kernel_cutoff.csv", pairs)
    write_rows(DATA / "imaginary_time_convergence.csv", failures)


def collect():
    for name, grid in GRIDS.items():
        rows, arrays = [], []
        for config in grid:
            run = Run.of(config, RUNS / "points")
            if not run.complete:
                print("missing:", name, config)
                continue
            rows.append({"q": config.q, "beta_curly_j": config.beta_curly_j} | dict(run.metrics))
            rows[-1] |= {"cutoff": config.cutoff, "length": config.length}
            arrays.append(run.load_arrays()["g"])
        columns = list(dict.fromkeys(key for row in rows for key in row))
        write_rows(DATA / f"{name}.csv", rows, columns)
        if name == "strong":
            shape = (len(STRONG), len(QS), len(THETA))
            if len(arrays) == len(STRONG) * len(QS):
                g = np.reshape(arrays, shape)
                data = xarray.Dataset(
                    {"g": (("beta_curly_j", "q", "theta"), g, {"long_name": "G(theta)"})},
                    {"beta_curly_j": list(STRONG), "q": [float(q) for q in QS], "theta": THETA},
                )
                write_arrays(DATA / "strong_g.nc", data)


if __name__ == "__main__":
    command = sys.argv[1]
    if command in GRIDS:
        run_grid(GRIDS[command], float(sys.argv[2]) if len(sys.argv) > 2 else 480)
    else:
        {"curves": curves, "limits": solver_limits, "collect": collect}[command]()
