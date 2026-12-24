"""Compare the saved data with the numbers and formulas printed in the paper.

Writes data/ledger.csv, data/trajectory_check.csv, data/decay_fits.csv and data/caption_order.csv. Differences are ours
minus paper. Equation numbers are those of arXiv:1908.00775v2, with the numbering of its appendices.
"""

import jax
import numpy as np
from common import (
    DATA,
    HERE,
    entropy_limit,
    haar_line,
    otoc_same_limit,
    quadratic_otoc,
    read_csv,
    write_csv,
)
from run import QUANTITIES

from sykx.brownian import haar_renyi2, otoc, renyi2, scaling_otoc

ROWS = []


def scrambling_time(n):
    return 0.75 * np.log(n)  # t*(N) = 3 ln(N)/4, text after Eq. 69


def add(target, paper, where, ours, settings, verdict, difference=None):
    difference = ours - paper if difference is None else difference
    ROWS.append([target, paper, where, ours, difference, settings, verdict])


def largest(ours, paper):
    """The signed difference with the largest absolute value."""
    difference = np.ravel(ours - paper)
    return float(difference[np.argmax(np.abs(difference))])


# Both sides come from our own code, so agreement is not a match with the paper.
CHECK = "not tested (consistency check)"


def consistent(difference, tolerance):
    if abs(difference) > tolerance:
        raise ValueError(f"inconsistent by {difference}")
    return CHECK


def within(difference, tolerance):
    return "matched" if abs(difference) <= tolerance else "discrepancy"


def growth():
    """Eqs. 65 to 70 and Figs. 5 and 6."""
    big = read_csv("otoc/n1000000.csv")
    t, same, other = big["t"], big["F_1_0_0"], big["F_0_1_1"]
    early = t <= 3
    # At fixed t the correction is 2 exp(4t/3)/N, which is 1.1e-4 at t = 3.
    where = "N = 1e6, 0 <= t <= 3"
    d = largest(same[early], otoc_same_limit(t[early]))
    add("Fig. 5(a): limit of F_xx, largest difference", "-1 + 2 exp(-2t/3)", "Eq. 65", "", where, within(d, 1.2e-4), d)
    d = largest(other[early], -1)
    add("Fig. 5(b): limit of F_xy, largest difference", -1, "Eq. 66", "", where, within(d, 1.2e-4), d)

    # The tolerances for the verdicts were set after a first look at the data; the signed differences do not depend on
    # them. The window leaves out the times where exp(-2t) or the first correction from saturation exceed one percent.
    for n in (10**5, 10**6):
        data = read_csv(f"otoc/n{n}.csv")
        t, f = data["t"], data["F_0_1_1"]
        stop = max(3.5, scrambling_time(n) - 5.1)
        window = (t >= 2.5) & (t <= stop)
        slope, constant = np.polyfit(t[window], np.log(1 + f[window]) + np.log(n), 1)
        where = f"N = {n:.0e}, straight-line fit for 2.5 <= t <= {t[window][-1]:.1f}"
        verdict = [within(slope - 4 / 3, 0.02), within(np.exp(constant) - 2, 0.02)]
        add("Fig. 6(a): growth rate lambda_xy", 4 / 3, "Eq. 69", slope, where, verdict[0])
        add("Fig. 6(a): prefactor c_xy", 2, "Eq. 69", np.exp(constant), where, verdict[1])

    # Without a window: before saturation 1 + F_xy = 2 [exp(4t/3) - exp(-2t/3)]/N, where the last term is the weight
    # that has not left x. This correction is ours.
    data = read_csv("otoc/n1000000.csv")
    t = data["t"]
    prefactor = 1e6 * (1 + data["F_0_1_1"]) * np.exp(-4 * t / 3) / (1 - np.exp(-2 * np.maximum(t, 0.1)))
    early = (t >= 0.5) & (t <= 2)
    d = largest(prefactor[early], 2)
    plain = (prefactor * (1 - np.exp(-2 * t)))[early]
    low, high = plain.min(), plain.max()
    where = "N (1 + F_xy) exp(-4t/3)/(1 - exp(-2t)) at every time in 0.5 <= t <= 2, N = 1e6; no fit. "
    where += f"The factor 1/(1 - exp(-2t)) is ours; without it the value runs from {low:.2f} to {high:.2f}"
    add("Fig. 6(a): prefactor and rate together", 2, "Eq. 69", 2 + d, where, within(d, 0.02))

    def half_time(n):
        data = read_csv(f"otoc/n{n}.csv")
        return np.interp(-0.5, data["F_0_1_1"], data["t"])

    rate = (half_time(10**6) - half_time(10**4)) / np.log(100)
    where = "time where F_xy = -1/2, N = 1e4 and 1e6"
    add("t*(N)/ln N", 0.75, "text after Eq. 69", rate, where, within(rate - 0.75, 0.005))

    x = np.arange(-6, 10.01, 0.1)
    shifted = {}
    for n in (400, 800, 1000, 10**4, 10**5, 10**6):
        data = read_csv(f"otoc/n{n}.csv")
        shifted[n] = np.interp(x, data["t"] - scrambling_time(n), data["F_0_1_1"], left=np.nan)
    spread = {}
    for n in (400, 800):
        # linear interpolation on the grid of 0.1 adds errors below 5e-4
        good = np.isfinite(shifted[n]) & np.isfinite(shifted[10**6])
        spread[n] = largest(shifted[n][good], shifted[10**6][good])
    d = spread[800]
    where = f"F_xy at N = 800 minus N = 1e6, both shifted by t*(N); {spread[400]:.4f} for N = 400"
    add("Fig. 6(b): collapse at N = 800", "perfect for N >= 800", "text on Eq. 70", "", where, within(d, 0.01), d)
    distance = {}
    for n in (10**4, 10**6):
        data = read_csv(f"otoc/n{n}.csv")
        x = data["t"] - scrambling_time(n)
        distance[n] = np.abs(data["F_0_1_1"] - scaling_otoc(x))[x > -8].max()
    print("largest distance from the scaling function, at the saved times:", distance)

    at_star, later = {}, 0
    for n in (100, 1000, 10**4, 10**5, 10**6):
        data = read_csv(f"otoc/n{n}.csv")
        gap = data["F_1_0_0"] - data["F_0_1_1"]
        at_star[n] = np.interp(scrambling_time(n), data["t"], gap)
        later = max(later, np.abs(gap[data["t"] >= 7]).max())
    # The caption says that the curves coincide after the scrambling time. It gives no threshold, and we do not choose
    # one: the verdict is partial.
    sizes = ", ".join(f"{at_star[n]:.3f} (N = {n:.0e})" for n in (100, 10**4, 10**6))
    where = f"largest F_xx - F_xy for t >= 7, N = 100 to 1e6; at t*(N) it is {sizes}"
    paper = "coincide after the scrambling time"
    add("Fig. 5(c): F_xx and F_xy", paper, "caption and text on Fig. 5(c)", "", where, "partial", later)


