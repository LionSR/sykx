r"""The normalization of the library, and how each paper differs from it.

Library: $\{\psi_i, \psi_j\} = \delta_{ij}$, couplings of variance $(q-1)!/N^{q-1}$, energies in units of $J$.
This is the normalization of arXiv:1604.07818 with $J = 1$.
"""

from collections.abc import Callable
from math import comb, factorial, sqrt
from typing import NamedTuple


def variance(n: int, q: int = 4) -> float:
    r"""Variance $(q-1)!/N^{q-1}$ of one coupling, for $J = 1$."""
    return factorial(q - 1) / n ** (q - 1)


def curly_j(q: int) -> float:
    r"""$\mathcal{J}/J = \sqrt{q/2^{q-1}}$, the coupling that stays fixed when q is large (Eq. 2.16 of arXiv:1604.07818)."""
    return sqrt(q / 2 ** (q - 1))


class Convention(NamedTuple):
    r"""$\{\chi_i, \chi_j\} = c\,\delta_{ij}$ and the variance of one coupling, with the paper's energy scale set to 1."""

    clifford: int
    variance: Callable[[int, int], float]


PAPERS = {
    # Lecture notes and reviews
    "1807.03334": Convention(1, variance),
    "1711.08482": Convention(1, variance),
    "2002.12187": Convention(1, variance),
    "2507.07195": Convention(1, variance),
    "2407.09396": Convention(2, lambda n, q: n / (2 * q**2 * comb(n, q))),
    # Research papers
    "1604.07818": Convention(1, variance),
    "1609.07832": Convention(1, variance),
    "1610.03816": Convention(1, variance),
    "1611.04650": Convention(1, variance),
    "1801.10073": Convention(2, lambda n, q: 1 / comb(n, q)),
    "1804.00491": Convention(1, variance),
    "1806.06840": Convention(1, variance),
    "1810.11958": Convention(2, lambda n, q: 1 / (2 * q * comb(n - 1, q - 1))),
    "2002.05725": Convention(1, variance),
    "2003.03916": Convention(1, lambda n, q: variance(n, q) / curly_j(q) ** 2),
    "2003.13147": Convention(1, variance),
    "2507.07530": Convention(2, variance),
    "2607.18998": Convention(2, lambda n, q: variance(n, q) / 2**q),
    "2607.27185": Convention(2, lambda n, q: 1 / comb(n, q)),
    "2608.03771": Convention(2, lambda n, q: 1 / comb(n, q)),
    "2609.28962": Convention(1, lambda n, q: variance(n, q) / curly_j(q) ** 2),
    "2609.35024": Convention(2, lambda n, q: 1.0),
    "2610.05953": Convention(2, variance),
    "2610.18440": Convention(2, variance),
}


def energy_factor(paper: str, n: int, q: int = 4) -> float:
    """Energy in the paper's units divided by the energy in the library's units, for the same random numbers.

    Some papers also leave out the factor i^(q/2) = -1 for q = 4; NOTATION.md lists them.
    Inverse temperatures and times are divided by the same factor.
    """
    c, var = PAPERS[paper]
    return sqrt(c**q * var(n, q) / variance(n, q))
