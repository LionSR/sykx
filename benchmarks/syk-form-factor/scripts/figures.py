"""Every figure, from the files in data/. Each is saved as PDF and PNG in figures/.

python figures.py
"""

import csv

import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from gaussianx import plotting
from random_matrices import DATA

from sykx import symmetry_class
from sykx.spectrum import wigner_surmise

FIGURES = DATA.parent / "figures"
COLORS = {"GOE": plotting.BLUE, "GUE": plotting.RUST, "GSE": plotting.TEAL}
BETAS = (0.0, 1.0, 5.0)


def table(name):
    """A CSV file as a record array. A column that does not hold numbers stays text."""
    with open(DATA / name, newline="") as f:
        header, *rows = csv.reader(f)
    columns = []
    for cells in zip(*rows, strict=True):
        try:
            columns.append(np.array([float(x) if x else np.nan for x in cells]))
        except ValueError:
            columns.append(np.array(cells))
    return np.rec.fromarrays(columns, names=header)


def save(fig, name):
    plotting.savefig(fig, FIGURES / f"{name}.pdf")
    fig.savefig(FIGURES / f"{name}.png", dpi=110)
    plt.close(fig)


def shades(sizes):
    return {n: plt.cm.viridis(x) for n, x in zip(sizes, np.linspace(0, 0.88, len(sizes)), strict=True)}


def thin(time, *curves, per=8):
    """Averages over 1/32 of a decade, for plots."""
    size = len(time) // per * per
    return [np.exp(np.log(time[:size]).reshape(-1, per).mean(1))] + [
        np.asarray(c)[:size].reshape(-1, per).mean(1) for c in curves
    ]


def form_factor():
    data = xr.open_dataset(DATA / "form_factor.nc")
    time = data.time.values
    color = shades(data.N.values)
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6), sharey=True)
    for ax, beta in zip(axes, BETAS, strict=True):
        for n in data.N.values:
            if n < 16:
                continue
            one = data.sel(N=n, beta=beta)
            ax.loglog(*thin(time, one.g), color=color[n], lw=0.9, label=f"{n}")
            ax.plot(1.6e6, one.plateau, "<", color=color[n], ms=4, clip_on=False)
        ax.set(xlabel="time $tJ$", title=rf"$\beta J = {beta:g}$", xlim=(0.1, 1.6e6), ylim=(1e-7, 1.5))
    axes[0].set_ylabel(r"$g(t;\beta)$")
    axes[2].legend(title="N", ncols=2)
    save(fig, "figure4_form_factor")

    fig, axes = plt.subplots(3, 3, figsize=(10.5, 9), sharex=True, sharey="row")
    for row, beta in zip(axes, BETAS, strict=True):
        for ax, name, label in zip(row, ("g", "connected", "disconnected"), ("$g$", "$g_c$", "$g_d$"), strict=True):
            for n in data.N.values:
                if n < 16:
                    continue
                values = thin(time, data[name].sel(N=n, beta=beta))
                values[1] = np.where(values[1] > 0, values[1], np.nan)
                ax.loglog(*values, color=color[n], lw=0.8, label=f"{n}")
            ax.set(ylim=(1e-8, 2), title=rf"{label}, $\beta J = {beta:g}$")
    for ax in axes[-1]:
        ax.set_xlabel("time $tJ$")
    axes[0, 0].legend(title="N", ncols=2)
    save(fig, "figure12_parts")


