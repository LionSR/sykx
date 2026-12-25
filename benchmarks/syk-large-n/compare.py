"""Compares the runs with the numbers and formulas of the paper, and writes one table for each figure in data/.

Every difference is ours minus paper. Coefficients at strong coupling come from fits in t = 1/(beta curly J) through the
points with the smallest t. The powers are those of the theory:

- G, the chaos exponent and the kernel, relative to the leading term: 1, h_1 - 2, 2 and h_1 - 1, where h_1 is the first
  dimension above 2 with k_c(h_1) = 1. The next one is 3.
- E and S: integers. The operator with dimension h_1 has no average in the thermal state, so it does not enter at first
  order.

`*_error` is the change of a coefficient when the next power and one more point are added. data/extrapolation_choices.csv
has the results for other powers. Run `python compare.py` for the tables and `python compare.py print` to print them.
"""

import sys

import numpy as np
from gaussianx.experiment import read_arrays, read_rows, write_rows
from scipy.optimize import least_squares
from settings import (
    ALPHA_G,
    CHAOS_COEFFICIENT,
    CHAOS_COEFFICIENT_J,
    DATA,
    FIGURE_15,
    FIGURE_16,
    HOT,
    LARGE_Q_BETAS,
    LARGE_QS,
    QS,
    SPECIFIC_HEAT,
    alpha_g_pade,
    alpha_k_factor,
    alpha_s_factor,
    chaos_formula,
    conformal_retarded,
    conformal_wightman,
    corrections,
    f_0,
    k_r_slope,
)

from sykx import limits
from sykx.conventions import curly_j
from sykx.four_point import dimensions


def number(text):
    return float(text) if text not in ("", None) else np.nan


def table(name):
    return [{key: number(value) for key, value in row.items()} for row in read_rows(DATA / f"{name}.csv")]


def next_dimension(q):
    """The dimension h_1 of the first irrelevant operator. The paper prints 3.7735 for q = 4."""
    return float(dimensions(1, q)[0])


def power_fit(t, y, powers, extra, term=0):
    """One coefficient of a constant plus powers of t, through the points with the smallest t, and its change with the
    extra powers and as many more points."""

    def fit(exponents):
        order = np.argsort(t)[: len(exponents) + 1]
        scale = t[order[-1]]
        basis = np.stack([(t[order] / scale) ** p for p in (0, *exponents)], axis=1)
        return np.linalg.solve(basis, y[order])[term] / scale ** (0, *exponents)[term]

    value = fit(powers)
    return value, abs(fit((*powers, *extra)) - value)


def extrapolate(x, y, q):
    """The value at x = 0 of a coefficient of G, of the chaos exponent or of the kernel, and its error."""
    h = next_dimension(q)
    return power_fit(x, y, (1, h - 2, 2, h - 1), (3,))


