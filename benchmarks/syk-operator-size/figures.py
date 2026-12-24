"""Draw Figures 7 to 9 from the tables in data/, as PDF and PNG."""

import matplotlib.pyplot as plt
import numpy as np
from gaussianx import plotting
from gaussianx.experiment import read_rows
from matplotlib.lines import Line2D
from settings import BETAS, DATA, FIGURE_8_TIMES, FIGURES

from sykx.operator_size import growth_distribution, large_q_delta, large_q_growth, renormalized_time

# An ordered parameter (temperature, time) gets one hue from light to dark.
RAMP = ("#9DC3DC", "#6FA6C9", "#4489B4", "#176597", "#0F4A70", "#08304A")
Q_COLORS = {4: plotting.BLUE, 6: plotting.GOLD, 8: plotting.RUST}
N_MARKERS = {12: "o", 16: "s", 20: "^", 24: "D"}


def rows(name, **chosen):
    out = []
    for row in read_rows(DATA / f"{name}.csv"):
        if all(row[key] == str(value) if key == "n" else float(row[key]) == value for key, value in chosen.items()):
            out.append({key: float(value) if value not in ("", "inf") else np.nan for key, value in row.items()})
    return out


def column(data, name):
    return np.array([row[name] for row in data])


def save(fig, name):
    plotting.savefig(fig, FIGURES / f"{name}.pdf")
    fig.savefig(FIGURES / f"{name}.png", dpi=200)
    plt.close(fig)


def handles(*entries):
    return [Line2D([], [], **{"color": plotting.INK, "linestyle": "none"} | entry) for entry in entries]


def figure_7():
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    beta = np.logspace(-1, 2, 200)
    for q in (4, 8):
        left.plot(beta, [(1 - large_q_delta(b, q)) / 2 for b in beta], color=Q_COLORS[q])
        data = rows("figure7", q=q, n="inf")
        left.plot(column(data, "beta"), column(data, "size_per_n"), color=Q_COLORS[q], linestyle="--")
        left.annotate(f"q = {q}", (60, 0.33 if q == 4 else 0.17), color=plotting.INK)
    for n, marker in N_MARKERS.items():
        for q in (4, 8):
            data = rows("figure7", q=q, n=n)
            if data:
                left.plot(column(data, "beta"), column(data, "size_per_n"), marker, color=Q_COLORS[q], mfc="none", ms=3)
        data = rows("figure7", q=4, n=n)
        right.errorbar(
            column(data, "beta"), column(data, "difference"), column(data, "sem"), color=plotting.BLUE, marker=marker,
            mfc="none", ms=3, linewidth=0.5,
        )  # fmt: skip
    for q in (4, 6, 8):
        data = rows("figure7", q=q, n="inf")
        right.plot(column(data, "beta"), column(data, "difference"), "--", color=Q_COLORS[q])
    right.axhline(0, color=plotting.GRAY, linewidth=0.55)
    left.set(xscale="log", xlabel=r"$\beta\mathcal{J}$", ylabel=r"mean size of $\rho^{1/2}$, divided by N")
    right.set(xscale="log", xlabel=r"$\beta\mathcal{J}$", ylabel="difference from Eq. 5.2")
    left.set_title("Mean size")
    right.set_title("Ours minus paper")
    left.legend(
        handles=handles(
            {"linestyle": "-", "label": "Eq. 5.2 of the paper"},
            {"linestyle": "--", "label": "infinite N, exact in q"},
            *({"marker": m, "mfc": "none", "label": f"N = {n}"} for n, m in N_MARKERS.items()),
        ),
        loc="upper left",
    )
    right.legend(
        handles=[Line2D([], [], color=c, linestyle="--", label=f"q = {q}, infinite N") for q, c in Q_COLORS.items()]
    )
    save(fig, "figure7")