def largest(n=30, other=26):
    """Fig. 1 and Fig. 10: the average and one sample, at a smaller N than in the paper."""
    data = xr.open_dataset(DATA / "form_factor.nc").sel(beta=5.0)
    n = n if n in data.N else int(data.N.max())
    single = xr.open_dataset(DATA / "single_sample.nc")
    times = table("times.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for ax, size in zip(axes, (other, n), strict=True):
        one = data.sel(N=size)
        ax.loglog(single.time, single.g.sel(N=size), color=plotting.RUST, lw=0.4, label="1 sample")
        ax.loglog(data.time, one.g, color=plotting.BLUE, lw=0.8, label=f"average of {int(one.samples)}")
        ax.axhline(one.plateau, color=plotting.GRAY, lw=0.8, ls="--", label=r"$2Z(2\beta)/Z(\beta)^2$")
        row = times[(times["N"] == size) & (times["beta"] == 5)][0]
        ax.axvline(row["plateau_time"], color=plotting.GRAY, lw=0.8, ls=":", label="plateau time")
        ax.set(xlabel="time $tJ$", title=rf"$N = {size}$, $\beta J = 5$", ylim=(1e-7, 2))
        ax.legend(loc="lower left")
    axes[0].set_ylabel(r"$g(t;\beta)$")
    save(fig, "figure1_10_samples")


def gaps():
    data, reference = table("gaps.csv"), table("random_matrix_gaps.csv")
    ratios = table("gap_ratios.csv")
    ratios = ratios[ratios["N"] >= 16]
    sizes = [int(n) for n in ratios["N"]]
    largest = {symmetry_class(n): n for n in sizes}
    fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), width_ratios=(1, 1, 1, 1.2))
    s = np.linspace(0, 4, 300)
    for ax, ensemble in zip(axes, COLORS, strict=False):
        n = largest[ensemble]
        rmt = reference[reference["ensemble"] == ensemble]
        ax.plot(rmt["s"], rmt["density"], color=plotting.INK, lw=1, label="random matrices")
        ax.plot(s, wigner_surmise(s, ensemble), color=plotting.GRAY, lw=0.8, ls="--", label="surmise")
        ax.errorbar(data["s"], data[f"N{n}"], data[f"N{n}_error"], fmt=".", color=COLORS[ensemble], ms=3, label="SYK")
        ax.set(title=f"$N = {n}$, {ensemble}", xlabel="gap $s$ / mean gap", xlim=(0, 3.5))
        ax.legend()
    axes[0].set_ylabel("$P(s)$")
    for row in ratios:
        color = COLORS[symmetry_class(int(row["N"]))]
        axes[3].errorbar(row["N"], row["ratio"], row["error"], fmt="o", color=color)
    for (ensemble, color), value in zip(COLORS.items(), (0.5307, 0.5996, 0.6744), strict=True):
        axes[3].axhline(value, color=color, lw=0.7, ls="--")
        axes[3].text(sizes[-1] + 1, value + 0.004, ensemble, color=color, va="center", fontsize=8)
    axes[3].set(xlabel="$N$", title="mean gap ratio", xticks=sizes, xlim=(15, sizes[-1] + 4))
    save(fig, "figure3_gaps")


def thermodynamics():
    data, infinite, fit = table("thermodynamics.csv"), table("large_n.csv"), table("extrapolation.csv")
    sizes = [int(n) for n in np.unique(data["N"]) if n >= 16]
    color = shades(sizes)
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for ax, name in zip(axes, ("energy", "entropy"), strict=False):
        for n in sizes:
            one = data[data["N"] == n]
            ax.plot(one["T"], one[name], color=color[n], lw=0.8, label=f"$N = {n}$")
        ax.errorbar(fit["T"][::4], fit[name][::4], fit[f"{name}_error"][::4], fmt=".", color=plotting.RUST,
                    label=r"$N \to \infty$ from these $N$")  # fmt: skip
        ax.plot(infinite["T"], infinite[name], color=plotting.INK, lw=1, ls="--", label="large-N equations")
        ax.set(xlabel="temperature $T/J$", title=("Energy" if name == "energy" else "Entropy") + " per fermion")
    t = fit["T"]
    axes[0].legend(fontsize=7)
    inside = (t >= 0.05) & (t <= 0.5)
    axes[2].errorbar(t[inside], fit["energy_1_over_N"][inside], fit["energy_1_over_N_error"][inside], fmt=".",
                     color=plotting.RUST, label="our fit")  # fmt: skip
    axes[2].plot(t[inside], np.polyval([2.9, -3.4, 1.6, -0.23], t[inside]), color=plotting.INK, label="Eq. 22")
    axes[2].set(xlabel="temperature $T/J$", title="Energy: coefficient of $1/N$")
    axes[2].legend()
    save(fig, "figure5_6_thermodynamics")


