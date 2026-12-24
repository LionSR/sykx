"""The tables and figures of the record of arXiv:1711.08482, Section 4.

pytest test/test_sarosi_*.py --ledger benchmarks/syk-basics/data/ledger.csv
python benchmarks/syk-basics/compare.py compute    # the other files in data/
python benchmarks/syk-basics/compare.py figures
python benchmarks/syk-basics/compare.py ledger     # writes the tables into README.md
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import jax
import numpy as np
from equations import ROWS

from sykx import SYK, four_point, large_n, limits
from sykx.conventions import curly_j

HERE = Path(__file__).parent
DATA, FIGURES = HERE / "data", HERE / "figures"


def read(name):
    with (DATA / name).open() as file:
        return list(csv.DictReader(file))


def write(name, header, rows):
    with (DATA / name).open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def r(n):
    """The fourth cumulant of the energies for q = 4 is -32 r(n)/n (arXiv:1610.03816)."""
    return (n - 4) * (n**2 - 11 * n + 36) / ((n - 1) * (n - 2) * (n - 3))


def fit(columns, values, errors):
    """The first coefficient of a weighted linear fit, its error, and chi^2."""
    matrix = np.stack(columns, 1) / errors[:, None]
    covariance = np.linalg.inv(matrix.T @ matrix)
    solution = covariance @ matrix.T @ (values / errors)
    return solution[0], np.sqrt(covariance[0, 0]), np.sum((matrix @ solution - values / errors) ** 2)


def ladder(beta, times):
    """The sum of ladders and its first term, extrapolated in the grid."""
    t1, t2, t3, _ = times
    out = []
    for n in (64, 128):
        s = four_point.ladder(beta, tau3=int(t3 * n), points=n)
        out.append([float(x[int(t1 * n), int(t2 * n)]) for x in (s.f, s.first)])
    return (4 * out[1][0] - out[0][0]) / 3, out[1][1]


# The forms of the finite-N extrapolation, as functions of N after the constant term.
FORMS = {
    "(1-R) a": lambda n: [1 - r(n)],
    "(1-R)(a + b/N)": lambda n: [1 - r(n), (1 - r(n)) / n],
    "(1-R)(a + b(1-R))": lambda n: [1 - r(n), (1 - r(n)) ** 2],
    "a/N + b/N^2": lambda n: [1 / n, 1 / n**2],
    "a/N + b/N^2 + c/N^3": lambda n: [1 / n, 1 / n**2, 1 / n**3],
}


def compute_four_point():
    groups = defaultdict(list)
    for row in read("four_point_finite_n.csv"):
        key = (float(row["beta"]), int(row["rescaled"]), *(float(row[f"tau{k}"]) for k in (1, 2, 3, 4)))
        groups[key].append([float(row[c]) for c in ("n", "connected", "error")])
    rows = []
    for (beta, rescaled, *times), data in groups.items():
        n, value, error = np.array(data).T
        total, first = ladder(beta, times)
        for form, columns in FORMS.items():
            ours, sigma, chi2 = fit([np.ones_like(n), *columns(n)], value, error)
            dof = len(n) - 1 - len(columns(n))
            numbers = [f"{x:.6g}" for x in (total, first, ours, sigma, ours - total, chi2)]
            rows.append([beta, rescaled, *times, form, *numbers, dof, int(n.min()), int(n.max())])
    header = (
        "beta rescaled tau1 tau2 tau3 tau4 form ladder without_rungs finite_n error difference chi2 dof n_min n_max"
    )
    write("four_point.csv", header.split(" "), rows)


def compute_saddle():
    """Eq. 167 with the saddle point G*, as printed: N (<four> - G* G*), without scaling beta."""
    rows = []
    for row in read("four_point_finite_n.csv"):
        if row["rescaled"] == "0":
            beta, n = float(row["beta"]), int(row["n"])
            s = large_n.solve(beta)
            t1, t2, t3, t4 = (beta * float(row[f"tau{k}"]) for k in (1, 2, 3, 4))
            product = float(np.interp(t1 - t2, s.tau, s.g) * np.interp(t3 - t4, s.tau, s.g))
            total, _ = ladder(beta, [float(row[f"tau{k}"]) for k in (1, 2, 3, 4)])
            printed = n * (float(row["four"]) - product)
            times = [row[f"tau{k}"] for k in (1, 2, 3, 4)]
            rows.append([row["beta"], *times, n, f"{printed:.5f}", row["connected"], row["error"], f"{total:.6f}"])
    header = "beta tau1 tau2 tau3 tau4 n with_saddle connected error ladder"
    write("four_point_saddle.csv", header.split(" "), rows)


def compute_figure_5():
    """All levels for one set of couplings at N = 20."""
    rows = []
    for q in (2, 4):
        model = SYK(20, q)
        levels = np.sort(np.ravel(model.levels(model.sample(jax.random.key(0)))))
        rows += [[q, k, f"{e:.10g}"] for k, e in enumerate(levels)]
    write("figure5.csv", ["q", "k", "energy"], rows)


def compute_figure_6():
    rows = []
    for t in np.round(np.geomspace(0.02, 5, 25), 5):
        for q in (4, 6, 8):
            s = large_n.solve(1 / t / curly_j(q), q=q, points=2**15)
            assert s.change < 1e-11
            formula = limits.large_q_entropy(1 / t, q)
            rows.append([t, q, f"{formula:.8f}", f"{float(s.entropy):.8f}", f"{float(s.entropy) - formula:.8f}"])
    write("figure6.csv", ["temperature", "q", "formula", "large_n", "large_n_minus_formula"], rows)


def draw_figures():
    import matplotlib.pyplot as plt
    from gaussianx import plotting

    colors = {4: plotting.BLUE, 6: plotting.GOLD, 8: plotting.RUST}

    def save(fig, name):
        plotting.savefig(fig, FIGURES / f"{name}.pdf")
        fig.savefig(FIGURES / f"{name}.png", dpi=200)
        plt.close(fig)

    with plotting.style():
        fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
        data = read("figure5.csv")
        for ax, q in zip(axes, (2, 4), strict=True):
            energy = np.array([float(row["energy"]) for row in data if row["q"] == str(q)])
            ax.hist(energy, bins=40, color=plotting.BLUE, edgecolor="white", linewidth=0.4)
            ax.set(xlabel="E / J", ylabel="levels per bin", title=f"q = {q}, N = 20, one sample")
            ax.locator_params(axis="x", nbins=5)
        save(fig, "figure5")

        fig, (left, right) = plt.subplots(1, 2, figsize=(7.2, 3.0))
        data = read("figure6.csv")
        for q in (4, 6, 8):
            t, formula, ours = np.array(
                [[float(row[c]) for c in ("temperature", "formula", "large_n")] for row in data if row["q"] == str(q)]
            ).T
            left.plot(t, formula, color=colors[q], label=f"q = {q}")
            left.plot(t, ours, "--", color=colors[q])
            right.plot(t, ours - formula, color=colors[q], label=f"q = {q}")
        left.axhline(np.log(2) / 2, color=plotting.INK, linewidth=0.8)
        left.annotate("q = ∞", (0.03, np.log(2) / 2 - 0.009), color=plotting.INK)
        left.set(xscale="log", xlabel=r"$T/\mathcal{J}$", ylabel="S / N", title="Eq. 143 (solid), large N (dashed)")
        right.set(xscale="log", xlabel=r"$T/\mathcal{J}$", ylabel="difference in S / N", title="large N minus Eq. 143")
        right.axhline(0, color=plotting.INK, linewidth=0.8)
        left.legend()
        right.legend()
        save(fig, "figure6")

        data, table = read("four_point_finite_n.csv"), read("four_point.csv")
        fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
        for ax, times in zip(axes, (("0.75", "0.5", "0.25"), ("0.75", "0.25", "0.5")), strict=True):
            for beta, color in (("1.0", plotting.BLUE), ("2.0", plotting.RUST)):
                chosen = [
                    row
                    for row in data
                    if row["beta"] == beta
                    and row["rescaled"] == "1"
                    and (row["tau1"], row["tau2"], row["tau3"]) == times
                ]
                n, value, error = np.array([[float(row[c]) for c in ("n", "connected", "error")] for row in chosen]).T
                ax.errorbar(
                    1 - r(n), value, error, fmt="o", ms=3, color=color, label=f"β = {float(beta):g}, N = 8 to 18"
                )
                key = tuple(map(float, (beta, *times)))
                line = next(x for x in table if tuple(float(x[c]) for c in ("beta", "tau1", "tau2", "tau3")) == key)
                ax.plot(0, float(line["ladder"]), "D", ms=5, color=color, clip_on=False)
                ax.plot(0, float(line["without_rungs"]), "x", ms=5, color=color, clip_on=False)
            order = "1 > 2 > 3 > 4" if times[1] == "0.5" else "1 > 3 > 2 > 4"
            ax.set(xlabel="1 − R(N)", ylabel="N × connected part", title=f"times in the order {order}", xlim=(0, 0.85))
        axes[0].legend()
        axes[1].annotate(
            "at 0: ladders (diamond), without rungs (cross)", (0.12, 0.42), xycoords="axes fraction", fontsize=7
        )
        save(fig, "four_point")


def number(x):
    x = complex(x)
    return f"{x.real:.4g}" if x.imag == 0 else f"{x.imag:.4g}i" if x.real == 0 else f"{x:.4g}"


def ledger_table():
    """The rows of equations.py, with the largest difference that the named tests recorded."""
    recorded = defaultdict(list)
    for row in read("ledger.csv"):
        recorded[row["test"].split("[")[0]].append(row)
    lines = [
        "| Equation | Formula | Test | Reference | Ours − printed | Verdict |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for equation, formula, tests, reference, verdict, note in ROWS:
        rows = [row for name in tests for row in recorded[name]]
        if rows:
            # The worst comparison relative to the size of the printed value.
            def relative(row):
                size = max(abs(complex(row["printed"])), abs(complex(row["ours"])), 1e-300)
                return abs(float(row["ours_minus_printed"])) / size

            worst = max(rows, key=relative)
            difference = float(worst["ours_minus_printed"])
            result = f"{difference:+.1e} of {number(worst['printed'])}"
        else:
            result = "holds" if verdict == "matched" else "—"
        if note:
            result = note if result == "—" else f"{result}. {note}"
        elif verdict == "definition":
            result = "—"
        names = "<br>".join(f"`{name}`" for name in tests) or "—"
        formula = formula.replace("|", r"\vert ")  # a bar would end the cell of the table
        lines.append(f"| {equation} | {formula} | {names} | {reference} | {result} | {verdict} |")
    return "\n".join(lines)


def times_of(row):
    return ", ".join(f"{float(row[f'tau{k}']):g}" for k in (1, 2, 3, 4))


def four_point_table():
    """One line for each temperature and configuration, with the relative difference from the ladders for each form."""
    groups = defaultdict(dict)
    for row in read("four_point.csv"):
        groups[row["beta"], row["rescaled"], times_of(row)][row["form"]] = row
    names = {"(1-R) a": "a(1−R)", "(1-R)(a + b/N)": "(1−R)(a + b/N)", "(1-R)(a + b(1-R))": "(1−R)(a + b(1−R))"}
    names |= {"a/N + b/N^2": "1/N, 1/N²", "a/N + b/N^2 + c/N^3": "1/N, 1/N², 1/N³"}
    lines = ["| βJ | β scaled | Times / β | Ladders | No rungs | " + " | ".join(names[f] for f in FORMS) + " |"]
    lines.append("| --- " * (5 + len(FORMS)) + "|")
    for (beta, rescaled, times), forms in groups.items():
        some = forms["(1-R) a"]
        cells = [f"{float(beta):g}", "yes" if rescaled == "1" else "no", times]
        cells += [f"{float(some[c]):.4f}" for c in ("ladder", "without_rungs")]
        for form in FORMS:
            row = forms[form]
            size = abs(float(row["ladder"])) / 100
            difference, error = float(row["difference"]) / size, float(row["error"]) / size
            cells.append(f"{difference:+.1f} ± {error:.1f}% ({float(row['chi2']):.0f}/{row['dof']})")
        lines.append(f"| {' | '.join(cells)} |")
    return "\n".join(lines)


def saddle_table():
    rows = [row for row in read("four_point_saddle.csv") if times_of(row) == "0.75, 0.5, 0.25, 0"]
    lines = ["| N | " + " | ".join(row["n"] for row in rows) + " | sum of ladders |"]
    lines.append("| --- |" + " --- |" * (len(rows) + 1))
    for name, column in (("connected part", "connected"), ("with $G_*$", "with_saddle")):
        values = " | ".join(f"{float(row[column]):.4f}" for row in rows)
        lines.append(f"| {name} | {values} | {float(rows[0]['ladder']):.4f} |")
    return "\n".join(lines)


def write_ledger():
    path = HERE / "README.md"
    text = path.read_text(encoding="utf-8")
    for name, table in (("ledger", ledger_table), ("four-point", four_point_table), ("saddle", saddle_table)):
        start, end = f"<!-- {name}: written by compare.py -->\n", f"\n<!-- end of {name} -->"
        before, rest = text.split(start)
        text = before + start + table() + end + rest.split(end, 1)[1]
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    commands = {
        "compute": (compute_figure_5, compute_figure_6, compute_four_point, compute_saddle),
        "figures": (draw_figures,),
        "ledger": (write_ledger,),
    }
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    with jax.enable_x64():
        for command in commands[sys.argv[1]]:
            command()