def strong():
    """Figs. 9 and 12 and Eq. 3.166, from beta curly J = 25 to 400."""
    rows, data = table("strong"), read_arrays(DATA / "strong_g.nc")
    theta, x = data.theta.values, 1 / data.beta_curly_j.values
    f = f_0(theta)
    by_beta, figure_9, figure_12, chaos, choices = [], [], [], [], []
    for q in QS:
        mine = sorted((row for row in rows if row["q"] == q), key=lambda row: row["beta_curly_j"])
        beta = np.array([row["beta_curly_j"] for row in mine]) / curly_j(q)
        assert np.allclose(1 / x, beta * curly_j(q))
        # Least squares for alpha_G in G/G_c - 1 = -alpha_G f_0/(beta curly J) for pi/2 <= theta <= pi
        conformal = np.stack([limits.conformal_g(theta * b / (2 * np.pi), b, q) for b in beta])
        ratio = data.g.sel(q=q).values / conformal - 1
        alphas = -(ratio @ f) / (f @ f) / x
        misfit = np.sqrt(((ratio + np.outer(alphas * x, f)) ** 2).mean(1)) / np.abs(ratio).max(1)
        alpha, alpha_error = extrapolate(x, alphas, q)
        # The largest deviation from f_0 of the shape at infinite beta curly J, relative to the largest value
        shape = np.array([extrapolate(x, -ratio[:, k] / x, q)[0] for k in range(len(theta))])
        printed = ALPHA_G.get(q, np.nan)

        # E/N = E_0 + c T^2/2 + ..., S/N = S_0 + c T + ...
        energy = np.array([row["energy"] for row in mine])
        slope = 2 * np.diff(energy) / np.diff(1 / beta**2)
        t = 1 / beta
        # At second order the operator with dimension h_1 does enter the energy, as T^(2 h_1 - 1).
        following = min(6, 2 * next_dimension(q) - 1)
        c, c_error = (2 * value for value in power_fit(t, energy, (2, 3, 4, 5), (following,), term=1))
        e_0, e_0_error = power_fit(t, energy, (2, 3, 4, 5), (following,))
        s_0 = limits.zero_temperature_entropy(q)
        entropy = np.array([row["imaginary_entropy"] for row in mine])
        c_entropy, c_entropy_error = power_fit(t, (entropy - s_0) * beta, (1, 2), (3,))
        free_s_0, free_s_0_error = power_fit(t, entropy, (1, 2, 3), (4,))

        coefficients = (1 - np.array([row["exponent"] for row in mine]) * beta / (2 * np.pi)) / x
        coefficient, coefficient_error = extrapolate(x, coefficients, q)

        for k, row in enumerate(mine):
            by_beta.append(
                {
                    "q": q,
                    "beta_curly_j": row["beta_curly_j"],
                    "alpha_g": alphas[k],
                    "misfit_of_f0": misfit[k],
                    "c_between_points": slope[k] if k < len(slope) else np.nan,
                    "c_from_entropy": (entropy[k] - s_0) * beta[k],
                    "chaos_coefficient": coefficients[k],
                    "alpha_k_n2": (1 - row["k_2_2"]) / x[k] / 2,
                    "alpha_k_n3": (1 - row["k_2_3"]) / x[k] / 3,
                }
            )
        direct = [extrapolate(x, (1 - np.array([row[f"k_2_{n}"] for row in mine])) / x / n, q) for n in (2, 3)]
        figure_9.append(
            {
                "q": q,
                "h_1": next_dimension(q),
                "alpha_g": alpha,
                "alpha_g_error": alpha_error,
                "shape_error": np.abs(shape / alpha - f).max() / f.max(),
                "paper": printed,
                "difference": alpha - printed,
                "pade": alpha_g_pade(q),
                "pade_over_ours_minus_1": alpha_g_pade(q) / alpha - 1,
                "alpha_k": alpha_k_factor(q) * alpha,
                "alpha_k_from_k_2_2": direct[0][0],
                "alpha_k_from_k_2_2_error": direct[0][1],
                "alpha_k_from_k_2_3": direct[1][0],
                "alpha_k_from_k_2_3_error": direct[1][1],
            }
        )
        figure_12.append(
            {
                "q": q,
                "c": c,
                "c_error": c_error,
                "c_from_entropy": c_entropy,
                "c_from_entropy_error": c_entropy_error,
                "ground_state_energy": e_0,
                "ground_state_energy_error": e_0_error,
                "s_0": free_s_0,
                "s_0_error": free_s_0_error,
                "s_0_paper": s_0,
                "s_0_difference": free_s_0 - s_0,
                "alpha_s_from_c": c * curly_j(q) / (4 * np.pi**2),
                "alpha_s_from_alpha_g": alpha_s_factor(q) * alpha,
                "relative_difference": c * curly_j(q) / (4 * np.pi**2) / (alpha_s_factor(q) * alpha) - 1,
            }
        )
        formula = alpha_k_factor(q) / k_r_slope(q)
        h = next_dimension(q)
        for name, relative, thermal in (
            ("first version", (1, 2, 3), (2, 3, 4, 5)),
            ("first audit", (1, h - 2, 2), (2, 3, h)),
            ("final", (1, h - 2, 2, h - 1), (2, 3, 4, 5)),
        ):
            a, k = (power_fit(x, y, relative, ())[0] for y in (alphas, coefficients))
            heat = 2 * power_fit(t, energy, thermal, (), term=1)[0]
            choices.append(
                {
                    "q": q,
                    "choice": name,
                    "powers_of_g": " ".join(f"{p:.4g}" for p in relative),
                    "powers_of_energy": " ".join(f"{p:.4g}" for p in thermal),
                    "alpha_g": a,
                    "c": heat,
                    "chaos_coefficient": k,
                    "chaos_relative_difference": k / (formula * a) - 1,
                    "c_relative_difference": heat * curly_j(q) / (4 * np.pi**2) / (alpha_s_factor(q) * a) - 1,
                }
            )
        chaos.append(
            {
                "q": q,
                "coefficient": coefficient,
                "coefficient_error": coefficient_error,
                "formula_with_our_alpha_g": formula * alpha,
                "relative_difference": coefficient / (formula * alpha) - 1,
                "formula_with_printed_alpha_g": formula * printed,
                "printed": CHAOS_COEFFICIENT if q == 4 else np.nan,
                "coefficient_beta_j": coefficient / curly_j(q),
                "printed_beta_j": CHAOS_COEFFICIENT_J if q == 4 else np.nan,
            }
        )
    write_rows(DATA / "strong_by_beta.csv", by_beta)
    write_rows(DATA / "figure9.csv", figure_9)
    write_rows(DATA / "figure12.csv", figure_12)
    write_rows(DATA / "chaos_strong_coupling.csv", chaos)
    write_rows(DATA / "extrapolation_choices.csv", choices)
    row = next(row for row in figure_12 if row["q"] == 4)
    return [
        ("h_1, q = 4", 3.7735, next_dimension(4), 0),
        ("c J/N, q = 4", SPECIFIC_HEAT, row["c"], row["c_error"]),
        *(
            (f"alpha_G, q = {row['q']}", row["paper"], row["alpha_g"], row["alpha_g_error"])
            for row in figure_9
            if row["q"] in ALPHA_G
        ),
        *(
            (f"chaos coefficient, q = 4, {name}", row[p], row[o], row["coefficient_error"] / (curly_j(4) if s else 1))
            for row in chaos
            if row["q"] == 4
            for name, p, o, s in (
                ("beta curly J", "printed", "coefficient", False),
                ("beta J", "printed_beta_j", "coefficient_beta_j", True),
            )
        ),
    ]