def estimate():
    """Fig. 7 at our sizes."""
    data = xr.open_dataset(DATA / "form_factor.nc").sel(beta=5.0)
    theory = table("figure7.csv")
    sizes = [n for n in (26, 28, 30) if n in data.N]
    fig, axes = plt.subplots(1, len(sizes), figsize=(3.6 * len(sizes), 3.3), sharey=True, squeeze=False)
    for ax, n in zip(axes[0], sizes, strict=True):
        one, line = data.sel(N=n), theory[theory["N"] == n]
        ax.loglog(*thin(data.time.values, one.g), color=plotting.BLUE, label="exact levels")
        ax.loglog(line["time"], line["slope_eq47"], color=plotting.RUST, ls="--", label="Eq. 47")
        ax.loglog(line["time"], line["ramp_eq42"], color=plotting.TEAL, ls="--", label="Eq. 42, large N")
        ax.set(title=rf"$N = {n}$, $\beta J = 5$", xlabel="time $tJ$", ylim=(1e-7, 2))
    axes[0, 0].set_ylabel(r"$g(t;\beta)$")
    axes[0, 0].legend()
    save(fig, "figure7_estimate")


def two_point():
    """Figs. 8 and 9. For N mod 8 = 6 the ramp comes from below, so |G| is drawn, dotted where G < 0."""
    data = xr.open_dataset(DATA / "two_point.nc")
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
    colors = (plotting.BLUE, plotting.RUST, plotting.TEAL)
    panels = [
        [(n, beta, c, f"$N = {n}$, $\\beta J = {beta:g}$") for n, beta, c in
         ((18, 0.0, plotting.BLUE), (18, 5.0, plotting.TEAL), (26, 0.0, plotting.RUST), (26, 5.0, plotting.GOLD))],
        [(n, 5.0, c, f"$N = {n}$ (mod 8 = {n % 8})") for n, c in zip((14, 16, 18), colors, strict=True)],
        [(n, 5.0, c, f"$N = {n}$ (mod 8 = {n % 8})") for n, c in zip((20, 22, 24), colors, strict=True)],
    ]  # fmt: skip
    for ax, panel, title in zip(
        axes, panels, ("Fig. 8", r"Fig. 9, $\beta J = 5$", r"Fig. 9, $\beta J = 5$"), strict=True
    ):
        for n, beta, color, label in panel:
            if n in data.N:
                g = data.g.sel(N=n, beta=beta).values
                # Averages over 1/8 of a decade where the curves are noisy
                time, g = thin(data.time.values, g, per=4)
                ax.loglog(time, np.where(g > 0, g, np.nan), color=color, lw=0.9, label=label)
                ax.loglog(time, np.where(g < 0, -g, np.nan), color=color, lw=0.9, ls=":")
        ax.set(xlabel="time $tJ$", ylim=(1e-5, 1), title=title)
        ax.legend()
    axes[0].set_ylabel("$|G(t)|$, dotted for $G < 0$")
    save(fig, "figure8_9_two_point")


def times():
    data, fits = table("times.csv"), table("time_fits.csv")
    curve = table("plateau.csv")
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.2))
    marks = {0.0: ("o", plotting.BLUE), 1.0: ("s", plotting.RUST), 5.0: ("^", plotting.TEAL)}
    for beta, (mark, color) in marks.items():
        one = data[data["beta"] == beta]
        bars = np.abs(np.stack([one["dip"] - one["dip_low"], one["dip_high"] - one["dip"]]))
        axes[0].errorbar(one["N"], one["dip"], bars, fmt=mark, color=color, label=rf"$\beta J = {beta:g}$", lw=0.8)
        error = one["plateau_time"] * one["log_plateau_time_error"]
        axes[1].errorbar(one["N"], one["plateau_time"], error, fmt=mark, color=color, lw=0.8)
        line = fits[(fits["quantity"] == "plateau_time") & (fits["beta"] == beta)][0]
        n = np.linspace(10, 34, 50)
        axes[1].plot(n, np.exp(line["intercept"] + line["rate"] * n), color=color, lw=0.6)
    axes[1].plot(34, 3e4, "*", color=plotting.INK, ms=9, label="printed, $N=34$, $\\beta J=5$")
    axes[0].set(yscale="log", title="dip time", xlabel="$N$")
    axes[1].set(yscale="log", title="plateau time", xlabel="$N$")
    axes[0].legend()
    axes[1].legend()
    sizes = np.unique(curve["N"]).astype(int)
    color = shades(sizes)
    for n in sizes:
        one = curve[curve["N"] == n]
        axes[2].semilogy(one["beta"], one["plateau"], color=color[n], lw=0.9)
    axes[2].set(title=f"plateau height, $N = {sizes[0]}$ to ${sizes[-1]}$", xlabel=r"$\beta J$")
    for beta, mark in ((0.0, "o"), (5.0, "^")):
        one = curve[curve["beta"] == beta]
        d = np.where(one["N"] % 8 == 0, 1, 2)
        axes[3].semilogy(one["N"], one["plateau"], mark, color=plotting.BLUE, label=rf"plateau, $\beta J={beta:g}$")
        axes[3].semilogy(one["N"], one["plateau"] / d, "x", color=plotting.RUST, label=r"$Z(2\beta)/Z(\beta)^2$")
    axes[3].set(title="plateau height", xlabel="$N$")
    axes[3].legend(fontsize=7)
    save(fig, "figure13_14_times")


