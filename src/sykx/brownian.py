r"""Couplings that change randomly in time, and exact averages over them at finite N.

The Hamiltonian is that of `sykx.model`, with couplings that are white noise in time. In the units of arXiv:1908.00775
(Eqs. 1 to 3, with $\{\psi_i, \psi_j\} = 2\delta_{ij}$),

$$\overline{J_A(t)\,J_{A'}(t')} = \delta_{AA'}\,\delta(t - t') / N^{q-1}.$$

This fixes the unit of time: if the variance is larger by a factor s, all times are shorter by s. In this module
$\psi_i^2 = 1$, except that `BrownianSYK.increments` returns couplings for `SYK`, whose operators are smaller by
$\sqrt{2}$.

**Averages.** Write an evolved product of Majorana operators as $\psi_X(t) = \sum_S c_S \psi_S$, with S a set of fermions.
For white noise the averages $P(S) = \overline{|c_S|^2}$ obey a closed master equation: a term $\psi_A$ of H changes
$\psi_S$ only if they anticommute, that is if $|A \cap S|$ is odd, and then S becomes the symmetric difference
$S \triangle A$ at the rate $4/N^{q-1}$. The average does not depend on the labels of the fermions, so it is enough
to count how many members of S are in each group of equivalent fermions. `SizeChain` is this Markov chain. It contains
the averages of $U \otimes U^* \otimes U \otimes U^*$ in Section 5 of the paper that give out-of-time-order correlators
and second Rényi entropies. All its terms are positive, so exponentially small purities keep their relative accuracy.

Time steps come from gaussianx (`pip install "sykx[dynamics]"`).
"""

from dataclasses import dataclass
from functools import partial
from itertools import product
from math import comb, log, prod
from typing import NamedTuple

import jax
import jax.numpy as jnp
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.special import binom, gammaln, k0e

from .model import SYK, _need_double


@dataclass(frozen=True)
class BrownianSYK:
    """N Majorana operators with interactions between q of them that are white noise in time."""

    n: int
    q: int = 4

    @property
    def variance(self) -> float:
        r"""$1/N^{q-1}$, the variance of a coupling per unit of time, for $\psi_i^2 = 1$."""
        return 1 / self.n ** (self.q - 1)

    @property
    def model(self) -> SYK:
        return SYK(self.n, self.q)

    def increments(self, key, dt, shape: tuple[int, ...] = ()):
        r"""Integrals of the couplings over a time `dt`, of shape `(*shape, n_couplings)`.

        They are in the normalization of `SYK`: $e^{-iK}$ with `K = model.block(increment, parity)` is one time step.
        """
        _need_double()
        width = jnp.sqrt(2**self.q * self.variance * dt)
        return width * jax.random.normal(key, (*shape, self.model.n_couplings))

    def trajectory(self, key, times, max_dt: float):
        """U(t) for one sample of the couplings, of shape `(len(times), 2, block_dim, block_dim)`, even block first.

        `times` increases from 0 or later. Averages over the samples have an error proportional to `max_dt`.
        """
        from gaussianx import dynamics

        (_, dts), counts = dynamics.substeps(np.concatenate(([0.0], times)), max_dt)
        return _trajectory(self, key, jnp.asarray(dts), jnp.asarray(counts))


@partial(jax.jit, static_argnums=0)
def _trajectory(brownian, key, dts, counts):
    from gaussianx import dynamics

    def step(u, x):
        key, dt = x
        increment = brownian.increments(key, dt)
        blocks = jnp.stack([brownian.model.block(increment, parity) for parity in (0, 1)])
        energy, vectors = jnp.linalg.eigh(blocks)
        return (vectors * jnp.exp(-1j * energy)[:, None]) @ vectors.conj().mT @ u

    start = jnp.broadcast_to(jnp.eye(brownian.model.block_dim, dtype=complex), (2, *2 * (brownian.model.block_dim,)))
    keys = jax.random.split(key, dts.shape)
    return dynamics.record_steps(step, start, (keys, dts), lambda u: u, counts=counts)[1][1:]


