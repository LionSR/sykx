"""Fits to the data, and data/comparison.csv: our value, the paper's value, and the signed difference, ours minus paper.

The paper's values are those printed in arXiv:1611.04650v3. They are typed in here and nowhere computed from our runs.

    python compare.py
"""

import numpy as np
import xarray as xr
from correlators import TIMES as TWO_POINT_TIMES
from figures import table
from random_matrices import DATA
from reduce import TIMES, smooth, write_csv

from sykx import symmetry_class
from sykx.spectrum import sectors

ROWS = []


def add(target, source, printed, ours, error, unit, settings, note=""):
    """One line of the ledger. `error` is our standard error, or empty if there is none."""
    difference = "" if printed is None else ours - printed
    ROWS.append((target, source, "" if printed is None else printed, ours, difference, error, unit, settings, note))


def line(x, y, error):
    """Weighted straight line. Returns rate, intercept and their errors, and chi^2 per degree of freedom."""
    weight = 1 / np.asarray(error)
    matrix = np.stack([x, np.ones_like(x)], 1) * weight[:, None]
    covariance = np.linalg.inv(matrix.T @ matrix)
    rate, intercept = covariance @ matrix.T @ (y * weight)
    chi2 = np.sum(((y - rate * x - intercept) * weight) ** 2) / max(len(x) - 2, 1)
    return rate, intercept, *np.sqrt(np.diag(covariance)), chi2