def figure_11():
    """The chaos exponent times beta/2 pi. Right panel: q = 4. Left panel: large q."""
    rows = table("chaos")
    right = []
    for row in sorted((row for row in rows if row["q"] == 4), key=lambda row: row["beta_curly_j"]):
        x = row["beta_curly_j"]
        ours, formula = row["exponent"] * x / curly_j(4) / (2 * np.pi), chaos_formula(x, 4, ALPHA_G[4])
        right.append(
            {
                "beta_curly_j": x,
                "beta_j": x / curly_j(4),
                "exponent_over_j": row["exponent"],
                "ours": ours,
                "formula_3_166": formula,
                "difference": ours - formula,
                "difference_times_x_squared": (ours - formula) * x**2,
                "newton_change": row["newton_change"],
            }
        )
    write_rows(DATA / "figure11_right.csv", right)
    left = []
    for x in LARGE_Q_BETAS:
        values = []
        for q in LARGE_QS:
            row = next(row for row in rows if row["q"] == q and np.isclose(row["beta_curly_j"], x))
            values.append(row["exponent"] * x / curly_j(q) / (2 * np.pi))
        v, limit = limits.large_q_v(x), 2 * values[1] - values[0]
        left.append(
            {
                "beta_curly_j": x,
                "q32": values[0],
                "q64": values[1],
                "extrapolated": limit,
                "eq_3_160": v,
                "difference": limit - v,
                "difference_q64": values[1] - v,
            }
        )
    write_rows(DATA / "figure11_left.csv", left)


def convergence():
    """The exponents of Fig. 11 on other grids."""
    base = {row["beta_curly_j"]: row for row in table("chaos") if row["q"] == 4}
    rows = []
    for row in table("checks"):
        x = row["beta_curly_j"]
        rows.append(
            {
                "beta_curly_j": x,
                "cutoff": row["cutoff"],
                "length": row["length"],
                "points": int(row["points"]),
                "exponent_relative_change": row["exponent"] / base[x]["exponent"] - 1,
                "energy_change": row["energy"] - base[x]["energy"],
            }
        )
    write_rows(DATA / "convergence.csv", rows)


