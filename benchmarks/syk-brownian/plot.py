"""Draw the figures from data/. Solid lines are our data. Black lines are formulas printed in the paper or its Ref. 9."""

import matplotlib.pyplot as plt
import numpy as np
from common import (
    DATA,
    FIGURES,
    entropy_limit,
    haar_line,
    otoc_same_limit,
    quadratic_otoc,
    read_csv,
)
from gaussianx import plotting

from sykx.brownian import scaling_otoc


def shades(count):
    """From light to dark blue, for a parameter that increases."""
    return plt.get_cmap("Blues")(np.linspace(0.35, 1, count))


def panels(count, height=2.7):
    figure, axes = plt.subplots(1, count, figsize=(3.3 * count, height))
    for axis, letter in zip(np.atleast_1d(axes), "abc", strict=False):
        axis.set_title(f"({letter})")
    return figure, np.atleast_1d(axes)


def save(figure, name):
    plotting.savefig(figure, FIGURES / f"{name}.pdf")
    figure.savefig(FIGURES / f"{name}.png", dpi=150)
    plt.close(figure)


def power(n):
    return rf"$N = 10^{{{round(np.log10(n))}}}$" if n >= 1000 else f"$N = {n}$"


def t_star(n):
    return 0.75 * np.log(n)


def figure_5():
    sizes = (100, 1000, 10**4, 10**5, 10**6)
    figure, axes = panels(3)
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"otoc/n{n}.csv")
        axes[0].plot(d["t"], d["F_1_0_0"], color=color, label=power(n))
        axes[1].plot(d["t"], d["F_0_1_1"], color=color)
        if n in (100, 10**4, 10**6):
            axes[2].plot(d["t"], d["F_1_0_0"], color=color)
            axes[2].plot(d["t"], d["F_0_1_1"], color=color, linestyle="--")
    t = np.linspace(0, 20, 200)
    axes[0].plot(t, otoc_same_limit(t), "k:", label="Eq. 65")
    axes[0].legend(loc="upper right")
    axes[2].plot([], [], color="gray", label="$F_{xx}$")
    axes[2].plot([], [], color="gray", linestyle="--", label="$F_{xy}$")
    axes[2].legend()
    for axis, label in zip(axes, ("$F_{xx}(t)$", "$F_{xy}(t)$", "$F_{xx}$ and $F_{xy}$"), strict=True):
        axis.set(xlabel="$t$", ylabel=label, xlim=(0, 20), ylim=(-1.05, 0.05 if axis is axes[1] else 1.45))
    save(figure, "fig5")


def figure_6():
    sizes = (100, 1000, 10**4, 10**5, 10**6)
    figure, axes = panels(3)
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"otoc/n{n}.csv")
        t, f = d["t"][1:], d["F_0_1_1"][1:]
        rescaled = np.log(1 + f) + np.log(n)
        axes[0].plot(t, rescaled, color=color)
        axes[0].text(14.2, rescaled[139], power(n), va="center", fontsize=8)
    t = np.array([0, 11.5])
    axes[0].plot(t, 4 / 3 * t + np.log(2), "k--", label="Eq. 69")
    axes[0].set(xlabel="$t$", ylabel=r"$\ln(1 + F_{xy}) + \ln N$", xlim=(0, 14), ylim=(-2, 15.5))
    sizes = (200, 800, 10**4, 10**6)
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"otoc/n{n}.csv")
        axes[1].plot(d["t"] - t_star(n), d["F_0_1_1"], color=color, label=power(n))
    x = np.linspace(-5, 8, 40)
    axes[1].plot(x, scaling_otoc(x), "o", color=plotting.RUST, markersize=2.5, label=r"$N \to \infty$, ours")
    axes[1].set(xlabel=r"$t - \frac{3}{4}\ln N$", ylabel="$F_{xy}$", xlim=(-5, 8))
    single = {n: read_csv(f"otoc/n{n}.csv") for n in (800, 10**5)}
    for n, style in ((800, "--"), (10**5, "-")):
        pairs = read_csv(f"otoc_pairs/n{n}.csv")
        curves = [
            (single[n]["t"], single[n]["F_0_1_1"], "Eq. 64"),
            (pairs["t"], pairs["F_0_1_2"], "Eq. 71"),
            (pairs["t"], -pairs["F_0_2_2"], "$-$ Eq. 72"),
        ]
        for (t, f, label), color in zip(curves, (plotting.BLUE, plotting.TEAL, plotting.RUST), strict=True):
            axes[2].plot(t - t_star(n), f, style, color=color, label=label if style == "-" else None)
    axes[2].set(xlabel=r"$t - \frac{3}{4}\ln N$", ylabel="$F$", xlim=(-5, 8))
    axes[2].text(
        0.97, 0.05, "solid: $N = 10^5$\ndashed: $N = 800$", transform=axes[2].transAxes, ha="right", fontsize=8
    )
    axes[2].legend(loc="upper left")
    axes[0].legend(loc="upper left")
    axes[1].legend(loc="upper left")
    save(figure, "fig6")


