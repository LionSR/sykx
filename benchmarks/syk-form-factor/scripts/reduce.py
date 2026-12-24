"""Averages over the samples in runs/levels, for every figure that needs only the levels.

python reduce.py N [N ...]     averages for each N, saved in runs/reduced
python reduce.py --collect     the files in data/, from everything in runs/reduced
"""

import sys

import jax
import jax.numpy as jnp
import numpy as np
import xarray as xr
from levels import RUNS, load
from random_matrices import BINS, DATA

from sykx import SYK, spectrum
from sykx.form_factor import Moments, form_factor, moments, partition_function

BETAS = np.array([0.0, 1.0, 5.0])  # Figs. 4, 12 and 13
TIMES = np.geomspace(0.1, 1e6, 7 * 256 + 1)
TEMPERATURES = np.arange(1, 101) / 100
PLATEAU_BETAS = np.arange(0, 41) / 2  # Fig. 14
EDGES = np.arange(-250, 251) / 1000  # Fig. 15: bins of width 0.001 J for E/N
GROUPS = {30: None, 28: None}  # None: every sample is a group


def smooth(values, width=17):
    """Average over 1/16 of a decade in time."""
    kernel = np.ones(width)
    weight = np.convolve(np.ones(values.shape[-1]), kernel, "same")
    return np.apply_along_axis(lambda x: np.convolve(x, kernel, "same"), -1, values) / weight


def error_of_mean(values):
    return np.std(values, axis=0, ddof=1) / np.sqrt(len(values))


def dip(g):
    """The time of the smallest g, and the first and last time with g < 1.04 times the smallest (Appendix H)."""
    near = TIMES[g < 1.04 * g.min()]
    return TIMES[np.argmin(g)], near[0], near[-1]


def plateau_time(g, plateau):
    """Where a power law fitted to the ramp meets the plateau, with the window of Appendix H. Also the exponent.

    The ramp starts at 5 dip times if g is below 0.7 times the plateau there, and otherwise where g reaches 0.4 times
    the plateau. It ends where g reaches 0.7 times the plateau.
    """
    lowest = np.argmin(g)
    late = np.arange(len(g)) > lowest

    def reaches(fraction):
        found = np.flatnonzero(late & (g > fraction * plateau))
        return found[0] if len(found) else len(g) - 1

    start = min(np.searchsorted(TIMES, 5 * TIMES[lowest]), len(g) - 1)
    if g[start] >= 0.7 * plateau:
        start = reaches(0.4)
    stop = reaches(0.7)
    if stop - start < 5:
        return np.nan, np.nan
    x, y = np.log(TIMES[start:stop]), np.log(g[start:stop])
    slope, intercept = np.polyfit(x, y, 1)
    return np.exp((np.log(plateau) - intercept) / slope), slope


def jackknife(groups, statistic):
    """The statistic of the average over groups, and its standard error from leaving out one group at a time."""
    groups = [np.asarray(x) for x in groups]
    count = len(groups[0])
    best = np.asarray(statistic(*(x.mean(0) for x in groups)))
    totals = [x.sum(0) for x in groups]
    without = [
        statistic(*((t - x[i]) / (count - 1) for t, x in zip(totals, groups, strict=True))) for i in range(count)
    ]
    return best, np.std(without, axis=0) * np.sqrt(count - 1)


@jax.jit
def thermal(levels, beta):
    """Z, energy, log Z and entropy of each sample, from the levels with their degeneracy left out."""
    weights = -beta * levels
    log_z = jax.scipy.special.logsumexp(weights, axis=-1)
    energy = jnp.sum(levels * jnp.exp(weights - log_z[:, None]), axis=-1)
    return jnp.stack([jnp.exp(log_z), energy * jnp.exp(log_z), energy, log_z])