def decay():
    """Eq. 73 and Fig. 7(b): the fit a - t/tau - b/t. The paper does not give the window, so several are tried.

    A fit in a window that we chose cannot establish agreement, so its verdict is partial.
    """
    rows = []
    for n in (10**3, 10**4, 10**5):
        data = read_csv(f"otoc_late/n{n}.csv")
        t, f = data["t"], data["F_0_1_1"]
        for start, stop in ((5, 15), (8, 16), (10, 15), (10, 20), (10, 25), (12, 25), (15, 30), (20, 40), (10, 40)):
            window = (t >= start) & (t <= stop)
            columns = np.stack([np.ones(window.sum()), -t[window], -1 / t[window]], axis=1)
            (a, rate, b), residual, *_ = np.linalg.lstsq(columns, np.log(-f[window]))
            rows.append([n, start, stop, a, 1 / rate, b, np.sqrt(residual[0] / window.sum())])
    write_csv("decay_fits.csv", ["N", "t_from", "t_to", "a", "tau", "b", "rms_residual"], rows)
    taus = [row[4] for row in rows if row[0] == 10**5]
    long = [row[4] for row in rows if row[0] == 10**5 and row[2] >= 20]
    where = (
        f"N = 1e5, fit for 10 <= t <= 40. Six windows that end at t >= 20 give {min(long):.3f} to {max(long):.3f}, "
        f"three that end at t <= 16 give {min(taus):.3f} to {max(taus):.3f}"
    )
    add(
        "Fig. 7(b): decay time tau_N, same fit",
        "1.53 +- 0.04",
        "text on Eq. 73",
        taus[-1],
        where,
        "partial",
        taus[-1] - 1.53,
    )
    rates = read_csv("decay_rates.csv")
    exact = 1 / rates["total_1"][rates["N"] == 10**5][0]
    where = "N = 1e5, slowest eigenvalue of the generator"
    add(
        "Fig. 7(b): decay time tau_N, exact",
        "1.53 +- 0.04",
        "text on Eq. 73",
        exact,
        where,
        within(exact - 1.53, 0.04),
        exact - 1.53,
    )


