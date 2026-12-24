r"""Growth of the out-of-time-order correlator at infinite N, from the ladder kernel. J = 1.

Equation numbers are those of arXiv:1604.07818v1.
"""

from functools import partial
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np
from scipy.linalg import eigvalsh
from scipy.special import gamma

from .model import _need_double
from .real_time import Solution, half_line, to_frequency, to_time


class Growth(NamedTuple):
    r"""`exponent` is $\lambda_L$ in units of J, and `mode` is $f(t_{12})$ at the times of the solution, with maximum 1.

    `eigenvalue` is that of the retarded kernel at $\lambda_L$, which should be 1. `change` is the last step of Newton's
    method.
    """

    exponent: jax.Array
    eigenvalue: jax.Array
    mode: jax.Array
    change: jax.Array


@partial(jax.jit, static_argnames=("q", "iterations"))
def retarded_eigenvalue(solution: Solution, growth, q: int = 4, *, start=None, iterations: int = 40):
    r"""Largest eigenvalue of the retarded kernel $K_R = (q-1) G_R(t_{13}) G_R(t_{24}) G_{lr}(t_{34})^{q-2}$ (Eq. 3.152) on
    functions $e^{\lambda(t_1 + t_2)/2} f(t_{12})$ (Eq. 3.155), for the growth rate $\lambda$ = `growth`.

    In frequency the kernel multiplies $(q-1) G_{lr}^{q-2} f$ by $|G_R(\omega + i\lambda/2)|^2$, so it is similar to a positive
    symmetric operator. Power iteration finds the largest eigenvalue. Returns it with $\sqrt{(q-1) G_{lr}^{q-2}}\,f$, normalized.
    """
    _need_double()
    dt, d_omega = solution.t[1] - solution.t[0], solution.omega[1] - solution.omega[0]
    pair = jnp.abs(half_line(solution.rho, d_omega, growth / 2)) ** 2
    # G_lr is positive; far out it is zero up to rounding.
    root = jnp.sqrt((q - 1) * jnp.maximum(solution.wightman, 0) ** (q - 2))

    def kernel(v):
        return root * to_time(pair * to_frequency(root * v, dt), d_omega).real

    def step(v, _):
        new = kernel(v)
        return new / jnp.linalg.norm(new), None

    start = root / jnp.linalg.norm(root) if start is None else start
    v = jax.lax.stop_gradient(jax.lax.scan(step, start, None, length=iterations)[0])
    # At fixed v this is stationary, so its derivative with respect to `growth` is that of the eigenvalue.
    return v @ kernel(v), v


@partial(jax.jit, static_argnames=("q", "iterations", "max_steps"))
def exponent(solution: Solution, q: int = 4, *, iterations: int = 40, tolerance: float = 1e-12, max_steps: int = 50):
    r"""The chaos exponent $\lambda_L$: the growth rate at which the retarded kernel has the eigenvalue 1.

    `solution` comes from `real_time.solve` with the same q > 2. Newton's method on the inverse of the eigenvalue starts
    at $\min(2\pi/\beta, 2\mathcal{J})$, the values at strong and at weak coupling for large q.
    """

    def inverse(growth, v):
        k, v = retarded_eigenvalue(solution, growth, q, start=v, iterations=iterations)
        return 1 / k, (k, v)

    def step(state):
        growth, v, _, _, count = state
        (value, (k, v)), slope = jax.value_and_grad(inverse, has_aux=True)(growth, v)
        shift = (1 - value) / slope
        return growth + shift, v, k, jnp.abs(shift), count + 1

    def unfinished(state):
        return (state[3] > tolerance * state[0]) & (state[4] < max_steps)

    first = jnp.minimum(2 * jnp.pi / solution.beta, 2 * jnp.sqrt(q / 2.0 ** (q - 1)))
    v = jnp.exp(-(solution.t**2) / 2)
    growth, v, k, change, _ = jax.lax.while_loop(unfinished, step, (first, v / jnp.linalg.norm(v), 1.0, jnp.inf, 0))

    # f = K_R f, with f = v / root wherever root is not zero.
    dt, d_omega = solution.t[1] - solution.t[0], solution.omega[1] - solution.omega[0]
    root = jnp.sqrt((q - 1) * jnp.maximum(solution.wightman, 0) ** (q - 2))
    pair = jnp.abs(half_line(solution.rho, d_omega, growth / 2)) ** 2
    mode = to_time(pair * to_frequency(root * v, dt), d_omega).real
    return Growth(growth, k, mode / jnp.abs(mode).max(), change)


def conformal_eigenvalue(h, q: int = 4):
    r"""$k_R(h)$, the eigenvalue of the retarded kernel at strong coupling for the growth rate $-2\pi h/\beta$ (Eq. 3.156).

    $k_R(-1) = 1$, so $\lambda_L$ is $2\pi/\beta$ at strong coupling.
    """
    d, h = 2 / q, np.asarray(h)
    return gamma(3 - d) * gamma(d - h) / (gamma(1 + d) * gamma(2 - d - h))


def thermal_eigenvalue(g, beta: float, n: int, q: int = 4, *, pairs: int = 400) -> float:
    r"""$k(2, n)$, the largest eigenvalue of the kernel in imaginary time (Eq. 3.44) at total frequency $2\pi n/\beta$, $n \ge 2$,
    on functions with $F(\tau_1, \tau_2) = -F(\tau_2, \tau_1)$.

    `g` holds G at the midpoints $\tau = (k + 1/2)\beta/$`points`, as in `large_n.solve`. At strong coupling the h = 2 mode
    has the eigenvalue 1, and $1 - \alpha_K |n|/(\beta\mathcal{J})$ to the next order (Eq. 3.125). `pairs` cuts off the pairs
    of Matsubara frequencies, and the error falls as a power of it. Compare two values.
    """
    if n < 2:
        raise ValueError("n = 0 and 1 have no h = 2 mode")
    g = np.asarray(g)
    fraction = (np.arange(len(g)) + 0.5) / len(g)

    def transform(values, k):
        return beta * np.array([np.mean(values * np.exp(1j * np.pi * x * fraction)) for x in k])

    # The frequencies of a pair are pi (n + d)/beta and pi (n - d)/beta. G is i times a real function.
    d = 2 * np.arange(pairs) + 1 + n % 2
    pair = -(transform(g, n + d).imag * transform(g, n - d).imag)
    w = transform((q - 1) * g ** (q - 2), np.arange(0, 4 * pairs + 4, 2)).real / beta
    # On F(d) = -F(-d) the kernel is -G(n + d) G(n - d) [w(d - d') - w(d + d')], similar to a symmetric matrix.
    rows, columns = d[:, None], d[None, :]
    lower = np.linalg.cholesky(w[np.abs(rows - columns) // 2] - w[(rows + columns) // 2])
    return float(eigvalsh(-lower.T @ (pair[:, None] * lower), subset_by_index=[pairs - 1, pairs - 1])[0])
