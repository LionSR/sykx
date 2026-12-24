r"""Sections 4.2 to 4.5 of arXiv:1711.08482v6 (Eqs. 96 to 149): the large-N equations, the conformal limit and large q.

The references are `reference.solve`, a solver of the same equations by another method, exact diagonalization, and
numerical integrals. Formulas for large q are compared with solutions at finite q. J = 1.
"""

from functools import cache
from itertools import combinations, pairwise
from math import factorial, gamma

import jax
import jax.numpy as jnp
import numpy as np
import pytest
import reference
from scipy.integrate import quad, solve_ivp

from sykx import SYK, large_n, limits
from sykx.conventions import curly_j, variance

solve_reference = cache(reference.solve)


def reference_energy(beta, q=4):
    """E/N from the slope of G at 0+: q E/N = G'(0+), by Eqs. 137 and 138."""
    return solve_reference(beta, q).slope(0) / q


def reference_log_z(beta, q=4, points=24):
    """log Z/N = log(2)/2 minus the integral of E/N over the inverse temperature."""
    x, w = np.polynomial.legendre.leggauss(points)
    return np.log(2) / 2 - beta / 2 * sum(w * [reference_energy(beta * (y + 1) / 2, q) for y in x])


def matsubara(f, omega, beta):
    r"""The integral of $e^{i\omega\tau} f(\tau)$ over [0, beta] for $f(\beta - \tau) = f(\tau)$: only the sine is left."""
    return 1j * 2 * quad(lambda t: np.sin(omega * t) * f(t), 0, beta / 2, epsabs=1e-12, epsrel=1e-12, limit=400)[0]


# Section 4.2: the two-point function


def ordered_pair(h, psi, beta, tau):
    """Eqs. 96 and 97 for one operator, written out: psi(tau) = e^(tau H) psi e^(-tau H), and time ordering."""
    energy, u = np.linalg.eigh(h)

    def e(t):
        return (u * np.exp(t * energy)) @ u.conj().T

    evolved = e(tau) @ psi @ e(-tau)
    product = evolved @ psi if tau > 0 else -psi @ evolved
    return np.trace(e(-beta) @ product).real / np.exp(-beta * energy).sum()