def extrapolate():
    """Figs. 5 and 6: at each temperature, a parabola in 1/N through eight values of N, as in the paper.

    The errors are multiplied by the square root of chi^2 per degree of freedom where the parabola does not fit.
    """
    data, infinite = table("thermodynamics.csv"), table("large_n.csv")
    sizes = np.array([n for n in np.unique(data["N"]) if n >= 16])[-8:]
    names = ("energy", "energy_annealed", "entropy", "entropy_annealed")
    out = []
    for t in np.unique(data["T"]):
        row, quality = [t], []
        here = data[(data["T"] == t) & np.isin(data["N"], sizes)]
        for name in names:
            weight = 1 / here[f"{name}_error"]
            matrix = np.stack([here["N"] ** -k for k in (0.0, 1.0, 2.0)], 1) * weight[:, None]
            covariance = np.linalg.inv(matrix.T @ matrix)
            fit = covariance @ matrix.T @ (here[name] * weight)
            chi2 = np.sum((matrix @ fit - here[name] * weight) ** 2) / (len(here) - 3)
            scale = max(1, np.sqrt(chi2))
            row += [fit[0], scale * np.sqrt(covariance[0, 0]), fit[1], scale * np.sqrt(covariance[1, 1])]
            quality.append(chi2)
        equal = np.polyfit(1 / here["N"], here["energy"], 2)[::-1]
        out.append([*row, equal[0], equal[1], *quality])
    header = ["T"] + [f"{name}{x}" for name in names for x in ("", "_error", "_1_over_N", "_1_over_N_error")]
    header += ["energy_equal_weights", "energy_equal_weights_1_over_N", *(f"{name}_chi2" for name in names)]
    write_csv("extrapolation.csv", header, out)
    out = np.array(out)
    settings = f"N = {', '.join(str(int(n)) for n in sizes)}"
    t = out[:, 0]
    energy, energy_error, slope, slope_error = out[:, 1:5].T
    entropy, entropy_error = out[:, 9:11].T
    equal, equal_slope, energy_chi2, _, entropy_chi2, _ = out[:, 17:].T
    eq21 = -0.04 - 0.0025 * t + 0.22 * t**2 - 0.52 * t**3 + 0.37 * t**3.77
    eq22 = -0.23 + 1.6 * t - 3.4 * t**2 + 2.9 * t**3
    for temperature in (0.05, 0.1, 0.2, 0.3):
        i = np.argmin(abs(t - temperature))
        note = f"chi^2 per degree of freedom {energy_chi2[i]:.1f}"
        add(f"Fig. 5: E/N at T = {temperature}", "Eq. 21, fit to its extrapolation", eq21[i], energy[i], energy_error[i], "J", settings, note)  # fmt: skip
        add(f"1/N part of the energy at T = {temperature}", "Eq. 22", eq22[i], slope[i], slope_error[i], "J", settings, note)  # fmt: skip
    inside = np.flatnonzero((t > 0.045) & (t < 0.305))
    for what, source, printed, value, error in (
        ("Fig. 5: E/N", "Eq. 21", eq21, energy, energy_error),
        ("Fig. 5: E/N with equal weights for all N", "Eq. 21", eq21, equal, None),
        ("1/N part of the energy", "Eq. 22", eq22, slope, slope_error),
        ("1/N part of the energy with equal weights for all N", "Eq. 22", eq22, equal_slope, None),
    ):
        k = inside[np.argmax(np.abs(value - printed)[inside])]
        add(f"{what}, largest difference for 0.05 <= T <= 0.3", source, printed[k], value[k], "" if error is None else error[k], "J", settings, f"at T = {t[k]:.2f}")  # fmt: skip
    for temperature in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0):
        i, j = np.argmin(abs(t - temperature)), np.argmin(abs(infinite["T"] - temperature))
        for name, value, error, chi2 in (
            ("Fig. 5: E/N", energy, energy_error, energy_chi2),
            ("Fig. 6: S/N", entropy, entropy_error, entropy_chi2),
        ):
            exact = infinite["energy" if "E/N" in name else "entropy"][j]
            note = f"large-N equations give {exact:.5f}; ours minus that is {value[i] - exact:+.5f}"
            note += f"; chi^2 per degree of freedom {chi2[i]:.1f}"
            add(f"{name} at T = {temperature}, extrapolated", "no printed number", None, value[i], error[i], "J" if "E/N" in name else "", settings, note)  # fmt: skip
    for low, high in ((0.05, 0.3), (0.05, 0.5), (0.1, 0.5)):
        inside = (t >= low - 1e-9) & (t <= high + 1e-9)
        x, y = t[inside], slope[inside]
        fit = np.polyfit(x, y, 3)[::-1]
        add("Coefficient a of T in the 1/N energy", "Eq. 22 (1.6; theory 3/2)", 1.6, fit[1], "", "", f"{settings}; cubic on {low} <= T <= {high}")  # fmt: skip
    annealed = out[:, 5]
    for temperature in (0.1, 0.2):
        i = np.argmin(abs(t - temperature))
        add(f"Annealed minus quenched E/N at T = {temperature}, extrapolated", "not printed", None, annealed[i] - energy[i], energy_error[i], "J", settings)  # fmt: skip
    low = table("large_n_low_temperature.csv")[-1]
    for name, printed, source in (("e0", -0.0406, "Eq. 19"), ("half_c", 0.198, "Eq. 19"), ("c2", -0.419, "text of Section 4, with its basis in footnote 13")):  # fmt: skip
        add(f"Large-N equations: {name}", source, printed, low[name], "", "J", "sykx.large_n, fit for T <= 0.025")


