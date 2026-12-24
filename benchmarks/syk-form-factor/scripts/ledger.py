"""The ledger in README.md, from data/comparison.csv. The verdicts are written here, the numbers are not.

python ledger.py
"""

import csv

from random_matrices import DATA

README = DATA.parent / "README.md"
START, END = "<!-- ledger: written by scripts/ledger.py -->", "<!-- end of ledger -->"

# Verdicts that follow from the numbers. A row agrees if the difference is at most 3 errors and the error at most 3%. The gap ratios of random
# matrices have an error of 0.0001 of their own.
RULE = "matched if within 3 errors"
FEWER = "partial: fewer samples, agrees"

# (first words of the target in comparison.csv, printed value as text or None to use the number, verdict).
# $ ends a target.
ENTRIES = [
    ("Largest difference between the levels of the two blocks", None, "matched"),
    ("Largest split of the pairs", None, "matched"),
    ("Mean gap ratio", None, FEWER),
    ("Fig. 3: P(s) minus random matrices, largest bin, N = 30", "excellent agreement", "partial: fewer samples, no N = 32"),
    ("Plateau of g at N", None, FEWER),
    ("Late g over", "0, from the same samples", "consistency check"),
    *((f"g_c over Eq. 42 for {name}, largest deviation for tJ > 100, N = {n}, beta = {beta}", None, RULE)
      for beta in (0, 1, 5)
      for n, name in ((16, "GOE"), (18, "GUE"), (20, "GSE"), (22, "GUE"), (24, "GOE"), (26, "GUE"))),
    *((f"g_c over Eq. 42 for {name} at tJ = 71, N = {n}, beta = {beta}", None, RULE)
      for beta in (0, 5) for n, name in ((22, "GUE"), (24, "GOE"), (26, "GUE"))),
    *((f"Ramp exponent at N = {n}, beta = {beta}", None, "partial: smaller N") for beta in (0, 1, 5) for n in (18, 22, 26, 30)),
    ("Plateau time at N = 34, beta = 5, from GUE", "about 3e4", "partial: extrapolated"),
    ("Plateau time at N = 34, beta = 5", "about 3e4", "partial: extrapolated"),
    ("Growth of the plateau time", "0.249 +- 0.014", "partial: smaller N"),
    ("Growth of the dip time", "no number", "partial: nothing printed"),
    ("Large-N equations: e0", None, "matched"),
    ("Large-N equations: half_c", None, "matched"),
    ("Large-N equations: c2", None, "partial: a conjecture in the paper"),
    ("Fig. 5: E/N at T = 0.02, extrapolated", "no number", "partial"),
    ("Fig. 5: E/N at T = 0.05", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.1", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.2", None, "partial: smaller N"),
    ("Fig. 5: E/N at T = 0.3", None, "partial: smaller N"),
    ("Fig. 5: E/N, largest difference", None, "partial: smaller N"),
    ("Fig. 5: E/N with equal weights", None, "partial: smaller N"),
    ("1/N part of the energy", None, "partial: smaller N"),
    ("Coefficient a of T", None, "partial: depends on the range"),
    ("Fig. 6: S/N at T = 0.02", "no number", "partial"),
    ("Fig. 6: S/N at T = 0.05", "no number", "partial"),
    ("Fig. 6: S/N at T = 0.1", "no number", "partial"),
    ("Fig. 7: exact g over", "reasonably good", "partial: settings not printed"),
    ("Fig. 7: exact g_c", "order-one factors", "partial: settings not printed"),
    ("Plateau of G(t) at N = 18, beta = 0", "about 0.0075", "partial: agrees, but beta = 0 is inferred"),
    ("Plateau of G(t) at N = 14, beta = 5", "0", "consistency check: built in"),
    ("Plateau of G(t) at N = 16, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 20, beta = 5", "0", "matched"),
    ("Plateau of G(t) at N = 22, beta = 5", "0", "consistency check: built in"),
    ("Plateau of G(t) at N = 24, beta = 5", "0", "partial: fewer samples and fermions"),
    ("G(t) averaged over 150 < tJ < 600 at N = 16", "no ramp", RULE),
    ("G(t) averaged over 150 < tJ < 600 at N = 20", "no ramp", RULE),
    ("G(t) averaged over 150 < tJ < 600 at N = 24", "no ramp", "partial: fewer samples and fermions"),
    ("Lowest G(t)", None, "partial: an estimate"),
    *((f"h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = {beta}, dt = {dt}$", None, RULE)
      for beta in (0, 2.5) for dt in (0, 1, 2, 4, 8)),
    ("Action of the saddle", None, None),
    ("GUE near the center", None, RULE),
    ("GUE g_c over Eq. 42", None, RULE),
    ("GUE slope", "0", "matched"),
    ("GUE plateau", None, RULE),
    ("F(2,2) - 1", None, "consistency check"),
    ("Quenched over annealed g, minus 1, at N = 16, beta = 5, tJ = 100$", "well within a percent", "partial: 0.9%"),
    ("Quenched over annealed g, minus 1, at N = 22, beta = 5, tJ = 100$", "well within a percent", "partial: settings not printed"),
]  # fmt: skip


def number(text, digits=5):
    return f"{float(text):.{digits}g}" if text else ""


def verdict(entry, row):
    if entry in (RULE, FEWER):
        difference = abs(float(row["ours_minus_paper"]))
        error = float(row["our_error"])
        if "gap ratio" in row["target"]:
            error = (error**2 + 1e-4**2) ** 0.5
        if entry == RULE and error > 0.03 * float(row["paper"]) > 0 and difference <= 3 * error:
            return f"partial: agrees, but the error is {100 * error / float(row['paper']):.0f}%"
        if difference <= 3 * error:
            return "matched" if entry == RULE else entry
        size = f"{100 * difference / float(row['paper']):.2g}% off" if float(row["paper"]) else "not 0"
        return f"partial: {size}, {difference / error:.1f} errors"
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
