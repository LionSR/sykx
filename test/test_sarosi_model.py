"""Section 4.1 of arXiv:1711.08482v6 (Eqs. 87 to 95): the operators, the Hamiltonian and the couplings.

The matrices of the notes (Eqs. 91 and 92) are built here with Kronecker products, independently of `sykx.model`.
"""

from itertools import combinations, permutations
from math import comb, factorial

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from sykx import SYK, large_n, limits

X = np.array([[0, 1], [1, 0]])
Y = np.array([[0, -1j], [1j, 0]])


def printed_matrices(k):
    """The 2K matrices of Eqs. 91 and 92."""
    if k == 1:
        return [Y / np.sqrt(2), X / np.sqrt(2)]
    old = [np.kron(m, np.diag([-1, 1])) for m in printed_matrices(k - 1)]
    return [*old, *(np.kron(np.eye(2 ** (k - 1)), m) / np.sqrt(2) for m in (X, Y))]


def library_matrices(n):
    """The matrices of `SYK.apply_majorana`, with the even block first."""
    model, zero = SYK(n), np.zeros((2 ** (n // 2 - 1),) * 2)
    eye = jnp.eye(model.block_dim)
    return [
        np.block([[zero, model.apply_majorana(i, eye, 1)], [model.apply_majorana(i, eye, 0), zero]]) for i in range(n)
    ]


def hamiltonian(psi, couplings, q):
    """Eq. 94."""
    terms = zip(np.asarray(couplings), combinations(range(len(psi)), q), strict=True)
    return 1j ** (q // 2) * sum(j * np.linalg.multi_dot([psi[i] for i in term]) for j, term in terms)


@pytest.mark.parametrize("matrices", [library_matrices, lambda n: printed_matrices(n // 2)])
def test_eq87_anticommutators(compare, matrices):
    psi = matrices(8)
    for i, j in [(i, j) for i in range(8) for j in range(8)]:
        compare(psi[i] @ psi[j] + psi[j] @ psi[i], (i == j) * np.eye(16))
        compare(psi[i], psi[i].conj().T)


def complex_fermions(n, first):
    """c_i of Eq. 88 for i = 1 ... K, from psi_(2i + first) and the next one. The fermions are numbered from 1."""
    psi = dict(enumerate(printed_matrices(n // 2), start=1))
    return [(psi[2 * i + first] - 1j * psi[2 * i + first + 1]) / np.sqrt(2) for i in range(1, n // 2 + 1)]


def check_complex_fermions(c):
    """Eq. 89, and Eq. 90: the products of creation operators on the vacuum are an orthonormal basis."""
    dimension = 2 ** len(c)
    for i, a in enumerate(c):
        for j, b in enumerate(c):
            assert np.allclose(a @ b + b @ a, 0)
            assert np.allclose(a @ b.conj().T + b.conj().T @ a, (i == j) * np.eye(dimension))
    number = sum(a.conj().T @ a for a in c)
    values, vectors = np.linalg.eigh(number)
    assert np.isclose(values[0], 0) and values[1] > 0.5
    states = [vectors[:, 0]]
    for a in c:
        states += [a.conj().T @ state for state in states]
    assert np.allclose(np.conj(states) @ np.transpose(states), np.eye(dimension))


def test_eq88_to_90_complex_fermions():
    check_complex_fermions(complex_fermions(8, first=-1))


@pytest.mark.xfail(strict=True, raises=KeyError, reason="Eq. 88 pairs psi_2i with psi_(2i+1), so i = K needs psi_(N+1)")
def test_eq88_printed_indices():
    check_complex_fermions(complex_fermions(8, first=0))


@pytest.mark.parametrize("n, q", [(8, 4), (10, 4), (10, 6), (8, 2)])
def test_eq91_92_94_hamiltonian(compare, n, q):
    """The library and the matrices of the notes give the same energies for the same couplings."""
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(n * q))
    printed = hamiltonian(printed_matrices(n // 2), couplings, q)
    compare(printed, printed.conj().T)
    compare(np.sort(np.ravel(model.levels(couplings))), np.linalg.eigvalsh(printed))


def eq93_and_eq94(orders):
    """Eq. 93 with the sum over these orders of each four indices, and Eq. 94, for couplings that are antisymmetric."""
    n = 6
    psi = printed_matrices(n // 2)
    couplings = np.random.default_rng(0).normal(size=comb(n, 4))
    h = 0
    for j, term in zip(couplings, combinations(range(n), 4), strict=True):
        for order in orders:
            sign = np.linalg.det(np.eye(4)[list(order)])
            h = h + sign * j * np.linalg.multi_dot([psi[term[k]] for k in order])
    return h, hamiltonian(psi, couplings, 4)


def test_eq93_ordered_sum(compare):
    """With the sum over i < j < k < l, as in Eq. 108, Eq. 93 is minus Eq. 94, because of the factor i^2."""
    eq93, eq94 = eq93_and_eq94([(0, 1, 2, 3)])
    compare(-eq94, eq93)


@pytest.mark.xfail(
    strict=True, reason="Eq. 93 sums over all i, j, k, l = 1 ... N, which gives 4! times the H of Eq. 94"
)
def test_eq93_printed_sum(compare):
    """The largest energy, so that the sign does not matter."""
    eq93, eq94 = eq93_and_eq94(list(permutations(range(4))))
    compare(np.linalg.norm(eq94, 2), np.linalg.norm(eq93, 2))


@pytest.mark.parametrize("n, q", [(10, 4), (8, 6), (12, 2)])
def test_eq101_variance(compare, n, q):
    """The couplings are independent, with mean 0 and variance (q-1)! J^2/N^(q-1), which is 3! J^2/N^3 for q = 4."""
    samples = 40000
    couplings = np.asarray(SYK(n, q).sample(jax.random.key(7), (samples,)))
    x = couplings / np.sqrt(factorial(q - 1) / n ** (q - 1))
    covariance = x.T @ x / samples
    error = np.sqrt((1 + np.eye(comb(n, q))) / samples)
    assert np.abs(x.mean(0) * np.sqrt(samples)).max() < 5
    assert np.abs((covariance - np.eye(comb(n, q))) / error).max() < 5
    compare(np.mean(x**2), 1, rtol=0, atol=5 * np.sqrt(2 / x.size))
    assert abs(np.mean(x**4) - 3) < 5 * np.sqrt(96 / x.size)


def test_eq95_127_order_of_limits(compare):
    """At finite N the entropy falls to log(degeneracy), at most log 2. At infinite N it stays near S_0 N."""
    for n in (8, 10, 12, 14, 16):
        model = SYK(n)
        for seed in range(5):
            levels = np.sort(np.ravel(model.levels(model.sample(jax.random.key(seed)))))
            assert np.sum(levels - levels[0] < 1e-9) == (1 if n % 8 == 0 else 2)
            beta = 200 / (levels[2] - levels[0])
            weights = np.exp(-beta * (levels - levels[0]))
            p = weights / weights.sum()
            assert -np.sum(p * np.log(p + 1e-300)) < np.log(2) + 1e-9
    s = large_n.solve(1000.0, points=2**16)
    assert s.change < 1e-11
    compare(s.entropy, limits.zero_temperature_entropy(4), rtol=0, atol=1e-3)