def equal_lengths():
    """Fig. 7(a): correlators of strings of the same length approach one curve after t*."""
    for n in (1000, 10**4):
        data = read_csv(f"otoc_equal/n{n}.csv")
        curves = np.array([data[k] for k in ("F_3_0_0", "F_2_1_1", "F_1_2_2", "F_0_3_3")])
        spread = np.ptp(curves, axis=0)
        after = [np.interp(scrambling_time(n) + s, data["t"], spread) for s in (-4, 0, 2)]
        print(f"N = {n}: spread of the four strings of length 3 at t* - 4, t*, t* + 2:", after)
    where = "N = 1e4, (3,0,0), (2,1,1), (1,2,2), (0,3,3): spread at t* + 2; it is 2.0 at t = 0"
    add("Fig. 7(a): strings of length 3", "same curve", "caption of Fig. 7", "", where, "partial", after[2])


def entropies():
    """Eqs. 17 and 74, Figs. 8 to 10."""
    errors = {}
    for n in (400, 1000, 10**4):
        data = read_csv(f"entropy_time/n{n}.csv")
        errors[n] = largest(data["S_AC"], entropy_limit(10, data["t"]))
    d = errors[10**4]
    ok = abs(d) < 0.01 and 8 < errors[1000] / d < 12
    where = f"lbar = 10, 0 <= t <= 15, N = 1e4; N = 400 gives {errors[400]:.4f}, so it falls as 1/N"
    add(
        "Fig. 8(a): limit of S_AC, largest difference",
        "lbar ln[2/(1 + exp(-2t/3))]",
        "Eq. 74",
        "",
        where,
        "matched" if ok else "discrepancy",
        d,
    )
    data = read_csv("entropy_region/n400.csv")
    start = largest(data["S_AD"][data["t"] == 0], 200 * np.log(2))
    add(
        "Fig. 8(b): S_AD at t = 0",
        "(N/2) ln 2",
        "text on Fig. 8(b)",
        "",
        "N = 400, every lbar; it follows from U(0) = 1",
        consistent(start, 1e-9),
        start,
    )
    peak = {n: read_csv(f"entropy_time/n{n}.csv")["I3"].max() for n in (50, 400, 10**4)}
    where = f"lbar = 10, N = 400; N = 50 gives {peak[50]:.3f} and N = 1e4 {peak[10**4]:.3f}"
    add(
        "Fig. 8(c): largest I3 at short times",
        "positive",
        "text on Fig. 8(c)",
        peak[400],
        where,
        "matched" if peak[400] > 0 else "discrepancy",
        "",
    )

    ours = max(
        abs(getattr(haar_renyi2(n, bar), name) - haar_line(n, bar, key))
        for n in (50, 200, 400)
        for bar in range(n + 1)
        for name, key in (("ac", "S_AC"), ("ad", "S_AD"))
    )
    print("haar_renyi2 against the formulas of Ref. 9:", ours)
    for n, figure, keys in ((200, "Fig. 9(a)", ["S_AC"]), (200, "Fig. 10(b)", ["S_AD"]), (400, "Fig. 9(c)", ["I3"])):
        data = read_csv(f"entropy_region/n{n}.csv")
        last = data["t"] == 15
        key = keys[0]
        line = np.array([haar_line(n, bar, key) for bar in data["lbar"][last]])
        d = largest(data[key][last], line)
        where = f"{key} minus the line, N = {n}, t = 15, every lbar; the line is {line[-1]:.4g} at lbar = N/2"
        add(
            f"{figure}: Haar average at late times",
            "dashed line",
            "Eqs. 66 and 70 of Ref. 9",
            "",
            where,
            within(d, 0.02),
            d,
        )
    data = read_csv("entropy_region/n200_late.csv")
    for t in (15, 20, 30, 60):
        now = data["t"] == t
        d = [
            largest(data[k][now], np.array([haar_line(200, b, k) for b in data["lbar"][now]])) for k in ("S_AC", "S_AD")
        ]
        print(f"N = 200, t = {t}: distance from the Haar average {d}")

    data, other = read_csv("entropy_region/n200.csv"), read_csv("entropy_region/n200_complement.csv")
    d = max(
        abs(largest(other[key][other["lbar"] == bar], data[key][data["lbar"] == 200 - bar]))
        for bar in (120, 160, 190)
        for key in ("S_AC", "S_AD")
    )
    add(
        "Figs. 9 and 10: exchange of lbar and N - lbar",
        0,
        "text on Fig. 9",
        d,
        "N = 200, lbar = 120, 160, 190; our code with itself",
        consistent(d, 1e-9),
    )

    # N = 20 and 40 are also calculated with the printed equations of the paper, in paper_method.py.
    small = read_csv("paper_average.csv")
    for n in (20, 40, 50, 100, 200, 400):
        if n < 50:
            t, mean = small["t"][small["N"] == n], small["ours"][small["N"] == n]
        else:
            data = read_csv(f"entropy_average/n{n}.csv")
            t, mean = data["t"], data["mean_S_AD"]
        turn, star = t[mean.argmin()], scrambling_time(n)
        where = f"N = {n}, S_AD averaged over lbar = 0 ... N, grid of 0.1 in t"
        verdict = within(turn - star, 0.5)
        paper = f"t* = 3 ln(N)/4, which is {star:.2f}"
        add("Fig. 10: time where S_AD stops decreasing", paper, "text on Fig. 10", turn, where, verdict, turn - star)


