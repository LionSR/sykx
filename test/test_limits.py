"""Closed formulas against each other and against numbers printed in the papers."""

import numpy as np
import pytest

from sykx import chords, limits


def test_entropy():
    assert np.isclose(limits.zero_temperature_entropy(4), 0.2324, atol=5e-5)
    assert np.isclose(limits.zero_temperature_entropy(2), 0, atol=1e-9)
    q = 40
    assert np.isclose(limits.zero_temperature_entropy(q), np.log(2) / 2 - np.pi**2 / (4 * q**2), atol=4 / q**3)


def test_conformal_b():
    assert np.isclose(limits.conformal_b(4), (4 * np.pi) ** -0.25)


def test_large_q_at_strong_coupling():
    """Eq. 2.31 of arXiv:1604.07818: v = 1 - 2/x + 4/x^2 - (24 + pi^2)/(3 x^3)."""
    x = 200.0
    assert np.isclose(limits.large_q_v(x), 1 - 2 / x + 4 / x**2 - (24 + np.pi**2) / (3 * x**3), atol=1e-7)


@pytest.mark.parametrize("n", [6, 10, 16, 36])
def test_fourth_cumulant(n):
    """The fourth cumulant for q = 4, as printed in arXiv:1610.03816."""
    printed = -32 * (n - 4) * (n**2 - 11 * n + 36) / (n * (n - 1) * (n - 2) * (n - 3))
    assert np.isclose(chords.crossing(n, 4) - 1, printed)


@pytest.mark.parametrize("t", [0.0, 0.3, 0.8])
def test_chord_density(t):
    """The density has the moments of the transfer matrix."""
    assert np.isclose(chords.moment(4, t), 2 + t)
    assert np.isclose(chords.moment(6, t), 5 + 6 * t + 3 * t**2 + t**3)
    theta = (np.arange(400) + 0.5) * np.pi / 400
    energy, weight = chords.density(theta, t)
    for k in (0, 2, 4, 6):
        assert np.isclose(np.mean(energy**k * weight) * np.pi, chords.moment(k, t))


def test_chord_density_close_to_one():
    """For t close to 1 the energies in units of their standard deviation have a Gaussian density."""
    theta = (np.arange(4000) + 0.5) * np.pi / 4000
    energy, weight = chords.density(theta, 0.998, 20000)
    assert np.isclose(weight.mean() * np.pi, 1)
    assert np.isclose(np.mean(energy**4 * weight) * np.pi, 2.998)
    # The density in the energy, at E = 0, where dE/dtheta = 2/sqrt(1 - t).
    centre = chords.density(np.pi / 2, 0.998, 20000)[1]
    assert np.isclose(centre * np.sqrt(1 - 0.998) / 2, 1 / np.sqrt(2 * np.pi), rtol=1e-3)


def test_crossing_tends_to_the_double_scaled_value():
    errors = [abs(chords.crossing(4 * q**2, q) - np.exp(-0.5)) for q in (4, 8, 16)]
    assert errors[2] < 0.55 * errors[1] < 0.55 * 0.6 * errors[0]
