"""Exact averages of the Brownian model against sampled trajectories, closed formulas and conservation laws.

Equation numbers are those of arXiv:1908.00775.
"""

from math import comb

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from sykx.brownian import BrownianSYK, SizeChain, haar_renyi2, otoc, renyi2, scaling_otoc


def full(blocks, n):
    """The matrix on all qubits from its even and odd blocks. Bit k of the index is qubit k."""
    states = np.arange(2 ** (n // 2))
    odd = np.bitwise_count(states) & 1
    matrix = np.zeros((*blocks.shape[:-3], len(states), len(states)), complex)
    for parity in (0, 1):
        basis = states[odd == parity]
        matrix[..., basis[:, None], basis] = blocks[..., parity, :, :]
    return matrix


def dense_majoranas(n):
    """Operators with square 1 on all qubits, in the order of sykx.model."""
    x, y, z = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
    out = []
    for qubit in range(n // 2):
        for pauli in (x, y):
            matrix = np.eye(1)
            for k in range(n // 2):  # later qubits are higher bits, so they go to the left
                matrix = np.kron(z if k < qubit else pauli if k == qubit else np.eye(2), matrix)
            out.append(matrix)
    return np.array(out)


def purity(u, region):
    """Purity of the first `region` Majoranas before and after u, by a partial trace over the other qubits."""
    a = 2 ** (region // 2)
    b = u.shape[-1] // a
    m = u.reshape(-1, b, a, b, a).transpose(0, 2, 4, 1, 3).reshape(-1, a * a, b * b)
    rho = m @ m.conj().mT / (a * b)
    return np.sum(np.abs(rho) ** 2, axis=(1, 2))


def test_trajectories():
    """N = 8: 2000 trajectories, each a product of matrix exponentials, against the averages of the size chain."""
    n, times, samples = 8, np.array([0.4, 1.6]), 2000
    brownian = BrownianSYK(n)
    keys = jax.random.split(jax.random.key(0), samples)
    blocks = jax.lax.map(lambda key: brownian.trajectory(key, times, 0.02), keys, batch_size=500)
    u = full(np.asarray(blocks), n)
    psi = dense_majoranas(n)
    exchange = np.linalg.multi_dot([(psi[i] - psi[i + n // 2]) / np.sqrt(2) for i in range(n // 2)])

    def correlator(x, y):
        moved = np.einsum("sji,jk,skl->sil", u[:, k].conj(), x, u[:, k], optimize=True) @ y
        return np.einsum("sij,sji->s", moved, moved).real / len(y)

    for k in range(len(times)):
        entropies = renyi2(n, n // 2, times)
        two, pair = psi[1] @ psi[2], psi[2] @ psi[6]
        for values, exact in [
            (correlator(psi[0], psi[0]), otoc(n, times, shared=1, left=0, right=0)[k]),
            (correlator(psi[0], psi[5]), otoc(n, times)[k]),
            (correlator(two, pair), otoc(n, times, shared=1, left=1, right=1)[k]),
            (correlator(two, psi[7]), otoc(n, times, left=2, right=1)[k]),
            (purity(u[:, k], n // 2), np.exp(-entropies.ac[k])),
            (purity(u[:, k] @ exchange, n // 2), np.exp(-entropies.ad[k])),
        ]:
            assert abs(values.mean() - exact) < 4 * values.std() / np.sqrt(samples)


def test_increments():
    """The variance per unit of time is 1/N^3 for operators with square 1, and 2^4 times that for those of SYK."""
    brownian = BrownianSYK(10)
    values = brownian.increments(jax.random.key(1), 0.3, (1000,))
    assert values.shape == (1000, 210)
    assert np.isclose(np.mean(values**2), 16 * 0.3 / 10**3, rtol=0.02)


@pytest.mark.parametrize("n", [4, 10, 60])
def test_quadratic(n):
    """For q = 2 the correlators have closed forms (Eqs. A8 and A9)."""
    times = np.array([0.0, 0.1, 0.7, 3.0])
    assert np.allclose(otoc(n, times, q=2), -1 + 2 / n - 2 / n * np.exp(-4 * times), atol=1e-12)
    same = otoc(n, times, shared=1, left=0, right=0, q=2)
    assert np.allclose(same, -1 + 2 / n + 2 / n * (n - 1) * np.exp(-4 * times), atol=1e-12)


@pytest.mark.parametrize("groups, q", [((3, 5, 4), 2), ((3, 5, 4), 4), ((4, 7), 6)])
def test_conserved(groups, q):
    """Total weight and parity are conserved, and the uniform distribution over all products is stationary."""
    chain = SizeChain(groups, q)
    start = np.random.default_rng(0).random([size + 1 for size in groups])
    odd = np.indices(start.shape).sum(axis=0) % 2 == 1
    end = np.asarray(chain.evolve(start, [0.0, 1.5]))
    assert np.allclose(end[0], start)
    assert np.isclose(end[1].sum(), start.sum()) and np.isclose(end[1][odd].sum(), start[odd].sum())
    assert end[1].min() > 0
    uniform = np.ones(())
    for size in groups:
        uniform = np.multiply.outer(uniform, [comb(size, k) for k in range(size + 1)])
    assert np.allclose(chain.evolve(uniform, [2.0])[0], uniform)
    assert abs(chain.matrix().sum(axis=0)).max() < 1e-12


def test_infinite_n():
    """Limits at fixed t: Eqs. 65 and 74 for q = 4, and Eq. A13 for q = 2.

    The corrections fall as 1/N. That of Eq. 65 is about twice the size of the operator over N, exp(8/3)/400 at t = 2.
    """
    times = np.array([0.5, 2.0])
    same = -1 + 2 * np.exp(-2 * times / 3)
    entropy = {q: 4 * np.log(2 / (1 + np.exp(-rate * times))) for q, rate in ((4, 2 / 3), (2, 4))}
    errors = [
        (
            np.abs(otoc(n, times, shared=1, left=0, right=0) - same).max(),
            np.abs(renyi2(n, n - 4, times).ac - entropy[4]).max(),
            np.abs(renyi2(n, n - 4, times, q=2).ac - entropy[2]).max(),
        )
        for n in (200, 400, 800)
    ]
    assert max(errors[-1]) < 0.04
    ratios = np.divide(errors[:-1], errors[1:])
    assert np.all((ratios > 1.7) & (ratios < 2.3))


@pytest.mark.parametrize("n, limit", [(1000, 4e-3), (100000, 6e-5)])
def test_scaling_function(n, limit):
    """Growth and saturation at large N, and the two ways to step in time."""
    x = np.array([-4.0, 0.0, 4.0])
    implicit = otoc(n, x + 0.75 * np.log(n), max_dt=0.1)
    assert np.abs(implicit - scaling_otoc(x)).max() < limit
    if n == 1000:
        assert np.allclose(otoc(n, x + 0.75 * np.log(n)), implicit, atol=1e-10)
    # Eq. 69: the correlator starts as -1 + 2 exp(4x/3).
    assert np.isclose((1 + scaling_otoc(-8.0)) * np.exp(32 / 3), 2, rtol=1e-3)


@pytest.mark.parametrize("n, region", [(6, 2), (6, 4)])
def test_haar(n, region):
    """Averages over Haar-random unitaries, drawn from the QR decomposition of Gaussian matrices."""
    rng, dim, samples = np.random.default_rng(1), 2 ** (n // 2), 20000
    z = rng.normal(size=(samples, dim, dim)) + 1j * rng.normal(size=(samples, dim, dim))
    u, r = np.linalg.qr(z)
    diagonal = np.einsum("sii->si", r)
    u = u * (diagonal / np.abs(diagonal))[:, None]
    values = purity(u, region)
    exact = haar_renyi2(n, region)
    assert abs(values.mean() - np.exp(-exact.ac)) < 4 * values.std() / np.sqrt(samples)
    # The Brownian model keeps the parity of the size, which changes the late value by a relative 2^(-N/2) or less.
    late = renyi2(40, 16, [80.0])
    assert np.isclose(late.ac[0], haar_renyi2(40, 16).ac, atol=1e-4)
    assert np.isclose(late.ad[0], haar_renyi2(40, 16).ad, atol=1e-4)


def test_entropy_symmetry():
    """Before any evolution S_AC = 0 and S_AD = (N/2) log 2; exchanging a region and its complement changes nothing."""
    times = [0.0, 0.8, 5.0]
    one = renyi2(60, 12, times)
    assert np.allclose([one.ac[0], one.ad[0], one.tripartite[0]], [0, 30 * np.log(2), 0], atol=1e-12)
    # renyi2 always takes the smaller region, so the larger one is followed here with the chain itself.
    start = np.zeros((49, 13))
    start[:, 0] = [comb(48, k) / 2**48 for k in range(49)]
    end = SizeChain((48, 12)).evolve(start, times)
    assert np.allclose(-np.log(end[:, :, 0].sum(axis=1)), one.ac)
    assert np.allclose((30 - 48) * np.log(2) - np.log(end[:, 0].sum(axis=1)), one.ad)


def test_large_region():
    """2^-1990 is below the smallest double, but the complement has only 10 fermions."""
    large, small = renyi2(2000, 1990, [0.0, 0.1]), renyi2(2000, 10, [0.0, 0.1])
    assert np.isclose(large.ad[0], 1000 * np.log(2)) and np.isfinite(large.ad[1])
    assert np.allclose(large, small)


def test_input():
    with pytest.raises(ValueError):
        SizeChain((4, 4), 3)
    with pytest.raises(ValueError):
        otoc(8, [1.0], shared=0, left=8, right=1)
    for n, region in ((10, -1), (10, 11), (2400, 1200)):
        with pytest.raises(ValueError, match="0 to 1000"):
            renyi2(n, region, [1.0])
    with pytest.raises(ValueError, match="even size"):
        SizeChain((10,)).evolve_implicit(jnp.ones(11), [1.0])
    with jax.enable_x64(False), pytest.raises(RuntimeError, match="64-bit"):
        otoc(8, [1.0])