def quadratic():
    """Appendix A, q = 2."""
    differences = []
    for n in (10, 20, 50, 100):
        data = read_csv(f"quadratic/otoc_n{n}.csv")
        for key, same in (("F_1_0_0", True), ("F_0_1_1", False)):
            differences.append(largest(data[key], quadratic_otoc(n, data["t"], same)))
    d = max(differences, key=abs)
    add(
        "Fig. 11: F_xx and F_xy for q = 2",
        "Eqs. A8, A9",
        "Eqs. A8 and A9",
        "",
        "N = 10, 20, 50, 100, 0 <= t <= 3",
        within(d, 1e-12),
        d,
    )
    errors = {}
    lowest = {}
    for n in (20, 50, 100, 200, 400, 1000):
        data = read_csv(f"quadratic/entropy_n{n}.csv")
        errors[n] = largest(data["S_AC"], entropy_limit(10, data["t"], 2))
        lowest[n] = data["I3"][1:].min()
    ok = abs(errors[1000]) < 0.2 and 2 < errors[400] / errors[1000] < 3
    where = f"lbar = 10, 0 <= t <= 3, N = 1000; N = 400 gives {errors[400]:.3f}, so it falls as 1/N"
    add(
        "Fig. 12(a): limit of S_AC for q = 2",
        "lbar ln[2/(1 + exp(-4t))]",
        "Eq. A13",
        "",
        where,
        "matched" if ok else "discrepancy",
        errors[1000],
    )
    data = read_csv("quadratic/region_n200.csv")
    inside = (data["t"] > 0) & (data["lbar"] > 0)
    smallest = min(data["I3"][inside].min(), *lowest.values())
    where = "smallest value for t > 0, lbar = 10 for N = 20 to 1000 and lbar = 1 ... 100 for N = 200"
    add(
        "Fig. 12(c): I3 for q = 2",
        "always positive",
        "caption of Fig. 12",
        smallest,
        where,
        "matched" if smallest > 0 else "discrepancy",
        "",
    )
    late = data["t"] == 15
    line = np.array([haar_line(200, bar, "S_AC") for bar in data["lbar"][late]])
    ratio = data["S_AC"][late][1:] / line[1:]
    ours = data["S_AC"][late][100]
    where = (
        f"S_AC at N = 200, lbar = 100, t = 15. The ratio to the line is {ratio[0]:.3f} at lbar = 1, {ratio[9]:.3f} at 10 "
        f"and {ratio[19]:.3f} at 20. Criterion: below 0.9 for every lbar >= 20, at this N only"
    )
    verdict = "matched" if ratio[19:].max() < 0.9 else "discrepancy"
    paper = f"below the Haar average at finite lbar/N ({line[100]:.2f})"
    add("Fig. 13(a): late entropy for q = 2", paper, "text on Fig. 13", ours, where, verdict, ours - line[100])


