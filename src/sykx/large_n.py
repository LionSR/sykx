r"""The model at infinite N, in imaginary time. J = 1.

The Schwinger-Dyson equations are $1/G(\omega) = -i\omega - \Sigma(\omega)$ and $\Sigma(\tau) = G(\tau)^{q-1}$
(Eq. 2.6 of arXiv:1604.07818), with $G(\tau) = \langle T \psi(\tau) \psi(0) \rangle$.
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp

from .model import _need_double


class Solution(NamedTuple):
    """Per fermion: energy, entropy and log Z. `change` is the largest change of G in the last step."""

    tau: jax.Array
    g: jax.Array
    log_z: jax.Array
    energy: jax.Array
    entropy: jax.Array
    change: jax.Array


@partial(jax.jit, static_argnames=("q", "points", "max_steps", "mixing"))
def solve(
    beta,
    q: int = 4,
    *,
    start=None,
    points: int = 2**14,
    tolerance: float = 1e-11,
    max_steps: int = 5000,
    mixing: float | None = None,
):
    r"""Solve at inverse temperature `beta` by damped iteration from `start`, or from the free G = 1/2.

    Check `change < tolerance` in the result. The error of G and of the energy falls as
    `(beta / points)**4`, and that of log Z and of the entropy as `(beta / points)**3`.

    Each step adds `mixing` times the change of G. The derivative of the iteration is the ladder kernel. At strong coupling
    its lowest eigenvalue is $k_c(1/2)$ (Eq. 3.73), which is -2.4 for q = 4 and goes to -8 at large q. The iteration
    converges for `mixing < 2 / (1 - k)`, so 1/2, the default up to q = 4, diverges at large q, and the default above
    q = 4 is 1/5.
    """
    _need_double()
    mixing = (1 / 2 if q <= 4 else 1 / 5) if mixing is None else mixing
    tau = (jnp.arange(points) + 0.5) * beta / points
    n = jnp.fft.fftfreq(points, 1 / points)
    omega = (2 * n + 1) * jnp.pi / beta
    turn, half = jnp.exp(1j * jnp.pi * tau / beta), jnp.exp(1j * jnp.pi * n / points)

    # The slowly decaying parts at high frequency come from the jumps at tau = 0 and are transformed exactly:
    # Sigma = 2^(1-q) gives i m^2/omega, and G of a free fermion with energy m or -m gives i omega/(omega^2 + m^2).
    m = 2.0 ** (1 - q / 2)
    free_g = jnp.exp(jnp.logaddexp(-m * tau, m * (tau - beta)) - jnp.logaddexp(0, -m * beta)) / 2
    free_omega = 1j * omega / (omega**2 + m**2)

    def self_energy(g):
        return jnp.fft.ifft((g ** (q - 1) - 2.0 ** (1 - q)) * turn) * half * beta + 1j * m**2 / omega

    def step(state):
        g, _, count = state
        rest = 1 / (-1j * omega - self_energy(g)) - free_omega
        new = free_g + (jnp.fft.fft(rest * half.conj()) * turn.conj()).real / beta
        new = (new + new[::-1]) / 2  # G(beta - tau) = G(tau); rounding errors break this and then grow
        return g + mixing * (new - g), jnp.abs(new - g).max(), count + 1

    def unfinished(state):
        return (state[1] > tolerance) & (state[2] < max_steps)

    g = jnp.full(points, 0.5) if start is None else start
    g, change, _ = jax.lax.while_loop(unfinished, step, (g, jnp.inf, 0))

    # The integral of G^q equals -G'(0) (Eq. 2.27), which also gives the leading error of the midpoint rule.
    integral = beta * jnp.mean(g**q) / (1 - (beta / points) ** 2 * q * 2.0 ** (2 - q) / 24)
    energy = -integral / q
    # log Z/N from the action at the solution. The sum of log(1 + m^2/omega^2)/2 is log cosh(beta m/2).
    logs = jnp.log1p(-1j * self_energy(g) / omega).real - jnp.log1p(m**2 / omega**2)
    x = beta * m / 2
    log_z = logs.sum() / 2 + jnp.logaddexp(x, -x) - jnp.log(2) / 2 - beta * (1 - 1 / q) * integral / 2
    return Solution(tau, g, log_z, energy, log_z + beta * energy, change)