def figure_7():
    figure, axes = panels(2)
    d = read_csv("otoc_equal/n10000.csv")
    colors = (plotting.BLUE, plotting.TEAL, plotting.GOLD, plotting.RUST)
    for key, color in zip(("F_3_0_0", "F_2_1_1", "F_1_2_2", "F_0_3_3"), colors, strict=True):
        axes[0].plot(d["t"], d[key], color=color, label=f"({key[2:].replace('_', ', ')})")
    axes[0].axvline(t_star(10**4), color="gray", linewidth=0.7)
    axes[0].text(t_star(10**4) + 0.2, 0.85, "$t^*$")
    axes[0].legend(title="$(p, n, m)$")
    axes[0].set(xlabel="$t$", ylabel="$F_{(p,n,m)}$ at $N = 10^4$", xlim=(0, 14))
    for n, color in zip((10**3, 10**4, 10**5), shades(3), strict=True):
        d = read_csv(f"otoc_late/n{n}.csv")
        axes[1].plot(d["t"], np.log(-d["F_0_1_1"]), color=color, label=power(n))
    fits = read_csv("decay_fits.csv")
    best = (fits["N"] == 10**5) & (fits["t_from"] == 10) & (fits["t_to"] == 40)
    a, tau, b = (fits[key][best][0] for key in ("a", "tau", "b"))
    t = np.linspace(10, 40, 100)
    axes[1].plot(t, a - t / tau - b / t, "k:", linewidth=2, label=rf"fit, $\tau = {tau:.3f}$")
    axes[1].legend()
    axes[1].set(xlabel="$t$", ylabel=r"$\ln(-F_{xy})$", xlim=(0, 40))
    save(figure, "fig7")


def figure_8():
    sizes = (50, 100, 200, 400, 10**4)
    figure, axes = panels(3)
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"entropy_time/n{n}.csv")
        axes[0].plot(d["t"], d["S_AC"], color=color, label=power(n))
        axes[1].plot(d["t"], d["S_AD"] - n / 2 * np.log(2), color=color)
        axes[2].plot(d["t"], d["I3"], color=color)
    t = np.linspace(0, 12, 200)
    axes[0].plot(t, entropy_limit(10, t), "k--", label="Eq. 74")
    axes[0].legend(loc="lower right")
    axes[2].axhline(0, color="gray", linewidth=0.6)
    axes[2].axhline(haar_line(400, 10, "I3"), color=plotting.RUST, linestyle=":", label="Haar average")
    axes[2].legend()
    labels = (r"$S^{(2)}_{AC}$", r"$S^{(2)}_{AD} - \frac{N}{2}\ln 2$", r"$I^{(2)}_3$")
    for axis, label in zip(axes, labels, strict=True):
        axis.set(xlabel="$t$", ylabel=label + r", $\bar\ell = 10$", xlim=(0, 12))
    save(figure, "fig8")


