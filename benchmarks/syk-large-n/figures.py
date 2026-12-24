"""Draws the figures from the tables in data/. Each figure is a PDF and a PNG.

Black circles or solid lines are our solutions. Dashed and dash-dotted lines are formulas of the paper, as in its figures.
The numerical curves of the paper exist only as drawings, which could not be read, so they are not shown.
"""

import sys

import matplotlib as mpl
import numpy as np
from gaussianx import plotting
from gaussianx.experiment import read_rows
from settings import ALPHA_G, DATA, FIGURES, alpha_g_pade, alpha_k_factor, alpha_s_factor, chaos_formula

from sykx import limits

mpl.use("Agg")
import matplotlib.pyplot as plt

OURS = {"color": "black", "marker": "o", "linestyle": "none", "markerfacecolor": "white", "zorder": 3}


def columns(name):
    rows = read_rows(DATA / f"{name}.csv")
    return {key: np.array([float(row[key]) if row[key] else np.nan for row in rows]) for key in rows[0]}


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    plotting.savefig(fig, FIGURES / f"{name}.pdf")
    fig.savefig(FIGURES / f"{name}.png", dpi=200)
    plt.close(fig)


def figure_9():
    table, q = columns("figure9"), np.linspace(2.001, 20, 400)
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6))
    axes[0].plot(q, alpha_g_pade(q), "--", color="C1", label="Padé formula of the paper (G.237)")
    axes[0].plot(list(ALPHA_G), list(ALPHA_G.values()), "x", color="C1", markersize=7, label="printed in the paper")
    axes[0].plot(table["q"], table["alpha_g"], label="this work", **OURS)
    axes[0].set(xlabel="q", ylabel=r"$\alpha_G$", ylim=(0, 0.21), xticks=range(2, 21, 2))
    axes[0].legend(loc="lower center")
    axes[1].plot(q, alpha_k_factor(q) * alpha_g_pade(q), "--", color="C1", label="Eq. 3.125 with (G.237)")
    axes[1].plot(table["q"], table["alpha_k"], label=r"Eq. 3.125 with our $\alpha_G$", **OURS)
    axes[1].plot(
        table["q"], table["alpha_k_from_k_2_2"], "+", color="C0", markersize=8, label="from the kernel, k(2, 2)"
    )
    axes[1].axhline(3, color="0.7", linewidth=0.6)
    axes[1].set(xlabel="q", ylabel=r"$\alpha_K$", ylim=(2.75, 3.2), xticks=range(2, 21, 2))
    axes[1].legend(loc="upper right")
    save(fig, "figure9")


def figure_11():
    left, right = columns("figure11_left"), columns("figure11_right")
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.7), sharey=True)
    x = np.geomspace(0.1, 100, 200)
    axes[0].plot(x, [limits.large_q_v(y) for y in x], "-", color="C1", label="Eq. 3.160")
    axes[0].plot(
        left["beta_curly_j"], left["extrapolated"], label="this work, q = 32 and 64\nextrapolated in 1/q", **OURS
    )
    axes[0].set(title="large q", ylabel=r"$\lambda_L \beta/2\pi$")
    x = x[x > 6]
    axes[1].plot(x, chaos_formula(x, 4, ALPHA_G[4]), "-", color="C1", label="Eq. 3.166, printed $\\alpha_G$")
    axes[1].plot(right["beta_curly_j"], right["ours"], label="this work", **OURS)
    axes[1].set(title="q = 4")
    for ax in axes:
        ax.set(xscale="log", xlabel=r"$\beta\mathcal{J}$", ylim=(0, 1))
        ax.legend(loc="upper left")
    save(fig, "figure11")


def figure_12():
    table, q = columns("figure12"), np.linspace(2.001, 20, 400)
    fig, ax = plt.subplots(figsize=(3.6, 2.7))
    ax.plot(q, alpha_s_factor(q) * alpha_g_pade(q), "--", color="C1", label="Eq. 4.173 with (G.237)")
    ax.plot(
        table["q"], table["alpha_s_from_alpha_g"], "x", color="C0", markersize=6, label=r"Eq. 4.173 with our $\alpha_G$"
    )
    ax.plot(table["q"], table["alpha_s_from_c"], label="from our specific heat (5.181)", **OURS)
    ax.set(xlabel="q", ylabel=r"$\alpha_S$", ylim=(0, 0.015), xticks=range(2, 21, 2))
    ax.legend()
    save(fig, "figure12")


def figure_13():
    rows = columns("figure13")
    counts = columns("level_counts")
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.7))
    axes[0].stairs(
        rows["levels"], np.append(rows["energy"], 2 * rows["energy"][-1] - rows["energy"][-2]), color="black"
    )
    axes[0].set(
        xlabel="E/J", ylabel="levels in one of 300 bins", title="q = 4, N = 32, one realization", ylim=(0, None)
    )
    for band, color, slope in (("center", "C0", 0.33), ("edge", "C1", 0.24)):
        axes[1].semilogy(counts["n"], counts[band], "o", color=color, markerfacecolor="none", label=band)
        n = np.array([24, 32])
        last = np.log(counts[band][counts["n"] == 28]).mean()
        axes[1].plot(n, np.exp(last + slope * (n - 28)), "--", color=color, label=f"slope {slope} of the paper")
    axes[1].set(xlabel="N", title="levels in a band of width 0.3 J", xticks=range(24, 33, 2), ylim=(200, 6e4))
    axes[1].legend()
    save(fig, "figure13")


def curves(ax, x, ours, conformal, corrected):
    ax.plot(x, conformal, "-.", color="0.55", label="conformal")
    ax.plot(x, corrected, "--", color="C1", label="with the first correction")
    ax.plot(x, ours, "-", color="black", label="this work")


def figure_15():
    table = columns("figure15")
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
    for ax, beta in zip(axes, (10, 50), strict=True):
        keep = table["beta_j"] == beta
        curves(ax, *(table[key][keep] for key in ("theta", "g", "conformal", "corrected")))
        ax.set(title=rf"q = 4, $\beta J$ = {beta}", xlabel=r"$\theta$", ylim=(0, 0.65), xlim=(0, 2 * np.pi))
    axes[0].set_ylabel(r"$G(\theta)$")
    axes[0].legend()
    save(fig, "figure15")


def figure_16():
    table = columns("figure16")
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6))
    for ax, name, title, top in zip(axes, ("g_r", "g_lr"), ("$G_R$", "$G_{lr}$"), (1.05, 0.32), strict=True):
        curves(ax, *(table[key] for key in ("angle", name, f"{name}_conformal", f"{name}_corrected")))
        ax.set(title=rf"{title}, q = 4, $\beta J$ = 10", xlabel=r"$2\pi t/\beta$", ylim=(0, top), xlim=(0, 12))
    axes[0].legend()
    save(fig, "figure16")


if __name__ == "__main__":
    names = sys.argv[1:] or ["9", "11", "12", "13", "15", "16"]
    with plotting.style():
        for number in names:
            globals()[f"figure_{number}"]()