def curves():
    """Figs. 15 and 16: our curves, the conformal ones, and those with the first correction."""
    data = read_arrays(DATA / "two_point.nc")
    theta, alpha, rows = data.theta.values, ALPHA_G[4], []
    summary = []
    for beta in FIGURE_15:
        g = data.g.sel(beta_j=beta).values
        conformal = limits.conformal_g(theta * beta / (2 * np.pi), beta)
        corrected = conformal * (1 - alpha / (beta * curly_j(4)) * f_0(theta))
        rows += [
            {"beta_j": beta, "theta": a, "g": b, "conformal": c, "corrected": d}
            for a, b, c, d in zip(theta, g, conformal, corrected, strict=True)
        ]
        solver = np.abs(g - data.g_imaginary.sel(beta_j=beta).values)
        for name, keep in (
            ("pi/2 to 3 pi/2", (theta >= np.pi / 2 - 1e-9) & (theta <= 3 * np.pi / 2 + 1e-9)),
            ("0.5 to 2 pi - 0.5", (theta > 0.5) & (theta < 2 * np.pi - 0.5)),
        ):
            summary.append(
                {
                    "curve": f"G at beta J = {beta:g}",
                    "range": name,
                    "ours_minus_conformal": signed_max((g - conformal)[keep]),
                    "ours_minus_corrected": signed_max((g - corrected)[keep]),
                    "relative_to_conformal": signed_max((g / conformal - 1)[keep]),
                    "relative_to_corrected": signed_max((g / corrected - 1)[keep]),
                    "other_solver": solver[keep].max(),
                }
            )
    write_rows(DATA / "figure15.csv", rows)

    beta, t = FIGURE_16, data.t.values
    with np.errstate(divide="ignore", invalid="ignore"):
        delta_r, delta_lr = corrections(t, beta, alpha)
        g_r, g_lr = conformal_retarded(t, beta), conformal_wightman(t, beta)
        columns = (
            2 * np.pi * t / beta,
            data.g_retarded.values,
            g_r,
            g_r * (1 + delta_r),
            data.g_lr.values,
            g_lr,
            g_lr * (1 + delta_lr),
        )
    names = ("angle", "g_r", "g_r_conformal", "g_r_corrected", "g_lr", "g_lr_conformal", "g_lr_corrected")
    write_rows(DATA / "figure16.csv", [dict(zip(names, row, strict=True)) for row in zip(*columns, strict=True)][1:])
    angle = columns[0]
    for name, k in (("G_R", 1), ("G_lr", 4)):
        for low, high in ((0, 2), (2, 6), (6, 12)):
            keep = (angle > low) & (angle <= high)
            ours, conformal, corrected = (columns[k + j][keep] for j in range(3))
            summary.append(
                {
                    "curve": f"{name} at beta J = {beta:g}",
                    "range": f"2 pi t/beta from {low} to {high}",
                    "ours_minus_conformal": signed_max(ours - conformal),
                    "ours_minus_corrected": signed_max(ours - corrected),
                    "relative_to_conformal": signed_max(ours / conformal - 1),
                    "relative_to_corrected": signed_max(ours / corrected - 1),
                    "other_solver": np.nan,
                }
            )
    write_rows(DATA / "figures15_16_summary.csv", summary)


def signed_max(x):
    """The entry with the largest absolute value."""
    return x[np.argmax(np.abs(x))]


def infinite_temperature():
    """The exponent at beta curly J = 0.001 against Table I of arXiv:1812.08657 (Parker et al.), a later paper."""
    rows = []
    for row, printed in zip(table("hot"), HOT.values(), strict=True):
        ours = row["exponent"] / curly_j(row["q"]) / 2
        rows.append({"q": row["q"], "exponent_over_2_curly_j": ours, "printed": printed, "difference": ours - printed})
    write_rows(DATA / "infinite_temperature.csv", rows)


