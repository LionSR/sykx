"""The real-time equations at infinite N against exact results and against the solver in imaginary time."""

import jax.numpy as jnp
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import j1

from sykx import large_n, limits, real_time
from sykx.conventions import curly_j


def test_half_line():
    r"""The half-line transform of $e^{-t^2/2}$, against quadrature, on the real axis and above it."""
    omega, _ = real_time.grid(256, 10.0)
    rho = np.sqrt(2 * np.pi) * np.exp(-(omega**2) / 2)
    for shift in (0.0, 0.7):
        out = real_time.half_line(rho, omega[1] - omega[0], shift)
        for k in (128, 133, 180):
            x = float(omega[k])
            z = 1j * x - shift
            exact = quad(lambda t, z=z: np.exp(-(t**2) / 2 + z * t), 0, 20, epsabs=1e-13, limit=200, complex_func=True)
            assert np.isclose(out[k], exact[0], rtol=0, atol=1e-11)


def test_q2_is_free():
    r"""Exact at q = 2, at every temperature: $\rho = \sqrt{4 - \omega^2}$ (Eq. 2.21) and $G_R = J_1(2t)/t$."""
    s = real_time.solve(5.0, q=2, points=2**14, omega_max=16.0, tolerance=1e-9)
    assert s.change < 1e-9
    inside = jnp.abs(s.omega) < 1.9
    assert jnp.abs(s.rho - jnp.sqrt(jnp.maximum(4 - s.omega**2, 0)))[inside].max() < 1e-2
    times = (s.t > 0) & (s.t < 30)
    assert jnp.abs(s.retarded[times] - j1(2 * s.t[times]) / s.t[times]).max() < 1e-4


@pytest.mark.parametrize(
    ("q", "beta", "points"), [(4, 0.5, 2**12), (4, 10.0, 2**14), (4, 100.0, 2**16), (8, 20.0, 2**15)]
)
def test_agrees_with_imaginary_time(q, beta, points):
    """`large_n.solve` never uses the spectral function."""
    s = real_time.solve(beta, q, points=points, omega_max=32 * curly_j(q) / curly_j(4))
    e = large_n.solve(beta, q, points=2**15)
    assert max(s.change, e.change) < 1e-11
    assert max(abs(s.rho[0]), abs(s.retarded[0])) < 1e-12
    assert np.isclose(s.energy, e.energy, rtol=0, atol=1e-9)
    k = np.array([0, 100, 5000, 2**14])
    assert np.allclose(real_time.imaginary_time(s, e.tau[k]), e.g[k], rtol=0, atol=1e-9)
    # G_lr at t = 0 is G(beta/2), and the sum rule gives G_R(0+) = 1.
    middle = points // 2
    assert np.isclose(s.wightman[middle], real_time.imaginary_time(s, beta / 2)[0], rtol=0, atol=1e-12)
    assert np.isclose(s.retarded[middle], 1, rtol=0, atol=1e-10)


def test_strong_coupling():
    r"""$G_R$ and $G_{lr}$ against the conformal form with its leading correction (Eqs. 3.153 and 3.161 of arXiv:1604.07818),
    with $\alpha_G = 0.1872$ as printed there. The rest falls faster than $1/\beta$."""
    rest = []
    for beta in (100.0, 200.0):
        s = real_time.solve(beta, points=2**17)
        x = np.pi * np.array([0.2, 0.5, 1.0, 1.5])
        k = s.t.size // 2 + np.round(x * beta / np.pi / (s.t[1] - s.t[0])).astype(int)
        x = np.pi * np.asarray(s.t[k]) / beta
        b, small = limits.conformal_b(4), 0.1872 / (beta * curly_j(4))
        g_r = np.sqrt(2) * b * np.sqrt(np.pi / (beta * np.sinh(x))) * (1 - small * (2 - (np.pi + 2 * x) / np.tanh(x)))
        g_lr = b * np.sqrt(np.pi / (beta * np.cosh(x))) * (1 - small * (2 - 2 * x * np.tanh(x)))
        rest.append((np.abs(s.retarded[k] / g_r - 1).max() / small, np.abs(s.wightman[k] / g_lr - 1).max() / small))
    # `rest` is in units of the correction itself, whose brackets are of order 1 to 5.
    assert rest[1][0] < 0.65 * rest[0][0] < 0.65 * 0.6
    assert rest[1][1] < 0.65 * rest[0][1] < 0.65 * 0.1