def times():
    """Fig. 13: exponential growth of the dip time and the plateau time."""
    data, fits = table("times.csv"), []
    for beta in (0.0, 1.0, 5.0):
        one = data[data["beta"] == beta]
        for quantity in ("dip", "plateau_time"):
            keep = np.isfinite(one[quantity])
            x, y = one["N"][keep].astype(float), np.log(one[quantity][keep])
            if quantity == "dip":  # the paper's error bar: from the first to the last time with g < 1.04 of its minimum
                error = np.log(one["dip_high"][keep] / one["dip_low"][keep]) / 2
            else:
                error = one["log_plateau_time_error"][keep]
            # A common floor of 5% keeps the small N with many samples from fixing the line alone.
            rate, intercept, d_rate, d_intercept, chi2 = line(x, y, np.hypot(error, 0.05))
            d_rate *= max(1, np.sqrt(chi2))
            fits.append((quantity, beta, rate, d_rate, intercept, d_intercept, chi2, x.min(), x.max()))
            settings = f"N = {int(x.min())} to {int(x.max())}"
            if quantity == "plateau_time" and beta == 5:
                add("Growth of the plateau time with N at beta = 5", "Appendix H: 0.249 +- 0.014", 0.249, rate, d_rate, "", settings)  # fmt: skip
                error = d_rate * (34 - np.average(x, weights=np.hypot(error, 0.05) ** -2.0))
                value = np.exp(rate * 34 + intercept)
                settings += f"; chi^2 per degree of freedom {chi2:.0f}, from the pattern in N mod 8"
                add("Plateau time at N = 34, beta = 5", "Fig. 1 caption: 3e4", 3e4, value, value * error, "1/J", f"extrapolated from {settings}")  # fmt: skip
            elif quantity == "dip":
                add(f"Growth of the dip time with N at beta = {beta:g}", "no printed number", None, rate, d_rate, "", settings)  # fmt: skip
        if beta == 5:  # N = 34 is in the class GUE
            same = np.isfinite(one["plateau_time"]) & (one["N"] % 4 == 2) & (one["N"] >= 18)
            x, y = one["N"][same].astype(float), np.log(one["plateau_time"][same])
            rate, intercept, d_rate, _, chi2 = line(x, y, np.hypot(one["log_plateau_time_error"][same], 0.05))
            fits.append(("plateau_time_gue", beta, rate, d_rate, intercept, np.nan, chi2, x.min(), x.max()))
            value = np.exp(rate * 34 + intercept)
            error = value * d_rate * (34 - x.mean())
            sizes = ", ".join(str(int(n)) for n in x)
            add("Growth of the plateau time with N at beta = 5, from GUE sizes only", "Appendix H: 0.249 +- 0.014", 0.249, rate, d_rate, "", f"N = {sizes}")  # fmt: skip
            add("Plateau time at N = 34, beta = 5, from GUE sizes only", "Fig. 1 caption: 3e4", 3e4, value, error, "1/J", f"extrapolated from N = {sizes}")  # fmt: skip
        keep = np.isfinite(one["dip"])
        power = np.polyfit(np.log(one["N"][keep]), np.log(one["dip"][keep]), 1)
        fits.append(("dip_power_law", beta, power[0], np.nan, power[1], np.nan, np.nan, 10, one["N"].max()))
    header = ["quantity", "beta", "rate", "rate_error", "intercept", "intercept_error", "chi2", "from_N", "to_N"]
    write_csv("time_fits.csv", header, fits)
    for beta in (0.0, 1.0, 5.0):
        for n in (18, 22, 26, 30):
            row = data[(data["N"] == n) & (data["beta"] == beta)]
            if len(row):
                add(f"Ramp exponent at N = {n}, beta = {beta:g} (GUE)", "Sec. 3.1: 1 within a few percent, at N = 34", 1.0, row["ramp_exponent"][0], row["ramp_exponent_error"][0], "", f"{int(row['samples'][0])} samples")  # fmt: skip