def by_region(name, key, times):
    """Curves over lbar = 0 ... N from the saved half, with the symmetry under lbar -> N - lbar."""
    d = read_csv(name)
    for t in times:
        half = d[key][d["t"] == t]
        yield t, np.concatenate([half, half[-2::-1]])


def figure_9():
    times = (0, 0.4, 1, 2, 4, 6, 15)
    figure, axes = panels(3)
    for (t, values), color in zip(by_region("entropy_region/n200.csv", "S_AC", times), shades(7), strict=True):
        axes[0].plot(values, color=color, label=f"$t = {t}$")
    axes[0].plot([haar_line(200, bar, "S_AC") for bar in range(201)], "k--")
    axes[0].legend(fontsize=7)
    for n, color in zip((50, 100, 200, 400), shades(4), strict=True):
        ((_, values),) = by_region(f"entropy_region/n{n}.csv", "S_AC", [1])
        axes[1].plot(values, color=color, label=f"$N = {n}$")
    axes[1].legend(loc="lower right", bbox_to_anchor=(0.9, 0.02))
    for (t, values), color in zip(by_region("entropy_region/n400.csv", "I3", times), shades(7), strict=True):
        axes[2].plot(values, color=color)
    axes[2].plot([haar_line(400, bar, "I3") for bar in range(401)], "k--", label="Haar average")
    axes[2].legend(loc="lower left")
    labels = (r"$S^{(2)}_{AC}$, $N = 200$", r"$S^{(2)}_{AC}$ at $t = 1$", r"$I^{(2)}_3$, $N = 400$")
    for axis, label in zip(axes, labels, strict=True):
        axis.set(xlabel=r"$\bar\ell$", ylabel=label)
    save(figure, "fig9")


def figure_10():
    figure, axes = panels(3)
    for axis, times in ((axes[0], (0, 0.2, 0.4, 1)), (axes[1], (2, 4, 6, 15))):
        for (t, values), color in zip(by_region("entropy_region/n200.csv", "S_AD", times), shades(4), strict=True):
            axis.plot(values, color=color, label=f"$t = {t}$")
        axis.set(xlabel=r"$\bar\ell$", ylabel=r"$S^{(2)}_{AD}$, $N = 200$")
    axes[1].plot([haar_line(200, bar, "S_AD") for bar in range(201)], "k--", label="Haar average")
    axes[0].legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 0.12))
    axes[1].legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 0.2))
    sizes = [n for n in (50, 100, 200, 400) if (DATA / f"entropy_average/n{n}.csv").exists()]
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"entropy_average/n{n}.csv")
        value = d["mean_S_AD"] - n / 2 * np.log(2)
        axes[2].plot(d["t"], value, color=color, label=f"$N = {n}$")
        axes[2].plot(t_star(n), np.interp(t_star(n), d["t"], value), "o", color=color)
    axes[2].plot([], [], "o", color="gray", label=r"$t^*(N)$")
    axes[2].set(xlabel="$t$", ylabel=r"mean of $S^{(2)}_{AD} - \frac{N}{2}\ln 2$ over $\bar\ell$", xlim=(0, 8))
    axes[2].legend()
    save(figure, "fig10")


