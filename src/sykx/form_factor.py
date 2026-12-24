r"""The spectral form factor and the two-point function at late times, from all levels of many samples.

With $Z(\beta, t) = \mathrm{Tr}\, e^{-\beta H - iHt}$ and an average over the couplings (Eqs. 11 to 13 of arXiv:1611.04650),

$$g = \frac{\langle |Z(\beta,t)|^2 \rangle}{\langle Z(\beta) \rangle^2}, \qquad
g_d = \frac{|\langle Z(\beta,t) \rangle|^2}{\langle Z(\beta) \rangle^2}, \qquad g_c = g - g_d.$$
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np

from .model import SYK, _need_double
from .spectrum import sectors, time_reversal


class Moments(NamedTuple):
    r"""Averages over one group of samples. Stack several groups along the first axis to get errors.

    `norm` is $\langle Z(\beta) \rangle$ and `norm2` is $\langle Z(2\beta) \rangle$, with shape (betas,).
    `amplitude` is $\langle Z(\beta, t) \rangle$ and `square` is $\langle |Z(\beta, t)|^2 \rangle$, with shape (betas, times).
    """

    samples: jax.Array
    norm: jax.Array
    norm2: jax.Array
    amplitude: jax.Array
    square: jax.Array


@partial(jax.jit, static_argnames="degeneracy")
def partition_function(levels, betas, times, degeneracy: int = 1):
    r"""$Z(\beta, t) = \mathrm{Tr}\, e^{-\beta H - iHt}$ with shape (..., betas, times), from levels of shape (..., levels)."""
    _need_double()
    weights = degeneracy * jnp.exp(-betas[:, None] * levels[..., None, :])

    def at(t):
        phase = levels[..., None, :] * t
        return (weights * jnp.cos(phase)).sum(-1) - 1j * (weights * jnp.sin(phase)).sum(-1)

    return jnp.moveaxis(jax.lax.map(at, times, batch_size=8), 0, -1)


def moments(levels, betas, times, degeneracy: int = 1) -> Moments:
    """Averages over the first axis of `levels`, which has shape (samples, levels). Put all blocks in the last axis."""
    betas, times = jnp.asarray(betas, float), jnp.asarray(times, float)
    z = partition_function(levels, betas, times, degeneracy)
    norm = partition_function(levels, jnp.concatenate([betas, 2 * betas]), jnp.zeros(1), degeneracy).real.mean(0)[:, 0]
    return Moments(
        jnp.asarray(len(z)), norm[: len(betas)], norm[len(betas) :], z.mean(0), (z.real**2 + z.imag**2).mean(0)
    )


class FormFactor(NamedTuple):
    """g and its parts with shape (betas, times), the plateau with shape (betas,), and their standard errors."""

    g: jax.Array
    disconnected: jax.Array
    connected: jax.Array
    plateau: jax.Array
    g_error: jax.Array
    disconnected_error: jax.Array
    connected_error: jax.Array
    plateau_error: jax.Array


def form_factor(groups: Moments, degeneracy: int = 1) -> FormFactor:
    r"""The form factor from groups of samples of equal size, with errors from leaving out one group at a time.

    $|\langle Z \rangle|^2$ from M samples is too large by $\langle Z Z^* \rangle_c / M$ on average. This is subtracted
    from `disconnected` and added to `connected`, so `disconnected` can be negative within its error.
    `plateau` is $d \langle Z(2\beta) \rangle / \langle Z(\beta) \rangle^2$ for the degeneracy d.
    """
    count = len(groups.samples)
    if count > 1 and len(set(np.asarray(groups.samples).tolist())) > 1:
        raise ValueError("The groups must have the same number of samples")

    def evaluate(total, scale):
        m = total.samples
        norm, norm2, amplitude, square = (x / scale for x in total[1:])
        connected = m / (m - 1) * (square - jnp.abs(amplitude) ** 2)
        parts = (square, square - connected, connected)
        return *(x / norm[:, None] ** 2 for x in parts), degeneracy * norm2 / norm**2

    total = jax.tree.map(lambda x: x.sum(0), groups)
    best = evaluate(total, count)
    without = jax.vmap(lambda group: evaluate(jax.tree.map(jnp.subtract, total, group), count - 1))(groups)
    errors = (jnp.sqrt((count - 1) * jnp.mean((x - x.mean(0)) ** 2, 0)) for x in without)
    return FormFactor(*best, *errors)


def random_matrix_form_factor(tau, ensemble: str):
    r"""The connected form factor of unfolded random-matrix levels per level, which tends to 1 at large $\tau$.

    $\tau = t/(2\pi\rho)$ for levels with density $\rho$. These are the Fourier transforms $1 - b(\tau)$ of the two-level
    cluster functions in M. L. Mehta, Random Matrices, for matrices of infinite size.
    """
    tau = jnp.abs(jnp.asarray(tau, float))
    if ensemble == "GUE":
        return jnp.minimum(tau, 1.0)
    if ensemble == "GOE":
        late = jnp.where(tau > 1, tau, 2.0)
        return jnp.where(tau <= 1, tau * (2 - jnp.log1p(2 * tau)), 2 - late * jnp.log((2 * late + 1) / (2 * late - 1)))
    # The logarithm at tau = 1 is the kink of the GSE ramp.
    return jnp.where(tau < 2, tau / 2 - tau / 4 * jnp.log(jnp.abs(1 - tau)), 1.0)


def ramp_and_plateau(times, beta: float, energy, density, ensemble: str, blocks: int = 1, degeneracy: int = 1):
    r"""$\langle |Z(\beta, t)|^2 \rangle_c$ if the levels near each energy follow a random-matrix ensemble.

    This is the second term of Eq. 44 of arXiv:1611.04650 for any ensemble,
    $b\,d^2 \int dE\, e^{-2\beta E} \rho(E) K(t/2\pi\rho(E))$ for b independent blocks and degeneracy d.
    `density` is the number of distinct levels of one block per unit of energy, on the uniform grid `energy`.
    """
    energy, density = jnp.asarray(energy, float), jnp.asarray(density, float)
    inside = density > 0
    rho = jnp.where(inside, density, 1.0)
    form = random_matrix_form_factor(jnp.asarray(times, float)[:, None] / (2 * jnp.pi * rho), ensemble)
    values = jnp.where(inside, jnp.exp(-2 * beta * energy) * rho * form, 0.0)
    return blocks * degeneracy**2 * values.sum(-1) * (energy[1] - energy[0])


class Elements(NamedTuple):
    r"""Levels of the even and odd block, and $\frac{1}{N}\sum_i |\langle m|\psi_i|n\rangle|^2$ for even m and odd n."""

    even: np.ndarray
    odd: np.ndarray
    square: np.ndarray


def matrix_elements(model: SYK, couplings, fermions=None, eigh=np.linalg.eigh) -> Elements:
    """Diagonalize one sample. `fermions` lists the fermions to average over, all of them by default."""
    fermions = range(model.n) if fermions is None else fermions
    even, left = eigh(np.asarray(model.block(couplings, 0)))
    if sectors(model.n, model.q) == (1, 2):  # time reversal gives the states of the odd block
        odd, right = even, (time_reversal(model.n)[:, None] * left.conj())[::-1]
    else:
        odd, right = eigh(np.asarray(model.block(couplings, 1)))
    square = np.zeros((model.block_dim, model.block_dim))
    for i in fermions:
        element = left.conj().T @ np.asarray(model.apply_majorana(i, right, 1))
        square += element.real**2 + element.imag**2
    return Elements(even, odd, square / len(fermions))


@jax.jit
def two_point(elements: Elements, betas, times):
    r"""$\frac{1}{N}\sum_i \mathrm{Tr}[e^{-\beta H} \psi_i(t) \psi_i]$ with shape (betas, times), for one sample.

    Average it over samples and divide by the average of $Z(\beta)$ to get G(t) (Eq. 51 of arXiv:1611.04650). At t = 0 it
    is $Z(\beta)/2$.
    """
    _need_double()
    even, odd, square = (jnp.asarray(x) for x in elements)
    betas, times = jnp.asarray(betas, float), jnp.asarray(times, float)

    def at(t):
        phase_even, phase_odd = jnp.exp(1j * even * t), jnp.exp(-1j * odd * t)
        from_even = jnp.exp(-betas[:, None] * even) * phase_even @ (square @ phase_odd)
        from_odd = jnp.exp(-betas[:, None] * odd) * phase_odd.conj() @ (phase_even.conj() @ square)
        return from_even + from_odd

    return jax.lax.map(at, times, batch_size=16).T


def two_point_plateau(elements: Elements, betas, tolerance: float = 1e-9) -> np.ndarray:
    r"""The average of `two_point` over all times, from pairs of states with equal energy (Eq. 52 of arXiv:1611.04650)."""
    even, odd, square = (np.asarray(x) for x in elements)
    first, last = np.searchsorted(odd, even - tolerance), np.searchsorted(odd, even + tolerance)
    equal = np.array([row[a:b].sum() for row, a, b in zip(square, first, last, strict=True)])
    return 2 * np.exp(-np.multiply.outer(np.asarray(betas, float), even)) @ equal
