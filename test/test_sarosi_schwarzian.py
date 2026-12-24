r"""Section 4.6 of arXiv:1711.08482v6 (Eqs. 150 to 163): the action of the reparametrizations. J = 1.

Eqs. 150, 151, 156, 157 and 159 are definitions. They are used here to evaluate the action directly, without the
expansions of Eqs. 160 and 161, for the map to finite temperature $\phi = \tan(\pi\tau/\beta)$, where the Schwarzian
is the constant $2\pi^2/\beta^2$.
"""

from math import gamma

import jax
import jax.numpy as jnp
import numpy as np
import pytest
import reference
from scipy.integrate import quad

from sykx import large_n, limits


def cubic(t):
    return jnp.sinh(t) + 0.3 * t**2


def expansion_coefficient(q, tau, d):
    r"""The bracket of Eq. 160 divided by $S/q$, for `tau` and `tau - d`."""
    ours = limits.reparametrized_g(cubic, tau, tau - d, q) / limits.conformal_b(q) - d ** (-2 / q)
    return ours * d ** (2 / q - 2) * q / limits.schwarzian(cubic, tau - d / 2)


@pytest.fixture(scope="module", params=[4, 6])
def coefficient(request):
    with jax.enable_x64():
        a, b = (expansion_coefficient(request.param, 0.7, d) for d in (0.02, 0.01))
        return float((4 * b - a) / 3)


def test_schwarzian(compare):
    for beta, t in ((1.0, 0.2), (3.0, -0.4)):
        compare(limits.schwarzian(lambda s, k=np.pi / beta: jnp.tan(k * s), t), 2 * np.pi**2 / beta**2)
    compare(limits.schwarzian(lambda s: (2 * s + 1) / (s + 3), 0.5), 0, atol=1e-12)
    # f'''/f' - 3/2 (f''/f')^2 for f = s^3.
    compare(limits.schwarzian(lambda s: s**3, 0.8), -4 / 0.8**2)


def test_eq160_with_one_sixth(compare, coefficient):
    compare(coefficient, 1 / 6, rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="The coefficient of S in Eq. 160 is 1/(6q), not 1/(12q)")
def test_eq160_printed_coefficient(compare, coefficient):
    compare(coefficient, 1 / 12, rtol=1e-6)


@pytest.mark.parametrize("q", [4, 6])
def test_eq153_short_times(compare, q):
    """G is 1/2 at short times, and the slope there is of order J."""
    r = reference.solve(40.0, q)
    compare(r.g(0.0), 0.5)
    compare(large_n.solve(40.0, q=q).g[:3], 0.5, atol=1e-2)
    assert abs(r.g(1e-3) - 0.5) < 1e-3


def regularized_derivative(f, tau, eps):
    r"""Eqs. 154 and 155. $-\partial_{\tau'} \delta_\epsilon(\tau - \tau')$ is the derivative of $\delta_\epsilon$ at $\tau - \tau'$."""

    def integrand(a):  # a = tau - tau'; the derivative of delta_eps is odd
        return -np.exp(-a / eps) / (2 * eps**2) * (f(tau - a) - f(tau + a))

    return quad(integrand, 0, 40 * eps, epsabs=1e-13, epsrel=1e-12, limit=200, points=[eps, 5 * eps])[0]


def test_eq154_155_regularized_derivative(compare):
    """delta_eps has integral 1, and the regularized derivative tends to the derivative as eps^2."""
    compare(quad(lambda a: 2 * np.exp(-a / 0.1) / 0.2, 0, 4)[0], 1)
    errors = [regularized_derivative(np.sin, 0.4, eps) - np.cos(0.4) for eps in (0.1, 0.05)]
    compare(errors[1] / errors[0], 0.25, atol=0.01)


def inverse_applied(factor, eps=0.3, tau=0.35):
    r"""$\frac12 \mathrm{sgn} - \epsilon^2 c\, \delta'$ applied to the regularized derivative of a Gaussian, with c = `factor`.

    It gives the Gaussian back if this is the inverse. The derivative is known in closed form up to one integral:
    $\partial_\epsilon f$ solves $(1 - \epsilon^2 \partial^2) u = f'$.
    """

    def f(t):
        return np.exp(-(t**2))

    def u(t):
        return regularized_derivative(f, t, eps)

    half = (quad(u, -8, tau, epsabs=1e-10)[0] - quad(u, tau, 8, epsabs=1e-10)[0]) / 2
    h = 1e-2
    slope = (8 * (u(tau + h) - u(tau - h)) - (u(tau + 2 * h) - u(tau - 2 * h))) / (12 * h)
    return half - factor * eps**2 * slope, f(tau)


def test_inverse_after_eq155(compare):
    compare(*inverse_applied(1.0), rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="The inverse after Eq. 155 has a factor pi that should not be there")
def test_inverse_after_eq155_printed(compare):
    compare(*inverse_applied(np.pi), rtol=1e-6)


def eq158(phi, t1, t2, q):
    """Eq. 158 as printed, at times much farther apart than eps."""
    slope = jax.grad(phi)(t1) * jax.grad(phi)(t2)
    return float(jnp.sign(t1 - t2) * (slope / (phi(t1) - phi(t2)) ** 2) ** (1 / q))


def test_eq156_158_with_b(compare):
    """For phi = tau, Eq. 158 has to be Eq. 156, which is Eq. 121 at these times."""
    b = limits.conformal_b(4)
    compare(limits.reparametrized_g(lambda t: t, 1.3, 0.4, 4), b * 0.9 ** (-1 / 2))
    compare(limits.reparametrized_g(cubic, 1.3, 0.4, 4), b * eq158(cubic, 1.3, 0.4, 4))