def plateaus():
    data = xr.open_dataset(DATA / "form_factor.nc")
    late = data.time.values > 3e5
    for n in data.N.values:
        g = data.g.sel(N=n, beta=0.0).values[late]
        printed = sectors(n)[1] / 2 ** (n // 2)
        add(f"Plateau of g at N = {n}, beta = 0", "Sec. 3.1: 2/L, or 1/L for N mod 8 = 0", printed, g.mean(), g.std() / np.sqrt(len(g)), "", f"{int(data.samples.sel(N=n))} samples, 3e5 < tJ < 1e6")  # fmt: skip
    for beta in (1.0, 5.0):
        ratios = []
        for n in data.N.values:
            one = data.sel(N=n, beta=beta)
            g = one.g.values[late]
            ratios.append((g.mean() / float(one.plateau) - 1, g.std() / np.sqrt(len(g)) / float(one.plateau)))
        value, error = np.array(ratios).T
        worst = np.argmax(np.abs(value / error))
        add(f"Late g over N_E Z(2 beta)/Z(beta)^2, minus 1, beta = {beta:g}: largest in units of its error", "Eq. 5 and Fig. 4 caption: 0", 0.0, value[worst], error[worst], "", f"N = {data.N.values[worst]}")  # fmt: skip


def gap_ratios():
    exact = {"GOE": 0.5307, "GUE": 0.5996, "GSE": 0.6744}
    ours = {row["ensemble"]: row for row in table("random_matrix_ratios.csv")}
    for row in table("gap_ratios.csv"):
        n = int(row["N"])
        name = symmetry_class(n)
        note = f"our random matrices give {ours[name]['ratio']:.4f} +- {ours[name]['error']:.4f}"
        add(f"Mean gap ratio at N = {n} ({name})", "class: table in Sec. 3.1; value: arXiv:1212.5611, Table I", exact[name], row["ratio"], row["error"], "", f"{int(row['samples'])} samples, middle half of each block", note)  # fmt: skip
    gaps, reference = table("gaps.csv"), table("random_matrix_gaps.csv")
    for n in (20, 24, 28, 30):
        rmt = reference[reference["ensemble"] == symmetry_class(n)]
        difference = gaps[f"N{n}"] - rmt["density"]
        error = np.hypot(gaps[f"N{n}_error"], rmt["error"])
        used = rmt["density"] > 0.01
        worst = np.argmax(np.where(used, np.abs(difference), 0))
        chi2 = np.mean((difference[used] / error[used]) ** 2)
        add(f"Fig. 3: P(s) minus random matrices, largest bin, N = {n} ({symmetry_class(n)})", "Fig. 3 and text: excellent agreement", 0.0, difference[worst], error[worst], "", "bins of 0.05 with P > 0.01, matrices with L = 2048", f"mean square deviation {chi2:.2f} errors^2 over {used.sum()} bins, at s = {rmt['s'][worst]:.3f}")  # fmt: skip


def two_point():
    for row in table("two_point_plateau.csv"):
        n, beta = int(row["N"]), row["beta"]
        printed = 0.0075 if n == 18 and beta == 0 else (None if n % 8 == 2 else 0.0)
        source = "Sec. 7: about 0.0075" if printed == 0.0075 else "Sec. 7: zero unless N mod 8 = 2"
        add(f"Plateau of G(t) at N = {n}, beta = {beta:g}", source, printed, row["plateau"], row["plateau_error"], "", f"{int(row['samples'])} samples", f"late average {row['late_average']:.3g} +- {row['late_average_error']:.1g}")  # fmt: skip


def two_point_dip():
    """Eq. 55 without a plateau: G is about t/L^2 - 1/L, so it is negative before it returns to 0."""
    data = xr.open_dataset(DATA / "two_point.nc")
    for n in (14, 22):
        g = data.g.sel(N=n, beta=0.0).values
        lowest = np.argmin(g)
        add(f"Lowest G(t) at N = {n}, beta = 0", "Eq. 55 with G_p = 0: -1/L, as an estimate", -(2.0 ** (-n // 2)), g[lowest], float(data.g_error.sel(N=n, beta=0.0)[lowest]), "", f"{int(data.samples.sel(N=n))} samples, at tJ = {TWO_POINT_TIMES[lowest]:.0f}")  # fmt: skip


def between():
    """Section 7: a ramp only for N mod 8 = 2 and 6."""
    for row in table("two_point_plateau.csv"):
        n = int(row["N"])
        if n % 4 == 0 and n >= 16:
            add(f"G(t) averaged over 150 < tJ < 600 at N = {n}, beta = {row['beta']:g}", "Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4", 0.0, row["average_150_600"], row["average_150_600_error"], "", f"{int(row['samples'])} samples")  # fmt: skip


def degeneracy():
    for row in table("degeneracy.csv"):
        n, name = int(row["N"]), row["class"]
        if name == "GOE":
            add(f"Smallest gap between levels, both blocks, N = {n} ({name})", "App. A: no degeneracy", None, row["smallest_gap"], "", "J", f"{int(row['samples'])} samples")  # fmt: skip
        else:
            what = (
                "difference between the levels of the two blocks" if name == "GUE" else "split of the pairs in a block"
            )
            add(f"Largest {what}, N = {n} ({name})", "App. A: two-fold degeneracy", 0.0, row["largest_even_minus_odd" if name == "GUE" else "largest_split_of_pairs"], "", "J", f"{int(row['samples'])} samples, full complex blocks", f"the smallest gap between other levels is {row['smallest_gap']:.1g}")  # fmt: skip


def others():
    for row in table("saddles.csv"):
        if np.isinf(row["beta_J"]):
            add(f"Action of the saddle with n = {row['flipped']} flipped, q = 4", "Eq. 108: (n + 1)/2, within a percent or so" if int(row["flipped"]) <= 5 else "Eq. 108, beyond the n = 0 to 5 of the paper", row["gap_q4_eq108"], row["gap_q4"], "", "per N", "extrapolated from beta J = 800, 1600, 3200")  # fmt: skip
    for row in table("trace_pairs.csv"):
        add(f"F(2,2) - 1 at N = {int(row['N'])}", "App. F: 2 f_2 = 2/binomial(N, 4)", row["two_over_binomial"], row["F22_minus_1"], row["error"], "", f"{int(row['samples'])} samples")  # fmt: skip
    gue = xr.open_dataset(DATA / "gue_form_factor.nc")
    size = gue.attrs["size"]
    zero = gue.sel(beta=0.0)
    window = table("gue_window.csv")
    for name, part in (("ramp, t < 1.8 L", window["time"] < 1.8 * window["size"]), ("plateau, t > 2.2 L", window["time"] > 2.2 * window["size"])):  # fmt: skip
        ratio, error = (window[x][part] / window["eq35"][part] for x in ("connected", "error"))
        value, spread = np.average(ratio, weights=error**-2.0), np.sum(error**-2.0) ** -0.5
        add(f"GUE near the center over Eq. 35: {name}", "Eq. 35", 1.0, value, spread, "", "L = 1024, 2000 samples, window 0.1")  # fmt: skip
    for beta in (0.0, 5.0):
        one = gue.sel(beta=beta)
        part = (one.time > 100) & (one.time < 1e6)
        pull = ((one.connected - one.eq42_ramp) / one.connected_error).values[part]
        ratio = (one.connected / one.eq42_ramp).values[part]
        add(f"GUE g_c over Eq. 42, average for t > 100, beta = {beta:g}", "Eq. 42 with the semicircle, Eq. 29", 1.0, ratio.mean(), ratio.std() / np.sqrt(len(ratio)), "", f"L = 4096, {gue.attrs['samples']} samples", f"rms deviation {np.sqrt(np.mean(pull**2)):.2f} errors")  # fmt: skip
    late = zero.g.values[zero.time > 1e4]
    add("GUE plateau times L at beta = 0", "Eq. 5 with Z(0) = L: 1", 1.0, late.mean() * size, late.std() * size / np.sqrt(len(late)), "", "L = 4096")  # fmt: skip
    early = (zero.time > 0.2) & (zero.time < 3)
    from scipy.special import j1

    exact = (j1(2 * zero.time) / zero.time).values[early] ** 2
    add("GUE slope minus [J1(2t)/t]^2, largest for 0.2 < t < 3", "Eq. 30", 0.0, np.abs(zero.disconnected.values[early] - exact).max(), float(zero.disconnected_error.values[early].max()), "", "L = 4096")  # fmt: skip


def ground():
    data = table("moments.csv")
    from math import comb

    from sykx import chords
    from sykx.conventions import variance

    for row in data:
        n = int(row["N"])
        square = variance(n) * comb(n, 4) / 16
        add(f"Tr H^2 / L at N = {n}", "exact, from the variance of Eq. 6", square, row["tr_h2"], row["tr_h2_error"], "J^2", f"{int(row['samples'])} samples")  # fmt: skip
        add(f"Tr H^4 / L at N = {n}", "exact, NOTATION.md", square**2 * (2 + chords.crossing(n, 4)), row["tr_h4"], row["tr_h4_error"], "J^4", f"{int(row['samples'])} samples")  # fmt: skip


def autocorrelation():
    scale = 1.0
    for row in table("autocorrelation.csv"):
        n, name = int(row["N"]), f"N = {int(row['N'])}, beta = {row['beta']:g}, dt = {row['dt']:g}"
        settings = f"{int(row['samples'])} samples, 1e6 < tJ < 1e8"
        if sectors(n)[1] == 1:
            add(f"h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), {name}", "Eq. 58, for small dt and levels without degeneracy", 1.0, row["ratio"], row["ratio_error"], "", settings)  # fmt: skip
        scale = row["full"] if row["dt"] == 0 else scale
        add(f"h(t, dt; beta) minus Eq. 58 with two more terms, over its value at dt = 0, {name}", "ours, not in the paper", None, row["h_minus_full"] / scale, row["error"] / scale, "", settings)  # fmt: skip


def ramps():
    data = table("ramp.csv")
    for n in np.unique(data["N"]):
        for beta in (0.0, 1.0, 5.0):
            one = data[(data["N"] == n) & (data["beta"] == beta)]
            name = symmetry_class(int(n))
            source = (
                "Eq. 42" if name == "GUE" else f"Eq. 42 and footnote 21, with the formula for {name} from Mehta's book"
            )
            for early in one[one["time"] < 100][-1:]:
                add(f"g_c over Eq. 42 for {name} at tJ = {early['time']:.0f}, N = {int(n)}, beta = {beta:g}", source, 1.0, early["over_own_class"], early["error"], "", f"{int(early['samples'])} samples")  # fmt: skip
            one = one[one["time"] > 100]
            worst = one[np.argmax(np.abs(one["over_own_class"] - 1))]
            wrong = [max(np.abs(one[f"over_{x}"] - 1)) for x in ("GOE", "GUE", "GSE") if x != name]
            add(f"g_c over Eq. 42 for {name}, largest deviation for tJ > 100, N = {int(n)}, beta = {beta:g}", source, 1.0, worst["over_own_class"], worst["error"], "", f"{int(worst['samples'])} samples, at tJ = {worst['time']:.0f}", f"the other two ensembles deviate by up to {min(wrong):.2f} and {max(wrong):.2f}")  # fmt: skip


def estimate():
    """Fig. 7: exact g_c over the large-N estimate, on the ramp and on the plateau."""
    data, theory = xr.open_dataset(DATA / "form_factor.nc").sel(beta=5.0), table("figure7.csv")
    for n in (26, 28, 30):
        exact, one = smooth(data.connected.sel(N=n).values[None])[0], theory[theory["N"] == n]
        whole = smooth(data.g.sel(N=n).values[None])[0]
        early = (one["time"] >= 10) & (one["time"] <= 60)
        ratio = np.interp(np.log(one["time"][early]), np.log(TIMES), whole) / one["slope_eq47"][early]
        add(f"Fig. 7: exact g over the slope of Eq. 47, N = {n}, 10 <= tJ <= 60", "text: reasonably good agreement, at N = 34", None, np.median(ratio), "", "", f"beta = 5 is our choice, {int(data.samples.sel(N=n))} samples", f"median; the range is {ratio.min():.1f} to {ratio.max():.1f}")  # fmt: skip
        for name, time in (("ramp, tJ = 1000", 1e3), ("plateau, tJ = 3e5", 3e5)):
            values = [
                np.interp(np.log(time), np.log(x), y) for x, y in ((TIMES, exact), (one["time"], one["ramp_eq42"]))
            ]
            add(f"Fig. 7: exact g_c over the large-N estimate, N = {n}, {name}", "text: ramp and plateau differ by order-one factors, at N = 34", None, values[0] / values[1], "", "", f"beta = 5 is our choice, {int(data.samples.sel(N=n))} samples")  # fmt: skip


def annealed():
    """Footnote 7: annealed and quenched averages stay well within a percent of each other."""
    for row in table("quenched.csv"):
        add(f"Quenched over annealed g, minus 1, at N = {int(row['N'])}, beta = {row['beta']:g}, tJ = {row['time']:g}", "footnote 7: well within a percent", None, row["ratio"] - 1, row["error"], "", f"{int(row['samples'])} samples")  # fmt: skip


if __name__ == "__main__":
    assert len(TIMES) == len(smooth(np.ones(len(TIMES))))
    for step in (
        gap_ratios,
        plateaus,
        extrapolate,
        times,
        two_point,
        two_point_dip,
        between,
        degeneracy,
        others,
        ground,
        autocorrelation,
        ramps,
        estimate,
        annealed,
    ):
        step()
    header = ["target", "source", "paper", "ours", "ours_minus_paper", "our_error", "unit", "settings", "note"]
    with open(DATA / "comparison.csv", "w") as f:
        f.write(",".join(header) + "\n")
        for row in ROWS:
            cells = [f'"{x}"' if isinstance(x, str) and x else x if isinstance(x, str) else f"{x:.6g}" for x in row]
            f.write(",".join(cells) + "\n")
    print(len(ROWS), "rows")
