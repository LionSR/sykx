"""Compare the runs with the formulas of the paper, and write one table for each figure in data/.

Every difference is ours minus paper. `sem` is the standard error of the mean over the couplings (jackknife for ratios).
For infinite N, `n` is "inf" and `sem` holds the error estimate of the extrapolation in the spacing.

python compare.py          writes the tables in data/
python compare.py print    prints the tables of README.md
"""

import sys

import numpy as np
from gaussianx.experiment import read_arrays, read_rows, write_rows
from settings import DATA, FIGURE_8_TIMES, MU_HATS

from sykx.operator_size import (
    growth_distribution,
    large_q_angles,
    large_q_delta,
    large_q_growth,
    large_q_thermal_variance,
    renormalized_time,
)


def jackknife(samples, statistic):
    """The statistic of the mean over the first axis, and its standard error."""
    count, total = len(samples), samples.sum(0)
    left_out = np.stack([statistic((total - x) / (count - 1)) for x in samples])
    error = np.sqrt((count - 1) * ((left_out - left_out.mean(0)) ** 2).mean(0))
    return statistic(total / count), error


def finite():
    for path in sorted(DATA.glob("finite_n_*.nc")):
        data = read_arrays(path).astype(np.float64)
        yield int(data.attrs["q"]), int(data.attrs["n"]), data


def table(name):
    numbers = read_rows(DATA / f"infinite_n_{name}.csv", default=float)
    return [row | {"q": int(row["q"])} for row in numbers]


def figure_7():
    """Mean size of rho^(1/2) per Majorana operator, against Eq. 5.2, and its variance, against Eq. 5.4."""
    rows = []

    def add(q, n, beta, samples, delta, sem):
        paper = large_q_delta(beta, q)
        rows.append(
            {
                "q": q,
                "n": n,
                "beta": beta,
                "samples": samples,
                "size_per_n": (1 - delta) / 2,
                "sem": sem / 2,
                "paper": (1 - paper) / 2,
                "difference": (paper - delta) / 2,
                "delta": delta,
                "delta_paper": paper,
                "delta_relative_difference": delta / paper - 1,
            }
        )

    for row in table("figure7"):
        add(row["q"], "inf", row["beta"], "", row["delta"], 0.0)
    for q, n, data in finite():
        for beta in data.thermal_beta.values:
            size = data.fine.sel(thermal_beta=beta).values @ np.arange(n + 1)
            sem = size.std(ddof=1) / np.sqrt(len(size))
            add(q, n, beta, len(size), 1 - 2 * size.mean() / n, 2 * sem / n)
    write_rows(DATA / "figure7.csv", rows)

    rows = []
    for row in table("thermal"):
        paper = large_q_thermal_variance(row["beta"], row["q"])
        rows.append([row["q"], "inf", row["beta"], row["variance_per_n"], row["variance_error"], paper])
    for q, n, data in finite():
        sizes = np.arange(n + 1)
        for beta in data.beta.values:
            p = data.root.sel(beta=beta).values
            variance = p @ sizes**2 - (p @ sizes) ** 2  # in each sample, as in Eq. 5.4
            sem = variance.std(ddof=1) / np.sqrt(len(p))
            rows.append([q, n, beta, variance.mean() / n, sem / n, large_q_thermal_variance(beta, q)])
    columns = ["q", "n", "beta", "variance_per_n", "sem", "paper", "difference"]
    write_rows(DATA / "thermal_variance.csv", [[*row, row[3] - row[5]] for row in rows], columns)