@dataclass(frozen=True)
class SizeChain:
    """The averaged weight of products of Majorana operators, by the number of their members in each group of fermions.

    `groups` has the number of fermions in each group. A state is an array of shape `(groups[0] + 1, ...)`: the entry
    `[k_0, k_1, ...]` is the total weight of all products with `k_i` members in group i.
    """

    groups: tuple[int, ...]
    q: int = 4

    def __post_init__(self):
        if self.q % 2 or not 2 <= self.q <= self.n:
            raise ValueError(f"q must be even, with 2 <= q <= N; got N = {self.n}, q = {self.q}")

    @property
    def n(self) -> int:
        return sum(self.groups)

    def rates(self) -> dict[tuple[int, ...], np.ndarray]:
        """For each change of the counts, the rate of this change from every state."""
        counts = np.indices([size + 1 for size in self.groups])
        rates = {}
        # A term has `inside[i]` members of S and `outside[i]` other fermions of group i.
        for split in product(range(self.q + 1), repeat=2 * len(self.groups)):
            inside, outside = split[::2], split[1::2]
            if sum(split) != self.q or sum(inside) % 2 == 0:
                continue
            ways = prod(
                binom(k, a) * binom(size - k, b)
                for k, size, a, b in zip(counts, self.groups, inside, outside, strict=True)
            )
            change = tuple(b - a for a, b in zip(inside, outside, strict=True))
            rates[change] = rates.get(change, 0) + 4 / self.n ** (self.q - 1) * ways
        return {change: rate for change, rate in rates.items() if rate.any()}

    def matrix(self) -> sparse.csc_array:
        """The generator Q on flattened states: dP/dt = Q @ P. Its columns sum to zero."""
        shape = [size + 1 for size in self.groups]
        index = np.arange(prod(shape)).reshape(shape)
        rates = self.rates()
        q = -sparse.diags_array(sum(rates.values()).ravel())
        for change, rate in rates.items():
            source = index[rate > 0]
            target = np.roll(index, [-c for c in change], range(index.ndim))[rate > 0]
            q = q + sparse.coo_array((rate[rate > 0], (target, source)), q.shape)
        return sparse.csc_array(q)

    def evolve(self, state, times, weights=None):
        r"""P(t) at each of the increasing `times`, from the state P(0).

        With `weights` of shape `(m, *grid)`, only the m sums of weights times P(t) are returned.

        The exponential is a sum of positive terms (uniformization): with $\Lambda$ the largest total rate and
        $M = 1 + Q/\Lambda$, $e^{Qt} = \sum_k e^{-\Lambda t} (\Lambda t)^k M^k / k!$. The cost is about $\Lambda t$
        products with Q, and $\Lambda \approx N/12$ for q = 4.
        """
        _need_double()
        from gaussianx import dynamics

        rates = self.rates()
        out = sum(rates.values())
        fastest = out.max()
        jumps = 200.0  # the largest mean number of jumps in one step
        terms = np.arange(int(jumps + 10 * np.sqrt(jumps) + 20))  # the rest of the sum is below 1e-17
        (_, dts), counts = dynamics.substeps(np.concatenate(([0.0], times)), jumps / fastest)
        return _uniformized(
            jnp.asarray(state, float),
            jnp.asarray(np.stack(list(rates.values())) / fastest),
            jnp.asarray(1 - out / fastest),
            tuple(rates),
            jnp.asarray(dts * fastest),
            jnp.asarray(counts),
            jnp.asarray(gammaln(terms + 1.0)),
            None if weights is None else jnp.asarray(weights, float),
        )

    def evolve_implicit(self, state, times, weights=None, *, max_dt: float = 0.05):
        """The same as `evolve`, in steps of at most `max_dt`, for long chains of small width.

        Each step solves two sparse systems (the Padé approximant [3/4] of the exponential, which damps fast modes).
        The cost does not grow with the rates, so this is the faster method for N above about 1e5. The error is
        absolute, not relative: check it by halving `max_dt`.
        """
        start = np.asarray(state, float)
        # Every change keeps the parity of the total size, so half of the states are never reached.
        total = np.indices(start.shape).sum(axis=0).ravel()
        keep = np.flatnonzero(total % 2 == total[np.argmax(np.abs(start))] % 2)
        keep = keep[np.argsort(total[keep], kind="stable")]  # sorted by size, the matrix has a narrow band
        p = start.ravel()[keep]
        if np.count_nonzero(p) != np.count_nonzero(start):
            raise ValueError("The products in the initial state must all have an even size, or all an odd size.")
        generator = self.matrix()[keep][:, keep]
        eye = sparse.eye_array(len(keep), format="csc")
        poles, residues = _pade(3, 4)

        def solvers(dt):
            return [splu(sparse.csc_array(dt * generator - pole * eye), permc_spec="NATURAL") for pole in poles]

        spans = np.diff(np.concatenate(([0.0], times)))
        counts = np.maximum(np.ceil(spans / max_dt - 1e-9), spans > 0).astype(int)
        previous, results = None, []
        for span, count in zip(spans, counts, strict=True):
            dt = span / max(count, 1)
            if count and (previous is None or abs(dt - previous) > 1e-12 * dt):
                factors, previous = solvers(dt), dt
            for _ in range(count):
                rhs = p.astype(complex)
                p = sum((c * f.solve(rhs)).real for c, f in zip(residues, factors, strict=True))
            if weights is None:
                full = np.zeros(start.size)
                full[keep] = p
                results.append(full.reshape(start.shape))
            else:
                results.append(np.reshape(weights, (len(weights), -1))[:, keep] @ p)
        return np.stack(results)


