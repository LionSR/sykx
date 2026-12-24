"""The form factor and the two-point function against exact averages, full matrices and random matrices."""

import jax
import jax.numpy as jnp
import numpy as np
import pytest

from sykx import SYK, spectrum
from sykx.conventions import variance
from sykx.form_factor import (
    Moments,
    form_factor,
    matrix_elements,
    moments,
    partition_function,
    ramp_and_plateau,
    random_matrix_form_factor,
    two_point,
    two_point_plateau,
)

BETAS, TIMES = jnp.array([0.0, 1.0, 5.0]), jnp.array([0.0, 0.5, 3.0, 20.0, 400.0])


def grouped(levels, betas, times, degeneracy, groups):
    parts = [moments(part, betas, times, degeneracy) for part in np.split(levels, groups)]
    return Moments(*(jnp.stack(x) for x in zip(*parts, strict=True)))


@pytest.mark.parametrize("n", [8, 10, 12])
def test_partition_function(n):
    """Tr exp(-(beta + it) H) from the matrix exponential of both blocks."""
    model = SYK(n)
    couplings = spectrum.draw(model, [3])[0]
    levels = spectrum.distinct_levels(model, couplings).ravel()
    z = partition_function(levels, BETAS, TIMES, spectrum.sectors(n)[1])
    for i, beta in enumerate(BETAS):
        for j, t in enumerate(TIMES[:4]):
            exact = sum(jnp.trace(jax.scipy.linalg.expm(-(beta + 1j * t) * model.block(couplings, p))) for p in (0, 1))
            assert np.allclose(z[i, j], exact)


def test_exact_average_at_n_4():
    r"""For N = 4 there is one coupling J, and the levels are J/4 and -J/4, twice each. With variance v of J,

    <Z> = 4 exp((beta + it)^2 v / 32) and <|Z|^2> = 8 [exp(beta^2 v / 8) + exp(-t^2 v / 8)].
    """
    samples, betas, times = 200000, jnp.array([0.0, 2.0, 6.0]), jnp.array([0.0, 1.0, 4.0, 15.0])
    model, v = SYK(4), variance(4)
    levels = spectrum.distinct_levels(model, spectrum.draw(model, jnp.arange(samples))).reshape(samples, -1)
    result = form_factor(grouped(levels, betas, times, 2, 50), 2)
    norm = 4 * np.exp(betas**2 * v / 32)
    square = 8 * (np.exp(betas[:, None] ** 2 * v / 8) + np.exp(-(times**2) * v / 8))
    amplitude = 16 * np.exp((betas[:, None] ** 2 - times**2) * v / 16)
    exact = [x / norm[:, None] ** 2 for x in (square, amplitude, square - amplitude)]
    values = (result.g, result.disconnected, result.connected)
    errors = (result.g_error, result.disconnected_error, result.connected_error)
    for value, error, reference in zip(values, errors, exact, strict=True):
        # The bias left by dividing by a squared average is g_c / samples, about 1e-7. At t = 0 the error is smaller.
        assert np.all(np.abs(value - reference) < 4.5 * error + 1e-6)
        assert np.max(error) < 0.01
    # At t = 0 without an average, |Z|^2 is Z(beta)^2.
    assert np.allclose(partition_function(levels[:9], betas, jnp.zeros(1), 2)[..., 0].imag, 0)
    assert np.allclose(result.g[0, 0], 1)


