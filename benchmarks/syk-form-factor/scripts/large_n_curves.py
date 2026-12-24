"""Curves at infinite N for Figs. 5, 6 and 7. Nothing here uses the levels at finite N.

- data/large_n.csv: energy, entropy and log Z per fermion from `sykx.large_n`, on the temperatures of reduce.py.
- data/figure7.csv: the large-N estimate of g(t) at beta = 5 (Eqs. 44, 49), for N = 34 and for our largest N.
- data/large_n_low_temperature.csv: the coefficients of Eq. 20 from our large-N energies.

    python large_n_curves.py
"""

import jax
import numpy as np
from reduce import TEMPERATURES, write_csv

from sykx import large_n, limits
from sykx.form_factor import ramp_and_plateau
from sykx.spectrum import sectors

FIGURE7_BETA = 5.0
FIGURE7_SIZES = (26, 28, 30, 34)


def solutions(betas):
    """log Z, energy, entropy per fermion at each beta, from high to low temperature, each started from the last."""
    out, start = [], None
    for beta in sorted(betas):
        solution = large_n.solve(beta, start=start, points=2**14)
        if solution.change > 1e-11:
            raise RuntimeError(f"not converged at beta = {beta}")
        start = solution.g
        out.append((beta, float(solution.log_z), float(solution.energy), float(solution.entropy)))
    return np.array(out)


def low_temperature():
    """e0, c/2 and c2 of E/N = e0 + (c/2) T^2 + c2 T^3 + ... (Eqs. 19 and 20), from fits to our large-N energies.

    The next power is T^3.77, from the operator dimension 3.77 that the paper quotes in footnote 14.
    """
    beta, _, energy, _ = solutions(np.geomspace(20, 200, 25)).T
    rows = []
    for lowest in (20, 30, 40):
        t = 1 / beta[beta >= lowest]
        powers = np.stack([t**0, t**2, t**3, t**3.77], 1)
        fit, *_ = np.linalg.lstsq(powers, energy[beta >= lowest], rcond=None)
        rows.append((1 / lowest, *fit[:3]))
    return rows


def figure7():
    """Eq. 44 with the density of levels of the large-N entropy, and Eq. 49 for the slope.

    rho(E) = exp(S(E)) / sqrt(2 pi d^2 log Z / d beta^2) is the inverse Laplace transform of Z at the saddle point. With
    this density the integral of rho exp(-beta E) returns the large-N Z(beta), without the factor from the Schwarzian,
    as in the paper. The energies E > 0 mirror those below, because the spectrum is symmetric at large N.
    """
    betas = np.concatenate([np.linspace(0.02, 2, 100), np.geomspace(2.05, 300, 200)])
    beta, _, energy, entropy = solutions(betas).T
    curvature = -np.gradient(energy, beta)  # (1/N) d^2 log Z / d beta^2
    c = 2 * 0.198  # Eq. 20
    times = np.geomspace(0.1, 1e6, 449)
    rows = []
    for n in FIGURE7_SIZES:
        log_rho = n * entropy - 0.5 * np.log(2 * np.pi * n * curvature)
        grid = np.linspace(n * energy.min(), -n * energy.min(), 40001)
        log_density = np.interp(-np.abs(grid), n * energy[::-1], log_rho[::-1], left=-np.inf)
        density = np.exp(log_density)
        step = grid[1] - grid[0]
        norm = np.sum(density * np.exp(-FIGURE7_BETA * grid)) * step
        degeneracy = sectors(n)[1]
        ensemble = {0: "GOE", 2: "GUE", 4: "GSE", 6: "GUE"}[n % 8]
        blocks = sectors(n)[0]
        ramp = ramp_and_plateau(
            times, FIGURE7_BETA, grid, density / (blocks * degeneracy), ensemble, blocks, degeneracy
        )
        b = FIGURE7_BETA
        slope = b**3 / (b**2 + times**2) ** 1.5 * np.exp(-c * n * times**2 / (b * (b**2 + times**2)))
        rows += [(n, t, s, r) for t, s, r in zip(times, slope, np.asarray(ramp) / norm**2, strict=True)]
    write_csv("figure7.csv", ["N", "time", "slope_eq49", "ramp_eq44"], rows)


if __name__ == "__main__":
    with jax.enable_x64():
        rows = solutions(1 / TEMPERATURES)
        write_csv("large_n.csv", ["T", "log_z", "energy", "entropy"], [(1 / b, *x) for b, *x in rows[::-1]])
        write_csv("large_n_low_temperature.csv", ["largest_T", "e0", "half_c", "c2"], low_temperature())
        print("S0/N", limits.zero_temperature_entropy())
        figure7()
