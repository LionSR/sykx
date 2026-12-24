r"""The four-point function at order 1/N, in imaginary time. J = 1.

With G the average of $\frac{1}{N} \sum_i \langle T \psi_i(\tau) \psi_i(0) \rangle$, the function $\mathcal{F}$ is
the part of the average at order 1/N that does not factorize:

$$\frac{1}{N^2} \sum_{ij} \langle T \psi_i(\tau_1) \psi_i(\tau_2) \psi_j(\tau_3) \psi_j(\tau_4) \rangle
= G(\tau_{12}) G(\tau_{34}) + \frac{1}{N} \mathcal{F}(\tau_1, \tau_2, \tau_3, \tau_4) + \dots$$

This is the normalization of arXiv:1604.07818. In arXiv:1711.08482, whose equation numbers are used here, $\mathcal{F}$
is divided by $G(\tau_{12}) G(\tau_{34})$ (Eq. 167). $\mathcal{F}$ is a sum of ladders: it solves
$\mathcal{F} = \mathcal{F}_0 + K \mathcal{F}$.

`ladder` solves this at any temperature. The other functions belong to the conformal limit, where the ladders depend on
the cross ratio $z = \tau_{12}\tau_{34} / (\tau_{13}\tau_{24})$ and the eigenvalues $k_c(h)$ of K are known.
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import digamma, gamma, hyp2f1, rgamma

from . import large_n
from .limits import conformal_b


class Ladder(NamedTuple):
    r"""$\mathcal{F}(\tau_1, \tau_2, \tau_3, 0)$ with `tau[i]` as $\tau_1$ and `tau[j]` as $\tau_2$, for one $\tau_3$.

    `first` is $\mathcal{F}_0$, without rungs, and `g[i, j]` is $G(\tau_i - \tau_j)$. Where a function jumps, the grid has
    the mean of both sides. `change` is the largest change of $\mathcal{F}$ in the last step.
    """

    tau: jax.Array
    g: jax.Array
    f: jax.Array
    first: jax.Array
    change: jax.Array


def ladder(beta: float, q: int = 4, *, tau3: int, points: int = 64, tolerance: float = 1e-12, max_steps: int = 10000):
    r"""The sum of all ladders at inverse temperature `beta`, on the times `beta * arange(points) / points`.

    `tau3` is the index of $\tau_3$, and $\tau_4 = 0$. The kernel is
    $K(\tau_1, \tau_2; \tau_3, \tau_4) = -(q-1)\, G(\tau_{13}) G(\tau_{24}) G(\tau_{34})^{q-2}$, with G from `large_n.solve`.
    The error falls as `(beta / points)**2`, so two grids give a better value: `(4 * fine - coarse) / 3`.
    """
    if not 0 < tau3 < points:
        raise ValueError(f"tau3 is an index between 1 and {points - 1}, got {tau3}")
    solution = large_n.solve(beta, q=q)
    if not solution.change < 1e-9:
        raise RuntimeError(f"the large-N equations did not converge at beta = {beta}")
    times = np.concatenate([[0.0], solution.tau, [beta]])
    half = CubicSpline(times, np.concatenate([[0.5], solution.g, [0.5]]))
    tau = np.arange(points) * beta / points
    difference = tau[:, None] - tau
    g = np.sign(difference) * half(np.abs(difference))
    weight = -(q - 1) * (beta / points) ** 2 * half(np.abs(difference)) ** (q - 2)
    first = np.outer(g[:, 0], g[:, tau3]) - np.outer(g[:, tau3], g[:, 0])
    f, change = _sum_ladders(jnp.asarray(g), jnp.asarray(weight), jnp.asarray(first), tolerance, max_steps)
    return Ladder(jnp.asarray(tau), jnp.asarray(g), f, jnp.asarray(first), change)


@partial(jax.jit, static_argnames="max_steps")
def _sum_ladders(g, weight, first, tolerance, max_steps):
    def step(state):
        f, _, count = state
        new = first + g @ (weight * f) @ g.T
        return new, jnp.abs(new - f).max(), count + 1

    def unfinished(state):
        return (state[1] > tolerance) & (state[2] < max_steps)

    f, change, _ = jax.lax.while_loop(unfinished, step, (first, jnp.inf, 0))
    return f, change


def kernel_eigenvalue(h, q: int = 4):
    r"""$k_c(h)$, the eigenvalue of K on $\mathrm{sgn}(\tau_{12}) |\tau_{12}|^{h-1}$ in the conformal limit. h can be complex.

    K multiplies this function by $G^{q-2}$ and convolves it with G on both sides. All of these are powers of time, so
    Eq. 124 gives the eigenvalue. Eq. 181 is the result for q = 4, q = 2 and infinite q. It satisfies $k_c(1-h) = k_c(h)$.
    """
    if q == 2:
        return -np.ones_like(h, float)
    d, h = 1 / q, np.asarray(h) / 2
    scale = -(q - 1) * np.pi * conformal_b(q) ** q * (gamma(1 - d) * rgamma(0.5 + d)) ** 2
    return scale * gamma(d + h) * gamma(0.5 + d - h) * rgamma(1.5 - d - h) * rgamma(1 - d + h)


def kernel_slope(h, q: int = 4):
    r"""The derivative $k_c'(h)$ for real h."""
    d, x = 1 / q, np.asarray(h) / 2
    logs = digamma(d + x) - digamma(0.5 + d - x) + digamma(1.5 - d - x) - digamma(1 - d + x)
    return kernel_eigenvalue(h, q) * logs / 2


def dimensions(count: int, q: int = 4) -> np.ndarray:
    r"""The first `count` solutions of $k_c(h) = 1$ above $h = 2$ (Eq. 185), for q > 2.

    They are the dimensions $h_1, h_2, \dots$ of the operators in the product of two fermions. $h_0 = 2$ is not in the list:
    it belongs to the reparametrizations.
    """
    margin = 1e-9
    ends = [(1 + 2 / q + 2 * m + margin, 3 - 2 / q + 2 * m - margin) for m in range(1, count + 1)]
    return np.array([brentq(lambda h: kernel_eigenvalue(h, q) - 1, *end, xtol=1e-14) for end in ends])


def block(h, z):
    r"""The conformal block $z^h\, {}_2F_1(h, h, 2h, z)$ (Eq. 164), for $0 < z < 1$."""
    return z**h * hyp2f1(h, h, 2 * h, z)


def ope_coefficients(count: int, q: int = 4) -> np.ndarray:
    r"""The coefficients $c_h^2$ in Eq. 186, for the first `count` dimensions."""
    h = dimensions(count, q)
    alpha = 1 / ((q - 1) * conformal_b(q) ** q)
    measure = (h - 0.5) / (np.pi * np.tan(np.pi * h / 2)) * gamma(h) ** 2 / gamma(2 * h)
    return alpha * measure / kernel_slope(h, q)


def conformal_ladder(z, q: int = 4, terms: int = 40):
    r"""$\mathcal{F} / (G(\tau_{12}) G(\tau_{34}))$ in the conformal limit for $0 < z < 1$ (Eq. 186).

    The mode h = 2 is left out. It dominates at low temperature and depends on the temperature.
    """
    z = np.asarray(z, float)[..., None]
    return (ope_coefficients(terms, q) * block(dimensions(terms, q), z)).sum(-1)