@pytest.mark.parametrize("n", [16, 18, 20])
def test_plateau(n):
    """The average of |Z|^2 over late times is d Z(2 beta), with the degeneracy d of each class."""
    model = SYK(n)
    levels = spectrum.distinct_levels(model, spectrum.draw(model, jnp.arange(40))).reshape(40, -1)
    degeneracy = spectrum.sectors(n)[1]
    times = jnp.linspace(1e6, 2e6, 400)
    result = form_factor(grouped(levels, BETAS, times, degeneracy, 10), degeneracy)
    late, error = result.g.mean(1), result.g.std(1) / np.sqrt(len(times))
    assert np.all(np.abs(late - result.plateau) < 5 * error + 3 * result.plateau_error)
    assert np.isclose(result.plateau[0], degeneracy / 2 ** (n // 2))


@pytest.mark.parametrize("ensemble", ["GOE", "GUE", "GSE"])
def test_random_matrix_form_factor(ensemble):
    """The formulas against sampled matrices, through the local density of the semicircle (Eq. 42 of arXiv:1611.04650)."""
    size, samples = 200, 4000
    levels = spectrum.random_matrix_levels(ensemble, size, samples, np.random.default_rng(1))
    energy = np.linspace(-2, 2, 4001)
    density = size * np.sqrt(4 - energy**2) / (2 * np.pi)
    times = jnp.array([30.0, 60.0, 120.0, 250.0, 380.0, 500.0, 900.0])
    result = form_factor(grouped(levels, jnp.zeros(1), times, 1, 40))
    exact = ramp_and_plateau(times, 0.0, energy, density, ensemble) / size**2
    assert np.all(np.abs(result.connected[0] - exact) < 4 * result.connected_error[0] + 0.02 * exact)
    other = "GOE" if ensemble != "GOE" else "GSE"
    wrong = ramp_and_plateau(times, 0.0, energy, density, other) / size**2
    assert np.any(np.abs(result.connected[0] - wrong) > 8 * result.connected_error[0] + 0.02 * wrong)


@pytest.mark.parametrize("n", [10, 12, 16])
def test_blocks_and_degeneracy(n):
    """At late times `ramp_and_plateau` has to give the sum of d^2 exp(-2 beta E) over the distinct levels of a sample."""
    levels = spectrum.distinct_levels(SYK(n), spectrum.draw(SYK(n), jnp.arange(2000)))
    blocks, degeneracy = spectrum.sectors(n)
    edges = np.linspace(-0.1 * n, 0.1 * n, 801)
    density = np.histogram(levels, edges)[0] / (len(levels) * blocks * (edges[1] - edges[0]))
    energy = (edges[1:] + edges[:-1]) / 2
    for beta in (0.0, 1.0):
        late = ramp_and_plateau([1e7], beta, energy, density, spectrum.symmetry_class(n), blocks, degeneracy)[0]
        full = np.repeat(levels.reshape(len(levels), -1), degeneracy, axis=1)
        same = full[:, :, None] == full[:, None, :]
        exact = np.mean(np.sum(same * np.exp(-beta * (full[:, :, None] + full[:, None, :])), axis=(1, 2)))
        assert np.isclose(late, exact, rtol=2e-3)


def test_errors_and_bias():
    """Late times of random matrices are independent, so they show the bias of g_c and the size of its error."""
    size = 60
    levels = spectrum.random_matrix_levels("GUE", size, 2000, np.random.default_rng(5))
    times = jnp.linspace(1e4, 1e6, 500)
    result = form_factor(grouped(levels, jnp.zeros(1), times, 1, 40))
    pull = (result.connected[0] - 1 / size) / result.connected_error[0]
    assert abs(pull.mean()) < 0.2 and 0.9 < pull.std() < 1.15
    # With 4 samples, |<Z>|^2 alone has a bias of 1/4 of the plateau. It has to be removed.
    few = [
        form_factor(grouped(part, jnp.zeros(1), times, 1, 4)).connected[0].mean()
        for part in levels.reshape(-1, 4, size)
    ]
    assert abs(np.mean(few) * size - 1) < 0.01


def test_random_matrix_limits():
    """The slope at small tau is 2/beta for Dyson index beta, and every ensemble reaches 1."""
    for ensemble, beta in spectrum.DYSON.items():
        assert np.isclose(random_matrix_form_factor(1e-6, ensemble) / 1e-6, 2 / beta, rtol=1e-5)
        assert np.isclose(random_matrix_form_factor(1e4, ensemble), 1, rtol=1e-6)


@pytest.mark.parametrize("n", [8, 10, 12, 14])
def test_two_point(n):
    """Against the matrix exponentials, and the plateau against the pairs of equal energies in the full matrix."""
    model = SYK(n)
    couplings = spectrum.draw(model, [2])[0]
    elements = matrix_elements(model, couplings)
    values = two_point(elements, BETAS, TIMES)
    eye = jnp.eye(model.block_dim)
    h = [model.block(couplings, p) for p in (0, 1)]
    z = np.array([sum(np.trace(jax.scipy.linalg.expm(-b * x)).real for x in h) for b in BETAS])
    assert np.allclose(values[:, 0], z / 2)
    for k, t in [(1, 0.5), (2, 3.0)]:
        exact = np.zeros(3, complex)
        for p in (0, 1):
            forward, back = (jax.scipy.linalg.expm(s * 1j * t * h[x]) for s, x in [(1, 1 - p), (-1, p)])
            for i in range(n):
                up = model.apply_majorana(i, eye, p)
                down = model.apply_majorana(i, eye, 1 - p)
                # Tr over the block 1 - p of exp(-beta H) exp(iHt) psi exp(-iHt) psi
                exact += [jnp.trace(jax.scipy.linalg.expm(-b * h[1 - p]) @ forward @ up @ back @ down) for b in BETAS]
        assert np.allclose(values[:, k], exact / n)
    plateau = two_point_plateau(elements, BETAS)
    # Eq. 51 and Table 1 of arXiv:1611.04650: only N mod 8 = 2 has a plateau.
    assert (plateau.min() > 1e-3 * z.min()) == (n % 8 == 2)
    late = np.asarray(two_point(elements, BETAS, jnp.linspace(1e5, 1e6, 3000)))
    assert np.all(np.abs(late.mean(1) - plateau) < 5 * late.std(1) / np.sqrt(3000) + 1e-9)
