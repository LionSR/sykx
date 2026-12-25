r"""Sections 4.7 and 4.8 of arXiv:1711.08482v6 (Eqs. 164 to 194): the four-point function and the bulk. J = 1.

The notes refer to arXiv:1604.07818 (called MS here) for the weights in Eq. 183. `spectral_sum` uses those weights, and
`test_eq175_182_completeness` checks them: without the factor 1/(1 - k) the sum has to give the ladder without rungs.
"""

import jax
import jax.numpy as jnp
import numpy as np
import pytest
import reference
from scipy.integrate import quad
from scipy.special import gamma, iv, loggamma

from sykx import SYK, four_point, limits
from sykx.four_point import block, dimensions, kernel_eigenvalue


def cross_ratio(t1, t2, t3, t4):
    return (t1 - t2) * (t3 - t4) / ((t1 - t3) * (t2 - t4))


def printed_cross_ratio(t1, t2, t3, t4):
    return (t1 - t2) * (t2 - t4) / ((t1 - t3) * (t2 - t4))


def zero_rungs(z, q):
    """The ladder without rungs divided by G G, for 0 < z < 1: -G13 G24 + G14 G23 with conformal G (MS, Eq. 3.80)."""
    return -(z ** (2 / q)) + (z / (1 - z)) ** (2 / q)


# Eqs. 164 to 167: the four-point function


@pytest.mark.parametrize("h", [2.0, 3.7735, 5.2])
def test_eq164_block(compare, h):
    """The block solves the Casimir equation z^2 (1 - z) f'' - z^2 f' = h (h - 1) f, and starts as z^h."""
    z, d = 0.4, 1e-3
    f = [block(h, z + k * d) for k in (-2, -1, 0, 1, 2)]
    first = (8 * (f[3] - f[1]) - (f[4] - f[0])) / (12 * d)
    second = (16 * (f[3] + f[1]) - (f[4] + f[0]) - 30 * f[2]) / (12 * d**2)
    compare(z**2 * (1 - z) * second - z**2 * first, h * (h - 1) * f[2], rtol=1e-7)
    compare(block(h, 1e-6) * 1e6**h, 1, rtol=1e-5)


def expand_in_blocks(values, z, h):
    """Coefficients of a fit by blocks and the largest relative error of the fit."""
    basis = block(np.asarray(h), z[:, None]) / values[:, None]
    c = np.linalg.lstsq(basis, np.ones(z.size), rcond=None)[0]
    return c, np.abs(basis @ c - 1).max()


@pytest.mark.parametrize("q", [4, 6])
def test_eq164_free_fermions(compare, q):
    """Without interactions the operators have the dimensions 2/q + 1 + 2m, with positive squares of coefficients."""
    z = 0.25 * (1 - np.cos(np.pi * (np.arange(40) + 0.5) / 40)) + 0.01
    h = 2 / q + 1 + 2 * np.arange(8)
    c, error = expand_in_blocks(zero_rungs(z, q), z, h)
    compare(error, 0, atol=1e-6)
    assert np.all(c[:4] > 0)
    assert expand_in_blocks(zero_rungs(z, q), z, h + 0.3)[1] > 1e-3


def moebius_change(ratio):
    """The change of a function of four times under a projective map."""
    t = np.array([2.0, 1.3, 0.4, 0.1])
    return ratio(*((2 * t + 1) / (t + 3))) - ratio(*t)


def test_eq165_with_tau34(compare):
    compare(0, moebius_change(cross_ratio), atol=1e-14)


@pytest.mark.xfail(strict=True, reason="The numerator of Eq. 165 is tau_12 tau_34. As printed, tau_24 cancels")
def test_eq165_printed(compare):
    compare(0, moebius_change(printed_cross_ratio), atol=1e-14)


def correlators_by_definition(n, couplings, beta, times):
    """The four-point function from matrices for each pair of fermions, with evolution and time ordering written out."""
    model = SYK(n)
    eye, zero = jnp.eye(model.block_dim), np.zeros((model.block_dim,) * 2)
    psi = [
        np.block([[zero, model.apply_majorana(i, eye, 1)], [model.apply_majorana(i, eye, 0), zero]]) for i in range(n)
    ]
    even, odd = (np.asarray(model.block(couplings, p)) for p in (0, 1))
    energy, u = np.linalg.eigh(np.block([[even, zero], [zero, odd]]))

    def evolved(op, t):
        return (u * np.exp(t * energy)) @ u.conj().T @ op @ (u * np.exp(-t * energy)) @ u.conj().T

    order = np.argsort(times)[::-1]
    sign = round(np.linalg.det(np.eye(4)[order]))
    rho = (u * np.exp(-beta * energy)) @ u.conj().T / np.exp(-beta * energy).sum()
    total = 0
    for a in psi:
        for b in psi:
            ops = [evolved(op, t * beta) for op, t in zip((a, a, b, b), times, strict=True)]
            total += sign * np.trace(np.linalg.multi_dot([rho, *(ops[k] for k in order)])).real
    return total / n**2