def printed_formulas():
    table = np.genfromtxt(DATA / "paper_method.csv", delimiter=",", skip_header=1, usecols=(3, 4, 5, 6))
    d = float(table[np.argmax(np.abs(table[:, 3])), 3])
    where = f"N = 4, 8, 12, 16, {len(table)} values, 0 <= t <= 4"
    add("Eqs. 50, 56, 59, 60, 80, 88-93", "printed formulas", "the same equations", "", where, within(d, 1e-10), d)
    table = np.genfromtxt(DATA / "paper_quadratic.csv", delimiter=",", names=True, dtype=None, encoding="utf8")
    for equation, what in (("A6", "Eq. A6, H for q = 2"), ("A7", "Eq. A7, H for q = 2"), ("A12", "Eq. A12, mean size")):
        rows = table[[name.startswith(f"Eq. {equation} ") for name in table["quantity"]]]
        d = float(rows["ours_minus_paper"][np.argmax(np.abs(rows["ours_minus_paper"]))])
        where = (
            "mean size against our F_xx and F_xy; q = 2 and 4, N = 50 and 400" if equation == "A12" else "N = 4, 8, 12"
        )
        where += f", {len(rows)} values, 0 <= t <= 2"
        verdict = consistent(d, 1e-10) if equation == "A12" else within(d, 1e-10)
        add(what, "printed formula", f"Eq. {equation}", "", where, verdict, d)


