"""The infinite-N equations against the exact limits, and against the Hamiltonian at finite N."""

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from sykx import SYK, four_point, large_n, limits
from sykx.conventions import curly_j


@pytest.mark.parametrize("beta", [0.5, 5.0, 200.0])
def test_q2_is_free(beta):
    s = large_n.solve(beta, q=2)
    assert s.change < 1e-11
    assert np.isclose(s.log_z, limits.q2_log_z(beta), rtol=0, atol=1e-6)
    for k in (0, 1000, 8000):
        assert np.isclose(s.g[k], limits.q2_g(float(s.tau[k]), beta), rtol=0, atol=1e-9)


@pytest.mark.parametrize("q", [4, 6])
def test_high_temperature(q):
    """log Z/N = log(2)/2 + beta^2/(q 2^(q+1)) + O(beta^4), from Tr H^2."""
    beta = 0.02
    s = large_n.solve(beta, q=q)
    assert np.isclose(s.log_z - np.log(2) / 2, beta**2 / (q * 2 ** (q + 1)), rtol=1e-3)
    assert np.isclose(s.energy, -beta / (q * 2**q), rtol=1e-3)


def test_energy_is_the_derivative_of_log_z():
    beta, d = 7.0, 0.01
    low, middle, high = (large_n.solve(b).log_z for b in (beta - d, beta, beta + d))
    s = large_n.solve(beta)
    assert np.isclose(-(high - low) / (2 * d), s.energy, atol=1e-6)
    assert np.isclose(s.log_z, middle)


@pytest.mark.parametrize("beta_curly_j", [1.0, 5.0, 20.0])
def test_large_q(beta_curly_j):
    """The error of the large-q formulas falls as the next power of 1/q."""
    errors = []
    for q in (32, 64):
        s = large_n.solve(beta_curly_j / curly_j(q), q=q)
        assert s.change < 1e-11
        exact = limits.large_q_log_z(beta_curly_j, q) - np.log(2) / 2
        g = limits.large_q_g(s.tau / s.tau[-1] / (1 + 0.5 / s.tau.size), beta_curly_j, q)
        errors.append((abs((s.log_z - np.log(2) / 2) / exact - 1), jnp.abs(s.g - g).max()))
    assert errors[1][0] < 0.6 * errors[0][0] < 0.1
    assert errors[1][1] < 0.35 * errors[0][1] < 0.01


@pytest.mark.parametrize("q", [4, 6])
def test_low_temperature(q):
    """G approaches the conformal form, and the entropy is S_0 + c T + O(T^2)."""
    betas, solutions = (100.0, 200.0, 400.0), []
    for beta in betas:
        solutions.append(large_n.solve(beta, q=q, points=2**16))
        assert solutions[-1].change < 1e-11
    k = solutions[0].g.size // 2
    error = [abs(s.g[k] / limits.conformal_g(s.tau[k], b, q) - 1) for s, b in zip(solutions, betas, strict=True)]
    assert error[2] < 0.6 * error[1] < 0.6 * 0.6 * error[0]
    _, c, s0 = np.polyfit(1 / np.array(betas), [float(s.entropy) for s in solutions], 2)
    assert np.isclose(s0, limits.zero_temperature_entropy(q), rtol=0, atol=1e-5)
    if q == 4:  # Eq. 5.181 of arXiv:1604.07818 and Section 4 of arXiv:1611.04650
        assert np.isclose(c, 0.396, atol=1e-3)
        assert np.isclose(solutions[2].energy, -0.0406, atol=5e-5)


@pytest.mark.parametrize("q", [10, 32])
def test_strong_coupling_above_q4(q):
    """The iteration converges, and S - c T approaches S_0. With `mixing=1/2` it does not converge: k_c(1/2) < -3."""
    betas = np.array([100.0, 200.0]) / curly_j(q)
    solutions = [large_n.solve(beta, q=q) for beta in betas]
    assert max(s.change for s in solutions) < 1e-11
    s0 = 2 * solutions[1].entropy - solutions[0].entropy  # removes c T
    assert np.isclose(s0, limits.zero_temperature_entropy(q), rtol=0, atol=2e-5)
    assert four_point.kernel_eigenvalue(0.5, q) < -3
    assert large_n.solve(betas[1], q=q, mixing=0.5).change > 1e-3


def test_finite_n_approaches_large_n():
    """log Z/N at beta = 2, from the average over the couplings. The difference falls as 1/N."""
    beta, difference = 2.0, []
    for n, samples in ((8, 1000), (16, 100)):
        model = SYK(n)
        couplings = model.sample(jax.random.key(5), (samples,))
        log_z = jax.scipy.special.logsumexp(-beta * jax.vmap(model.levels)(couplings), axis=(1, 2)) / n
        difference.append(float(jnp.mean(log_z) - large_n.solve(beta).log_z))
    assert 0.35 < difference[1] / difference[0] < 0.65