@pytest.mark.xfail(strict=True, reason="Eq. 158 does not have the factor b of Eq. 156. Eq. 161 has it again")
def test_eq158_printed(compare):
    compare(limits.conformal_b(4) * 0.9 ** (-1 / 2), eq158(lambda t: t, 1.3, 0.4, 4))


def infrared_product(beta, omega, q=4):
    """Sigma^(-1) and G at one frequency, for the conformal solution at finite temperature."""

    def transform(power):
        x, w = np.polynomial.legendre.leggauss(200)
        top = (beta / 2) ** (1 / q)
        u = top * (x + 1) / 2
        values = q * u ** (q - 1) * np.sin(omega * u**q) * limits.conformal_g(u**q, beta, q) ** power
        return 2j * np.sum(w * values) * top / 2

    return 1 / transform(q - 1), transform(1)


def test_eq152_with_the_other_sign(compare):
    """In the first line of Eq. 152, Sigma^(-1) = -G in the infrared, by Eq. 118."""
    inverse, g = infrared_product(2.0, 3 * np.pi / 2)
    compare(inverse, -g, rtol=1e-8)


@pytest.mark.xfail(
    strict=True, reason="The second line of Eq. 152 uses Sigma^(-1) = +G; the line after Eq. 159 is right"
)
def test_eq152_printed_sign(compare):
    inverse, g = infrared_product(2.0, 3 * np.pi / 2)
    compare(inverse, g, rtol=1e-8)


def test_eq152_first_line(compare):
    """The change of -log det(d - Sigma)/2 at first order in the derivative is Tr[d Sigma^(-1)]/2."""
    rng = np.random.default_rng(0)
    a, b, d = (m - m.T for m in rng.normal(size=(3, 8, 8)))  # two self-energies and a derivative, all antisymmetric
    b = b * (np.linalg.det(a) / np.linalg.det(b)) ** (1 / 8)  # a change of time does not change det Sigma

    def change(t):
        return -np.linalg.slogdet(t * d - a)[1] / 2 + np.linalg.slogdet(t * d - b)[1] / 2

    t = 1e-4
    slope = (change(t) - change(-t)) / (2 * t)
    compare(slope, np.trace(d @ (np.linalg.inv(a) - np.linalg.inv(b))) / 2, rtol=1e-6)


def direct_action(q, eps, beta, ultraviolet):
    r"""The line after Eq. 159 per unit time, for $\phi = \tan(\pi\tau/\beta)$, without an expansion.

    sgn_eps is one of the two limits of Eq. 157: sgn, or $|a|^{2/q} \mathrm{sgn}(a)/(2b)$ at short times. The term with
    $\delta'$ does not contribute, because the rest vanishes as $a^2$.
    """
    b = limits.conformal_b(q)

    def integrand(a):
        change = (np.pi / (beta * np.sin(np.pi * a / beta))) ** (2 / q) - a ** (-2 / q)
        sign = a ** (2 / q) / (2 * b) if ultraviolet else 1.0
        return -np.exp(-a / eps) / (2 * eps**2) * b * change * sign

    # -d/d tau_2 delta_eps(tau_1 - tau_2) = delta_eps'(a), odd like G, so both signs of a give the same.
    return quad(integrand, 0, 40 * eps, epsabs=1e-15, epsrel=1e-11, points=[eps, 5 * eps])[0]


def printed_action(q, eps, beta, ultraviolet):
    """Eq. 162 per unit time."""
    size = eps if ultraviolet else limits.conformal_b(q) * gamma(3 - 2 / q) * eps ** (1 - 2 / q)
    return -size / (24 * q) * 2 * np.pi**2 / beta**2


@pytest.fixture(scope="module", params=[(4, True), (4, False), (6, True), (6, False)])
def action_ratio(request):
    q, ultraviolet = request.param
    beta = 1.0
    coarse, fine = (
        direct_action(q, eps, beta, ultraviolet) / printed_action(q, eps, beta, ultraviolet) for eps in (0.01, 0.005)
    )
    return (4 * fine - coarse) / 3


def test_eq161_162_with_one_sixth(compare, action_ratio):
    """Both limits have the printed dependence on q, b and eps, and twice the printed size, because of Eq. 160."""
    compare(action_ratio, 2, rtol=1e-4)


@pytest.mark.xfail(
    strict=True, reason="Eqs. 161 and 162 inherit the factor 1/12 of Eq. 160, so they are too small by 2"
)
def test_eq161_162_printed(compare, action_ratio):
    compare(action_ratio, 1, rtol=1e-4)


@pytest.mark.parametrize("q", [4, 6])
def test_eq163_scaling(compare, q):
    r"""An action $-(\alpha/J) \int S\,d\tau$ per fermion gives log Z/N the term $2\pi^2\alpha/(\beta J)$, and the entropy twice that.

    So the entropy above S_0 falls as 1/(beta J), with corrections of relative order 1/(beta J). alpha is positive.
    """
    betas = np.array([100.0, 200.0, 400.0, 800.0])
    excess = []
    for beta in betas:
        s = large_n.solve(beta, q=q, points=2**17)
        assert s.change < 1e-11
        excess.append(beta * float(s.entropy - limits.zero_temperature_entropy(q)))
    steps = np.diff(excess)
    assert np.all(np.array(excess) > 0)
    compare(steps[1:] / steps[:-1], 0.5, atol=0.1)  # beta (S - S_0) = c + d/beta
    assert abs(steps[-1]) < 0.02 * excess[-1]
