r"""The model at infinite N in real time, in thermal equilibrium. J = 1.

The spectral function $\rho(\omega) = 2\,\mathrm{Re}\,G_R(\omega)$ determines every two-point function:

- $G^>(t) = \langle\psi(t)\psi(0)\rangle = \int \frac{d\omega}{2\pi} \frac{\rho(\omega)}{1 + e^{-\beta\omega}} e^{-i\omega t}$,
- $G_R(t) = \theta(t) \langle\{\psi(t), \psi(0)\}\rangle = 2\theta(t)\,\mathrm{Re}\,G^>(t)$,
- $G_{lr}(t) = G^>(t - i\beta/2) = \int \frac{d\omega}{2\pi} \frac{\rho(\omega)}{2\cosh(\beta\omega/2)} e^{-i\omega t}$.

The Schwinger-Dyson equations continue to $1/G_R(\omega) = -i\omega + \Sigma_R(\omega)$ and
$\Sigma_R(t) = 2\theta(t)\,\mathrm{Re}\,G^>(t)^{q-1}$ (Appendix G of arXiv:1604.07818).
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp

from .model import _need_double


class Solution(NamedTuple):
    r"""Two-point functions at inverse temperature `beta`.

    `rho` is the spectral function at the frequencies `omega`. `greater` is $G^>$, `retarded` is $2\,\mathrm{Re}\,G^>$, which is
    $G_R$ for t > 0, and `wightman` is $G_{lr}$, all at the times `t`. `energy` is per fermion. `change` bounds the change
    of $2\,\mathrm{Re}\,G^>$ in the last step.
    """

    beta: jax.Array
    omega: jax.Array
    rho: jax.Array
    t: jax.Array
    greater: jax.Array
    retarded: jax.Array
    wightman: jax.Array
    energy: jax.Array
    change: jax.Array


def to_time(f, d_omega):
    r"""$\int \frac{d\omega}{2\pi} f(\omega) e^{-i\omega t}$ at the times `Solution.t`, for f at `Solution.omega`."""
    return jnp.fft.fftshift(jnp.fft.fft(jnp.fft.ifftshift(f))) * d_omega / (2 * jnp.pi)


def to_frequency(f, dt):
    r"""$\int dt f(t) e^{i\omega t}$ at the frequencies `Solution.omega`, for f at `Solution.t`."""
    return jnp.fft.fftshift(jnp.fft.ifft(jnp.fft.ifftshift(f))) * f.size * dt


def half_line(rho, d_omega, shift=0.0):
    r"""$\int_0^T dt\, e^{i(\omega + is)t} \int \frac{d\omega'}{2\pi} \rho(\omega') e^{-i\omega' t}$ for the shift s, with $T = \pi/d\omega$.

    This continues a spectral function to $G(\omega + is)$ in the upper half plane. The integral over t is exact, so the
    error is that of the sum over $\omega'$. It falls exponentially if the function of t decays before T.
    """
    n = rho.size
    m = jnp.fft.fftfreq(2 * n, 1 / (2 * n))
    cutoff = jnp.pi / d_omega
    origin = (m == 0) & (shift * cutoff < 1e-14)
    # The integral of exp(i(m d_omega + i s)t) up to T. A sum over differences of frequencies needs twice the points.
    kernel = (jnp.where(m % 2 == 0, 1, -1) * jnp.exp(-shift * cutoff) - 1) / jnp.where(
        origin, 1, 1j * m * d_omega - shift
    )
    kernel = jnp.where(origin, cutoff, kernel)
    out = jnp.fft.ifft(jnp.fft.fft(rho, 2 * n) * jnp.fft.fft(kernel))[:n]
    return out * d_omega / (2 * jnp.pi)


def grid(points: int, omega_max: float):
    """Frequencies from -omega_max to omega_max, and times from -T to T with T = pi points / (2 omega_max)."""
    k = jnp.arange(points) - points // 2
    return k * 2 * omega_max / points, k * jnp.pi / omega_max


def _large_q(beta, q, t):
    r"""$2\,\mathrm{Re}\,G^>$ from $G = \frac{1}{2} [\cos\frac{\pi v}{2} / \cos \pi v(\frac{1}{2} - \frac{\tau}{\beta})]^{2/q}$ at
    $\tau = it$, with v from Eq. 2.19."""
    curly_j = jnp.sqrt(q / 2.0 ** (q - 1))
    a = beta * curly_j / 2
    y = jnp.pi / 2 * a / (a + jnp.pi / 2)
    for _ in range(6):  # Newton's method for y = pi v/2 = a cos y
        y -= (y - a * jnp.cos(y)) / (1 + a * jnp.sin(y))
    z = curly_j * jnp.cos(y) * jnp.abs(t) - 1j * y  # 2 y/beta = curly J cos y holds at beta = 0, too
    log_cosh = z + jnp.log1p(jnp.exp(-2 * z)) - jnp.log(2)
    return jnp.exp((jnp.log(jnp.cos(y)) - log_cosh) * 2 / q).real


@partial(jax.jit, static_argnames=("q", "points", "max_steps", "mixing"))
def solve(
    beta,
    q: int = 4,
    *,
    start=None,
    points: int = 2**14,
    omega_max: float = 32.0,
    tolerance: float = 1e-11,
    max_steps: int = 5000,
    mixing: float | None = None,
):
    r"""Solve at inverse temperature `beta` by damped iteration of $\rho$ from `start`, or from the large-q formula.

    The grid must hold two lengths. $\rho$ falls as $e^{-c|\omega|}$ with c of order 1, and must vanish at `omega_max`. At
    strong coupling $G_R$ falls as $e^{-2\pi t/(q\beta)}$, and must vanish at $T = \pi\,$`points / (2 omega_max)`.
    Then the errors are exponentially small. Compare `rho[0]` and `retarded[0]`, at the two ends, with the accuracy you
    need, and check `change < tolerance`. For q > 4, scale `omega_max` with $\mathcal{J}$ (`conventions.curly_j`). q = 2 has algebraic errors, since its $\rho$ has edges and $G_R$ falls as $t^{-3/2}$.

    Each step adds `mixing` times the new $\rho$. The derivative of the iteration is the ladder kernel. At strong coupling
    its lowest eigenvalue is $k_c(1/2)$ (Eq. 3.73), which is -2.4 for q = 4 and goes to -8 at large q. So 1/2, the
    default up to q = 4, diverges at large q, and the default above q = 4 is 1/5.
    """
    _need_double()
    omega, t = grid(points, omega_max)
    d_omega, dt = 2 * omega_max / points, jnp.pi / omega_max
    occupied = jax.nn.sigmoid(beta * omega)
    mixing = (1 / 2 if q <= 4 else 1 / 5) if mixing is None else mixing

    def step(state):
        rho, _, count = state
        greater = to_time(rho * occupied, d_omega)
        rho_sigma = to_frequency(2 * (greater ** (q - 1)).real, dt).real
        new = 2 * (1 / (-1j * omega + half_line(rho_sigma, d_omega))).real
        change = jnp.abs(new - rho).sum() * d_omega / (2 * jnp.pi)
        return rho + mixing * (new - rho), change, count + 1

    def unfinished(state):
        return (state[1] > tolerance) & (state[2] < max_steps)

    start = to_frequency(_large_q(beta, q, t), dt).real if start is None else start
    rho, change, _ = jax.lax.while_loop(unfinished, step, (start, jnp.inf, 0))

    greater = to_time(rho * occupied, d_omega)
    half = jnp.exp(-jnp.logaddexp(beta * omega / 2, -beta * omega / 2))
    # dG/dtau at tau = 0 is q E/N (Eq. 2.27).
    energy = -(omega * rho * jnp.tanh(beta * omega / 2)).sum() * d_omega / (4 * jnp.pi * q)
    return Solution(
        jnp.asarray(beta, float),
        omega,
        rho,
        t,
        greater,
        2 * greater.real,
        to_time(rho * half, d_omega).real,
        energy,
        change,
    )


def imaginary_time(solution: Solution, tau):
    r"""$G(\tau) = \int \frac{d\omega}{2\pi} \rho(\omega) \frac{e^{-\omega\tau}}{1 + e^{-\beta\omega}}$ for $0 \le \tau \le \beta$, as in `large_n.solve`."""
    omega, beta = solution.omega, solution.beta
    weights = solution.rho * (omega[1] - omega[0]) / (2 * jnp.pi)
    return jax.lax.map(lambda x: weights @ jnp.exp(-omega * x - jnp.logaddexp(0, -beta * omega)), jnp.atleast_1d(tau))
