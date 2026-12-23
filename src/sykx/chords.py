r"""Moments and density of the energies in the double-scaled limit: N and q go to infinity with $\lambda = 2q^2/N$ fixed.

Energies are in units of their standard deviation. Follows Section 2 of arXiv:2407.09396, where our `t` is called q.
"""

from math import comb

import numpy as np


def crossing(n: int, q: int) -> float:
    r"""Average sign from exchanging two products of q Majorana operators, at finite N. It tends to $e^{-\lambda}$."""
    return sum((-1) ** m * comb(q, m) * comb(n - q, q - m) for m in range(q + 1)) / comb(n, q)


def transfer_matrix(t: float, size: int) -> np.ndarray:
    """The matrix T on 0, 1, ..., size - 1 open chords, in the symmetric form. The k-th moment is (T^k)[0, 0]."""
    step = np.sqrt(np.cumsum(t ** np.arange(size - 1)))
    return np.diag(step, 1) + np.diag(step, -1)


def moment(k: int, t: float) -> float:
    """The k-th moment of the energy."""
    return np.linalg.matrix_power(transfer_matrix(t, k // 2 + 1), k)[0, 0]


def density(theta, t: float, factors: int = 2000):
    r"""Energies $E(\theta) = 2\cos\theta/\sqrt{1-t}$ and their density in $\theta$ on $[0, \pi]$, for $0 \le t < 1$."""
    theta = np.asarray(theta, float)
    powers = t ** np.arange(factors)
    product = np.prod(np.abs(1 - np.exp(2j * theta)[..., None] * powers) ** 2, axis=-1)
    return 2 * np.cos(theta) / np.sqrt(1 - t), np.prod(1 - powers[1:]) * product / (2 * np.pi)
