"""Gaussian random matrices: the form factor of Fig. 2, Eq. 35, and the gaps between levels for Fig. 3.

The levels come from random tridiagonal matrices, so nothing here uses the SYK Hamiltonian.

    python random_matrices.py
"""

from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import xarray as xr

from sykx import spectrum
from sykx.form_factor import Moments, form_factor, moments, ramp_and_plateau

DATA = Path(__file__).parents[1] / "data"
SIZE, GROUPS, PER_GROUP = 4096, 30, 20  # L = 2^12 as in Fig. 2. The paper does not print its number of samples.
GAP_SIZE, GAP_SAMPLES = 2048, 200
BINS = np.linspace(0, 4, 81)


def figure2():
    times = np.geomspace(0.1, 1e6, 449)
    betas = np.array([0.0, 5.0])
    rng = np.random.default_rng(2)
    parts = [moments(spectrum.random_matrix_levels("GUE", SIZE, PER_GROUP, rng), betas, times) for _ in range(GROUPS)]
    result = form_factor(Moments(*(jnp.stack(x) for x in zip(*parts, strict=True))))
    # Eqs. 29, 30 and 42 with the semicircle, integrated on a grid in energy.
    energy = np.linspace(-2, 2, 40001)
    density = SIZE * np.sqrt(4 - energy**2) / (2 * np.pi)
    step = energy[1] - energy[0]
    norm = np.array([np.sum(density * np.exp(-b * energy)) * step for b in betas])
    amplitude = np.array(
        [[np.sum(density * np.exp(-(b + 1j * t) * energy)) * step for t in times[times < 5000]] for b in betas]
    )
    slope = np.full((2, len(times)), np.nan)
    slope[:, times < 5000] = np.abs(amplitude) ** 2 / norm[:, None] ** 2
    ramp = np.stack([ramp_and_plateau(times, b, energy, density, "GUE") for b in betas]) / norm[:, None] ** 2
    variables = {name: (("beta", "time"), np.asarray(getattr(result, name))) for name in result._fields[:3]}
    variables |= {
        f"{name}_error": (("beta", "time"), np.asarray(getattr(result, f"{name}_error"))) for name in variables
    }
    variables |= {"eq42_slope": (("beta", "time"), slope), "eq42_ramp": (("beta", "time"), ramp)}
    variables["plateau"] = ("beta", np.asarray(result.plateau))
    attrs = {"matrix": "GUE, density sqrt(4 - x^2) / (2 pi)", "size": SIZE, "samples": GROUPS * PER_GROUP, "seed": 2}
    data = xr.Dataset(variables, {"beta": betas, "time": times}, attrs)
    data.to_netcdf(DATA / "gue_form_factor.nc")


def window():
    """Eq. 35, which holds for levels near the center: weights exp(-E^2 / 2 w^2) select them, with w = 0.1.

    Eq. 42 then gives g_c = integral of f(E)^2 min(t / 2 pi, rho(E)). Divided by L^2 times the integral of f^2, this is
    t / (2 pi L^2) before t = 2 L and 1 / (pi L) after it, up to the change of the density inside the window.
    """
    width, samples = 0.1, 2000
    size = SIZE // 4
    times = np.concatenate([np.geomspace(0.02, 1.8, 40), np.geomspace(2.2, 20, 20)]) * size
    levels = spectrum.random_matrix_levels("GUE", size, samples, np.random.default_rng(4))
    weights = np.exp(-(levels**2) / (2 * width**2))
    groups = 20
    z = np.stack([np.sum(weights * np.exp(-1j * levels * t), axis=1) for t in times], 1)
    z = z.reshape(groups, -1, len(times))
    parts = np.array([np.mean(np.abs(x - x.mean(0)) ** 2, 0) * len(x) / (len(x) - 1) for x in z])
    connected = parts / (size**2 * np.sqrt(np.pi) * width)
    exact = np.where(times < 2 * size, times / (2 * np.pi * size**2), 1 / (np.pi * size))
    with open(DATA / "gue_window.csv", "w") as f:
        f.write("size,samples,window,time,connected,error,eq35\n")
        f.writelines(
            f"{size},{samples},{width},{t:.6g},{g:.6g},{e:.3g},{x:.6g}\n"
            for t, g, e, x in zip(times, connected.mean(0), connected.std(0) / np.sqrt(groups), exact, strict=True)
        )


def gaps():
    rows, ratios = [], []
    for ensemble in spectrum.DYSON:
        levels = spectrum.random_matrix_levels(ensemble, GAP_SIZE, GAP_SAMPLES, np.random.default_rng(3))
        spacing = np.diff(spectrum.middle(spectrum.unfold(levels), 0.8), axis=-1)
        histogram = np.stack([np.histogram(x, BINS)[0] for x in spacing]) / spacing.shape[1] / np.diff(BINS)
        error = histogram.std(0) / np.sqrt(GAP_SAMPLES)
        middle = (BINS[1:] + BINS[:-1]) / 2
        rows += [(ensemble, *x) for x in zip(middle, histogram.mean(0), error, strict=True)]
        parts = [spectrum.random_matrix_levels(ensemble, 1024, 500, np.random.default_rng(100 + k)) for k in range(8)]
        ratio = np.concatenate([spectrum.gap_ratios(spectrum.middle(x)).mean(1) for x in parts])
        ratios.append((ensemble, 1024, len(ratio), ratio.mean(), ratio.std() / np.sqrt(len(ratio))))
    with open(DATA / "random_matrix_gaps.csv", "w") as f:
        f.write("ensemble,s,density,error\n")
        f.writelines(f"{e},{s:.3f},{p:.6f},{d:.6f}\n" for e, s, p, d in rows)
    with open(DATA / "random_matrix_ratios.csv", "w") as f:
        f.write("ensemble,size,samples,ratio,error\n")
        f.writelines(f"{e},{n},{m},{r:.6f},{d:.6f}\n" for e, n, m, r, d in ratios)


if __name__ == "__main__":
    with jax.enable_x64():
        figure2()
    window()
    gaps()
