r"""Size of an operator: how many Majorana operators it contains, at infinite and at finite temperature.

Expand $O = \sum_I c_I \Gamma_I$ in products $\Gamma_I$ of different Majorana operators. The size distribution is
$P_n[O] = \sum_{|I| = n} |c_I|^2 / \sum_I |c_I|^2$, and $\mathcal{Z}_\mu[O] = \sum_n e^{-\mu n} P_n[O]$ generates it.
At inverse temperature $\beta$ the operator is $\psi(t) \rho^{1/2}$, and its size is compared with that of $\rho^{1/2}$:
$\mathcal{G}_\mu(t) = \mathcal{Z}_\mu[\psi(t) \rho^{1/2}] / \mathcal{Z}_\mu[\rho^{1/2}]$.

Equation numbers are those of arXiv:1810.11958v3. Sizes do not depend on the normalization of the Majorana operators.
There are three parts: exact at finite N, closed formulas at large q, and the large-N equations at any q.
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np
from scipy.optimize import brentq
from scipy.special import gammaln

from .model import SYK, _bases, _need_double

# Finite N


@partial(jax.jit, static_argnames="fermionic")
def size_distribution(blocks, fermionic: bool = False):
    """P_n for n = 0, ..., N, from the matrix of the operator in the basis of `SYK`.

    `blocks` has shape (2, d, d). Entry p acts on the states of parity p, as in `SYK.block`. A fermionic operator maps
    them to the other parity, as in `SYK.apply_majorana`.
    """
    _need_double()
    dim = blocks.shape[-1]
    qubits = dim.bit_length()
    states = jnp.arange(2 * dim)
    flips = _bases(2 * qubits)[0][int(fermionic)]
    index = jnp.asarray(_bases(2 * qubits)[1])
    parity = jnp.bitwise_count(states) & 1

    def one_flip(flip):
        # The coefficients of X^flip Z^sign for every sign are a Hadamard transform over the states.
        c = blocks[parity, index[states ^ flip], index]
        for k in range(qubits):
            c = c.reshape(-1, 2, 2**k)
            c = jnp.stack([c[:, 0] + c[:, 1], c[:, 0] - c[:, 1]], axis=1)
        # Undo the Jordan-Wigner strings. A flipped qubit has one Majorana operator, any other has none or two.
        # bitwise_count returns 8 bits, too few to shift.
        strings = sum((jnp.bitwise_count(flip >> (k + 1)).astype(int) & 1) << k for k in range(qubits))
        sizes = jnp.bitwise_count(flip) + 2 * jnp.bitwise_count((states ^ strings) & ~flip)
        return jnp.bincount(sizes, jnp.abs(c.ravel()) ** 2, length=2 * qubits + 1)

    weights = jax.lax.map(one_flip, jnp.asarray(flips), batch_size=64).sum(0)
    return weights / weights.sum()


@partial(jax.jit, static_argnames=("model", "flavor"))
def thermal_sizes(model: SYK, couplings, betas, times, flavor: int = 0):
    r"""P_n of $\rho^{1/2}$ and of $\psi(t) \rho^{1/2}$, by exact diagonalization.

    The shapes are (betas, N + 1) and (betas, times, N + 1). `flavor` numbers the Majorana operator.
    """
    _need_double()
    levels, states = jnp.linalg.eigh(jnp.stack([model.block(couplings, p) for p in (0, 1)]))
    adjoint = states.conj().swapaxes(-1, -2)
    # psi in the energy basis; block p maps parity p to parity 1 - p
    psi = jnp.stack([adjoint[1 - p] @ model.apply_majorana(flavor, states[p], p) for p in (0, 1)])

    def damped(beta):
        return jnp.exp(-beta * (levels - levels.min()) / 2)[:, :, None] * adjoint

    def evolved(t):
        phase = jnp.exp(1j * levels * t)
        left = states[::-1] @ (phase[::-1, :, None] * psi * phase.conj()[:, None, :])
        return jax.lax.map(lambda beta: size_distribution(left @ damped(beta), fermionic=True), betas)

    root = jax.lax.map(lambda beta: size_distribution(states @ damped(beta)), betas)
    return root, jax.lax.map(evolved, times).swapaxes(0, 1)


def generating_function(sizes, mu):
    r"""$\mathcal{Z}_\mu = \sum_n e^{-\mu n} P_n$ (Eq. 2.20). The last axis of `sizes` is n; the axes of `mu` come last."""
    n = jnp.arange(sizes.shape[-1])
    return jnp.tensordot(sizes, jnp.exp(-jnp.multiply.outer(n, jnp.asarray(mu))), 1)


# Large q. Times and inverse temperatures are in units of 1/curly J.


def large_q_angles(beta_curly_j: float, mu_hat: float = 0.0) -> tuple[float, float]:
    r"""$\alpha_\mu/\mathcal{J}$ and $\gamma_\mu$ for $\hat\mu = q \mu \delta_\beta \ge 0$ (Eq. 4.10)."""
    if mu_hat < 0:
        raise ValueError("mu_hat must not be negative")

    def excess(gamma):
        x = beta_curly_j * np.sin(gamma) / 2
        return x + 2 * gamma - np.pi + np.arcsin(np.exp(-mu_hat) * np.sin(x))

    gamma = brentq(excess, 0, np.pi / 2, xtol=1e-15)
    return np.sin(gamma), gamma


def large_q_delta(beta_curly_j: float, q: int) -> float:
    r"""$\delta_\beta = G(\beta/2) = (\alpha/\mathcal{J})^{2/q}$ (Eq. 4.15). The mean size of $\rho^{1/2}$ is $N(1-\delta_\beta)/2$."""
    return large_q_angles(beta_curly_j)[0] ** (2 / q)


def large_q_thermal_variance(beta_curly_j: float, q: int) -> float:
    r"""Variance of the size of $\rho^{1/2}$, divided by N.

    Eq. 5.4 with the derivative of Eq. 4.10 at $\mu = 0$ gives
    $\frac{1}{2} \delta_\beta^2 \tan^2 x / (1 + x \tan x)$ with $x = \alpha\beta/2$.
    """
    x = beta_curly_j * large_q_angles(beta_curly_j)[0] / 2
    return large_q_delta(beta_curly_j, q) ** 2 * np.tan(x) ** 2 / (1 + x * np.tan(x)) / 2


def renormalized_time(t, beta_curly_j: float):
    r"""$\mathcal{J}\tilde t = \mathrm{arcsinh}(\frac{\mathcal{J}}{\alpha} \sinh \alpha t)$ (Eq. 5.13), for t in units of $1/\mathcal{J}$.

    Divided by t it is the effective coupling $\tilde{\mathcal{J}}(t)/\mathcal{J}$ (Eq. 5.12).
    """
    alpha = large_q_angles(beta_curly_j)[0]
    return np.arcsinh(np.sinh(alpha * np.asarray(t)) / alpha)


def large_q_growth(t, beta_curly_j: float, q: int, mu: float, *, shift: bool = True):
    r"""$\mathcal{G}_\mu(t)$ (Eq. 5.5). With `shift=False`, $\alpha$ replaces $\alpha_\mu$, as in Eq. 5.10."""
    mu_hat = q * mu * large_q_delta(beta_curly_j, q)
    alpha = large_q_angles(beta_curly_j, mu_hat if shift else 0.0)[0]
    return np.exp(-mu_hat / q) * (1 - np.expm1(-mu_hat) * (np.sinh(alpha * np.asarray(t)) / alpha) ** 2) ** (-2 / q)


def growth_distribution(k, t, beta_curly_j: float, q: int):
    r"""$K^\beta$ at the size $\delta_\beta (1 + q k)$, for k = 0, 1, ... (Eqs. 5.11 and 5.14)."""
    k, x = np.asarray(k), renormalized_time(t, beta_curly_j)
    log_binomial = gammaln(k + 2 / q) - gammaln(2 / q) - gammaln(k + 1)
    return np.exp(log_binomial) * np.tanh(x) ** (2 * k) / np.cosh(x) ** (4 / q)


# Infinite N at any q. J = 1.


class Growth(NamedTuple):
    r"""Solution at one $\mu$.

    `growth` is $\mathcal{G}_\mu(t)$ at `times`, `delta` is $\mathcal{G}_\mu(\beta/2) = 1 - 2\langle n \rangle_\mu / N$ for $\rho^{1/2}$,
    `g` is the correlator on the contour, and `change` is its largest change in the last step.
    """

    times: jax.Array
    growth: jax.Array
    delta: jax.Array
    g: jax.Array
    change: jax.Array


@partial(jax.jit, static_argnames=("q", "points", "steps", "max_steps"))
def solve_growth(
    beta, t_max, mu, q: int = 4, *, points: int, steps: int, start=None, tolerance: float = 1e-10, max_steps: int = 1000
):
    r"""Solve $G = G_0 + G_0 \Sigma G$, $\Sigma = G^{q-1}$, on the contour with $e^{-\mu n}$ inserted (Sections 3.2 and 3.3).

    The contour is the thermal circle, cut at $\beta/4$ and $3\beta/4$ by $e^{-\mu n}$. On each side of the first cut a
    fold runs along real time to `t_max` and back. With H = 0, G is $\pm 1/2$, times $e^{-\mu}$ between the two sides of
    the cuts, and this is $G_0$. It contains the twisted boundary condition (Eq. 3.21).

    There are 4 `points` on the circle and `steps` on each of the four parts in real time. The error falls as the square
    of the spacings `beta / (4 points)` and `t_max / steps`. Check `change < tolerance` in the result.
    """
    _need_double()
    circle, fold = jnp.full(points, beta / (4 * points)), jnp.full(steps, 1j * t_max / steps if steps else 0)
    dz = jnp.concatenate([circle, fold, -fold, fold, -fold, circle, circle, circle])
    inside = (jnp.arange(len(dz)) >= points + 2 * steps) & (jnp.arange(len(dz)) < 3 * points + 4 * steps)
    order = jnp.arange(len(dz))
    free = jnp.sign(order[:, None] - order) / 2 * jnp.where(inside[:, None] == inside, 1, jnp.exp(-mu))

    def step(state):
        g, _, count = state
        kernel = (free * dz) @ (g ** (q - 1) * dz)
        new = jnp.linalg.solve(jnp.eye(len(dz)) - kernel, free.astype(complex))
        new = (new - new.T) / 2  # exact for Majorana operators; rounding errors break it and then grow
        return (g + new) / 2, jnp.abs(new - g).max(), count + 1

    def unfinished(state):
        return (state[1] > tolerance) & (state[2] < max_steps)

    start = free.astype(complex) if start is None else start
    g, change, _ = jax.lax.while_loop(unfinished, step, (start, jnp.inf, 0))

    first = points + jnp.arange(steps)
    growth = 2 * g[first + 2 * steps, first]
    # From the times beta/2 - h and beta/2 - 2h on the circle to beta/2
    low, high = points + 4 * steps, 3 * points + 4 * steps - 1
    delta = 4 * g[high, low].real - 2 * g[high - 1, low].real
    return Growth((jnp.arange(steps) + 0.5) * t_max / max(steps, 1), growth, delta, g, change)
