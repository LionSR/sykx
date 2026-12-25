"""Paths, tables and the closed formulas printed in arXiv:1908.00775v2 and in its Ref. 9."""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DATA, FIGURES = HERE / "data", HERE / "figures"


def write_csv(name, header, rows):
    path = DATA / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows([f"{x:.15g}" if isinstance(x, float | np.floating) else x for x in row] for row in rows)


def read_csv(name):
    """Columns of a numerical table, by name."""
    table = np.genfromtxt(DATA / name, delimiter=",", names=True)
    return {column: np.atleast_1d(table[column]) for column in table.dtype.names}


def otoc_same_limit(t):
    """Eq. 65: the same fermion twice, N to infinity at fixed t, q = 4."""
    return -1 + 2 * np.exp(-2 * t / 3)


def entropy_limit(bar, t, q=4):
    """S_AC for N to infinity at fixed lbar and t: Eq. 74 for q = 4 and Eq. A13 for q = 2."""
    return bar * np.log(2 / (1 + np.exp(-{4: 2 / 3, 2: 4}[q] * t)))


def quadratic_otoc(n, t, same):
    """Eqs. A8 (different fermions) and A9 (the same fermion), for q = 2 at every N."""
    return -1 + 2 / n + 2 / n * np.exp(-4 * t) * (n - 1 if same else -1)


def haar_line(n, bar, key):
    """The Haar average that the paper draws, from Eqs. 66 and 70 of its Ref. 9, arXiv:1511.04021, in nats.

    There a, b, c, d are numbers of qubits: a = c = (N - lbar)/2, b = d = lbar/2, and n = N/2.
    """
    a, b, half = (n - bar) / 2, bar / 2, n / 2
    ac = -np.log(2 ** (-2 * a) + 2 ** (-2 * b) - 2 * 2.0 ** (-2 * half))
    ad = -np.log(2 * 2.0**-half - 2 ** (-2 * a - half) - 2 ** (-2 * b - half))
    return {"S_AC": ac, "S_AD": ad, "I3": half * np.log(2) - ac - ad}[key]