def reduce(n):
    raw = load(n)
    degeneracy = spectrum.sectors(n)[1]
    count = len(raw) if n in GROUPS else 40
    size = len(raw) // count
    raw = raw[: count * size]
    levels = raw.reshape(len(raw), -1)
    parts = np.split(levels, count)

    many = [moments(part, BETAS, TIMES, degeneracy) for part in parts]
    many = Moments(*(jnp.stack(x) for x in zip(*many, strict=True)))
    result = form_factor(many, degeneracy)
    out = {name: np.asarray(value) for name, value in result._asdict().items()}

    # The dip and the plateau time of Fig. 13, from g averaged over 1/16 of a decade.
    square, norm, norm2 = (np.asarray(x) for x in (many.square, many.norm, many.norm2))
    for i in range(len(BETAS)):

        def statistic(s, z, z2, i=i):
            g, height = smooth(s[i] / z[i] ** 2), degeneracy * z2[i] / z[i] ** 2
            crossing, exponent = plateau_time(g, height)
            return np.array([np.log(dip(g)[0]), np.log(crossing), exponent])

        out[f"times_{i}"], out[f"times_error_{i}"] = jackknife([square, norm, norm2], statistic)
        g = square[:, i].mean(0) / norm[:, i].mean() ** 2
        out[f"dip_{i}"] = np.array([dip(smooth(g)), dip(g)])

    late = [moments(part, PLATEAU_BETAS, np.zeros(1), degeneracy) for part in parts]
    late = [np.mean([getattr(x, name) for x in late], axis=0) for name in ("norm", "norm2")]
    out["plateau_curve"] = degeneracy * late[1] / late[0] ** 2

    thermo, extra = [], np.log(degeneracy)
    for beta in 1 / TEMPERATURES:

        def curves(z, z_energy, energy, log_z, b=beta):
            annealed = z_energy / z
            return np.array([energy, annealed, log_z + extra + b * energy, np.log(z) + extra + b * annealed])

        means = np.stack([np.asarray(thermal(part, beta)).mean(-1) for part in parts], axis=1)
        thermo.append(jackknife(means, curves))
    out["thermo"], out["thermo_error"] = (np.stack(x) / n for x in zip(*thermo, strict=True))

    out["density"] = np.histogram(levels / n, EDGES)[0] / levels.size / np.diff(EDGES)
    ground = levels.min(1)
    out["ground"] = np.array([ground.mean(), error_of_mean(ground), ground.std(ddof=1)]) / n
    tr = [np.mean(levels**k, axis=1) for k in (2, 4)]
    out["moments"] = np.array([[x.mean(), error_of_mean(x)] for x in tr])
    if n >= 16:
        some = raw[:2000]
        gaps = np.diff(spectrum.middle(spectrum.unfold(some), 0.8), axis=-1)
        histogram = np.stack([np.histogram(x, BINS)[0] for x in gaps]) / gaps[0].size / np.diff(BINS)
        out["gaps"] = np.stack([histogram.mean(0), error_of_mean(histogram)])
    (RUNS / "reduced").mkdir(exist_ok=True)
    np.savez(RUNS / "reduced" / f"N{n}.npz", samples=len(levels), degeneracy=degeneracy, groups=count, **out)
    print(f"N = {n}: {len(levels)} samples in {count} groups", flush=True)


def write_csv(name, header, rows):
    rows = list(rows)
    if any(len(row) != len(header) for row in rows):
        raise ValueError(f"{name}: the rows do not match the header")
    with open(DATA / name, "w") as f:
        f.write(",".join(header) + "\n")
        f.writelines(",".join(x if isinstance(x, str) else f"{x:.8g}" for x in row) + "\n" for row in rows)