@partial(jax.jit, static_argnames="changes")
def _uniformized(state, moves, stay, changes, dts, counts, log_factorials, weights):
    from gaussianx import dynamics

    axes = tuple(range(state.ndim))

    def jump(p):
        # The rates vanish wherever a change would leave the grid, so nothing wraps around.
        return sum((jnp.roll(move * p, change, axes) for move, change in zip(moves, changes, strict=True)), stay * p)

    def step(p, dt):
        def add(carry, weight):
            p, total = carry
            return (jump(p), total + weight * p), None

        k = jnp.arange(len(log_factorials))
        poisson = jnp.exp(k * jnp.log(dt) - dt - log_factorials)
        return jax.lax.scan(add, (p, jnp.zeros_like(p)), poisson / poisson.sum())[0][1]

    def observe(p):
        return p if weights is None else jnp.tensordot(weights, p, p.ndim)

    # The first sample is the initial state.
    return dynamics.record_steps(step, state, dts, observe, counts=counts)[1][1:]


def _pade(k: int, m: int):
    """Poles and residues of the Padé approximant [k/m] of exp, for k < m.

    Of each complex pair only the upper pole is kept, with twice the residue, so that exp(z) is close to the sum of
    Re[residue / (z - pole)] for real z.
    """
    falling = np.cumprod([1.0, *(1 / (k + m - j) for j in range(m))])
    top = np.polynomial.Polynomial([comb(k, j) * falling[j] for j in range(k + 1)])
    bottom = np.polynomial.Polynomial([(-1) ** j * comb(m, j) * falling[j] for j in range(m + 1)])
    poles = bottom.roots().astype(complex)
    for _ in range(3):
        poles -= bottom(poles) / bottom.deriv()(poles)
    poles = poles[poles.imag > -1e-9]
    return poles, np.where(poles.imag > 1e-9, 2, 1) * top(poles) / bottom.deriv()(poles)


def otoc(n: int, times, *, shared: int = 0, left: int = 1, right: int = 1, q: int = 4, max_dt: float | None = None):
    r"""Average of $2^{-N/2}\,\mathrm{tr}[X(t)\,Y\,X(t)\,Y]$ at infinite temperature (Eqs. 51 to 53 of arXiv:1908.00775).

    X and Y are products of different $\psi_i$ with $\psi_i^2 = 1$. They have `shared` operators in common, `left` others
    are only in X and `right` others only in Y. The value at t = 0 is
    $(-1)^{n(n-1)/2 + m(m-1)/2 + nm}$ with n = `left` and m = `right`.

    With `max_dt`, the time steps are those of `SizeChain.evolve_implicit`.
    """
    # Exchanging X and Y reverses time, which does not change the average.
    left, right = max(left, right), min(left, right)
    size = shared + right
    if not 1 <= size <= n - left:
        raise ValueError(f"X and Y must not be empty and need shared + left + right <= N = {n}")
    chain = SizeChain((size, n - size), q)
    start = np.zeros((size + 1, n - size + 1))
    start[shared, left] = 1
    inside, outside = np.indices(start.shape)
    # Y psi_S Y^-1 = +- psi_S, and X^2 Y^2 is a sign too.
    sign = (-1.0) ** ((inside + outside) * size - inside + _reversal(shared + left) + _reversal(size))
    if max_dt is None:
        return chain.evolve(start, times, sign[None])[:, 0]
    return chain.evolve_implicit(start, times, sign[None], max_dt=max_dt)[:, 0]