def figures_quadratic():
    figure, axes = panels(1)
    for n, color in zip((10, 20, 50, 100), shades(4), strict=True):
        d = read_csv(f"quadratic/otoc_n{n}.csv")
        axes[0].plot(d["t"], d["F_1_0_0"], color=color, label=f"$N = {n}$")
        axes[0].plot(d["t"], d["F_0_1_1"], color=color, linestyle="--")
        for same in (True, False):
            axes[0].plot(d["t"][::6], quadratic_otoc(n, d["t"][::6], same), "k.", markersize=2.5)
    axes[0].plot([], [], "k.", label="Eqs. A8, A9")
    axes[0].set(xlabel="$t$", ylabel="$F_{xx}$ (solid), $F_{xy}$ (dashed)", xlim=(0, 3), title="")
    axes[0].legend()
    save(figure, "fig11")

    figure, axes = panels(3)
    sizes = (20, 50, 100, 200, 1000)
    for n, color in zip(sizes, shades(len(sizes)), strict=True):
        d = read_csv(f"quadratic/entropy_n{n}.csv")
        axes[0].plot(d["t"], d["S_AC"], color=color)
        axes[1].plot(d["t"], d["S_AD"] - n / 2 * np.log(2), color=color)
        axes[2].plot(d["t"], d["I3"], color=color, label=f"$N = {n}$")
    t = np.linspace(0, 3, 100)
    axes[0].plot(t, entropy_limit(10, t, 2), "k--", label="Eq. A13")
    axes[0].legend(loc="lower right")
    axes[2].legend(loc="upper right")
    axes[2].axhline(0, color="gray", linewidth=0.6)
    labels = (r"$S^{(2)}_{AC}$", r"$S^{(2)}_{AD} - \frac{N}{2}\ln 2$", r"$I^{(2)}_3$")
    for axis, label in zip(axes, labels, strict=True):
        axis.set(xlabel="$t$", ylabel=label + r", $q = 2$, $\bar\ell = 10$", xlim=(0, 3))
    save(figure, "fig12")

    figure, axes = panels(2)
    times = (0.05, 0.1, 0.2, 0.5, 1, 15)
    for axis, key in zip(axes, ("S_AC", "S_AD"), strict=True):
        for (t, values), color in zip(by_region("quadratic/region_n200.csv", key, times), shades(6), strict=True):
            axis.plot(values, color=color, label=f"$t = {t}$")
        axis.plot([haar_line(200, bar, key) for bar in range(201)], "k:", label="Haar average")
        axis.set(xlabel=r"$\bar\ell$", ylabel=rf"$S^{{(2)}}_{{{key[2:]}}}$, $q = 2$, $N = 200$")
    axes[1].legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    save(figure, "fig13")


def figure_check():
    """Sampled trajectories against the exact averages."""
    table = np.genfromtxt(DATA / "trajectory_check.csv", delimiter=",", names=True, dtype=None, encoding="utf8")
    figure, axes = panels(2)
    names = {"F_1_0_0": "(1, 0, 0)", "F_0_1_1": "(0, 1, 1)", "F_0_2_1": "(0, 2, 1)", "F_1_1_1": "(1, 1, 1)"}
    names |= {"purity_AC": r"$e^{-S_{AC}}$", "purity_AD": r"$e^{-S_{AD}}$"}
    rows = table[(table["N"] == 12) & (table["max_dt"] == 0.02)]
    for (key, label), color in zip(names.items(), plotting.PALETTE, strict=False):
        here = rows[rows["quantity"] == key]
        axes[0].errorbar(here["t"], here["sampled_mean"], here["standard_error"], fmt="o", color=color, label=label)
        axes[0].plot(here["t"], here["exact"], "_", color="k", markersize=9)
    axes[0].set(xlabel="$t$", ylabel="average, $N = 12$, 2000 samples", xlim=(0, 6.5))
    axes[0].legend(fontsize=7, loc="right")
    z = np.sort(table["deviation_in_errors"])
    axes[1].plot(z, (np.arange(len(z)) + 0.5) / len(z), ".", label=f"{len(z)} values")
    x = np.linspace(-3.5, 3.5, 200)
    normal = np.cumsum(np.exp(-(x**2) / 2))
    axes[1].plot(x, normal / normal[-1], "k", linewidth=0.8, label="normal distribution")
    axes[1].set(xlabel="(sampled $-$ exact) / standard error", ylabel="fraction below")
    axes[1].legend()
    save(figure, "check_trajectories")


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    with plotting.style():
        figure_5()
        figure_6()
        figure_7()
        figure_8()
        figure_9()
        figure_10()
        figures_quadratic()
        figure_check()