def collect():
    files = {int(f.stem[1:]): dict(np.load(f)) for f in (RUNS / "reduced").glob("N*.npz")}
    sizes = sorted(files)
    files = [files[n] for n in sizes]
    samples = [int(f["samples"]) for f in files]

    # Fig. 4 and Fig. 12
    names = ("g", "disconnected", "connected")
    variables = {
        name + end: (("N", "beta", "time"), np.stack([f[name + end] for f in files]).astype("f4"))
        for name in names
        for end in ("", "_error")
    }
    variables |= {name: (("N", "beta"), np.stack([f[name] for f in files])) for name in ("plateau", "plateau_error")}
    variables["samples"] = ("N", samples)
    attrs = {"units": "energies in J, times in 1/J", "normalization": "divided by <Z(beta)>^2, at t = 0"}
    data = xr.Dataset(variables, {"N": sizes, "beta": BETAS, "time": TIMES}, attrs)
    compressed = {name: {"zlib": True, "complevel": 9} for name in variables if name != "samples"}
    data.to_netcdf(DATA / "form_factor.nc", encoding=compressed)

    # Fig. 13
    rows = []
    for n, m, f in zip(sizes, samples, files, strict=True):
        for i, beta in enumerate(BETAS):
            (log_dip, log_crossing, exponent), errors = f[f"times_{i}"], f[f"times_error_{i}"]
            (_, low, high), (raw, raw_low, raw_high) = f[f"dip_{i}"]
            ours = (np.exp(log_dip), low, high, raw, raw_low, raw_high, np.exp(log_crossing), errors[1])
            rows.append((n, m, beta, *ours, exponent, errors[2]))
    header = "N samples beta dip dip_low dip_high raw_dip raw_dip_low raw_dip_high plateau_time log_plateau_time_error"
    write_csv("times.csv", [*header.split(), "ramp_exponent", "ramp_exponent_error"], rows)

    # Fig. 14
    write_csv(
        "plateau.csv", ["N", "beta", "plateau"],
        [(n, b, p) for n, f in zip(sizes, files, strict=True)
         for b, p in zip(PLATEAU_BETAS, f["plateau_curve"], strict=True)],
    )  # fmt: skip

    # Fig. 5 and Fig. 6
    names = ("energy", "energy_annealed", "entropy", "entropy_annealed")
    rows = [
        (n, t, *x, *dx)
        for n, f in zip(sizes, files, strict=True)
        for t, x, dx in zip(TEMPERATURES, f["thermo"], f["thermo_error"], strict=True)
    ]
    write_csv("thermodynamics.csv", ["N", "T", *names, *(f"{x}_error" for x in names)], rows)

    # Fig. 15, exact moments, ground state
    centers = (EDGES[1:] + EDGES[:-1]) / 2
    write_csv(
        "density.csv", ["energy_per_N", *(f"N{n}" for n in sizes)],
        np.column_stack([centers, *(f["density"] for f in files)]).tolist(),
    )  # fmt: skip
    header = ["N", "samples", "ground", "ground_error", "ground_spread", "tr_h2", "tr_h2_error", "tr_h4", "tr_h4_error"]
    rows = [(n, m, *f["ground"], *f["moments"].ravel()) for n, m, f in zip(sizes, samples, files, strict=True)]
    write_csv("moments.csv", header, rows)

    # Fig. 3
    big = [(n, f) for n, f in zip(sizes, files, strict=True) if n >= 16]
    rows = []
    for n, _ in big:
        parts = np.array_split(load(n), 20) if n < 26 else [load(n)]
        ratios = np.concatenate([spectrum.gap_ratios(spectrum.middle(x)).mean(axis=(1, 2)) for x in parts])
        rows.append((n, len(ratios), ratios.mean(), error_of_mean(ratios)))
    write_csv("gap_ratios.csv", ["N", "samples", "ratio", "error"], rows)
    middle = (BINS[1:] + BINS[:-1]) / 2
    write_csv(
        "gaps.csv", ["s", *(f"N{n}{e}" for n, _ in big for e in ("", "_error"))],
        np.column_stack([middle, *(x for _, f in big for x in f["gaps"])]).tolist(),
    )  # fmt: skip

    # Fig. 10: sample 0 alone
    some = [n for n in (18, 26, 28, 30) if n in sizes]
    z = [np.asarray(partition_function(load(n, 1).ravel(), BETAS[2:], TIMES)[0]) for n in some]
    single = np.stack([np.abs(x) ** 2 / np.exp(-5 * load(n, 1)).sum() ** 2 for n, x in zip(some, z, strict=True)])
    attrs = {"definition": "|Z(beta, t)|^2 / Z(beta)^2 of sample 0 at beta = 5"}
    xr.Dataset({"g": (("N", "time"), single.astype("f4"))}, {"N": some, "time": TIMES}, attrs).to_netcdf(
        DATA / "single_sample.nc"
    )

    # The spectra that take long to compute
    for n in (26, 28, 30):
        if n in sizes:
            levels = xr.DataArray(load(n).astype("f4"), dims=("sample", "block", "level"), name="levels")
            levels.attrs = {"units": "J", "N": n, "degeneracy": spectrum.sectors(n)[1]}
            levels.attrs["samples"] = "sample k has the couplings sykx.spectrum.draw(SYK(N), k)"
            levels.to_netcdf(DATA / f"levels_N{n}.nc")


if __name__ == "__main__":
    with jax.enable_x64():
        if sys.argv[1:] == ["--collect"]:
            collect()
        else:
            for size in map(int, sys.argv[1:]):
                assert SYK(size)
                reduce(size)