def figure_8():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.5), sharex=True, sharey=True)
    k = np.arange(100)
    for color, time in zip(RAMP[1:], FIGURE_8_TIMES, strict=True):
        for ax in axes:
            ax.plot(1 + 4 * k, growth_distribution(k, time, 0.0, 4), color=color)
        data = rows("figure8", q=4, n="inf", time=time)
        axes[0].plot(1 + 4 * column(data, "k"), column(data, "p"), "--", color=color)
        axes[1].plot(1 + 4 * column(data, "k"), column(data, "p"), "--", color=color)
        data = rows("figure8", q=4, n=24, time=time)
        axes[1].plot(1 + 4 * column(data, "k"), column(data, "p"), "D", color=color, mfc="none", ms=3)
    axes[0].set(xscale="log", yscale="log", ylim=(1e-5, 1.5), xlim=(0.9, 250), ylabel="probability")
    axes[0].set_title("q = 4, infinite N")
    axes[1].set_title("q = 4, N = 24")
    for ax in axes:
        ax.set_xlabel("1 + 4k, the size in Eq. 5.11")
    lines = [
        Line2D([], [], color=c, label=rf"$\mathcal{{J}}t = {t:g}$")
        for c, t in zip(RAMP[1:], FIGURE_8_TIMES, strict=True)
    ]
    lines += handles(
        {"linestyle": "-", "label": "Eq. 5.11"},
        {"linestyle": "--", "label": "infinite N"},
        {"marker": "D", "mfc": "none", "label": "N = 24"},
    )
    fig.legend(handles=lines, loc="outside lower center", ncols=8, columnspacing=1.2)
    save(fig, "figure8")


def figure_9():
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True)
    for color, beta in zip(RAMP, BETAS, strict=True):
        time = np.linspace(0.01, 10, 300)
        paper = renormalized_time(time, beta) / time
        data = rows("figure9", q=4, n="inf", beta=beta)[2:]
        for ax in axes:
            ax.plot(time, paper, color=color)
        for ax in axes[1:]:
            ax.plot(column(data, "time"), column(data, "coupling"), color=color, linestyle="--")
        data = rows("figure9", q=4, n=24, beta=beta)[2:]
        axes[2].plot(column(data, "time"), column(data, "coupling"), "D", color=color, mfc="none", ms=3)
    titles = ("Eq. 5.12 of the paper", "q = 4, infinite N", "q = 4, N = 24")
    for ax, title in zip(axes, titles, strict=True):
        ax.set_title(title)
        ax.set_xlabel(r"$\mathcal{J}t$")
    axes[0].set(ylim=(0, 1.05), ylabel=r"$\tilde{\mathcal{J}}(t)/\mathcal{J}$")
    lines = [Line2D([], [], color=c, label=f"{b:g}") for c, b in zip(RAMP, BETAS, strict=True)]
    axes[0].legend(handles=lines, title=r"$\beta\mathcal{J}$", ncols=2, loc="lower left")
    axes[2].legend(
        handles=handles(
            {"linestyle": "-", "label": "Eq. 5.12"},
            {"linestyle": "--", "label": "infinite N"},
            {"marker": "D", "mfc": "none", "label": "N = 24"},
        ),
        loc="lower left",
    )
    save(fig, "figure9")


def generating():
    """Eqs. 5.5 and 5.10 against the large-N equations at large q, extrapolated as in compare.py."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for ax, beta in zip(axes, (2.0, 8.0), strict=True):
        for color, mu_hat in ((RAMP[2], 1.0), (RAMP[4], 2.0)):
            data = {q: rows("generating_function", q=q, n="inf", beta=beta, mu_hat=mu_hat) for q in (32, 64, 128)}
            time = column(data[64], "time")
            value = {q: q * column(d, "log_growth") for q, d in data.items()}
            fine = np.linspace(0, time[-1], 200)
            mu = mu_hat / (64 * large_q_delta(beta, 64))
            ax.plot(fine, 64 * np.log(large_q_growth(fine, beta, 64, mu)), color=color)
            ax.plot(fine, 64 * np.log(large_q_growth(fine, beta, 64, mu, shift=False)), color=color, linestyle=":")
            ax.plot(
                time, 2 * value[64] - value[32], "o", color=color, mfc="none", ms=3.5, label=rf"$\hat\mu = {mu_hat:g}$"
            )
        ax.set_title(rf"$\beta\mathcal{{J}} = {beta:g}$")
        ax.set_xlabel(r"$\mathcal{J}t$")
    axes[0].set_ylabel(r"$q \log\, \mathcal{G}_\mu(t)$ at large q")
    axes[0].legend(loc="lower left")
    axes[1].legend(
        handles=handles(
            {"linestyle": "-", "label": r"Eq. 5.5, with $\alpha_\mu$"},
            {"linestyle": ":", "label": r"Eq. 5.10, with $\alpha$"},
            {"marker": "o", "mfc": "none", "label": "ours, from q = 32, 64 and 128"},
        ),
        loc="lower left",
    )
    save(fig, "generating_function")


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    with plotting.style():
        figure_7()
        figure_8()
        figure_9()
        generating()