def trajectories():
    """Sampled couplings against the exact averages, for three time steps."""
    rows = []
    strings = {"F_1_0_0": (1, 0, 0), "F_0_1_1": (0, 1, 1), "F_0_2_1": (0, 2, 1), "F_1_1_1": (1, 1, 1)}
    for n in (8, 12):
        times = np.array([0.5, 1.0, 2.0, 4.0])
        with jax.enable_x64():
            exact = {k: np.asarray(otoc(n, times, shared=p, left=a, right=b)) for k, (p, a, b) in strings.items()}
            r = renyi2(n, n // 2, times)
            exact |= {"purity_AC": np.exp(-np.asarray(r.ac)), "purity_AD": np.exp(-np.asarray(r.ad))}
        for max_dt in (0.08, 0.04, 0.02):
            data = read_csv(f"trajectories/n{n}_dt{max_dt}.csv")
            for k, t in enumerate(times):
                here = data["t"] == t
                samples = data["samples"][here].sum()
                for key in QUANTITIES:
                    mean = np.average(data[f"mean_{key}"][here], weights=data["samples"][here])
                    square = np.average(data[f"square_{key}"][here], weights=data["samples"][here])
                    error = np.sqrt((square - mean**2) / samples)
                    rows.append(
                        [n, max_dt, t, key, int(samples), mean, error, exact[key][k], (mean - exact[key][k]) / error]
                    )
    header = [
        "N",
        "max_dt",
        "t",
        "quantity",
        "samples",
        "sampled_mean",
        "standard_error",
        "exact",
        "deviation_in_errors",
    ]
    write_csv("trajectory_check.csv", header, rows)
    for n in (8, 12):
        for max_dt in (0.08, 0.04, 0.02):
            z = np.array([row[-1] for row in rows if row[0] == n and row[1] == max_dt])
            print(
                f"N = {n}, dt = {max_dt}: rms deviation {np.sqrt(np.mean(z**2)):.2f}, largest {np.abs(z).max():.2f} standard errors"
            )


def orders():
    """The order of the curves that the captions give, at every plotted point."""
    rows = []

    def check(label, curves, sign):
        """sign = 1: each curve lies above the one before."""
        steps = sign * np.diff(np.array(curves), axis=0)
        rows.append([label, steps.size, int((steps < -1e-9).sum()), float(steps.min())])

    def over_sizes(folder, key, sizes, grid):
        data = [read_csv(f"{folder}/n{n}.csv") for n in sizes]
        return [d[key][np.isin(np.round(d["t"], 6), np.round(grid, 6))] for d in data]

    grid = np.arange(1, 151) / 10
    sizes = (100, 1000, 10**4, 10**5, 10**6)
    check("Fig. 5(a): F_xx, N increases from top to bottom", over_sizes("otoc", "F_1_0_0", sizes, grid), -1)
    check("Fig. 5(b): F_xy, N increases from left to right", over_sizes("otoc", "F_0_1_1", sizes, grid), -1)
    rescaled = [
        np.log(1 + f) + np.log(n) for n, f in zip(sizes, over_sizes("otoc", "F_0_1_1", sizes, grid), strict=True)
    ]
    check("Fig. 6(a): l_N(t), N increases from bottom to top", rescaled, 1)
    pairs, single = read_csv("otoc_pairs/n100000.csv"), read_csv("otoc/n100000.csv")
    k = slice(1, 151)
    three = [single["F_0_1_1"][k], pairs["F_0_1_2"][k], -pairs["F_0_2_2"][k]]
    check("Fig. 6(c): Eqs. 64, 71 and minus 72 from bottom to top, N = 1e5", three, 1)
    sizes = (50, 100, 200, 400)
    check("Fig. 8(a): S_AC, N increases from bottom to top", over_sizes("entropy_time", "S_AC", sizes, grid), 1)
    shifted = [
        s - n / 2 * np.log(2) for n, s in zip(sizes, over_sizes("entropy_time", "S_AD", sizes, grid), strict=True)
    ]
    check("Fig. 8(b): S_AD - (N/2) ln 2, N increases from top to bottom", shifted, -1)
    check("Fig. 8(c): I3, N increases from bottom to top", over_sizes("entropy_time", "I3", sizes, grid), 1)

    def over_times(n, key, times):
        data = read_csv(f"entropy_region/n{n}.csv")
        return [data[key][data["t"] == t][1:] for t in times]  # without lbar = 0, where nothing changes

    late = (0, 0.4, 1, 2, 4, 6, 15)
    check("Fig. 9(a): S_AC, N = 200, t from bottom to top", over_times(200, "S_AC", late), 1)
    at_one = [read_csv(f"entropy_region/n{n}.csv") for n in sizes]
    at_one = [d["S_AC"][(d["t"] == 1) & (d["lbar"] >= 1) & (d["lbar"] <= 25)] for d in at_one]
    check("Fig. 9(b): S_AC at t = 1, lbar = 1 ... 25, N from bottom to top", at_one, 1)
    check("Fig. 9(c): I3, N = 400, t from top to bottom", over_times(400, "I3", late), -1)
    check("Fig. 10(a): S_AD, N = 200, t = 0 ... 1 from top to bottom", over_times(200, "S_AD", (0, 0.2, 0.4, 1)), -1)
    check("Fig. 10(b): S_AD, N = 200, t = 2 ... 15 from bottom to top", over_times(200, "S_AD", (2, 4, 6, 15)), 1)
    write_csv("caption_order.csv", ["statement", "pairs_compared", "pairs_in_other_order", "smallest_step"], rows)
    for row in rows:
        print(row)


def text(x):
    if isinstance(x, float | np.floating):
        return f"{x:.2e}" if 0 < abs(x) < 1e-3 else f"{x:.4f}"
    return str(x).replace("lbar", "ℓ̄")


def write_readme():
    """Put the ledger in README.md, between its two markers."""
    header = ["Target", "Paper", "Where printed", "Ours", "Ours - paper", "Settings", "Verdict"]
    lines = [" | ".join(row) for row in (header, ["---"] * len(header), *([text(x) for x in row] for row in ROWS))]
    path = HERE / "README.md"
    before, rest = path.read_text().split("<!-- ledger: written by analyze.py -->\n")
    after = rest.split("<!-- end of ledger -->")[1]
    table = "".join(f"| {line} |\n" for line in lines)
    path.write_text(f"{before}<!-- ledger: written by analyze.py -->\n{table}<!-- end of ledger -->{after}")


if __name__ == "__main__":
    growth()
    decay()
    equal_lengths()
    entropies()
    quadratic()
    printed_formulas()
    trajectories()
    orders()
    unread = "not readable here; only the captions of Figs. 9 and 10 give N and t"
    add("Figs. 5 to 10, 12 and 13: the curves", "drawn", "figures", "", unread, "not tested", "")
    write_csv(
        "ledger.csv", ["target", "paper", "where_printed", "ours", "ours_minus_paper", "settings", "verdict"], ROWS
    )
    write_readme()
    for row in ROWS:
        print(" | ".join(f"{x:.6g}" if isinstance(x, float) else str(x) for x in row))
