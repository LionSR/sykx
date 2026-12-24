r"""A second solver for the large-N equations, to test `sykx.large_n` against. It shares no code with it.

The equation $(\partial_\tau - \Sigma) G = 1$ with $\Sigma = G^{q-1}$ is written in imaginary time,

$$G'(\tau) = \int_0^\tau G(\tau - s)^{q-1} G(s)\, ds - \int_\tau^\beta G(\beta + \tau - s)^{q-1} G(s)\, ds, \qquad G(0^+) = \tfrac12,$$

and solved at Gauss-Legendre points, with G as a polynomial of high degree. `large_n` uses a Fourier series on a uniform
grid, so an error in a sign, in a jump or in the discretization would not be the same in both.
"""

from typing import NamedTuple

import numpy as np
from numpy.polynomial import legendre


class Reference(NamedTuple):
    """G as a function on [0, beta], its derivative there, and the largest change of G in the last step."""

    beta: float
    q: float
    coefficients: np.ndarray
    change: float

    def g(self, tau):
        return legendre.legval(2 * np.asarray(tau) / self.beta - 1, self.coefficients)

    def slope(self, tau):
        return legendre.legval(2 * np.asarray(tau) / self.beta - 1, legendre.legder(self.coefficients)) * 2 / self.beta

    def integral(self, f, points: int = 400):
        """The integral of f(tau, G(tau)) over [0, beta]."""
        x, w = legendre.leggauss(points)
        tau = self.beta * (x + 1) / 2
        return self.beta / 2 * np.sum(w * f(tau, self.g(tau)))


def solve(beta: float, q: float = 4, degree: int = 80, tolerance: float = 1e-13, steps: int = 2000) -> Reference:
    x, _ = legendre.leggauss(degree)
    nodes, weights = legendre.leggauss(degree + 20)
    tau = beta * (x + 1) / 2
    # Points s and weights for the two integrals, for each tau.
    below = tau[:, None] * (nodes + 1) / 2
    above = tau[:, None] + (beta - tau)[:, None] * (nodes + 1) / 2
    values = legendre.legvander(x, degree)
    slopes = legendre.legval(x, legendre.legder(np.eye(degree + 1))).T * 2 / beta
    at_below, at_above = (legendre.legvander(2 * s / beta - 1, degree) for s in (below, above))
    # Sigma is symmetric about beta/2, like G, so Sigma(beta + tau - s) = Sigma(s - tau).
    for_sigma = [legendre.legvander(2 * s / beta - 1, degree) for s in (tau[:, None] - below, above - tau[:, None])]
    start = legendre.legvander(np.array([-1.0]), degree)
    c = np.zeros(degree + 1)
    c[0] = 0.5
    change = np.inf
    for _ in range(steps):
        sigma = [(kernel @ c) ** (q - 1) for kernel in for_sigma]
        kernel = np.einsum("ts,s,tsk->tk", sigma[0], weights, at_below) * tau[:, None] / 2
        kernel -= np.einsum("ts,s,tsk->tk", sigma[1], weights, at_above) * (beta - tau)[:, None] / 2
        new = np.linalg.solve(np.vstack([slopes - kernel, start]), np.append(np.zeros(degree), 0.5))
        new[1::2] = 0  # G(beta - tau) = G(tau)
        change = np.abs(values @ (new - c)).max()
        c = (c + new) / 2
        if change < tolerance:
            break
    return Reference(beta, q, c, change)