def _reversal(k):
    """Number of exchanges that reverse the order of k operators."""
    return k * (k - 1) // 2


class Renyi2(NamedTuple):
    r"""Second Rényi entropies and the tripartite information $I_3 = \frac{N}{2}\log 2 - S_{AC} - S_{AD}$, in nats."""

    ac: jax.Array
    ad: jax.Array
    tripartite: jax.Array


def renyi2(n: int, region: int, times, *, q: int = 4) -> Renyi2:
    r"""Second Rényi entropies of the state $|U(t)\rangle\rangle$, from purities averaged over the couplings.

    A is a set of `region` fermions at time 0 and B is the rest; C and D are the same two sets at time t. The entropy is
    minus the logarithm of the average purity (Eqs. 14 to 17 of arXiv:1908.00775). The purity of A and C is
    $2^{-|A|}$ times the sum, over all products of operators in A, of the weight that is in C at time t.

    A region and its complement have the same entropies, so the smaller of the two is used. It can have up to 1000
    fermions: the purities are of the order of $2^{-|A|}$, and beyond that they are below the smallest double.
    """
    region = min(region, n - region)
    if not 0 <= region <= 1000:
        raise ValueError(f"The smaller of the region and its complement must have 0 to 1000 fermions; got {region}")
    chain = SizeChain((region, n - region), q)
    start = np.zeros((region + 1, n - region + 1))
    start[:, 0] = [comb(region, k) / 2**region for k in range(region + 1)]
    weights = np.zeros((2, *start.shape))
    weights[0, :, 0] = 1  # inside C
    weights[1, 0, :] = 1  # inside D
    inside = jnp.log(chain.evolve(start, times, weights))
    ac, ad = -inside[:, 0], (n / 2 - region) * jnp.log(2) - inside[:, 1]
    return Renyi2(ac, ad, n / 2 * jnp.log(2) - ac - ad)


def haar_renyi2(n: int, region: int) -> Renyi2:
    r"""The same quantities for a Haar-random unitary on all $2^{N/2}$ states.

    Every product of operators except the identity spreads evenly over the $2^N - 1$ others. This agrees with Eqs. 66
    and 70 of arXiv:1511.04021 up to a factor $1 - 2^{-N}$ in the purity.
    """

    def entropy(a, b):
        norm = 2**n - 1
        return log(norm) - log(norm + (2**a - 1) * (2**b - 1)) + (a + b) / 2 * log(2)

    ac, ad = entropy(region, region), entropy(region, n - region)
    return Renyi2(ac, ad, n / 2 * log(2) - ac - ad)


def scaling_otoc(x):
    r"""Limit of the correlator $F_{xy}$ of two different fermions for q = 4, at $x = t - \frac{3}{4}\log N$ fixed, $N \to \infty$.

    At first the size of $\psi_x(t)$ is a branching process: each member becomes three at the rate 2/3. So the size
    is $Z^2 e^{4t/3}$ with Z a standard normal variable. When the size is a finite fraction u of N, it follows
    $\dot u = \frac{4}{3} u (1-u)(1-2u)$. Together,
    $F_{xy} = -\langle (1 + 4 Z^2 e^{4x/3})^{-1/2} \rangle = -\sqrt{2w/\pi}\; e^{w} K_0(w)$ with $w = e^{-4x/3}/16$.
    """
    w = np.exp(-4 * np.asarray(x) / 3) / 16
    return -np.sqrt(2 * w / np.pi) * k0e(w)