def growth_of_size():
    """The exponent against the growth of operator size in the pull request syk-operator-size (#3).

    data/size_growth_pr3.csv has the rows with q = 4 and beta > 0 of benchmarks/syk-operator-size/data/infinite_n_growth.csv
    there. They come from
    `operator_size.solve_growth`, which solves the equations on a contour in real time. Times and beta are in units of
    1/curly J. The size is fitted by A exp(lambda t) + B + C exp(-lambda t), its form at large q.
    """
    source, out = table("size_growth_pr3"), []
    exponents = {row["beta_curly_j"]: row["exponent"] / curly_j(4) for row in table("sizes")}
    for beta in sorted({row["beta"] for row in source}):
        for count in (5, 6):
            last = [row for row in source if row["beta"] == beta][-count:]
            t, y, error = (np.array([row[k] for row in last]) for k in ("time", "size_change", "error"))

            def residual(p, t=t, y=y, error=error):
                return (p[0] * np.exp(p[3] * t) + p[1] + p[2] * np.exp(-p[3] * t) - y) / error

            fit = least_squares(
                residual, [y[-1] * np.exp(-exponents[beta] * t[-1]), 0, 0, exponents[beta]], x_scale="jac"
            )
            out.append(
                {
                    "beta_curly_j": beta,
                    "points": count,
                    "exponent_over_curly_j": exponents[beta],
                    "from_size": fit.x[3],
                    "relative_difference": exponents[beta] / fit.x[3] - 1,
                }
            )
    write_rows(DATA / "size_growth_comparison.csv", out)


def spectrum():
    """Fig. 13 and the counts of levels in bands of width 0.3 J (Section 5).

    The paper does not say where the bands are. `center` is |E| < 0.15 J, `edge` the lowest and the highest 0.3 J of each
    spectrum, and `next_to_edge` the 0.3 J after that. The error of a slope takes the scatter of log(count) between
    realizations at N = 24 for every N.
    """
    data, width = read_arrays(DATA / "levels.nc"), 0.3
    counts, single = [], data["n32"].values.ravel()
    histogram, edges = np.histogram(single, bins=300)
    rows = zip((edges[1:] + edges[:-1]) / 2, histogram, strict=True)
    write_rows(DATA / "figure13.csv", [{"energy": a, "levels": int(b)} for a, b in rows])
    for name in data.data_vars:
        n, levels = int(name[1:]), data[name].values
        copies = 2 ** (n // 2) // levels[0].size
        for sample, blocks in enumerate(levels):
            e = np.sort(blocks.ravel().astype(float))
            edge = (np.sum(e < e[0] + width) + np.sum(e > e[-1] - width)) / 2
            counts.append(
                {
                    "n": n,
                    "sample": sample,
                    "lowest": e[0],
                    "highest": e[-1],
                    "center": int(copies * np.sum(np.abs(e) < width / 2)),
                    "edge": copies * edge,
                    "next_to_edge": copies
                    * (
                        np.sum((e >= e[0] + width) & (e < e[0] + 2 * width))
                        + np.sum((e <= e[-1] - width) & (e > e[-1] - 2 * width))
                    )
                    / 2,
                }
            )
    write_rows(DATA / "level_counts.csv", counts)
    fits = []
    for band, paper in (("center", 0.33), ("edge", 0.24), ("next_to_edge", 0.24)):
        for sizes in ((24, 26, 28, 30, 32), (24, 28, 32)):
            samples = [np.log([row[band] for row in counts if row["n"] == n]) for n in sizes]
            slope = np.polyfit(sizes, [s.mean() for s in samples], 1)[0]
            weights = np.array(sizes) - np.mean(sizes)
            weights /= weights @ weights
            error = samples[0].std(ddof=1) * np.sqrt(np.sum(weights**2 / [len(s) for s in samples]))
            fits.append(
                {
                    "band": band,
                    "sizes": " ".join(map(str, sizes)),
                    "slope": slope,
                    "slope_error": error,
                    "paper": paper,
                    "difference": slope - paper,
                }
            )
    write_rows(DATA / "level_count_fits.csv", fits)


def main():
    figure_11()
    convergence()
    curves()
    infinite_temperature()
    ledger = strong()
    write_rows(
        DATA / "ledger.csv",
        [
            {"target": name, "paper": paper, "ours": ours, "difference": ours - paper, "extrapolation_error": error}
            for name, paper, ours, error in ledger
        ],
    )
    if (DATA / "size_growth_pr3.csv").exists():
        growth_of_size()
    if (DATA / "levels.nc").exists():
        spectrum()


if __name__ == "__main__":
    if sys.argv[1:] == ["print"]:
        for name in ("ledger", "figure9", "figure12", "chaos_strong_coupling", "figure11_right", "figure11_left"):
            print(name)
            rows = read_rows(DATA / f"{name}.csv")
            print(" ".join(f"{key[:16]:>16}" for key in rows[0]))
            for row in rows:
                print(" ".join(f"{value[:16]:>16}" for value in row.values()))
    else:
        main()