def operators(n):
    model, zero, eye = SYK(n), np.zeros((2 ** (n // 2 - 1),) * 2), jnp.eye(2 ** (n // 2 - 1))
    return [
        np.block([[zero, model.apply_majorana(i, eye, 1)], [model.apply_majorana(i, eye, 0), zero]]) for i in range(n)
    ]


def full(model, couplings):
    even, odd = (np.asarray(model.block(couplings, p)) for p in (0, 1))
    return np.block([[even, np.zeros_like(even)], [np.zeros_like(even), odd]])


def average_g(model, beta, fractions, samples, seed):
    """G(tau) from the energies and matrix elements, averaged over the couplings, with its standard error."""
    eye = jnp.eye(model.block_dim)
    psi = jnp.stack([model.apply_majorana(i, eye, 0) for i in range(model.n)])  # from the even to the odd block

    def one(key):
        couplings = model.sample(key)
        (even, u), (odd, v) = (jnp.linalg.eigh(model.block(couplings, p)) for p in (0, 1))
        weights = (jnp.abs(v.conj().T @ psi @ u) ** 2).sum(0) / model.n

        def g(t):
            return jnp.exp(-(beta - t) * odd) @ weights @ jnp.exp(-t * even) + jnp.exp(-t * odd) @ weights @ jnp.exp(
                -(beta - t) * even
            )

        z = jnp.exp(-beta * even).sum() + jnp.exp(-beta * odd).sum()
        size = jnp.mean(couplings**2) / variance(model.n, model.q) - 1
        return jnp.stack([g(f * beta) / z for f in fractions]), size

    values, size = jax.lax.map(one, jax.random.split(jax.random.key(seed), samples), batch_size=100)
    values, size = np.asarray(values), np.asarray(size)
    # The average of `size` is 0 exactly, so subtracting its share changes only the noise.
    slope = size @ (values - values.mean(0)) / (size @ size)
    values = values - size[:, None] * slope
    return values.mean(0), values.std(0) / np.sqrt(samples)


def test_eq96_two_point_function_by_definition(compare):
    """For one set of couplings: time ordering and evolution written out, against energies and matrix elements."""
    model, beta = SYK(8), 2.0
    ours, _ = average_g(model, beta, (0.25, 0.5), 1, seed=3)
    h = full(model, model.sample(jax.random.split(jax.random.key(3), 1)[0]))
    psi = operators(8)
    for f, value in zip((0.25, 0.5), ours, strict=True):
        compare(np.mean([ordered_pair(h, p, beta, f * beta) for p in psi]), value)
        compare(np.mean([ordered_pair(h, p, beta, -f * beta) for p in psi]), -value)


@pytest.mark.slow
def test_eq97_98_average_at_finite_n(compare):
    r"""The average of G over the couplings approaches the solution of the large-N equations.

    At finite N the self-energy is smaller by (1 - 1/N)(1 - 2/N)(1 - 3/N), so beta^2 is divided by this factor. The next
    order in beta contains the fourth cumulant of the energies, $-32 R_N/N$ (arXiv:1610.03816, tested in `test_limits`).
    So at high temperature the difference from infinite N is proportional to $1 - R_N$, which is 0.77, 0.69 and 0.61 here.
    """
    beta, fractions, sizes = 1.0, np.array([0.125, 0.25, 0.5]), np.array([8, 10, 12])
    r = (sizes - 4) * (sizes**2 - 11 * sizes + 36) / ((sizes - 1) * (sizes - 2) * (sizes - 3))
    values, errors = [], []
    for n, samples in zip(sizes, (20000, 10000, 4000), strict=True):
        b = beta / np.sqrt((1 - 1 / n) * (1 - 2 / n) * (1 - 3 / n))
        value, error = average_g(SYK(int(n)), b, fractions, samples, seed=int(n))
        values.append(value)
        errors.append(error)

    def ratios(b):
        s = large_n.solve(b)
        return (np.array(values) - np.interp(fractions * b, s.tau, s.g)) / (1 - r)[:, None]

    # A straight line in 1 - R_N gives G at infinite N within 2% of the effect of the interaction, 1/2 - G.
    s = large_n.solve(beta)
    exact = np.interp(fractions * beta, s.tau, s.g)
    compare(np.polyfit(1 - r, np.array(values), 1)[-1], exact, rtol=0, atol=0.02 * (0.5 - exact).max())
    assert np.max(np.array(errors) / (1 - r)[:, None] / np.abs(ratios(beta))) < 0.01
    assert np.all(np.ptp(ratios(beta), axis=0) < 0.06 * np.abs(ratios(beta)).mean(0))
    assert np.all(np.ptp(ratios(1.02 * beta), axis=0) > 0.06 * np.abs(ratios(1.02 * beta)).mean(0))  # it can fail


def test_eq99_100_free_fermions(compare):
    """Without couplings G = 1/2 for tau > 0. Its transform is -1/(i omega), here with a damping factor e^(-a |tau|)."""
    model = SYK(8)
    h = full(model, jnp.zeros(model.n_couplings))
    for tau in (0.3, 1.7, -0.4):
        compare(ordered_pair(h, operators(8)[3], 2.0, tau), np.sign(tau) / 2)
    compare(large_n.solve(1e-4).g, 0.5)
    for omega in (0.7, 3.0):

        def damped(a, omega=omega):
            return 1j * quad(lambda t: np.exp(-a * t), 0, np.inf, weight="sin", wvar=omega, epsabs=1e-12)[0]

        compare((4 * damped(1e-3) - damped(2e-3)) / 3, -1 / (1j * omega), rtol=1e-9)


@pytest.mark.parametrize("q", [2, 4, 6])
@pytest.mark.parametrize("beta", [1.0, 10.0, 40.0])
def test_eq105_to_107_solution(compare, q, beta):
    """The solution, energy and log Z of the library against the second solver."""
    s, r = large_n.solve(beta, q=q), solve_reference(beta, q)
    assert s.change < 1e-11 and r.change < 1e-12
    assert np.abs(s.g - r.g(s.tau)).max() < 1e-10
    compare(s.energy, reference_energy(beta, q), rtol=0, atol=1e-10)
    if beta <= 10:
        compare(s.log_z, reference_log_z(beta, q), rtol=0, atol=1e-10)
        compare(s.entropy, reference_log_z(beta, q) + beta * reference_energy(beta, q), rtol=0, atol=1e-10)


def kernels(beta, q, points):
    """The free G, and G and Sigma from the second solver, as matrices on a uniform grid (Eq. 102)."""
    tau = (np.arange(points) + 0.5) * beta / points
    d = tau[:, None] - tau
    r = solve_reference(beta, q)
    g = np.sign(d) * r.g(np.abs(d))
    sigma = np.sign(d) * r.g(np.abs(d)) ** (q - 1)
    return np.sign(d) / 2, g, sigma, beta / points


def test_eq102_to_104_ladder_of_self_energies(compare):
    """The partial sums of G0 + G0 Sigma G0 + ... tend to the solution, and G0 inverts the derivative."""
    errors = []
    for points in (200, 400):
        g0, g, sigma, step = kernels(3.0, 4, points)
        total, term, distance = g0, g0, []
        for _ in range(12):
            term = step**2 * g0 @ sigma @ term
            total = total + term
            distance.append(np.abs(total - g).max())
        assert distance[0] > 100 * distance[-1]
        closed = np.linalg.solve(np.eye(points) - step**2 * g0 @ sigma, g0)
        assert np.abs(total - closed).max() < 1e-9
        errors.append(distance[-1])
    assert errors[1] < 0.3 * errors[0] < 1e-4
    # Eq. 104: G0 applied to the derivative of an antiperiodic function f gives f back.
    beta, k = 3.0, np.pi / 3.0
    for t in (0.4, 1.1, 2.9):
        before, after = (quad(lambda s: -k * np.sin(k * s) / 2, *ends)[0] for ends in ((0, t), (t, beta)))
        compare(before - after, np.cos(k * t))


@pytest.mark.parametrize("q", [4, 6])
def test_eq117_frequency_form(compare, q):
    """1/G(omega) = -i omega - Sigma(omega), with both transforms from numerical integrals of the second solution."""
    beta = 10.0
    r = solve_reference(beta, q)
    for n in (0, 1, 5):
        omega = (2 * n + 1) * np.pi / beta
        g, sigma = matsubara(r.g, omega, beta), matsubara(lambda t: r.g(t) ** (q - 1), omega, beta)
        compare(1 / g, -1j * omega - sigma, rtol=1e-9)
        s = large_n.solve(beta, q=q)
        ours = np.mean(np.exp(1j * omega * s.tau) * s.g) * beta
        compare(ours, g, rtol=1e-5)


# Section 4.3: the path integral and the action


def test_eq108_path_integral_for_two_body_couplings(compare):
    """For q = 2 the path integral is a determinant. It gives Tr e^(-beta H) for one set of couplings."""
    n, beta = 8, 3.0
    model = SYK(n, 2)
    couplings = model.sample(jax.random.key(0))
    a = np.zeros((n, n))
    a[np.triu_indices(n, 1)] = couplings
    a = a - a.T
    # H = (i/2) sum_ij a_ij psi_i psi_j, so the exponent is -psi (d/dtau + i a) psi/2 and each frequency gives
    # det(1 - a/omega)^(1/2), relative to free fermions with Z = 2^(N/2).
    omega = (2 * np.arange(20000) + 1) * np.pi / beta
    e = np.abs(np.linalg.eigvals(a).imag)
    log_z = n / 2 * np.log(2) + np.sum(np.log1p((e[:, None] / omega) ** 2)) / 2
    log_z += np.sum(e**2) / 2 * beta**2 / (4 * np.pi**2 * omega.size)  # the frequencies above the last one
    compare(jax.scipy.special.logsumexp(-beta * model.levels(couplings)), log_z, rtol=0, atol=1e-8)


def test_eq109_110_average_over_the_couplings(compare):
    """For N = 4 there is one coupling, and its operator squares to 1/16. Eq. 110 is then exp(3 beta^2/(16 N^3))."""
    n, beta = 4, 5.0
    model = SYK(n)
    x, w = np.polynomial.hermite_e.hermegauss(60)
    z = [np.exp(-beta * model.levels(jnp.array([y * np.sqrt(variance(n))]))).sum() for y in x]
    compare(np.sum(w * z) / np.sqrt(2 * np.pi), 2 ** (n / 2) * np.exp(3 / n**3 * beta**2 / 16))


class Grassmann(dict):
    """A polynomial in anticommuting numbers: {set of generators as a bit mask: coefficient}."""

    def __mul__(self, other):
        out = Grassmann()
        for a, x in self.items():
            for b, y in other.items():
                if not a & b:
                    swaps = sum((a >> k + 1).bit_count() for k in range(b.bit_length()) if b >> k & 1)
                    out[a | b] = out.get(a | b, 0) + (-1) ** swaps * x * y
        return out


@pytest.mark.parametrize("q", [2, 4, 6])
def test_eq111_quartic_term(q):
    """The sum over products at two times is a power of sum_i psi_i(tau) psi_i(tau'). For q = 2 and 6 it needs i^q."""
    n = 6
    here, there = ([Grassmann({1 << (i + shift): 1}) for i in range(n)] for shift in (0, n))
    left = Grassmann()
    for term in combinations(range(n), q):
        product = Grassmann({0: 1})
        for factor in [here[i] for i in term] + [there[i] for i in term]:
            product = product * factor
        for mask, value in product.items():
            left[mask] = left.get(mask, 0) + (1j**q).real * value
    bilinear = Grassmann()
    for a, b in zip(here, there, strict=True):
        bilinear.update(a * b)
    power = Grassmann({0: 1})
    for _ in range(q):
        power = power * bilinear
    assert left == {mask: value / factorial(q) for mask, value in power.items()}


def lattice_action(g, sigma, step, q):
    """Eq. 116 on a grid, with an antiperiodic difference for the derivative. Its determinant is 2, as for Tr 1."""
    points = len(g)
    derivative = np.eye(points) - np.eye(points, k=-1)
    derivative[0, -1] = 1
    _, logdet = np.linalg.slogdet(derivative - step**2 * sigma)
    return -logdet / 2 + step**2 / 2 * np.sum(sigma * g - g**q / q), derivative


@pytest.mark.parametrize("q", [4, 6])
def test_eq112_to_116_135_action(compare, q):
    """-I at the solution is log Z/N, and the action is stationary there: (d - Sigma)^(-1) = G."""
    beta = 4.0
    r = solve_reference(beta, q)
    values, slopes = [], []
    for points in (200, 400, 800):
        step = beta / points
        d = (np.arange(points)[:, None] - np.arange(points)) * step
        g = np.sign(d) * r.g(np.abs(d))
        action, derivative = lattice_action(g, g ** (q - 1), step, q)
        inverse = np.linalg.inv(derivative - step**2 * g ** (q - 1))
        values.append(-action)
        slopes.append(np.abs(inverse - g)[d != 0].max())
    assert np.allclose(np.array(slopes[1:]) / slopes[:-1], 0.5, atol=0.02)  # first order in the step
    first = 2 * np.array(values[1:]) - values[:-1]
    compare(
        reference_log_z(beta, q), (4 * first[1] - first[0]) / 3, rtol=0, atol=1e-6
    )  # from the integral of the energy
    # The action is stationary: with the solution for another temperature, it changes by the square of the difference.
    changes = []
    for x in (0.1, 0.2):
        other = np.sign(d) * solve_reference((1 + x) * beta, q).g((1 + x) * np.abs(d))
        changes.append(-lattice_action(other, other ** (q - 1), step, q)[0] - values[-1])
    assert 3 < changes[1] / changes[0] < 5


# Section 4.4: the conformal limit


def sine_transform(power, omega):
    r"""$2i \int_0^\infty \sin(\omega\tau) \tau^{-power} d\tau$, the middle of Eq. 123, by numerical integration."""
    # Near 0 the integrand is omega tau^(1-power). Substitute tau = u^k to make it smooth there.
    k = 4 / (2 - power)
    near = quad(lambda u: k * u ** (k - 1 - k * power) * np.sin(omega * u**k), 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
    far = quad(lambda t: t**-power, 1, np.inf, weight="sin", wvar=omega, epsabs=1e-11, limlst=200)[0]
    return 2j * (near + far)


@pytest.mark.parametrize("d", [0.1, 0.25, 0.4, 0.75])
@pytest.mark.parametrize("omega", [0.6, 2.0])
def test_eq123_124_fourier_transform(compare, d, omega):
    printed = 2j * np.cos(np.pi * d) * gamma(1 - 2 * d) / omega ** (1 - 2 * d)
    middle = 2j * ((1j / omega) ** (1 - 2 * d) * gamma(1 - 2 * d)).imag
    compare(sine_transform(2 * d, omega), printed, rtol=1e-8)
    compare(sine_transform(2 * d, omega), middle, rtol=1e-8)


@pytest.mark.parametrize("q", [4, 6, 8])
def test_eq118_121_122_125_conformal_solution(compare, q):
    """G(omega) Sigma(omega) = -1 for Sigma = G^(q-1), if G decays with the power 2/q and has the coefficient b."""
    b = limits.conformal_b(q)
    for omega in (0.5, 3.0):
        g = b * sine_transform(2 / q, omega)
        sigma = b ** (q - 1) * sine_transform(2 - 2 / q, omega)
        compare(g * sigma, -1, rtol=1e-8)
    d = 0.8 / q  # another power gives a product that depends on omega
    wrong = [sine_transform(2 * d, w) * sine_transform(2 * d * (q - 1), w) for w in (0.5, 3.0)]
    assert not np.isclose(wrong[0], wrong[1], rtol=0.1)


def test_conformal_b_for_two_body_couplings(compare):
    """For q = 2 the bracket in Eq. 125 is 0 times infinity. The limit agrees with free fermions: G = 1/(pi tau)."""
    compare(limits.conformal_b(2), 1 / np.pi)
    tau = 1000.0
    compare(limits.q2_g(tau, 4 * tau) / limits.conformal_g(tau, 4 * tau, 2), 1, atol=1e-5)


@pytest.mark.parametrize("q", [4, 6])
def test_eq125_126_low_temperature(compare, q):
    """b and the form of G at finite temperature, from solutions at low temperature. The corrections fall as 1/beta."""
    x = np.array([0.1, 0.25, 0.5])
    ratios = []
    for beta in (200.0, 400.0, 800.0):
        s = large_n.solve(beta, q=q, points=2**16)
        assert s.change < 1e-11
        ratios.append(np.interp(x * beta, s.tau, s.g) * (beta * np.sin(np.pi * x) / np.pi) ** (2 / q))
    first = [2 * b - a for a, b in pairwise(ratios)]
    compare((4 * first[1] - first[0]) / 3, limits.conformal_b(q), rtol=0, atol=2e-5)
    assert np.all(np.abs(ratios[-1] / limits.conformal_b(q) - 1) > 1e-4)


def gauss(f, low, high, points=200):
    """Gauss-Legendre integral of a function of an array."""
    x, w = np.polynomial.legendre.leggauss(points)
    return (high - low) / 2 * np.sum(w * np.asarray(f(low + (high - low) * (x + 1) / 2)))


@pytest.mark.parametrize("q", [4, 6])
def test_eq126_solves_the_equations(compare, q):
    """The transforms over [0, beta] of G of Eq. 126 and of Sigma multiply to -1 at each frequency."""
    beta = 2.0

    def transform(omega, power):
        # tau = u^q makes the integrand smooth at 0.
        def f(u):
            return q * u ** (q - 1) * np.sin(omega * u**q) * limits.conformal_g(u**q, beta, q) ** power

        return 2j * gauss(f, 0, (beta / 2) ** (1 / q))

    for n in (0, 1, 3):
        omega = (2 * n + 1) * np.pi / beta
        compare(transform(omega, 1) * transform(omega, q - 1), -1, rtol=1e-9)


def bump(t):
    return t + 0.6 * jnp.tanh(t) + 0.3 * t**2 / (1 + t**2)


@pytest.mark.parametrize("q", [4, 6])
def test_eq119_120_reparametrization(compare, q):
    """For an increasing phi that is not a symmetry, the new G and Sigma still have (G Sigma)(tau, tau') = 0.

    This is for different times. The coefficient -1 of the delta function is tested for phi = tan(pi tau/beta), in
    `test_eq126_solves_the_equations`.

    The integral over tau'' is singular at tau, with the power -2/q, and at tau' = 0 it is a principal value of the power
    2/q - 2. tau' and phi(tau') are 0, so that small distances from it have no rounding error.
    """
    t, d, k = 1.3, 0.5, 2 * q
    transformed = jax.jit(jax.vmap(lambda a, b: limits.reparametrized_g(bump, a, b, q), in_axes=(0, 0)))

    def total(power):
        def product(s):
            s = jnp.asarray(s)
            sigma = transformed(s, jnp.zeros_like(s))
            return np.asarray(transformed(jnp.full_like(s, t), s) * jnp.sign(sigma) * jnp.abs(sigma) ** power)

        def pair(x):
            return product(x) + product(-x)

        def near(f, power, cut):
            """The integral of f from 0 to d, where f is a power of x below the cut."""
            above = gauss(lambda u: k * u ** (k - 1) * f(u**k), cut ** (1 / k), d ** (1 / k))
            return cut / (1 + power) * f(np.array([cut]))[0] + above

        pieces = [
            near(pair, 2 / q - 1, 1e-14),
            near(lambda x: product(t + x), -2 / q, 1e-11),
            near(lambda x: product(t - x), -2 / q, 1e-11),
            gauss(product, d, t - d),
            gauss(lambda u: product(t + d - 1 + 1 / u) / u**2, 0, 1),
            gauss(lambda u: product(-d + 1 - 1 / u) / u**2, 0, 1),
        ]
        return sum(pieces), sum(map(abs, pieces))

    value, size = total(q - 1)
    compare(value / size, 0, atol=1e-6)
    value, size = total(q - 1.1)  # with another dimension of Sigma the integral does not vanish
    assert abs(value) > 1e-3 * size


# Section 4.5: large q


def extrapolate(values, qs):
    """The limit of infinite q of a function a + b/q + c/q^2."""
    return np.linalg.solve(np.vander(1 / np.array(qs, float), 3), np.array(values))[-1]


QS = (32, 64, 128)


@cache
def at_large_q(beta_curly_j, q):
    with jax.enable_x64():
        s = large_n.solve(beta_curly_j / curly_j(q), q=q)
        assert s.change < 1e-11
        return s


@pytest.mark.parametrize("x", [2.0, 10.0])
def test_eq128_129_134_large_q(compare, x):
    """q (2G - 1) and q Sigma/curly_J^2 at q = 32, 64 and 128, extrapolated, against g(tau) and e^g(tau)."""
    f = np.array([0.02, 0.1, 0.3, 0.5])
    g, sigma = [], []
    for q in QS:
        s = at_large_q(x, q)
        value = np.interp(f * x / curly_j(q), s.tau, s.g)
        g.append((q - 1) * np.log(2 * value))
        sigma.append(value ** (q - 1) * q / curly_j(q) ** 2)
    v = limits.large_q_v(x)
    printed = 2 * np.log(np.cos(np.pi * v / 2) / np.cos(np.pi * v * (0.5 - f)))
    compare(extrapolate(g, QS), printed, rtol=0, atol=2e-4 * np.abs(printed).max())
    compare(extrapolate(sigma, QS), np.exp(printed), rtol=0, atol=2e-4)
    assert np.allclose(q * (2 * limits.large_q_g(f, x, q) - 1), printed)  # the library has the printed formula


def test_eq130_expansion_of_the_inverse(compare):
    """1/G(omega) from the solutions against Eq. 130. The error falls as 1/q^2."""
    x, errors = 4.0, []
    for q in (32, 64):
        s, beta = at_large_q(x, q), x / curly_j(q)
        omega = 3 * np.pi / beta
        transform = matsubara(lambda t, q=q, beta=beta: q * (2 * limits.large_q_g(t / beta, x, q) - 1), omega, beta)
        ours = np.mean(np.exp(1j * omega * s.tau) * (s.g - 0.5)) * beta - 1 / (1j * omega)  # the constant is exact
        errors.append(abs(ours * -1j * omega * (1 + 1j * omega / (2 * q) * transform) - 1))
    compare(errors[1] / errors[0], 1 / 4, atol=0.05)


def test_eq131_to_134_differential_equation(compare):
    """Liouville's equation, integrated numerically from tau = 0 with the slope of Eq. 134, returns to 0 at beta."""
    beta, cj = 3.0, 1.7
    v = limits.large_q_v(beta * cj)
    slope = -2 * np.pi * v / beta * np.tan(np.pi * v / 2)
    path = solve_ivp(
        lambda t, y: [y[1], 2 * cj**2 * np.exp(y[0])], (0, beta), [0, slope], rtol=1e-11, atol=1e-11, dense_output=True
    )
    tau = np.linspace(0, beta, 7)
    printed = 2 * np.log(np.cos(np.pi * v / 2) / np.cos(np.pi * v * (0.5 - tau / beta)))
    compare(path.sol(tau)[0], printed, atol=1e-8)
    # Eq. 133, with c = pi v/beta and c tau_0 = pi (1 - v)/2.
    c = np.pi * v / beta
    compare(np.exp(path.sol(tau)[0]), (c / cj / np.sin(c * tau + np.pi * (1 - v) / 2)) ** 2, atol=1e-7)
    # Eq. 131 at a Matsubara frequency: Sigma = curly_J^2 e^g/q.
    omega = 5 * np.pi / beta
    left = matsubara(lambda t: cj**2 * np.exp(path.sol(t)[0]), omega, beta)
    compare(left, -(omega**2) / 2 * matsubara(lambda t: path.sol(t)[0], omega, beta), rtol=1e-6)


def test_eq133_general_solution(compare):
    """Eq. 133 with any c and tau_0 solves Eq. 132, which is g'' = 2 curly_J^2 e^g for tau > 0."""
    c, shift, cj = 0.8, 0.45, 1.3
    assert np.isclose(curly_j(6), np.sqrt(6) / 2 ** (5 / 2))

    def g(t):
        return jnp.log(c**2 / cj**2 / jnp.sin(c * (t + shift)) ** 2)

    for t in (0.1, 0.9, 2.2):
        compare(jax.grad(jax.grad(g))(t), 2 * cj**2 * jnp.exp(g(t)))


@pytest.mark.parametrize("q", [4, 6])
def test_eq136_to_138_energy(compare, q):
    """J d/dJ of log Z is minus beta times the energy. The energy is the integral of G^q and the slope of G at 0."""
    beta, d = 6.0, 1e-2
    r, s = solve_reference(beta, q), large_n.solve(beta, q=q)
    integral = r.integral(lambda t, g: g**q)
    log_z = [large_n.solve(beta * (1 + e), q=q).log_z for e in (-2 * d, -d, d, 2 * d)]
    derivative = (8 * (log_z[2] - log_z[1]) - (log_z[3] - log_z[0])) / (12 * d)
    compare(derivative, beta / q * integral, rtol=1e-6)
    # Eq. 137, with the slope from the values of the library next to tau = 0.
    t, g = np.append(0, s.tau[:6]), np.append(0.5, s.g[:6])
    compare(np.polyfit(t / beta, g, 4)[-2] / beta, -integral, rtol=1e-5)


@pytest.mark.parametrize("n, q", [(8, 4), (10, 4), (10, 6), (8, 2)])
def test_eq138_commutator(compare, n, q):
    """The sum of [H, psi_i] psi_i is q H, for one set of couplings. It gives the slope of G at 0."""
    model = SYK(n, q)
    couplings = model.sample(jax.random.key(1))
    eye = jnp.eye(model.block_dim)
    h = [model.block(couplings, p) for p in (0, 1)]
    psi = [[model.apply_majorana(i, eye, p) for p in (0, 1)] for i in range(n)]
    total = sum(h[0] @ a[1] @ a[0] - a[1] @ h[1] @ a[0] for a in psi)
    compare(total, q * h[0])


@pytest.mark.parametrize("x", [2.0, 10.0])
def test_eq139_to_143_thermodynamics_at_large_q(compare, x):
    """Energy, log Z and entropy at q = 32, 64 and 128, extrapolated, against the printed formulas."""
    y = np.pi * limits.large_q_v(x)
    energy, log_z, entropy = [], [], []
    for q in QS:
        s, beta = at_large_q(x, q), x / curly_j(q)
        energy.append(q**2 * beta * s.energy)  # q beta G'(0) by Eq. 138
        log_z.append(q**2 * (s.log_z - np.log(2) / 2))
        entropy.append(q**2 * (s.entropy - np.log(2) / 2))
        # The library has the printed formulas.
        assert np.isclose(limits.large_q_log_z(x, q), np.log(2) / 2 + y * (np.tan(y / 2) - y / 4) / q**2)
        assert np.isclose(limits.large_q_entropy(x, q), np.log(2) / 2 - (y / (2 * q)) ** 2)
    scale = y * np.tan(y / 2)
    compare(extrapolate(energy, QS), -y * np.tan(y / 2), rtol=0, atol=3e-4 * scale)
    compare(extrapolate(log_z, QS), y * (np.tan(y / 2) - y / 4), rtol=0, atol=3e-4 * scale)
    compare(extrapolate(entropy, QS), -(y**2) / 4, rtol=0, atol=3e-4 * scale)


def test_eq140_141_derivatives(compare):
    """Finite differences in beta J against the formulas in v."""
    for x in (0.5, 3.0, 30.0):
        d, v = 1e-4 * x, limits.large_q_v(x)
        y = np.pi * v
        slope = x * (limits.large_q_v(x + d) - limits.large_q_v(x - d)) / (2 * d)
        compare(slope, v / (1 + y / 2 * np.tan(y / 2)), rtol=1e-6)
        slope = x * (limits.large_q_log_z(x + d, 10) - limits.large_q_log_z(x - d, 10)) / (2 * d)
        compare(slope, y / 100 * np.tan(y / 2), rtol=1e-6)


def test_eq144_strong_coupling(compare):
    """The remainder of the expansion of log Z falls as 1/(beta curly_J)^2, and each term is needed."""
    x = np.array([100.0, 200.0, 400.0])
    exact = np.array([limits.large_q_log_z(b, 1) - np.log(2) / 2 for b in x])
    rest = exact - (x - np.pi**2 / 4 + np.pi**2 / (2 * x))
    compare(rest[1:] / rest[:-1], 0.25, atol=0.01)


def derivative_in_q(f, q, d=0.02):
    return (8 * (f(q + d) - f(q - d)) - (f(q + 2 * d) - f(q - 2 * d))) / (12 * d)


@pytest.fixture(scope="module")
def q_slope():
    """The derivative of log Z/N with respect to q at q = 4 and beta = 5, and the integral in Eq. 145."""
    beta, q = 5.0, 4
    with jax.enable_x64():
        left = derivative_in_q(lambda p: float(large_n.solve(beta, q=p).log_z), q)
    integral = solve_reference(beta, q).integral(lambda t, g: (np.log(g) - 1 / q) * g**q)
    return left, beta / (2 * q) * integral


def test_eq145_with_the_other_sign(compare, q_slope):
    left, right = q_slope
    compare(left, right, rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="The right side of Eq. 145 has the wrong overall sign")
def test_eq145_printed_sign(compare, q_slope):
    left, right = q_slope
    compare(left, -right, rtol=1e-6)


def finite_part(cut, q=4, beta=7.0):
    """The integral of Eq. 147 with a cutoff, minus the first term of its expansion."""
    b = limits.conformal_b(q)

    def integrand(t):
        return (np.log(b * (np.pi / (beta * np.sin(t))) ** (2 / q)) - 1 / q) / np.sin(t) ** 2

    value = 2 * quad(integrand, cut, np.pi / 2, epsabs=1e-11, epsrel=1e-12, limit=500)[0]
    return value - 2 * (-3 + q * np.log(b) - 2 * np.log(cut) + 2 * np.log(np.pi / beta)) / (q * cut)


def test_eq147_expansion(compare):
    """The bracket in the second line of Eq. 147. The rest falls with the cutoff."""
    compare(finite_part(1e-3), 2 * np.pi / 4, atol=1e-2)
    assert abs(finite_part(1e-3) - np.pi / 2) < 0.2 * abs(finite_part(1e-2) - np.pi / 2)


@cache
def residual_entropy(q):
    """S_0/N from solutions at low temperature, extrapolated in the temperature."""
    betas = np.array([100.0, 200.0, 400.0])
    with jax.enable_x64():
        solutions = [large_n.solve(b, q=q, points=2**16) for b in betas]
        assert all(s.change < 2e-11 for s in solutions)
    return np.polyfit(1 / betas, [float(s.entropy) for s in solutions], 2)[-1]


@pytest.mark.parametrize("q", [3.5, 4, 5, 6, 8])
def test_eq149_residual_entropy(compare, q):
    compare(residual_entropy(q), limits.zero_temperature_entropy(q), rtol=0, atol=2e-5)


@cache
def slope_of_residual_entropy():
    return derivative_in_q(residual_entropy, 4, 0.1)


def eq146_finite_part():
    """The prefactor of Eqs. 146 and 147, without its sign, times the part of the integral without the cutoff."""
    return np.pi * limits.conformal_b(4) ** 4 / (2 * 4) * finite_part(1e-4)


def test_eq146_147_with_the_other_sign(compare):
    compare(slope_of_residual_entropy(), eq146_finite_part(), rtol=2e-3)


@pytest.mark.xfail(strict=True, reason="Eqs. 146 and 147 have the overall sign of Eq. 145, which is wrong")
def test_eq146_147_printed_sign(compare):
    compare(slope_of_residual_entropy(), -eq146_finite_part(), rtol=2e-3)


def test_eq148_with_the_other_sign(compare):
    compare(slope_of_residual_entropy(), np.pi**2 * limits.conformal_b(4) ** 4 / 4**2, rtol=2e-3)


@pytest.mark.xfail(
    strict=True, reason="The right side of Eq. 148 has the wrong sign: S_0 grows with q, as Eq. 149 says"
)
def test_eq148_printed_sign(compare):
    compare(slope_of_residual_entropy(), -(np.pi**2) * limits.conformal_b(4) ** 4 / 4**2, rtol=2e-3)
