r"""The four-point function at order 1/N, in imaginary time. J = 1.

With G the average of $\frac{1}{N} \sum_i \langle T \psi_i(\tau) \psi_i(0) \rangle$, the function $\mathcal{F}$ is
the part of the average at order 1/N that does not factorize:

$$\frac{1}{N^2} \sum_{ij} \langle T \psi_i(\tau_1) \psi_i(\tau_2) \psi_j(\tau_3) \psi_j(\tau_4) \rangle
= G(\tau_{12}) G(\tau_{34}) + \frac{1}{N} \mathcal{F}(\tau_1, \tau_2, \tau_3, \tau_4) + \dots$$

This is the normalization of arXiv:1604.07818. In arXiv:1711.08482, whose equation numbers are used here, $\mathcal{F}$
is divided by $G(\tau_{12}) G(\tau_{34})$ (Eq. 167). Here G is the average at the same N: its own corrections of
order 1/N are not part of $\mathcal{F}$.

$\mathcal{F}$ is a sum of ladders: it solves $\mathcal{F} = \mathcal{F}_0 + K \mathcal{F}$. `ladder` solves this equation, and
`thermal_average` gives the correlators for one set of couplings at finite N. The other functions belong to the conformal
limit, where the ladders depend on the cross ratio $z = \tau_{12}\tau_{34} / (\tau_{13}\tau_{24})$ and the eigenvalues
$k_c(h)$ of K are known.
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import digamma, gamma, gammaln, hyp2f1, rgamma

from . import large_n
from .limits import conformal_b
from .model import SYK, _bases, _signs, majorana


class Ladder(NamedTuple):
    r"""$\mathcal{F}(\tau_1, \tau_2, \tau_3, 0)$ with `tau[i]` as $\tau_1$ and `tau[j]` as $\tau_2$, for one $\tau_3$.

    `first` is $\mathcal{F}_0$, without rungs, and `g[i, j]` is $G(\tau_i - \tau_j)$. Where a function jumps, the grid has
    the mean of both sides. `residual` is the largest error in $\mathcal{F} = \mathcal{F}_0 + K \mathcal{F}$.
    """

    tau: jax.Array
    g: jax.Array
    f: jax.Array
    first: jax.Array
    residual: jax.Array


def ladder(beta: float, q: int = 4, *, tau3: int, points: int = 64, tolerance: float = 1e-12, max_steps: int = 5000):
    r"""The sum of all ladders at inverse temperature `beta`, on the times `beta * arange(points) / points`.

    `tau3` is the index of $\tau_3$, and $\tau_4 = 0$. The kernel is
    $K(\tau_1, \tau_2; \tau_3, \tau_4) = -(q-1)\, G(\tau_{13}) G(\tau_{24}) G(\tau_{34})^{q-2}$, with G from `large_n.solve`.
    At low temperature K has eigenvalues below -1, where the series $\sum_n K^n \mathcal{F}_0$ diverges, so this solves the
    linear equation. It raises an error if `residual` is above 1e-6. The error falls as `(beta / points)**2`, so two grids give a better
    value, `(4 * fine - coarse) / 3`. At low temperature use at least several points for each unit of time.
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
    edge = np.sqrt(q - 1) * beta / points * half(np.abs(difference)) ** (q / 2 - 1)
    first = np.outer(g[:, 0], g[:, tau3]) - np.outer(g[:, tau3], g[:, 0])
    f, residual = _sum_ladders(jnp.asarray(g), jnp.asarray(edge), jnp.asarray(first), tolerance, max_steps)
    if not residual < 1e-6:
        raise RuntimeError(f"the ladder equation did not converge at beta = {beta}: residual {residual:.1e}")
    return Ladder(jnp.asarray(tau), jnp.asarray(g), f, jnp.asarray(first), residual)


@partial(jax.jit, static_argnames="max_steps")
def _sum_ladders(g, edge, first, tolerance, max_steps):
    # With F = f/edge the kernel is symmetric (Eq. 171). On antisymmetric functions its eigenvalues are below 1, so 1 - K is
    # positive and conjugate gradients converge.
    def rungs(f):
        out = -g @ (edge * f) @ g.T
        return (out - out.T) / 2

    f, _ = jax.scipy.sparse.linalg.cg(lambda f: f - edge * rungs(f), edge * first, tol=tolerance, maxiter=max_steps)
    total = first + rungs(f)
    return total, jnp.abs(first + rungs(edge * total) - total).max()