def figure_8():
    """P_n at infinite temperature against Eq. 5.11.

    At finite q a commutator with H adds at most q - 2 Majorana operators, so the k-th size is 1 + (q-2) k, where the
    formula has 1 + q k. The two are compared at the same k. The total variation includes every size.
    """
    rows, summary = [], []

    def add(q, n, time, samples, p, sem):
        """`p` and `sem` are arrays over all sizes from 0."""
        sizes = np.arange(1, len(p), q - 2)
        k = np.arange(len(sizes))
        paper = growth_distribution(k, time, 0.0, q)
        difference = p[sizes] - paper
        for i, size in enumerate(sizes):
            entry = {"q": q, "n": n, "time": time, "samples": samples, "k": i, "size": size, "p": p[size]}
            rows.append(entry | {"sem": sem[size], "paper": paper[i], "difference": difference[i]})
        everywhere = np.zeros(len(p))
        everywhere[sizes] = paper
        distance = (np.abs(p - everywhere).sum() + abs(p.sum() - paper.sum())) / 2  # the last term is the cut tail
        largest = np.abs(difference).argmax()
        entry = {"q": q, "n": n, "time": time, "samples": samples, "p_first": p[1], "p_first_paper": paper[0]}
        entry |= {"largest_difference": difference[largest], "at_k": largest, "sem": sem[sizes[largest]]}
        summary.append(entry | {"total_variation": distance})

    for q in (4, 8):
        data = read_rows(DATA / f"infinite_n_sizes_q{q}.csv", default=float)
        for time in FIGURE_8_TIMES:
            p, error = np.zeros((2, 2 + (q - 2) * (len(data) // len(FIGURE_8_TIMES) - 1)))
            for row in data:
                if row["time"] == time:
                    p[int(row["size"])], error[int(row["size"])] = row["p"], row["error"]
            add(q, "inf", time, "", p, error)
    for q, n, data in finite():
        for time in FIGURE_8_TIMES:
            p = data.evolved.sel(beta=0, time=time).values
            add(q, n, time, len(p), p.mean(0), p.std(0, ddof=1) / np.sqrt(len(p)))
    write_rows(DATA / "figure8.csv", rows)
    write_rows(DATA / "figure8_summary.csv", summary)


def generating():
    """log G_mu(t) at every temperature against Eq. 5.5 (alpha_mu) and Eq. 5.10 (alpha)."""
    rows = []

    def add(q, n, beta, mu_hat, mu, time, samples, value, sem):
        full = np.log(large_q_growth(time, beta, q, mu))
        simple = np.log(large_q_growth(time, beta, q, mu, shift=False))
        entry = {"q": q, "n": n, "beta": beta, "mu_hat": mu_hat, "mu": mu, "time": time, "samples": samples}
        entry |= {"log_growth": value, "sem": sem, "eq_5_5": full, "difference_5_5": value - full}
        rows.append(entry | {"eq_5_10": simple, "difference_5_10": value - simple})

    for r in table("generating"):
        add(r["q"], "inf", r["beta"], r["mu_hat"], r["mu"], r["time"], "", r["log_growth"], r["error"])
    for q, n, data in finite():
        sizes = np.arange(n + 1)
        for beta in data.beta.values:
            # one array per sample: rho^(1/2) first, then psi(t) rho^(1/2) at every time
            both = np.concatenate(
                [data.root.sel(beta=beta).values[:, None], data.evolved.sel(beta=beta).values], axis=1
            )
            for mu_hat in MU_HATS:
                mu = mu_hat / (q * large_q_delta(beta, q))
                weighted = both @ np.exp(-mu * sizes)
                values, errors = jackknife(weighted, lambda z: np.log(z[1:] / z[0]))
                for time, value, error in zip(data.time.values, values, errors, strict=True):
                    add(q, n, beta, mu_hat, mu, time, len(both), value, error)
    write_rows(DATA / "generating_function.csv", rows)


def figure_9():
    """The size added by psi(t), Eq. 5.7, and the effective coupling arccosh(ratio) / (2 t), Eq. 5.12."""
    rows = []

    def coupling(ratio, time):
        return np.arccosh(np.maximum(ratio, 1)) / (2 * time)

    def add(q, n, beta, time, samples, added, sem, ratio, ratio_sem, value, value_sem):
        x = renormalized_time(time, beta)
        entry = {"q": q, "n": n, "beta": beta, "time": time, "samples": samples, "size_change": added, "sem": sem}
        paper = large_q_delta(beta, q) * np.cosh(2 * x)
        entry |= {"size_change_paper": paper, "difference": added - paper}
        entry |= {"ratio": ratio, "ratio_sem": ratio_sem, "ratio_paper": np.cosh(2 * x)}
        entry |= {"coupling": value, "coupling_sem": value_sem}
        if time > 0:
            entry |= {"coupling_paper": x / time, "coupling_difference": value - x / time}
        else:
            entry |= {"coupling_paper": "", "coupling_difference": ""}
        rows.append(entry)

    infinite = table("growth")
    start = {(r["q"], r["beta"]): r["size_change"] for r in infinite if r["time"] == 0}
    for r in infinite:
        first, time = start[r["q"], r["beta"]], r["time"]
        ratio, error = r["size_change"] / first, r["error"] / first
        value = coupling(ratio, time) if time else ""
        value_error = abs(coupling(ratio + error, time) - value) if time else ""
        add(r["q"], "inf", r["beta"], time, "", r["size_change"], r["error"], ratio, error, value, value_error)
    for q, n, data in finite():
        times, sizes = data.time.values, np.arange(n + 1)
        for beta in data.beta.values:
            # the mean of rho^(1/2), then of psi(t) rho^(1/2) at every time
            mean = np.concatenate(
                [data.root.sel(beta=beta).values[:, None], data.evolved.sel(beta=beta).values], axis=1
            )
            mean = mean @ sizes
            added = jackknife(mean, lambda m: m[1:] - m[0])
            ratio = jackknife(mean, lambda m: (m[1:] - m[0]) / (m[1] - m[0]))
            value = jackknife(mean, lambda m, later=times[1:]: coupling((m[2:] - m[0]) / (m[1] - m[0]), later))
            value = [np.concatenate([[np.nan], v]) for v in value]
            for i, time in enumerate(times):
                last = [v[i] if time else "" for v in value]
                add(q, n, beta, time, len(mean), added[0][i], added[1][i], ratio[0][i], ratio[1][i], *last)
    write_rows(DATA / "figure9.csv", rows)


def large_q_limit():
    """The large-N equations at q = 32, 64 and 128, extrapolated to infinite q, against the formulas for large q.

    The quantities have a finite limit: q log delta_beta (Eq. 5.2), the size added at t divided by the size added at 0
    (Eq. 5.7), the effective coupling (Eq. 5.12) and q log G_mu(t) (Eq. 5.5, and Eq. 5.10 in the last two columns).
    The fit is a + b/q + c/q^2. `error` is its difference from a + b/q through q = 64 and 128.
    """
    rows = []

    def add(name, beta, mu_hat, time, values, paper, simple=None):
        first, second, third = values
        limit, linear = (8 * third - 6 * second + first) / 3, 2 * third - second
        entry = {"quantity": name, "beta": beta, "mu_hat": mu_hat, "time": time, "q32": first, "q64": second}
        entry |= {"q128": third, "extrapolated": limit, "error": abs(limit - linear), "paper": paper}
        entry |= {"difference": limit - paper}
        extra = {"eq_5_10": "", "difference_5_10": ""}
        rows.append(entry | (extra if simple is None else {"eq_5_10": simple, "difference_5_10": limit - simple}))

    large, last = (32, 64, 128), 128
    deltas = {(r["q"], r["beta"]): r["delta"] for r in table("thermal")}
    for q, beta in deltas:
        if q == last:
            values = [p * np.log(deltas[p, beta]) for p in large]
            add("q log delta", beta, "", "", values, q * np.log(large_q_delta(beta, q)))
    growth = {(r["q"], r["beta"], r["time"]): r["size_change"] for r in table("growth")}
    for q, beta, time in growth:
        if q == last and time > 0:
            values = np.array([growth[p, beta, time] / growth[p, beta, 0.0] for p in large])
            x = renormalized_time(time, beta)
            add("ratio", beta, "", time, values, np.cosh(2 * x))
            add("coupling", beta, "", time, np.arccosh(values) / (2 * time), x / time)
    logs = {(r["q"], r["beta"], r["mu_hat"], r["time"]): r["q"] * r["log_growth"] for r in table("generating")}
    for q, beta, mu_hat, time in logs:
        if q == last:
            values = [logs[p, beta, mu_hat, time] for p in large]
            mu = mu_hat / (q * large_q_delta(beta, q))
            paper = [q * np.log(large_q_growth(time, beta, q, mu, shift=shift)) for shift in (True, False)]
            add("q log G", beta, mu_hat, time, values, *paper)
    write_rows(DATA / "large_q_limit.csv", rows)


def growth_kernel(q=4, n=20, terms=6):
    """K_m of Eqs. 3.11 and 3.12 at finite N, by dividing the power series of the averaged distributions in exp(-mu)."""
    data = next(d for p, m, d in finite() if (p, m) == (q, n))
    rows = []
    for beta in data.beta.values[:4]:
        root = data.root.sel(beta=beta).values.mean(0)
        for time in (0.0, 1.0, 2.0):
            evolved, kernel = data.evolved.sel(beta=beta, time=time).values.mean(0), np.zeros(n + 1)
            for m in range(n + 1):
                kernel[m] = (evolved[m] - kernel[:m] @ root[m:0:-1]) / root[0]
            for m in range(1, 2 * terms, 2):
                entry = {"q": q, "n": n, "beta": beta, "time": time, "m": m, "kernel": kernel[m], "evolved": evolved[m]}
                rows.append(entry | {"root_at_0": root[0]})
    write_rows(DATA / "growth_kernel.csv", rows)


def alpha_shift(q=4):
    """What alpha in place of alpha_mu changes, from the closed formulas (no independent calculation).

    `first` is the weight of the smallest size: Eq. 5.11 for n = 0, and Eq. 5.5 for mu_hat to infinity. The latter has
    the alpha of half the inverse temperature, `alpha_half_beta`, as it must: this weight is exactly the square of a
    two-point function at beta/2 (see README.md). The last columns are q log G at mu_hat = (alpha / sinh(alpha t))^2, the scale of the mean size, from Eq. 5.5 and Eq. 5.10.
    """
    rows = []
    for beta in (2.0, 8.0, 16.0):
        for time in (1.0, 2.0, 4.0, 8.0, 16.0):
            entry = {"q": q, "beta": beta, "time": time}
            for name, mu_hat in (("eq_5_11", 0.0), ("eq_5_5", 60.0)):
                alpha = large_q_angles(beta, mu_hat)[0]
                entry[f"first_{name}"] = (1 + (np.sinh(alpha * time) / alpha) ** 2) ** (-2 / q)
                entry[f"alpha_{name}"] = alpha
            entry["alpha_half_beta"] = large_q_angles(beta / 2)[0]
            alpha = entry["alpha_eq_5_11"]
            mu_hat = (alpha / np.sinh(alpha * time)) ** 2
            mu = mu_hat / (q * large_q_delta(beta, q))
            entry["mu_hat"] = mu_hat
            entry["log_eq_5_5"] = q * np.log(large_q_growth(time, beta, q, mu))
            entry["log_eq_5_10"] = q * np.log(large_q_growth(time, beta, q, mu, shift=False))
            rows.append(entry)
    write_rows(DATA / "alpha_shift.csv", rows)


def extrapolation(q=4):
    """P_n at infinite temperature: a fit a + b/N + c/N^2 to every N, against the large-N equations."""
    exact = {(r["time"], r["size"]): r["p"] for r in table(f"sizes_q{q}")}
    runs, rows = [(n, data) for p, n, data in finite() if p == q], []
    for time in (1.0, 2.0):
        for size in (1, 3, 5, 7):
            values = [data.evolved.sel(beta=0, time=time, size=size).values for _, data in runs]
            mean = np.array([v.mean() for v in values])
            sem = np.array([v.std(ddof=1) / np.sqrt(len(v)) for v in values])
            powers = np.array([[1 / n**k for k in range(3)] for n, _ in runs]) / sem[:, None]
            covariance = np.linalg.inv(powers.T @ powers)
            fit = covariance @ powers.T @ (mean / sem)
            entry = {"q": q, "time": time, "size": size, "fit": fit[0], "fit_error": np.sqrt(covariance[0, 0])}
            entry |= {"chi_square": ((powers @ fit - mean / sem) ** 2).sum(), "degrees": len(runs) - 3}
            entry |= {"infinite_n": exact[time, size], "difference": fit[0] - exact[time, size]}
            rows.append(entry | {"standard_errors": entry["difference"] / entry["fit_error"]})
    write_rows(DATA / "extrapolation.csv", rows)


def print_tables():
    """The tables of README.md for q = 4: the formula of the paper, and our values minus the formula."""

    def pick(name, column, **chosen):
        for row in read_rows(DATA / f"{name}.csv"):
            if all(row[k] == str(v) if k in ("q", "n") else np.isclose(float(row[k]), v) for k, v in chosen.items()):
                return float(row[column])
        return np.nan

    def show(title, name, paper, difference, sem, factor, points):
        print(f"\n{title}\n| | " + " | ".join(label for label, _ in points) + " |\n" + "|---" * (len(points) + 1) + "|")
        print("| paper | " + " | ".join(f"{pick(name, paper, q=4, n='inf', **p):.4f}" for _, p in points) + " |")
        for n in ("inf", 24, 22, 20, 16, 12):
            cells = []
            for _, p in points:
                error = f" ± {pick(name, sem, q=4, n=n, **p) * factor:.4f}" if n != "inf" else ""
                cells.append(f"{pick(name, difference, q=4, n=n, **p):+.4f}{error}")
            print(f"| N = {n} | " + " | ".join(cells) + " |")

    points = [(f"{10**x:.3g}", {"beta": 10**x}) for x in (0, 0.5, 1, 1.5, 2)]
    show("Fig. 7: mean size of rho^(1/2) / N", "figure7", "paper", "difference", "sem", 1, points)
    print("\nEq. 5.4: variance of the size of rho^(1/2) / N")
    for n in ("inf", 24, 22, 20, 16, 12):
        cells = [f"{pick('thermal_variance', 'variance_per_n', q=4, n=n, beta=b):.4f}" for b in (1, 2, 4, 8, 16)]
        print(f"| N = {n} | " + " | ".join(cells) + " |")
    points = [(f"{t:g}", {"time": t, "k": 0}) for t in FIGURE_8_TIMES]
    show("Fig. 8: P at k = 0", "figure8", "paper", "difference", "sem", 1, points)
    points = [(f"{t:g}", {"time": t, "k": 1}) for t in FIGURE_8_TIMES]
    show("Fig. 8: P at k = 1", "figure8", "paper", "difference", "sem", 1, points)
    points = [(f"{b:g}, {t:g}", {"beta": b, "time": t}) for b in (0, 2, 8) for t in (0.5, 1, 2, 4)]
    show("Fig. 9: effective coupling", "figure9", "coupling_paper", "coupling_difference", "coupling_sem", 1, points)
    show("Eq. 5.6: added size", "figure9", "size_change_paper", "difference", "sem", 1, points)
    print("\nFig. 8: total variation distance")
    for n in ("inf", 24, 22, 20, 16, 12):
        cells = [f"{pick('figure8_summary', 'total_variation', q=4, n=n, time=t):.4f}" for t in FIGURE_8_TIMES]
        print(f"| N = {n} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    if sys.argv[1:] == ["print"]:
        sys.exit(print_tables())
    figure_7()
    figure_8()
    generating()
    figure_9()
    large_q_limit()
    growth_kernel()
    alpha_shift()
    extrapolation()
