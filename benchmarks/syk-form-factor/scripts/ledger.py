"""The ledger in README.md, from data/comparison.csv. The verdicts are written here, the numbers are not.

python ledger.py
"""

import csv

from random_matrices import DATA

README = DATA.parent / "README.md"
START, END = "<!-- ledger: written by scripts/ledger.py -->", "<!-- end of ledger -->"

# The verdict of a row with an error: matched if the difference is at most 3 errors. The gap ratios of random matrices
# have an error of 0.0001 of their own.
RULE = object()

# (first words of the target in comparison.csv, printed value as text or None to use the number, verdict). $ ends a target.
ENTRIES = [
    ("Mean gap ratio", None, RULE),
    ("Fig. 3: P(s) minus random matrices, largest bin, N = 30", "excellent agreement", "partial: no N = 32"),
    ("Plateau of g at N", None, RULE),
    ("Late g over", "1, from the same samples", "consistency check"),
    ("g_c over Eq. 44 for GOE, largest deviation for tJ > 100, N = 16, beta = 0", None, RULE),
    ("g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 18, beta = 0", None, RULE),
    ("g_c over Eq. 44 for GSE, largest deviation for tJ > 100, N = 20, beta = 0", None, RULE),
    ("g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 22, beta = 0", None, RULE),
    ("g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 18, beta = 5", None, RULE),
    ("g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 22, beta = 5", None, RULE),
    ("Ramp exponent at N = 26, beta = 0", None, "partial: smaller N"),
    ("Ramp exponent at N = 30, beta = 0", None, "partial: smaller N"),
    ("Ramp exponent at N = 30, beta = 5", None, "partial: smaller N"),
    ("Plateau time at N = 34, beta = 5, from GUE", "about 3e4", "partial: extrapolated"),
    ("Plateau time at N = 34, beta = 5", "about 3e4", "partial: extrapolated"),
    ("Growth of the plateau time", "0.249 +- 0.014", "partial: smaller N"),
    ("Growth of the dip time", "no number", "partial: nothing printed"),
    ("Large-N equations: e0", None, "matched"),
    ("Large-N equations: half_c", None, "matched"),
    ("Large-N equations: c2", None, "partial: a conjecture in the paper"),
    ("Fig. 5: E/N at T = 0.05", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.1", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.2", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.3", None, "partial: smaller N"),
    ("1/N part of the energy", None, "partial: smaller N"),
    ("Coefficient a of T", None, "partial: depends on the range"),
    ("Fig. 6: S/N at T = 0.02", "no number", "partial"),
    ("Fig. 6: S/N at T = 0.05", "no number", "partial"),
    ("Fig. 6: S/N at T = 0.1", "no number", "partial"),
    ("Fig. 7: exact g_c", "order-one factors", "partial: settings not printed"),
    ("Plateau of G(t) at N = 18, beta = 0", "about 0.0075", "matched"),
    ("Plateau of G(t) at N = 14, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 16, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 20, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 22, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 24, beta = 5", "0", "partial: fewer samples and fermions"),
    ("Lowest G(t)", None, "partial: an estimate"),
    ("h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0", None, RULE),
    ("h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5", None, RULE),
    ("Action of the saddle", None, None),
    ("GUE near the center", None, RULE),
    ("GUE g_c over Eq. 44", None, RULE),
    ("GUE slope", "0", "matched"),
    ("GUE plateau", None, RULE),
    ("F(2,2) - 1", None, RULE),
    ("Quenched over annealed g, minus 1, at N = 16, beta = 5, tJ = 100$", "about a percent", "matched"),
]


def number(text, digits=5):
    return f"{float(text):.{digits}g}" if text else ""


def verdict(entry, row):
    if entry is RULE:
        difference = abs(float(row["ours_minus_paper"]))
        error = float(row["our_error"])
        if "gap ratio" in row["target"]:
            error = (error**2 + 1e-4**2) ** 0.5
        if difference <= 3 * error:
            return "matched"
        return f"partial: {100 * difference / float(row['paper']):.1f}% off, {difference / error:.1f} errors"
    if entry is None:
        # Every n = 0 to 5 gets the same verdict, because "within a percent or so" gives no threshold.
        return "not in the paper" if "beyond" in row["source"] else "partial: up to 2.4% off, see text"
    return entry


if __name__ == "__main__":
    with open(DATA / "comparison.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    lines = ["| Target | Paper | Where printed | Ours | Ours - paper | Settings | Verdict |", "|" + " --- |" * 7]
    used = set()
    for prefix, printed, mark in ENTRIES:
        found = [k for k, row in enumerate(rows) if (row["target"] + "$").startswith(prefix) and k not in used]
        found = [k for k in found if "equal weights" not in rows[k]["target"]]
        if not found:
            raise ValueError(f"no row for {prefix}")
        for k in found:
            row = rows[k]
            used.add(k)
            ours = number(row["ours"]) + (f" ± {number(row['our_error'], 2)}" if row["our_error"] else "")
            unit = f" {row['unit']}" if row["unit"] else ""
            difference = f"{float(row['ours_minus_paper']):+.2g}" if row["ours_minus_paper"] else ""
            note = f". {row['note'][0].upper()}{row['note'][1:]}" if row["note"] else ""
            cells = (
                row["target"],
                printed or number(row["paper"]),
                row["source"],
                ours + unit,
                difference + (unit if difference else ""),
            )
            text = " | ".join(c.replace("|", "\\|") for c in (*cells, row["settings"] + note, verdict(mark, row)))
            lines.append(f"| {text} |")
    text = README.read_text()
    before, rest = text.split(START)
    README.write_text(before + START + "\n" + "\n".join(lines) + "\n" + END + rest.split(END)[1])
    print(len(lines) - 2, "rows in the ledger,", len(rows), "in comparison.csv")
