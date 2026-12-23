"""The Hamiltonian against matrices built independently from gaussianx, and against known symmetries."""

from itertools import combinations
from math import comb

import jax
import jax.numpy as jnp
import numpy as np
import pytest
from gaussianx.fock import FermionFock, evolve

from sykx import SYK, chords, symmetry_class
from sykx.conventions import variance


def dense_majoranas(n):
    """N Hermitian matrices with {a_i, a_j} = 2 delta_ij."""
    first, second = FermionFock(n // 2).majorana_ops()
    return [np.asarray(a) for pair in zip(first, second, strict=True) for a in pair]


def dense(n, q, couplings):
    a = [x / np.sqrt(2) for x in dense_majoranas(n)]
    h = 0
    for value, term in zip(np.asarray(couplings), combinations(range(n), q), strict=True):
        h = h + value * np.linalg.multi_dot([a[i] for i in term])
    return 1j ** (q // 2) * h


@pytest.mark.parametrize("n, q", [(8, 2), (8, 4), (10, 4), (10, 6), (12, 4)])
def test_levels(n, q):
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(n + q))
    h = dense(n, q, couplings)
    assert np.allclose(h, h.conj().T)
    assert np.allclose(np.sort(model.levels(couplings).ravel()), np.linalg.eigvalsh(h))


@pytest.mark.parametrize("n, q", [(12, 4), (12, 6)])
@pytest.mark.parametrize("parity", [0, 1])
def test_apply_and_majorana(n, q, parity):
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(1))
    eye = jnp.eye(model.block_dim)
    h = [model.block(couplings, p) for p in (0, 1)]
    assert np.allclose(h[parity], h[parity].conj().T)
    assert np.allclose(model.apply(couplings, eye, parity), h[parity])
    assert np.allclose(model.apply(couplings, eye[:, 3], parity), h[parity][:, 3])
    psi = [[model.apply_majorana(i, eye, p) for p in (0, 1)] for i in range(n)]
    for i, j in [(0, 0), (0, 1), (3, 8), (11, 11)]:
        anticommutator = psi[i][1 - parity] @ psi[j][parity] + psi[j][1 - parity] @ psi[i][parity]
        assert np.allclose(anticommutator, (i == j) * eye)
    if q == 4:
        total = sum(
            value * psi[a][1 - parity] @ psi[b][parity] @ psi[c][1 - parity] @ psi[d][parity]
            for value, (a, b, c, d) in zip(couplings, combinations(range(n), 4), strict=True)
        )
        assert np.allclose(-total, h[parity])


@pytest.mark.parametrize("n, q", [(16, 4), (18, 4), (20, 4), (22, 4), (16, 8), (20, 8)])
def test_degeneracy(n, q):
    """The blocks share their levels for GUE, and levels come in pairs inside a block for GSE."""
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(2))
    even, odd = (jnp.linalg.eigvalsh(model.block(couplings, p)) for p in (0, 1))
    assert np.allclose(even, odd) == (symmetry_class(n) == "GUE")
    assert (np.diff(even)[::2].max() < 1e-9) == (symmetry_class(n) == "GSE")


@pytest.mark.parametrize("n, q", [(8, 4), (10, 4), (10, 6)])
def test_moments(n, q):
    """E Tr H^2 and E Tr H^4 are known exactly at every N."""
    model = SYK(n, q)
    samples = 20000
    levels = jax.lax.map(
        lambda key: model.levels(model.sample(key)), jax.random.split(jax.random.key(3), samples), batch_size=500
    )
    square = variance(n, q) * comb(n, q) / 2**q
    for power, exact in [(2, square), (4, square**2 * (2 + chords.crossing(n, q)))]:
        values = np.mean(np.asarray(levels) ** power, axis=(1, 2))
        assert abs(values.mean() - exact) < 4 * values.std() / np.sqrt(samples)


def test_evolution_with_gaussianx():
    model = SYK(12)
    h = model.block(model.sample(jax.random.key(4)))
    start = jax.nn.one_hot(0, model.block_dim, dtype=complex)
    states = evolve(h, start, [0.0, 1.0, 5.0])
    energy, vectors = np.linalg.eigh(h)
    exact = vectors @ (np.exp(-5j * energy) * vectors[0].conj())
    assert np.allclose(states[2], exact)


def test_input():
    with pytest.raises(ValueError):
        SYK(9)
    with pytest.raises(ValueError):
        SYK(8, 3)
    with jax.enable_x64(False), pytest.raises(RuntimeError, match="64-bit"):
        SYK(8).sample(jax.random.key(0))
