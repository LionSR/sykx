r"""Limits with a closed formula: low temperature, large q, and q = 2. J = 1 unless a function takes $\mathcal{J}$.

Equation numbers are those of arXiv:1604.07818, unless another paper is named.
"""

import jax
import jax.numpy as jnp
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def conformal_b(q: int = 4) -> float:
    r"""The coefficient in $b^q \pi = (1/2 - 1/q) \tan(\pi/q)$ (Eq. 2.10). For q = 2 this is the limit $b^2 = 1/\pi^2$."""
    x = 0.5 - 1 / q  # tan(pi/q) = 1/tan(pi x), and np.sinc(x) = sin(pi x)/(pi x)
    return (np.cos(np.pi * x) / np.sinc(x)) ** (1 / q) / np.pi ** (2 / q)


def conformal_g(tau, beta: float, q: int = 4):
    r"""$G = b\,[\pi / (\beta \sin(\pi\tau/\beta))]^{2/q}$, for $1 \ll \tau$ and $1 \ll \beta - \tau$ (Eq. 2.9)."""
    return conformal_b(q) * (np.pi / (beta * np.sin(np.pi * np.asarray(tau) / beta))) ** (2 / q)


def reparametrized_g(phi, tau1, tau2, q: int = 4):
    r"""$b\,\mathrm{sgn}(\tau_{12})\,[\phi'(\tau_1)\phi'(\tau_2)/(\phi(\tau_1)-\phi(\tau_2))^2]^{1/q}$, Eq. 119 of arXiv:1711.08482.

    `phi` is a function of one time that JAX can differentiate, and it increases between the two times. Every such
    function gives a solution of the conformal equations. $\phi = \tan(\pi\tau/\beta)$ gives `conformal_g`.
    """
    slope = jax.grad(phi)(tau1) * jax.grad(phi)(tau2)
    return conformal_b(q) * jnp.sign(tau1 - tau2) * (slope / (phi(tau1) - phi(tau2)) ** 2) ** (1 / q)


def schwarzian(phi, tau):
    r"""$(\phi''/\phi')' - \frac{1}{2} (\phi''/\phi')^2$, for a function of one time that JAX can differentiate."""
    log_slope = jax.grad(lambda t: jnp.log(jax.grad(phi)(t)))
    return jax.grad(log_slope)(tau) - log_slope(tau) ** 2 / 2


def zero_temperature_entropy(q: int = 4) -> float:
    r"""$S_0/N = \frac{1}{2}\log 2 - \int_0^{1/q} \pi(\frac{1}{2} - x)\tan(\pi x)\,dx$ (Eq. 2.33). N goes to infinity first."""
    return np.log(2) / 2 - quad(lambda x: np.pi * (0.5 - x) * np.tan(np.pi * x), 0, 1 / q)[0]


def large_q_v(beta_curly_j: float) -> float:
    r"""The v between 0 and 1 with $\beta\mathcal{J} = \pi v / \cos(\pi v/2)$ (Eq. 2.19)."""
    return brentq(lambda v: beta_curly_j * np.cos(np.pi * v / 2) - np.pi * v, 0, 1, xtol=1e-15)


def large_q_g(x, beta_curly_j: float, q: int):
    r"""$G = \frac{1}{2}(1 + g/q)$ at $x = \tau/\beta$, with $e^{g/2} = \cos(\pi v/2)/\cos(\pi v(1/2 - x))$ (Eqs. 2.14 and 2.18)."""
    v = large_q_v(beta_curly_j)
    return 0.5 + np.log(np.cos(np.pi * v / 2) / np.cos(np.pi * v * (0.5 - np.asarray(x)))) / q


def large_q_log_z(beta_curly_j: float, q: int) -> float:
    r"""$\log Z/N = \frac{1}{2}\log 2 + \pi v\,[\tan(\pi v/2) - \pi v/4]/q^2$ (Eq. 2.30)."""
    y = np.pi * large_q_v(beta_curly_j)
    return np.log(2) / 2 + y * (np.tan(y / 2) - y / 4) / q**2


def large_q_entropy(beta_curly_j: float, q: int) -> float:
    r"""$S/N = \frac{1}{2}\log 2 - (\pi v/(2q))^2$ (Eq. 143 of arXiv:1711.08482)."""
    return np.log(2) / 2 - (np.pi * large_q_v(beta_curly_j) / (2 * q)) ** 2


def _semicircle(f):
    """Average of f over the semicircle on [-2, 2], the one-body energies for q = 2."""
    return quad(lambda t: 2 / np.pi * np.sin(t) ** 2 * f(2 * np.cos(t)), 0, np.pi, epsabs=1e-13, epsrel=1e-13)[0]


def q2_g(tau: float, beta: float) -> float:
    """G for q = 2 and infinite N, where the fermions are free."""
    return _semicircle(lambda e: np.exp(-e * tau - np.logaddexp(0, -beta * e)))


def q2_log_z(beta: float) -> float:
    """log Z per fermion for q = 2 and infinite N."""
    return _semicircle(lambda e: np.logaddexp(beta * e / 2, -beta * e / 2)) / 2