@pytest.mark.parametrize("times", [(0.8, 0.5, 0.2, 0.05), (0.8, 0.2, 0.5, 0.05)])
def test_eq166_by_definition(compare, times):
    model = SYK(6)
    couplings = model.sample(jax.random.key(0))
    ours = four_point.thermal_average(model, couplings, 3.0, times)
    compare(ours[0], correlators_by_definition(6, couplings, 3.0, times), rtol=1e-9)
    with pytest.raises(ValueError):
        four_point.thermal_average(model, couplings, 3.0, (0.2, 0.5, 0.8, 0.0))


@pytest.mark.slow
@pytest.mark.parametrize("times", [(0.75, 0.5, 0.25, 0.0), (0.75, 0.25, 0.5, 0.0)])
def test_eq166_167_173_ladder_at_finite_n(compare, times):
    r"""N times the connected average at N = 8, 10 and 12 approaches the sum of ladders, for both orders of the times.

    As in `test_eq97_98_average_at_finite_n`, beta absorbs the size of the self-energy at finite N, and at high temperature
    the difference from infinite N is proportional to 1 - R_N, up to higher orders in beta. A straight line in 1 - R_N
    has to give the contribution of the rungs, the sum of ladders minus its first term, within 10%.
    """
    beta, sizes = 1.0, np.array([8, 10, 12])
    r = (sizes - 4) * (sizes**2 - 11 * sizes + 36) / ((sizes - 1) * (sizes - 2) * (sizes - 3))
    values = []
    for n, samples in zip(sizes, (20000, 10000, 4000), strict=True):
        model, b = SYK(int(n)), beta / np.sqrt((1 - 1 / n) * (1 - 2 / n) * (1 - 3 / n))
        keys = jax.random.split(jax.random.key(int(n)), samples)
        four, g12, g34 = jax.lax.map(
            lambda key, model=model, b=b: four_point.thermal_average(model, model.sample(key), b, times),
            keys,
            batch_size=50,
        ).mean(0)
        values.append(n * (four - g12 * g34))
    grids = [four_point.ladder(beta, tau3=int(times[2] * n), points=n) for n in (64, 128)]
    f, first = (
        [getattr(x, name)[int(times[0] * n), int(times[1] * n)] for x, n in zip(grids, (64, 128), strict=True)]
        for name in ("f", "first")
    )

    ladder = (4 * f[1] - f[0]) / 3
    extrapolated = np.polyfit(1 - r, np.array(values), 1)[-1]
    compare(extrapolated, ladder, rtol=0, atol=0.1 * abs(ladder - first[1]))


# Eqs. 168 to 176: the kernel


def lattice(beta, q, points):
    """G on a grid, with the mean of both sides where it jumps, from the second solver."""
    r = reference.solve(beta, q)
    d = (np.arange(points)[:, None] - np.arange(points)) * beta / points
    return np.sign(d) * r.g(np.abs(d)), r.g(np.abs(d)), beta / points


def action_change(e, g, sigma, change, step, q):
    r"""Eq. 116 for $G + e\,G\sigma G$ and $\Sigma + e\sigma$, minus its value at the solution for the determinant.

    With $\partial_\tau - \Sigma = G^{-1}$ the determinant is $\det(1 - e\,G\sigma)$ times that of the solution.
    """
    _, logdet = np.linalg.slogdet(np.eye(len(g)) - e * step**2 * g @ sigma)
    new = g + e * change
    return -logdet / 2 + step**2 / 2 * np.sum((g ** (q - 1) + e * sigma) * new - np.abs(new) ** q / q)


@pytest.mark.parametrize("q", [4, 6])
def test_eq168_170_171_quadratic_action(compare, q):
    r"""The second variation of the action, from the determinant, against Eqs. 170 and 171.

    For a change $\sigma$ of $\Sigma$, the action at fixed G is stationary if G changes by $G \sigma G$. In terms of
    $g = |G|^{(q-2)/2} \delta G$ (Eq. 168) this is $\tilde K^{-1} g = |G|^{(2-q)/2} \sigma/(q-1)$.
    """
    beta, errors = 3.0, []
    for points in (100, 200):
        g, size, step = lattice(beta, q, points)
        t = np.arange(points) * step
        sigma = np.sin(np.pi * (t[:, None] - t) / beta) * (1 + 0.5 * np.cos(2 * np.pi * (t[:, None] + t) / beta))
        change = step**2 * g @ sigma @ g
        e = 1e-3
        plus, zero, minus = (action_change(x, g, sigma, change, step, q) for x in (e, 0, -e))
        fluctuation = size ** ((q - 2) / 2) * change
        inverse = size ** ((2 - q) / 2) * sigma / (q - 1)
        printed = (q - 1) / 4 * step**2 * np.sum(fluctuation * (inverse - fluctuation))
        errors.append(abs((plus - 2 * zero + minus) / (2 * e**2) / printed - 1))
    compare(errors[1], 0, atol=1e-3)


