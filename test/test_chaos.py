"""The chaos exponent and the ladder kernel at infinite N against the limits of arXiv:1604.07818 and another method."""

import jax.numpy as jnp
import numpy as np
import pytest
from scipy.linalg import eigh

from sykx import chaos, large_n, limits, real_time
from sykx.conventions import curly_j


def exponent(beta_curly_j, q, points):
    """The exponent in units of 2 pi/beta."""
    beta = beta_curly_j / curly_j(q)
    s = real_time.solve(beta, q, points=points, omega_max=45 * curly_j(q))
    assert s.change < 1e-11
    growth = chaos.exponent(s, q)
    assert abs(growth.eigenvalue - 1) < 1e-10
    return float(growth.exponent) * beta / (2 * np.pi)


@pytest.mark.parametrize("beta_curly_j", [1.0, 10.0])
def test_large_q(beta_curly_j):
    r"""$\lambda_L = 2\pi v/\beta$ at large q (Eq. 3.160). The error falls as 1/q."""
    errors = [exponent(beta_curly_j, q, 2**16) / limits.large_q_v(beta_curly_j) - 1 for q in (32, 64)]
    assert 0.45 < errors[1] / errors[0] < 0.55
    assert abs(2 * errors[1] - errors[0]) < 1e-3


@pytest.mark.parametrize(("q", "printed"), [(4, 0.620), (7, 0.799), (10, 0.863)])
def test_infinite_temperature(q, printed):
    r"""$\lambda_L/(2\mathcal{J})$ at $\beta = 0$, as printed in Table I of arXiv:1812.08657."""
    s = real_time.solve(0.0, q, points=2**13, omega_max=45 * curly_j(q))
    assert s.change < 1e-11
    assert s.energy == 0
    assert np.isclose(chaos.exponent(s, q).exponent / (2 * curly_j(q)), printed, rtol=0, atol=6e-4)


def test_strong_coupling():
    r"""$\lambda_L = \frac{2\pi}{\beta} (1 - 4.28/(\beta\mathcal{J}))$ for q = 4, as printed in Eq. 3.167."""
    x = np.array([50.0, 100.0, 200.0])
    slopes = [y * (1 - exponent(y, 4, 2**17)) for y in x]
    limit = np.polyfit(1 / x, slopes, 2)[2]
    assert np.isclose(limit, 4.28, rtol=0.01)


def test_quadrature_in_time():
    """The kernel as a matrix in time, as in Appendix G of arXiv:1604.07818, with plain sums over both times.

    The error of the trapezoidal rule falls as the square of the spacing, and two spacings remove it.
    """
    eigenvalues, modes = [], []
    for refine in (1, 2):
        s = real_time.solve(10.0, points=2**12 * refine, omega_max=32.0 * refine)
        growth = chaos.exponent(s)
        lam, dt, middle = float(growth.exponent), float(s.t[1] - s.t[0]), s.t.size // 2
        g_r, n = np.asarray(s.retarded[middle:]), 400 * refine
        weights = np.where(np.arange(len(g_r)) == 0, 0.5, 1.0) * dt * np.exp(-lam * dt * np.arange(len(g_r)))
        # Integrate G_R(u) G_R(u + t) exp(-lambda (u + t/2)) over u.
        rung = np.array([(weights[: len(g_r) - k] * g_r[: len(g_r) - k] * g_r[k:]).sum() for k in range(2 * n + 1)])
        rung *= np.exp(-lam * dt * np.arange(2 * n + 1) / 2)
        window = np.arange(-n, n + 1)
        potential = 3 * np.asarray(s.wightman[middle + window]) ** 2
        matrix = np.sqrt(potential[:, None] * potential) * rung[np.abs(window[:, None] - window)] * dt
        values, vectors = eigh(matrix, subset_by_index=[2 * n, 2 * n])
        mode = np.abs(vectors[:, 0]) / np.sqrt(potential)
        eigenvalues.append(values[0])
        modes.append((mode / mode[n])[n - 100 * refine : n + 100 * refine + 1 : refine])
    assert np.isclose((4 * eigenvalues[1] - eigenvalues[0]) / 3, 1, rtol=0, atol=1e-6)
    ours = np.asarray(growth.mode[middle - 200 : middle + 201 : 2])
    assert np.allclose((4 * modes[1] - modes[0]) / 3, ours, rtol=0, atol=1e-5)


@pytest.mark.parametrize("q", [4, 6])
def test_conformal_eigenvalue(q):
    """The kernel at finite coupling approaches Eq. 3.156, and the difference falls as 1/beta."""
    h, difference = -np.array([0.5, 1.0, 1.5]), []
    for beta_curly_j in (100.0, 200.0):
        beta = beta_curly_j / curly_j(q)
        s = real_time.solve(beta, q, points=2**17, omega_max=45 * curly_j(q))
        k = [chaos.retarded_eigenvalue(s, -2 * np.pi * x / beta, q)[0] for x in h]
        difference.append(np.array(k) - chaos.conformal_eigenvalue(h, q))
    assert np.abs(difference[1]).max() < 0.02
    assert np.abs(2 * difference[1] - difference[0]).max() < 2e-3


@pytest.mark.parametrize(("q", "alpha_g"), [(4, 0.1872), (6, 0.1737)])
def test_thermal_eigenvalue(q, alpha_g):
    r"""$k(2, n) = 1 - \alpha_K |n|/(\beta\mathcal{J})$ (Eqs. 3.124 and 3.125), with $\alpha_G$ as printed in Fig. 9."""
    alpha_k = alpha_g * (np.pi * q / np.sin(2 * np.pi / q) + (q**3 * (6 - q) - 6 * q**2) / (2 * (q - 1) * (q - 2)))
    x = np.array([50.0, 100.0, 200.0])
    solutions = [large_n.solve(y / curly_j(q), q, points=2**15) for y in x]
    assert all(s.change < 1e-11 for s in solutions)
    for n in (2, 3):
        slopes = [
            (1 - chaos.thermal_eigenvalue(s.g, y / curly_j(q), n, q)) * y / n for s, y in zip(solutions, x, strict=True)
        ]
        assert np.isclose(np.polyfit(1 / x, slopes, 2)[2], alpha_k, rtol=0.01)


def test_mode_solves_the_equation():
    r"""At large q the mode is $1/\cosh(\pi v t/\beta)$ (below Eq. 3.159)."""
    q, x = 64, 10.0
    beta, v = x / curly_j(q), limits.large_q_v(x)
    s = real_time.solve(beta, q, points=2**16, omega_max=45 * curly_j(q))
    mode = chaos.exponent(s, q).mode
    assert jnp.abs(mode - 1 / jnp.cosh(np.pi * v * s.t / beta)).max() < 2 / q
