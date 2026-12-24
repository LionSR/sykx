"""Operator sizes against brute force, against free fermions (q = 2), and against numerical solutions."""

from itertools import combinations
from math import comb

import jax
import jax.numpy as jnp
import numpy as np
import pytest
from gaussianx.fock import FermionFock, evolve
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from sykx import SYK, large_n, limits
from sykx import operator_size as size
from sykx.conventions import curly_j, energy_factor, variance
from sykx.model import _bases


def majoranas(n):
    """Matrices with {a_i, a_j} = 2 delta_ij, from gaussianx."""
    first, second = FermionFock(n // 2).majorana_ops()
    return [np.asarray(a) for pair in zip(first, second, strict=True) for a in pair]


def hamiltonian(n, q, couplings, a):
    """H of the library, written out with the matrices a_i = sqrt(2) psi_i."""
    terms = zip(couplings, combinations(range(n), q), strict=True)
    return 1j ** (q // 2) / 2 ** (q / 2) * sum(c * np.linalg.multi_dot([a[i] for i in term]) for c, term in terms)


def strings(a):
    """Every product of different operators from the list, with its size."""
    n = len(a)
    for k in range(n + 1):
        for term in combinations(range(n), k):
            matrix = np.eye(2 ** (n // 2), dtype=complex)
            for i in term:
                matrix = matrix @ a[i]
            yield k, matrix


def brute_force(operator, a):
    """P_n from the trace of the operator with every string."""
    p = np.zeros(len(a) + 1)
    for k, string in strings(a):
        p[k] += abs(np.vdot(string, operator)) ** 2
    return p / p.sum()


def test_single_strings():
    """Products of the library's own operators, with matrices put together from their two blocks."""
    n, eye = 6, jnp.eye(4, dtype=complex)
    bases = _bases(n)[0]
    a = [np.zeros((8, 8), complex) for _ in range(n)]
    for i in range(n):
        for p in (0, 1):
            a[i][np.ix_(bases[1 - p], bases[p])] = np.sqrt(2) * SYK(n).apply_majorana(i, eye, p)
    for k, string in strings(a):
        blocks = jnp.stack([jnp.asarray(string[np.ix_(bases[p ^ (k % 2)], bases[p])]) for p in (0, 1)])
        assert np.allclose(size.size_distribution(blocks, bool(k % 2)), np.eye(7)[k])


@pytest.mark.parametrize("n, q", [(8, 4), (10, 4), (8, 6)])
def test_thermal_sizes(n, q):
    """Against matrices from gaussianx, in another basis, and Eq. 2.16 for the mean."""
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(n))
    betas, times, flavor = [0.0, 3.0], [0.0, 1.5], 2
    root, evolved = size.thermal_sizes(model, couplings, jnp.array(betas), jnp.array(times), flavor)
    a = majoranas(n)
    h = hamiltonian(n, q, np.asarray(couplings), a)
    assert np.allclose(evolved[0, 0], np.eye(n + 1)[1])
    assert np.allclose(root[0], np.eye(n + 1)[0])
    for i, beta in enumerate(betas):
        rho = expm(-beta * h / 2)
        assert np.allclose(root[i], brute_force(rho, a))
        for j, t in enumerate(times):
            operator = expm(1j * h * t) @ a[flavor] @ expm(-1j * h * t) @ rho
            assert np.allclose(evolved[i, j], brute_force(operator, a))
            # The weight of size 1 is a two-point function at beta/2, squared and summed over the operators.
            overlaps = sum(abs(np.trace(x @ operator)) ** 2 for x in a) / abs(np.trace(rho)) ** 2
            assert np.isclose(evolved[i, j, 1] / root[i, 0], overlaps)
            mean = -sum(np.trace(operator.conj().T @ x @ operator @ x) for x in a) / np.vdot(operator, operator)
            assert np.isclose(1 - 2 * np.arange(n + 1) @ evolved[i, j] / n, mean / n)


def test_evolution_with_gaussianx():
    """psi(t) acts on a state as evolution forward, psi, and evolution backward."""
    n, t = 8, 1.3
    model = SYK(n)
    couplings = model.sample(jax.random.key(5))
    eye = jnp.eye(model.block_dim, dtype=complex)

    def heisenberg(state, parity):
        forward = evolve(model.block(couplings, parity), state, [0.0, t])[1]
        return evolve(-model.block(couplings, 1 - parity), model.apply_majorana(0, forward, parity), [0.0, t])[1]

    blocks = jnp.stack([jnp.stack([heisenberg(e, p) for e in eye], axis=1) for p in (0, 1)])
    _, evolved = size.thermal_sizes(model, couplings, jnp.zeros(1), jnp.array([t]))
    assert np.allclose(size.size_distribution(blocks, True), evolved[0, 0], atol=1e-6)


@pytest.mark.parametrize("n, q", [(12, 4), (10, 6), (20, 4)])
def test_early_growth(n, q):
    """At infinite temperature, the first commutator has size q - 1 and norm 4 t^2 sum_I J_I^2, with psi^2 = 1."""
    model, t = SYK(n, q), 1e-3
    couplings = model.sample(jax.random.key(6))
    _, evolved = size.thermal_sizes(model, couplings, jnp.zeros(1), jnp.array([t]))
    weight = sum(float(c) ** 2 for c, term in zip(couplings, combinations(range(n), q), strict=True) if 0 in term)
    rate = 4 * weight / 2**q  # each library operator is 1/sqrt(2) of one with psi^2 = 1
    assert np.isclose(evolved[0, 0, q - 1] / t**2, rate, rtol=1e-4)


def liouville(beta, mu_hat, alpha, gamma, points=1500):
    """Solve Liouville's equation with the twist for curly J = 1, starting from the angles of region I.

    With u = tau_1 - beta/4 and v = beta/4 - tau_2, region II has d^2 sigma / du dv = 2 exp(sigma), and sigma is known on
    u = 0 and on v = 0 from region I. Returns u, sigma in region I, and sigma at v = u in region II.
    """
    u = np.linspace(0, beta / 2, points + 1)
    options = {"method": "DOP853", "t_eval": u, "rtol": 1e-12, "atol": 1e-12}
    start = [0, -2 * alpha / np.tan(gamma)]
    inside = solve_ivp(lambda _, y: [y[1], 2 * np.exp(y[0])], (0, u[-1]), start, **options).y[0]
    column = row = inside - mu_hat
    diagonal = [-mu_hat]
    for i in range(1, points + 1):
        new = np.empty(points + 1)
        new[0] = row[i]
        for j in range(1, points + 1):
            new[j] = new[j - 1] + column[j] - column[j - 1] + 2 * (u[1] ** 2) * np.exp((new[j - 1] + column[j]) / 2)
        column = new
        diagonal.append(new[i])
    return u, inside, np.array(diagonal)


@pytest.mark.parametrize("beta", [0.5, 3.0, 20.0])
def test_large_q_boundary_value_problem(beta):
    """Eqs. 4.8 to 4.10 against a numerical solution of the same equation.

    The symmetry (3.18) requires sigma = -mu_hat again at u = v = beta/2.
    """
    mu_hat = 0.7
    alpha, gamma = size.large_q_angles(beta, mu_hat)
    u, inside, diagonal = liouville(beta, mu_hat, alpha, gamma)
    assert np.allclose(inside, 2 * np.log(np.sin(gamma) / np.sin(alpha * u + gamma)), atol=1e-7)
    g = np.sin(gamma) / np.sin(2 * alpha * u + gamma)  # G_mu^(q/2) between u and -u
    exact = 2 * np.log(g / (1 + (1 - np.exp(-mu_hat)) / np.sin(gamma) ** 2 * g * np.sin(alpha * u) ** 2)) - mu_hat
    assert np.allclose(diagonal, exact, atol=2e-3)
    assert abs(diagonal[-1] + mu_hat) < 2e-3


def test_large_q_boundary_condition_needs_the_twist():
    """The angles at mu = 0 do not satisfy the symmetry (3.18) at another mu."""
    diagonal = liouville(3.0, 0.7, *size.large_q_angles(3.0))[2]
    assert abs(diagonal[-1] + 0.7) > 0.1


def test_convention():
    """The variance in Eq. 4.1 gives Tr H^2 / 2^(N/2) = N / (2 q^2), and G at large N is that of the library."""
    for n, q in [(12, 4), (24, 4), (20, 6), (16, 8)]:
        square = variance(n, q) * comb(n, q) / 2**q
        assert np.isclose(energy_factor("1810.11958", n, q) ** 2 * square, n / (2 * q**2))
        assert np.isclose(energy_factor("1810.11958", 10**6, q), 1 / curly_j(q), rtol=1e-4)


def test_large_q_formulas():
    beta, t, q = 3.0, 1.2, 4
    alpha, gamma = size.large_q_angles(beta)
    assert np.isclose(alpha, np.cos(alpha * beta / 2))  # Eq. 4.11
    assert np.isclose(gamma, (np.pi - alpha * beta) / 2)
    assert np.isclose(alpha, np.pi * limits.large_q_v(beta) / beta)
    # G(beta/2) of arXiv:1604.07818 is the first order in 1/q
    assert np.isclose(size.large_q_delta(beta, 10**6), 2 * limits.large_q_g(0.5, beta, 10**6), atol=1e-11)
    # K is a distribution with the mean of Eq. 5.6 and the generating function of Eq. 5.10
    k, delta = np.arange(4000), size.large_q_delta(beta, q)
    weights, mu = size.growth_distribution(k, t, beta, q), 0.3
    assert np.isclose(weights.sum(), 1)
    assert np.isclose(weights @ (1 + q * k), 1 + 2 * (np.sinh(alpha * t) / alpha) ** 2)
    assert np.isclose(weights @ np.exp(-mu * delta * (1 + q * k)), size.large_q_growth(t, beta, q, mu, shift=False))
    assert not np.isclose(weights @ np.exp(-mu * delta * (1 + q * k)), size.large_q_growth(t, beta, q, mu), rtol=1e-3)
    # At mu_hat = infinity, alpha is that of half the inverse temperature
    assert np.isclose(size.large_q_angles(beta, 50.0)[0], size.large_q_angles(beta / 2)[0])
    # The variance is the derivative of G_mu(beta/2) in mu (Eq. 5.4)
    mu = 1e-6
    alpha, gamma = size.large_q_angles(beta, q * mu * delta)
    slope = ((np.sin(gamma) / np.sin(alpha * beta / 2 + gamma)) ** (2 / q) - delta) / mu
    assert np.isclose(size.large_q_thermal_variance(beta, q), slope / 2, rtol=1e-4)
    with pytest.raises(ValueError):
        size.large_q_angles(beta, -0.1)


def test_infinite_n_free_fermions():
    """For q = 2 every mode of energy e is independent. With T = tanh(beta e/4), a pair has size 2 with weight T^2."""
    beta, mu = 4.0, 0.6
    x = np.exp(-mu)

    def pair(e):
        return (x * np.tanh(beta * e / 4)) ** 2

    results = [size.solve_growth(beta, 2.0, mu, 2, points=p, steps=p) for p in (20, 40)]
    for values, exact in [
        ([r.delta for r in results], limits._semicircle(lambda e: (1 - pair(e)) / (1 + pair(e)))),
        ([r.growth for r in results], limits._semicircle(lambda e: (x + pair(e) / x) / (1 + pair(e)))),
    ]:
        coarse, fine = (np.abs(np.asarray(v) - exact).max() for v in values)
        assert fine < 1e-3
        assert fine < coarse / 3
    assert max(r.change for r in results) < 1e-10


def test_infinite_n_without_the_twist():
    """At mu = 0 the folds cancel, and the circle gives the solution in frequency of `large_n`."""
    beta = 5.0
    exact = large_n.solve(beta)
    half = 2 * jnp.interp(beta / 2, exact.tau, exact.g)
    errors = []
    for points in (15, 30):
        solution = size.solve_growth(beta, 3.0, 0.0, points=points, steps=points)
        errors.append(max(abs(solution.delta - half), jnp.abs(solution.growth - 1).max()))
    assert errors[1] < 3e-3
    assert errors[1] < errors[0] / 3


def test_infinite_n_tends_to_large_q():
    """The difference from Eq. 5.5 falls as 1/q. With alpha in place of alpha_mu it does not."""
    beta, t, mu_hat = 4.0, 2.0, 1.0
    values, formula, unshifted = [], [], []
    for q in (32, 64):
        mu = mu_hat / (q * size.large_q_delta(beta, q))
        solution = size.solve_growth(beta / curly_j(q), t / curly_j(q), mu, q, points=30, steps=40)
        times = np.asarray(solution.times) * curly_j(q)
        values.append(q * np.log(np.asarray(solution.growth.real)))
        formula.append(q * np.log(size.large_q_growth(times, beta, q, mu)))
        unshifted.append(q * np.log(size.large_q_growth(times, beta, q, mu, shift=False)))
    limit = 2 * values[1] - values[0]
    assert np.abs(values[1] - formula[1]).max() < 0.6 * np.abs(values[0] - formula[0]).max()
    assert np.abs(limit - formula[1]).max() < 5e-3
    assert np.abs(limit - unshifted[1]).max() > 5e-2