@partial(jax.jit, static_argnums=(0, 3))
def thermal_average(model: SYK, couplings, beta, times: tuple[float, float, float, float]):
    r"""Exact correlators for one set of couplings: the four-point function, $G(\tau_{12})$ and $G(\tau_{34})$, as an array.

    The first is $\frac{1}{N^2} \sum_{ij} \langle T \psi_i(\tau_1) \psi_i(\tau_2) \psi_j(\tau_3) \psi_j(\tau_4) \rangle$.
    `times` are the four times divided by beta. The pairs either follow each other, 1 > 2 > 3 > 4, or cross, 1 > 3 > 2 > 4.
    The second case takes about N times longer.
    """
    t1, t2, t3, t4 = times
    crossed = t1 > t3 > t2 > t4
    if not (crossed or t1 > t2 > t3 > t4) or t1 - t4 >= 1:
        raise ValueError(f"times must have the order 1 > 2 > 3 > 4 or 1 > 3 > 2 > 4 within one period, got {times}")
    n = model.n
    phase, flip, sign = np.array([majorana(i) for i in range(n)]).T
    bases, index = _bases(n)
    # psi_i takes the state source[p, i, a] of block 1 - p to the state a of block p, times value[p, i, a].
    states = bases[:, None, :] ^ flip[:, None]
    source, value = jnp.asarray(index[states]), 1j ** phase[:, None] / np.sqrt(2) * _signs(states, sign[:, None])
    spectra = [jnp.linalg.eigh(model.block(couplings, p)) for p in (0, 1)]
    # Energies from the lowest one. The times in each trace add up to beta, so this cancels against Z.
    lowest = jnp.minimum(spectra[0][0][0], spectra[1][0][0])
    spectra = [(levels - lowest, vectors) for levels, vectors in spectra]
    z = sum(jnp.exp(-beta * levels).sum() for levels, _ in spectra)

    def damped(t, p):  # exp(-t beta H) in block p
        levels, vectors = spectra[p]
        return (vectors * jnp.exp(-t * beta * levels)) @ vectors.conj().T

    def times_majorana(m, i, p):  # M psi_i, where the columns of M are in block 1 - p. The result has them in block p.
        return m[:, source[p, i]] * value[p, i].conj()

    def dressed(
        m, row, column
    ):  # the sum over i of psi_i M psi_i. The result has its rows and columns in these blocks.
        def add(total, i):
            return total + value[row, i][:, None] * times_majorana(m, i, column)[source[row, i]], None

        return jax.lax.scan(add, jnp.zeros_like(m), jnp.arange(n))[0]

    def trace(a, b):
        return jnp.sum(a * b.T).real

    four = g12 = g34 = 0.0
    for p in (0, 1):
        o = 1 - p
        first, second = dressed(damped(t1 - t2, o), p, p), dressed(damped(t3 - t4, o), p, p)
        g12 += trace(damped(1 - t1 + t2, p), first) / n
        g34 += trace(damped(1 - t3 + t4, p), second) / n
        rest = damped(1 - t1 + t4, p)
        if crossed:  # psi_i psi_j psi_i psi_j, with a minus sign from the time ordering
            a, b, c = damped(t1 - t3, o), damped(t3 - t2, p), damped(t2 - t4, o)

            def add(total, j, a=a, b=b, c=c, rest=rest, p=p):
                inner = dressed(times_majorana(a, j, p) @ b, p, 1 - p)
                return total - trace(rest @ inner, times_majorana(c, j, p)) / n**2, None

            four = jax.lax.scan(add, four, jnp.arange(n))[0]
        else:
            four += trace(rest @ first @ damped(t2 - t3, p), second) / n**2
    return jnp.stack([four, g12, g34]) / z


def _kernel_scale(q):
    return -(q - 1) * np.pi * conformal_b(q) ** q * (gamma(1 - 1 / q) * rgamma(0.5 + 1 / q)) ** 2


def kernel_eigenvalue(h, q: int = 4):
    r"""$k_c(h)$, the eigenvalue of K on $\mathrm{sgn}(\tau_{12}) |\tau_{12}|^{h-1}$ in the conformal limit. h can be complex.

    K multiplies this function by $G^{q-2}$ and convolves it with G on both sides. All of these are powers of time, so
    Eq. 124 gives the eigenvalue. Eq. 181 is the result for q = 4, q = 2 and infinite q. It satisfies $k_c(1-h) = k_c(h)$.
    """
    if q == 2:
        return -np.ones_like(h, float)
    d, h = 1 / q, np.asarray(h) / 2
    return _kernel_scale(q) * gamma(d + h) * gamma(0.5 + d - h) * rgamma(1.5 - d - h) * rgamma(1 - d + h)


def _rgamma_slope(z):
    """The derivative of 1/Gamma(z). It is finite at z = 0, -1, ..., where the reflection formula is used."""
    with np.errstate(invalid="ignore", divide="ignore"):
        direct = -digamma(z) * rgamma(z)
        reflected = gamma(1 - z) * (np.cos(np.pi * z) - digamma(1 - z) * np.sin(np.pi * z) / np.pi)
    return np.where(z > 0.5, direct, reflected)


def kernel_slope(h, q: int = 4):
    r"""The derivative $k_c'(h)$ for real h."""
    if q == 2:
        return np.zeros_like(h, float)
    d, x = 1 / q, np.asarray(h) / 2
    top = gamma(d + x) * gamma(0.5 + d - x)
    a, b = 1.5 - d - x, 1 - d + x
    slope = (digamma(d + x) - digamma(0.5 + d - x)) * rgamma(a) * rgamma(b)
    slope = slope - _rgamma_slope(a) * rgamma(b) + rgamma(a) * _rgamma_slope(b)
    return _kernel_scale(q) * top * slope / 2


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
    measure = (h - 0.5) / (np.pi * np.tan(np.pi * h / 2)) * np.exp(2 * gammaln(h) - gammaln(2 * h))
    return alpha * measure / kernel_slope(h, q)


def conformal_ladder(z, q: int = 4, terms: int = 40):
    r"""The sum over $h_1, h_2, \dots$ in Eq. 186: a part of $\mathcal{F} / (G(\tau_{12}) G(\tau_{34}))$, for $0 < z < 1$.

    At low temperature $\mathcal{F}$ also has the modes with h = 2, which grow as $\beta J$. For the order
    $\tau_1 > \tau_2 > \tau_3 > \tau_4$ they depend on $\tau_{12}$ and $\tau_{34}$, but not on the distance of the two pairs, so
    this sum gives how $\mathcal{F}$ changes with the distance.
    """
    z = np.asarray(z, float)[..., None]
    return (ope_coefficients(terms, q) * block(dimensions(terms, q), z)).sum(-1)
