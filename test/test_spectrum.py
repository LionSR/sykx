"""The levels in each symmetry class, against the full matrices, exact moments and random matrices."""

from math import comb

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from sykx import SYK, chords, spectrum, symmetry_class

# Mean gap ratio of large random matrices: Table I of arXiv:1212.5611, with uncertainty 0.0001.
GAP_RATIO = {"GOE": 0.5307, "GUE": 0.5996, "GSE": 0.6744}


@pytest.mark.parametrize("n, q", [(8, 4), (10, 4), (12, 4), (14, 4), (16, 4), (18, 4), (20, 4), (16, 8)])
def test_distinct_levels(n, q):
    """Repeating each distinct level gives the spectrum of both complex blocks."""
    model = SYK(n, q)
    couplings = spectrum.draw(model, [5])[0]
    blocks, degeneracy = spectrum.sectors(n, q)
    distinct = spectrum.distinct_levels(model, couplings)
    assert distinct.shape == (blocks, 2 ** (n // 2) // (blocks * degeneracy))
    full = np.sort(np.concatenate([np.linalg.eigvalsh(model.block(couplings, p)) for p in (0, 1)]))
    assert np.allclose(np.sort(np.repeat(distinct.ravel(), degeneracy)), full, atol=1e-10)


@pytest.mark.parametrize("n", [8, 10, 12, 14, 16, 18])
def test_time_reversal(n):
    """T commutes with H, and its square and its action on the blocks follow Appendix A of arXiv:1611.04650."""
    model = SYK(n)
    couplings = spectrum.draw(model, [0])[0]
    signs = [spectrum.time_reversal(n, p) for p in (0, 1)]
    for parity in (0, 1):
        partner = parity ^ (n // 2 % 2)
        moved = signs[parity][:, None] * np.asarray(model.block(couplings, parity)).conj() * signs[parity]
        assert np.allclose(moved[::-1, ::-1], model.block(couplings, partner))
        square = signs[parity] * signs[partner][::-1]
        n_d = n // 2
        assert np.all(square == (-1) ** (n_d * (n_d - 1) // 2))  # Eq. 70


@pytest.mark.parametrize("n", [8, 16])
@pytest.mark.parametrize("parity", [0, 1])
def test_real_block(n, parity):
    model = SYK(n)
    block = np.asarray(model.block(spectrum.draw(model, [1])[0], parity))
    real = spectrum.real_block(block, spectrum.time_reversal(n, parity))
    assert real.dtype == np.float64 and np.allclose(real, real.T)
    assert np.allclose(np.linalg.eigvalsh(real), np.linalg.eigvalsh(block))


def test_real_block_needs_its_class():
    """For N mod 8 = 4 no real form exists, and the same formula gives other levels."""
    model = SYK(12)
    block = np.asarray(model.block(spectrum.draw(model, [1])[0], 0))
    real = spectrum.real_block(block, spectrum.time_reversal(12))
    assert not np.allclose(np.linalg.eigvalsh(real), np.linalg.eigvalsh(block))


@pytest.mark.parametrize("n, q", [(8, 2), (10, 4), (12, 4), (12, 6), (16, 4)])
@pytest.mark.parametrize("parity", [0, 1])
def test_blocks(n, q, parity):
    model = SYK(n, q)
    couplings = spectrum.draw(model, jnp.arange(4)).reshape(2, 2, -1)
    many = spectrum.blocks(model, couplings, parity)
    for i in range(4):
        assert np.allclose(many[i // 2, i % 2], model.block(couplings[i // 2, i % 2], parity), atol=1e-14)


def test_draw_is_reproducible():
    model = SYK(8)
    many = spectrum.draw(model, jnp.arange(6))
    assert np.array_equal(spectrum.draw(model, [4])[0], many[4])
    assert not np.allclose(many[3], many[4])


@pytest.mark.parametrize("n, samples", [(8, 20000), (10, 20000), (12, 5000)])
def test_moments(n, samples):
    """The exact averages of Tr H^2 and Tr H^4 (NOTATION.md, from arXiv:1610.03816)."""
    model = SYK(n)
    levels = spectrum.distinct_levels(model, spectrum.draw(model, jnp.arange(samples)))
    square = 6 / n**3 * comb(n, 4) / 16  # the variance 6 J^2 / N^3 of Eq. 6 of arXiv:1611.04650
    for power, exact in [(2, square), (4, square**2 * (2 + chords.crossing(n, 4)))]:
        values = np.mean(levels**power, axis=(1, 2))
        assert abs(values.mean() - exact) < 4 * values.std() / np.sqrt(samples)


@pytest.mark.parametrize("ensemble", ["GOE", "GUE", "GSE"])
def test_random_matrices(ensemble):
    """The tridiagonal matrices have the semicircle density, the known gap ratio, and gaps near the surmise."""
    size, samples = 400, 200
    levels = spectrum.random_matrix_levels(ensemble, size, samples, np.random.default_rng(0))
    assert abs(np.mean(levels**2) - 1) < 0.01 and abs(np.mean(levels**4) - 2) < 0.03
    ratios = spectrum.gap_ratios(spectrum.middle(levels)).mean(axis=1)
    assert abs(ratios.mean() - GAP_RATIO[ensemble]) < 4 * ratios.std() / np.sqrt(samples)

    gaps = np.diff(spectrum.middle(spectrum.unfold(levels))).ravel()
    assert abs(gaps.mean() - 1) < 0.01
    grid = np.linspace(0, 8, 8001)
    cumulative = np.cumsum(spectrum.wigner_surmise(grid, ensemble)) * (grid[1] - grid[0])
    assert abs(cumulative[-1] - 1) < 1e-3
    distance = {
        name: np.abs(
            np.interp(np.sort(gaps), grid, np.cumsum(spectrum.wigner_surmise(grid, name)) * grid[1])
            - np.linspace(0, 1, len(gaps))
        ).max()
        for name in spectrum.DYSON
    }
    assert distance[ensemble] < 0.012 < min(value for name, value in distance.items() if name != ensemble)


@pytest.mark.parametrize("n, samples", [(16, 400), (18, 200), (20, 50)])
def test_gap_ratio(n, samples):
    """Neighboring levels of SYK follow the ensemble of Table 1 of arXiv:1611.04650."""
    model = SYK(n)
    levels = spectrum.distinct_levels(model, spectrum.draw(model, jnp.arange(samples)))
    ratios = spectrum.gap_ratios(spectrum.middle(levels)).mean(axis=(1, 2))
    error = ratios.std() / np.sqrt(samples)
    assert error < 0.008
    for ensemble, exact in GAP_RATIO.items():
        assert (abs(ratios.mean() - exact) < 4 * error) == (ensemble == symmetry_class(n))


def test_input():
    with pytest.raises(ValueError):
        spectrum.sectors(16, 6)
    assert jax.config.jax_enable_x64  # set by conftest for the test only