def dense_kernel(beta, q, points):
    """Eq. 171 as a matrix on antisymmetric functions of (tau_1, tau_2) with tau_1 > tau_2, and G on the grid."""
    g, size, step = lattice(beta, q, points)
    first, second = np.tril_indices(points, -1)
    edge = size ** ((q - 2) / 2)
    pairs = g[np.ix_(first, first)] * g[np.ix_(second, second)] - g[np.ix_(first, second)] * g[np.ix_(second, first)]
    kernel = -(q - 1) * edge[first, second][:, None] * pairs * edge[first, second] * step**2
    return kernel, g, step, (first, second)


def test_eq172_to_176_ladder(compare):
    """Q^(-1) from the geometric series, from the inverse, and from the eigenvectors, against `ladder`."""
    beta, q, points = 6.0, 4, 24
    kernel, g, step, (first, second) = dense_kernel(beta, q, points)
    compare(kernel, kernel.T)
    one = np.eye(len(kernel))
    inverse = np.linalg.solve(one - kernel, kernel)
    total, power = kernel, kernel
    for _ in range(400):
        power = kernel @ power
        total = total + power
    compare(total, inverse)
    k, psi = np.linalg.eigh(kernel)
    assert k.max() < 1
    assert np.allclose(psi @ psi.T, one) and np.allclose((psi * (k / (1 - k))) @ psi.T, inverse)
    # F of `four_point` is 2 |G|^((2-q)/2) Q^(-1) |G|^((2-q)/2)/(q - 1) for an antisymmetric delta function.
    ours = four_point.ladder(beta, q, tau3=points // 3, points=points)
    column = np.flatnonzero((first == points // 3) & (second == 0))[0]
    edge = np.abs(g[first, second]) ** ((2 - q) / 2)
    f = edge * inverse[:, column] * edge[column] / (q - 1) / step**2
    compare(f, np.asarray(ours.f)[first, second], atol=1e-8)


def ladder_and_formula(power, q=4, beta=6.0, points=24):
    r"""F of Eq. 167 from `ladder`, and $\pm|G_{12}|^{power} |G_{34}|^{power}\, 2Q^{-1}/(q - 1)$, for both signs of both times.

    The sign is $\mathrm{sgn}(\tau_{12})\,\mathrm{sgn}(\tau_{34})$, and $Q^{-1}$ is antisymmetric in each pair of times.
    """
    kernel, g, step, (first, second) = dense_kernel(beta, q, points)
    third = points // 3
    column = np.flatnonzero((first == third) & (second == 0))[0]
    inverse = np.zeros_like(g)
    inverse[first, second] = np.linalg.solve(np.eye(len(kernel)) - kernel, kernel)[:, column] / (q - 1) / step**2
    inverse -= inverse.T
    off = ~np.eye(points, dtype=bool)
    size, sign = np.abs(g) + np.eye(points), np.where(off, np.sign(g), 1)  # the diagonal is not used
    # tau_3 = c and tau_4 = 0, for the index c = `third`.
    f = np.asarray(four_point.ladder(beta, q, tau3=third, points=points).f)
    ours = [f / (sign * size * g[third, 0])]
    formula = [sign * size**power * inverse * size[third, 0] ** power]
    # tau_3 = 0 and tau_4 = c: subtract c from all times. A fermion that leaves [0, beta) comes back with a minus sign.
    f = np.asarray(four_point.ladder(beta, q, tau3=points - third, points=points).f)
    index = np.arange(points) - third
    wrap = np.where(index < 0, -1, 1)
    f = -np.outer(wrap, wrap) * f[np.ix_(index % points, index % points)]
    ours.append(f / (sign * size * g[0, third]))
    formula.append(-sign * size**power * -inverse * size[0, third] ** power)
    return tuple(np.concatenate([x[off] for x in side]) for side in (ours, formula))


def test_eq169_172_with_the_exponent_q_over_2(compare):
    compare(*ladder_and_formula(-4 / 2), rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="The exponent of G in Eqs. 169 and 172 is -q/2, by Eq. 168, not -2/q")
def test_eq169_172_printed_exponent(compare):
    """The constant 2/(J^2 (q - 1)), which Eq. 172 leaves out, is included here."""
    compare(*ladder_and_formula(-2 / 4), rtol=1e-6)


@pytest.mark.parametrize("q", [4, 6])
def test_eq172_173_low_temperature(compare, q):
    """At low temperature the kernel has eigenvalues below -1. There the series of Eq. 173 diverges, and `ladder` does not."""
    beta, points = 20.0, 48
    kernel, g, step, (first, second) = dense_kernel(beta, q, points)
    k = np.linalg.eigvalsh(kernel)
    assert k[0] < -1.2 and k[-1] < 1
    column = np.flatnonzero((first == points // 3) & (second == 0))[0]
    edge = np.abs(g[first, second]) ** ((2 - q) / 2)
    inverse = np.linalg.solve(np.eye(len(kernel)) - kernel, kernel)[:, column]
    ours = four_point.ladder(beta, q, tau3=points // 3, points=points)
    assert ours.residual < 1e-10
    compare(np.asarray(ours.f)[first, second], edge * inverse * edge[column] / (q - 1) / step**2, rtol=0, atol=1e-7)


def test_thermal_average_at_low_temperature(compare):
    """N = 4 has two energies in each block, +-1 for the coupling 4. At beta = 1000 only the ground states are left.

    psi_i takes a ground state to an excited one, with the energy 2 above, so each product psi_i(t) psi_i(0) gives
    exp(-2 t)/2.
    """
    times = (0.8, 0.79, 0.78, 0.77)
    four, g12, g34 = four_point.thermal_average(SYK(4), jnp.array([4.0]), 1000.0, times)
    compare([four, g12, g34], [np.exp(-40) / 4, np.exp(-20) / 2, np.exp(-20) / 2], rtol=1e-8, atol=0)


def test_ladder_errors():
    with pytest.raises(ValueError):
        four_point.ladder(1.0, tau3=0)
    with pytest.raises(RuntimeError, match="did not converge"):
        four_point.ladder(20.0, tau3=16, max_steps=5)


def test_ladder_error_is_second_order(compare):
    values = [float(four_point.ladder(4.0, tau3=n // 4, points=n).f[3 * n // 4, n // 2]) for n in (32, 64, 128)]
    compare((values[2] - values[1]) / (values[1] - values[0]), 0.25, atol=0.02)


# Eqs. 177 to 182: the symmetry and the eigenvalues


def generator(p):
    """L_p of Eq. 177 acting on a function of (tau_1, tau_2)."""

    def apply(f):
        def weighted(t):
            return jnp.abs(t[0] - t[1]) * f(t)

        return lambda t: jax.grad(weighted)(t) @ t**p / jnp.abs(t[0] - t[1])

    return apply


def casimir(f):
    l0, l1, l2 = (generator(p) for p in (0, 1, 2))
    return lambda t: l1(l1(f))(t) - (l0(l2(f))(t) + l2(l0(f))(t)) / 2


def smooth(t):
    return jnp.sin(t[0]) * jnp.exp(0.3 * t[1]) + t[0] * t[1] ** 2


def three_point(h, t0=1.9):
    """The eigenfunction f of Eq. 180."""

    def f(t):
        d = jnp.abs
        return jnp.sign(t[0] - t[1]) * d(t0 - t[0]) ** -h * d(t0 - t[1]) ** -h * d(t[0] - t[1]) ** (h - 1)

    return f


def test_eq177_algebra(compare):
    t = jnp.array([0.7, -0.4])
    for p, q in ((0, 1), (0, 2), (1, 2)):
        a, b = generator(p), generator(q)
        compare(a(b(smooth))(t) - b(a(smooth))(t), (q - p) * generator(p + q - 1)(smooth)(t))


@pytest.mark.parametrize("h", [0.3, 2.0, 3.7])
def test_eq178_to_180_eigenfunctions(compare, h):
    f = three_point(h)
    for t in (jnp.array([0.7, -0.4]), jnp.array([2.5, 0.2])):
        compare(casimir(f)(t), h * (h - 1) * f(t))
    assert not np.isclose(casimir(smooth)(t), h * (h - 1) * smooth(t), rtol=0.01)


def conformal_kernel(t, q, power=None):
    """Eq. 171 with the conformal G. With another power of G it is not invariant."""
    d, power = 1 / q, 2 / q if power is None else power
    edges = jnp.abs((t[0] - t[1]) * (t[2] - t[3])) ** (-d * (q - 2))
    lines = [jnp.sign(x) * jnp.abs(x) ** -power for x in (t[0] - t[2], t[1] - t[3])]
    return -(q - 1) * limits.conformal_b(q) ** q * edges * lines[0] * lines[1]


@pytest.mark.parametrize("q", [4, 6])
def test_eq177_178_commute_with_the_kernel(compare, q):
    r"""The text after Eq. 177: the generators, and so C, commute with $\tilde K$.

    For the kernel as a function of four times this is $L_p^{(12)} \tilde K = (L_p^{(34)})^T \tilde K$, where the transpose is
    $-|\tau_{34}|\,(\partial_3 \tau_3^p + \partial_4 \tau_4^p)\,|\tau_{34}|^{-1}$.
    """
    x = jnp.array([0.7, -0.4, 1.6, 0.2])

    def sides(p, power=None):
        left = generator(p)(lambda t: conformal_kernel(jnp.concatenate([t, x[2:]]), q, power))(x[:2])

        def flux(t, k):
            return t[k] ** p * conformal_kernel(jnp.concatenate([x[:2], t]), q, power) / jnp.abs(t[0] - t[1])

        return left, -jnp.abs(x[2] - x[3]) * sum(jax.grad(flux)(x[2:], k)[k] for k in (0, 1))

    for p in (0, 1, 2):
        compare(*sides(p))
    assert not np.isclose(*sides(2, power=1.1 * 2 / q), rtol=1e-2)


def sine_transform(power):
    """The integral of 2 sin(t) t^power over t > 0, for -2 < power < 0, by numerical integration."""
    k = 4 / (2 + power)
    near = quad(lambda u: k * u ** (k - 1 + k * power) * np.sin(u**k), 1e-12, 1, epsabs=1e-13, epsrel=1e-13)[0]
    return 2 * (near + quad(lambda t: t**power, 1, np.inf, weight="sin", wvar=1.0, epsabs=1e-11, limlst=200)[0])


@pytest.mark.parametrize("q, h", [(4, 0.1), (4, 0.3), (4, 0.45), (6, 0.1), (6, 0.25), (8, 0.2)])
def test_eq181_kernel_eigenvalue(compare, q, h):
    """K on sgn |tau|^(h-1), with the two convolutions as products of numerical Fourier transforms.

    The integrals exist for 0 < h < 2/q. The transform of an odd function is i times `sine_transform`.
    """
    d = 1 / q
    convolved = -(sine_transform(-2 * d) ** 2) * sine_transform(h - 2 + 2 * d)  # i^2 from the two factors of G
    ours = (q - 1) * limits.conformal_b(q) ** q * convolved / sine_transform(h - 2 * d)
    compare(ours, kernel_eigenvalue(h, q), rtol=1e-7)


def test_eq181_printed_cases(compare):
    h = np.array([0.7, 1.2, 2.0, 3.3, 5.1, 0.5 + 0.8j, 0.5 + 6j])
    compare(kernel_eigenvalue(h, 4), -1.5 * np.tan(np.pi * (h - 0.5) / 2) / (h - 0.5))
    compare(kernel_eigenvalue(h, 2), -1)
    errors = [np.abs(kernel_eigenvalue(h, q) * h * (h - 1) / 2 - 1).max() for q in (1000, 2000)]
    assert np.isclose(errors[1] / errors[0], 0.5, atol=0.01)
    compare(kernel_eigenvalue(2.0, 6), 1)


def series(h, z):
    """2F1(h, h, 2h, z) for complex h."""
    total = term = np.ones_like(h, complex)
    for n in range(200):
        term = term * (h + n) ** 2 / ((2 * h + n) * (n + 1)) * z
        total = total + term
    return total


def weight(h, z):
    """(h - 1/2)/(pi tan(pi h/2)) Gamma(h)^2/Gamma(2h) z^h 2F1(h, h, 2h, z)."""
    h = np.asarray(h, complex)
    return (h - 0.5) / (np.pi * np.tan(np.pi * h / 2)) * np.exp(2 * loggamma(h) - loggamma(2 * h)) * z**h * series(h, z)


def spectral_sum(z, q, factor, first):
    r"""Eq. 183 with the weights of MS for 0 < z < 1: the integral over h = 1/2 + is and the sum over h = 2n, n >= first.

    The integrand oscillates without decay, so it is multiplied by a function that is 1 up to s of about 30.
    """
    x, w = np.polynomial.legendre.leggauss(3000)
    s = 60 * x
    h = 0.5 + 1j * s
    line = np.sum(60 * w * np.exp(-((s / 40) ** 8)) * weight(h, z) * factor(kernel_eigenvalue(h, q))) / (2 * np.pi)
    even = 2.0 * np.arange(first, 40)
    points = (2 * even - 1) / np.pi**2 * gamma(even) ** 2 / gamma(2 * even) * block(even, z)
    return (line.real + np.sum(points * factor(kernel_eigenvalue(even, q)))) / ((q - 1) * limits.conformal_b(q) ** q)


@pytest.mark.parametrize("q", [4, 6])
@pytest.mark.parametrize("z", [0.2, 0.5])
def test_eq175_182_183_completeness(compare, q, z):
    """With k instead of k/(1 - k), all h of Eq. 182 together give the ladder without rungs, and fail without h = 2."""
    compare(spectral_sum(z, q, lambda k: k, 1), zero_rungs(z, q), rtol=1e-6)
    assert not np.isclose(spectral_sum(z, q, lambda k: k, 2), zero_rungs(z, q), rtol=1e-2)


def residue(f, h, radius=0.05, points=64):
    e = radius * np.exp(2j * np.pi * np.arange(points) / points)
    return np.mean(f(h + e) * e)


def pole_at_two(z, q):
    """What the integral picks up at h = 2, where both 1/tan(pi h/2) and 1/(1 - k) have a pole."""

    def integrand(h):
        k = kernel_eigenvalue(h, q)
        return weight(h, z) * k / (1 - k)

    return -residue(integrand, 2.0).real / ((q - 1) * limits.conformal_b(q) ** q)


@pytest.fixture(scope="module", params=[(4, 0.2), (4, 0.5), (6, 0.2), (6, 0.5)])
def expansion(request):
    """Eq. 184 without h = 2, the sum of Eq. 186, and the term from the double pole."""
    q, z = request.param
    with jax.enable_x64():
        left = spectral_sum(z, q, lambda k: k / (1 - k), 2)
    return left, four_point.conformal_ladder(z, q), pole_at_two(z, q)


def test_eq184_to_186_with_the_double_pole(compare, expansion):
    left, right, pole = expansion
    compare(left, right + pole, rtol=1e-6)


@pytest.mark.xfail(strict=True, reason="Moving the contour from Eq. 184 to Eq. 186 also crosses a double pole at h = 2")
def test_eq184_to_186_printed(compare, expansion):
    left, right, _ = expansion
    compare(left, right, rtol=1e-2)


def test_eq186_low_temperature(compare):
    r"""The full sum of ladders at low temperature approaches Eq. 186, without the term from the double pole.

    For the order 1 > 2 > 3 > 4 the modes with h = 2 depend on tau_12 and tau_34, but not on the distance of the pairs. So
    the change of F with this distance, here at tau_12 = tau_34 = beta/4, is that of the sum over h_1, h_2, ... In
    arXiv:1604.07818 (Section 3.4) the double pole cancels against corrections to the modes with h = 2.
    """
    k = np.array([8, 7, 6, 5])  # tau_23 = (k - 4) beta/16
    z = np.sin(np.pi / 4) ** 2 / np.sin(np.pi * k / 16) ** 2

    def change(values):
        return values[1:] - values[0]

    def full(beta, n):
        s = four_point.ladder(beta, tau3=n // 4, points=n)
        assert s.residual < 1e-10
        second = k * n // 16
        return change(np.asarray(s.f[second + n // 4, second] / (s.g[second + n // 4, second] * s.g[n // 4, 0])))

    printed = change(four_point.conformal_ladder(z))
    ladders = [(4 * full(b, 8 * int(b)) - full(b, 4 * int(b))) / 3 for b in (32.0, 64.0, 128.0)]
    distance = [np.abs(x / printed - 1).max() for x in ladders]
    assert distance[1] < 0.6 * distance[0] and distance[2] < 0.6 * distance[1]
    compare(ladders[2], printed, rtol=0.1)
    with_the_pole = change(np.array([four_point.conformal_ladder(x) + pole_at_two(x, 4) for x in z]))
    assert np.all(with_the_pole > 3 * ladders[2])


@pytest.fixture(scope="module", params=[2, 3, 5])
def discrete_and_residue(request):
    """The term n of the sum in Eq. 183, and the residue of the integrand of Eq. 184 at h = 2n, for q = 4."""
    h, z = 2.0 * request.param, 0.3

    def integrand(h):  # the integral in Eq. 183 is over ds, so 1/(2 pi) belongs to alpha
        k = kernel_eigenvalue(h, 4)
        return weight(h, z) / (2 * np.pi) * k / (1 - k)

    k = kernel_eigenvalue(h, 4)
    term = (2 * h - 1) / np.pi**2 * gamma(h) ** 2 / gamma(2 * h) * block(h, z) * k / (1 - k)
    return term, residue(integrand, h).real


def test_eq184_with_two_pi(compare, discrete_and_residue):
    term, res = discrete_and_residue
    compare(term, 2 * np.pi * res, rtol=1e-8, atol=0)


@pytest.mark.xfail(
    strict=True, reason="With the integral over ds of Eq. 183, the residues in Eq. 184 need a factor 2 pi"
)
def test_eq184_printed(compare, discrete_and_residue):
    term, res = discrete_and_residue
    compare(term, res, rtol=1e-8, atol=0)


def test_eq185_dimensions(compare):
    """h_1 for q = 4 is 3.7735 in MS (after Eq. 3.120). For large q the dimensions tend to 1 + 2m."""
    h = dimensions(6)
    compare(-1.5 * np.tan(np.pi * (h - 0.5) / 2) / (h - 0.5), 1)
    compare(h[0], 3.7735, rtol=0, atol=1e-4)
    assert np.all((h > 2 / 4 + 1 + 2 * np.arange(1, 7)) & (h < 2 / 4 + 2 + 2 * np.arange(1, 7)))
    assert np.allclose(dimensions(3, 1000), [3, 5, 7], atol=0.01)


def test_kernel_slope_and_many_terms(compare):
    """The slope at a zero of k_c, from the tangent in Eq. 181, and against differences. Many terms do not overflow."""
    compare(four_point.kernel_slope(2.5), -3 * np.pi / 8)
    for q in (4, 6):
        for h in (0.7, 2.0, 3 - 2 / q, 3.7, 7 - 2 / q, 9.1):
            d = 1e-4
            values = [kernel_eigenvalue(h + k * d, q) for k in (-2, -1, 1, 2)]
            difference = (8 * (values[2] - values[1]) - (values[3] - values[0])) / (12 * d)
            compare(difference, four_point.kernel_slope(h, q), rtol=1e-6)
    compare(four_point.conformal_ladder(0.5, terms=80), four_point.conformal_ladder(0.5, terms=40), rtol=1e-12, atol=0)


def test_eq187_large_dimensions(compare):
    """The shift of h_m for q = 4 is 3/(2 pi m) up to 1/m^2."""
    m = np.arange(1, 81)
    shift = dimensions(80) - (2 / 4 + 1 + 2 * m)
    error = shift * 2 * np.pi * m / 3 - 1
    assert abs(error[-1]) < 0.01
    compare(error[79] / error[39], 0.5, atol=0.02)


# Section 4.8: the operators and the bulk


@pytest.mark.parametrize("n", range(1, 9))
def test_eq188_one_primary_for_odd_derivatives(n):
    r"""The combinations of $\sum_i \partial^a \psi_i \partial^b \psi_i$ with a + b = n that are primary: one for odd n.

    The generator of special conformal maps takes $\partial^a\psi$ to $a(a - 1 + 2\Delta)\,\partial^{a-1}\psi$. The fermions
    anticommute, so only a < b counts. Then the dimension is $2\Delta + n$, which is $2\Delta + 1 + 2m$ for n = 2m + 1.
    """
    d = 1 / 4
    pairs = [(a, n - a) for a in range(n + 1) if a < n - a]
    lower = [(a, n - 1 - a) for a in range(n) if a < n - 1 - a]
    matrix = np.zeros((len(lower), len(pairs)))
    for column, (a, b) in enumerate(pairs):
        for x, y, value in ((a - 1, b, a * (a - 1 + 2 * d)), (a, b - 1, b * (b - 1 + 2 * d))):
            if x >= 0 and x != y:
                matrix[lower.index((min(x, y), max(x, y))), column] += value if x < y else -value
    primaries = len(pairs) - (np.linalg.matrix_rank(matrix) if lower else 0)
    assert primaries == n % 2


def test_eq190_expansion_of_the_kernel(compare):
    """The error of the expansion is of second order in the distance from h_m."""
    for h in dimensions(3):
        errors = []
        for d in (1e-2, 5e-3):
            x = h + d
            printed = 1 - (x * (x - 1) - h * (h - 1)) / (2 * h - 1) * four_point.kernel_slope(h)
            errors.append(1 / kernel_eigenvalue(x) - printed)
        compare(errors[1] / errors[0], 0.25, atol=0.01)


def test_eq189_191_peaked_field(compare):
    """A field with a narrow weight at h + 0.001, h = h_1: K^(-1) - 1 acts as 1/k - 1, and C as a differential operator.

    Eq. 191 with a minus sign holds up to the relative distance of the weight from h.
    """
    h = dimensions(1)[0]
    x, w = np.polynomial.legendre.leggauss(8)
    values, weights = h + 1e-3 + 2e-4 * x, w * np.exp(-((2 * x) ** 2))

    def field(t):
        return sum(weight * three_point(value)(t) for value, weight in zip(values, weights, strict=True))

    t = jnp.array([0.7, -0.4])
    eigenvalues = 1 / kernel_eigenvalue(values) - 1
    left = sum(e * a * three_point(v)(t) for e, a, v in zip(eigenvalues, weights, values, strict=True))
    right = four_point.kernel_slope(h) / (2 * h - 1) * (casimir(field)(t) - h * (h - 1) * field(t))
    compare(left, -right, rtol=1e-2)


def ratio_of_eigenvalues(m):
    """K^(-1) - 1 divided by C - M^2 on an eigenfunction with lambda close to h_m, and k'(h_m)/(2 h_m - 1)."""
    h = dimensions(m)[-1]
    x = h + 1e-6
    slope = (kernel_eigenvalue(h + 1e-4) - kernel_eigenvalue(h - 1e-4)) / 2e-4
    return (1 / kernel_eigenvalue(x) - 1) / (x * (x - 1) - h * (h - 1)), slope / (2 * h - 1)


def test_eq191_with_a_minus_sign(compare):
    left, right = ratio_of_eigenvalues(2)
    compare(left, -right, rtol=1e-4)


@pytest.mark.xfail(strict=True, reason="The right side of Eq. 191 has the wrong sign. Eq. 190 has the right one")
def test_eq191_printed_sign(compare):
    left, right = ratio_of_eigenvalues(2)
    compare(left, right, rtol=1e-4)


def bulk(p):
    """A function of t and z."""
    return jnp.sin(1.3 * p[0]) * p[1] ** 2 + jnp.exp(0.4 * p[0] - p[1])


def coordinates(t):
    """Eq. 192: t = (tau_1 + tau_2)/2 and z = (tau_1 - tau_2)/2."""
    return jnp.array([t[0] + t[1], t[0] - t[1]]) / 2


def test_eq192_laplacian(compare):
    tau = jnp.array([1.1, -0.6])
    p = coordinates(tau)
    left = (tau[0] - tau[1]) * casimir(lambda t: bulk(coordinates(t)) / jnp.abs(t[0] - t[1]))(tau)
    second = jax.hessian(bulk)(p)
    compare(left, p[1] ** 2 * (second[1, 1] - second[0, 0]))


def test_eq193_quadratic_action(compare):
    """The integral of g (C - M^2) g over the two times is 1/2 of the integral over AdS2, for any function."""
    mass = dimensions(1)[0] * (dimensions(1)[0] - 1)
    x, w = np.polynomial.legendre.leggauss(40)
    ratios = []
    for width in (0.35, 0.5):

        def phi(p, width=width):
            return jnp.exp(-(p[0] ** 2 + (p[1] - 3) ** 2) / (2 * width**2)) * (1 + 0.4 * p[0] * p[1])

        def g(t, phi=phi):
            return phi(coordinates(t)) / jnp.abs(t[0] - t[1])

        def inner(t, g=g):
            return g(t) * (casimir(g)(t) - mass * g(t))

        def outer(p, phi=phi):
            h = jax.hessian(phi)(p)
            return phi(p) / p[1] ** 2 * (p[1] ** 2 * (h[1, 1] - h[0, 0]) - mass * phi(p))

        size = 2.8  # both functions vanish at the edges
        a, b = jnp.meshgrid(2 * size * x + 3, 2 * size * x - 3, indexing="ij")
        inside = np.asarray(a - b) > 0.2
        values = jax.vmap(inner)(jnp.stack([a.ravel(), b.ravel()], 1)).reshape(a.shape)
        left = np.sum(np.where(inside, values, 0) * np.outer(w, w)) * (2 * size) ** 2
        t, z = jnp.meshgrid(size * x, size * x + 3, indexing="ij")
        values = jax.vmap(outer)(jnp.stack([t.ravel(), z.ravel()], 1)).reshape(t.shape)
        ratios.append(left / (np.sum(values * np.outer(w, w)) * size**2))
    compare(ratios, 0.5, rtol=1e-4)


def test_eq194_geodesic_integral(compare):
    r"""A bulk field integrated over the geodesic between two boundary points, against the same operator product.

    In Euclidean signature $\phi = \sqrt z\, I_{h-1/2}(kz) \cos kt$ solves the bulk equation with the mass of Eq. 191 and
    behaves as $z^h O(t)$ at the boundary, with $O = (k/2)^{h-1/2} \cos(kt)/\Gamma(h + 1/2)$. The contribution of O and
    its derivatives to the product of two operators is $\int dw\, [(w-\tau_2)(\tau_1-w)/\tau_{12}]^{h-1} O(w)$. The ratio
    does not depend on k or on the points.
    """
    h = dimensions(1)[0]
    x, w = np.polynomial.legendre.leggauss(200)
    ratios = []
    for k, t1, t2 in ((0.5, 1.0, 0.0), (2.0, 1.0, 0.0), (2.0, 1.7, -0.6), (3.0, 0.4, 0.1)):
        middle, radius = (t1 + t2) / 2, (t1 - t2) / 2
        s = 12 * x  # the length along the geodesic t = middle + radius tanh s, z = radius / cosh s
        z = radius / np.cosh(s)
        field = np.sqrt(z) * iv(h - 0.5, k * z) * np.cos(k * (middle + radius * np.tanh(s)))
        y = middle + radius * x
        operator = (k / 2) ** (h - 0.5) * np.cos(k * y) / gamma(h + 0.5)
        product = radius * np.sum(w * ((y - t2) * (t1 - y) / (t1 - t2)) ** (h - 1) * operator)
        ratios.append(12 * np.sum(w * field) / product)
    compare(ratios, ratios[0], rtol=1e-8)
    assert abs(ratios[0]) > 0.1