def density():
    data = table("density.csv")
    names = data.dtype.names[1:]
    color = shades([int(x[1:]) for x in names])
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.3))
    for ax, scale in zip(axes, ("linear", "log"), strict=True):
        for name in names:
            values = np.where(data[name] > 0, data[name], np.nan)
            ax.plot(data["energy_per_N"], values, color=color[int(name[1:])], lw=0.8, label=name[1:])
        ax.set(xlabel="$E/(NJ)$", yscale=scale, xlim=(-0.12, 0.12))
        ax.axvline(-0.0406, color=plotting.GRAY, lw=0.7, ls=":")
    axes[0].set_ylabel(r"density of levels $\tilde\rho$")
    axes[0].legend(title="N", ncols=2)
    save(fig, "figure15_density")


def random_matrices():
    data = xr.open_dataset(DATA / "gue_form_factor.nc").sel(beta=5.0)
    fig, ax = plt.subplots(figsize=(4.4, 3.3))
    ax.loglog(data.time, data.g, color=plotting.BLUE, lw=0.9, label=f"{data.attrs['samples']} samples, $L = 4096$")
    ax.loglog(data.time, data.eq42_slope, color=plotting.RUST, ls="--", lw=0.8, label="semicircle, Eqs. 29 and 30")
    ax.loglog(data.time, data.eq42_ramp, color=plotting.TEAL, ls="--", lw=0.8, label="Eq. 42")
    ax.set(xlabel="time $t$", ylabel=r"$g(t;\beta=5)$", ylim=(1e-7, 2))
    ax.legend()
    save(fig, "figure2_gue")


def saddles():
    curves, gaps = table("saddle_curves.csv"), table("saddles.csv")
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2))
    style = {"standard": (plotting.BLUE, "-"), "1": (plotting.RUST, "--"), "2+6": (plotting.GOLD, ":")}
    for ax, q in zip(axes, (2, 4), strict=False):
        for name, (color, line) in style.items():
            one = curves[(curves["q"] == q) & (curves["saddle"] == name)]
            label = "standard" if name == "standard" else f"flipped n = {name.replace('+', ', ')}"
            ax.plot(one["tau_over_beta"], one["g"], color=color, ls=line, label=label)
        ax.set(title=rf"$q = {q}$, $\beta\mathcal{{J}} = 20\pi$", xlabel=r"$\tau/\beta$", ylabel=r"$G(\tau)$")
    axes[0].legend()
    n = np.arange(8)
    for beta, color in zip((200.0, 3200.0, np.inf), (plotting.GRAY, plotting.BLUE, plotting.RUST), strict=True):
        found = [gaps["gap_q4"][(gaps["beta_J"] == beta) & (gaps["flipped"] == str(k))][0] for k in n]
        label = "extrapolated" if np.isinf(beta) else rf"$\beta J = {beta:g}$"
        axes[2].plot(n, found, "o", color=color, label=label)
    axes[2].plot(n, (n + 1) / 2, color=plotting.INK, lw=0.8, label="$(n+1)/2$, Eq. 108")
    axes[2].set(xlabel="flipped frequency $n$", title="difference of the action per $N$, $q = 4$")
    axes[2].legend()
    save(fig, "figure11_saddles")


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    with plotting.style():
        for draw in (
            form_factor, largest, gaps, thermodynamics, estimate, two_point, times, density, random_matrices, saddles,
        ):  # fmt: skip
            draw()
            print(draw.__name__)
