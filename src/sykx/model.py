r"""The random Hamiltonian at finite N,

$$H = i^{q/2} \sum_{i_1 < \dots < i_q} J_{i_1 \dots i_q} \psi_{i_1} \cdots \psi_{i_q}.$$

Two Majorana operators make one qubit (Jordan-Wigner). H keeps the number of fermions even or odd, so it splits into
two blocks of dimension $2^{N/2-1}$.
"""

from dataclasses import dataclass
from functools import lru_cache, partial
from itertools import combinations

import jax
import jax.numpy as jnp
import numpy as np

from .conventions import variance


def majorana(i: int) -> tuple[int, int, int]:
    r"""$\sqrt{2}\,\psi_i$, with i from 0, as (phase, flip, sign): the operator $i^{phase} X^{flip} Z^{sign}$ on bit masks."""
    qubit, second = divmod(i, 2)
    below = (1 << qubit) - 1
    # X on the qubit, or Y = i X Z, after Z on every qubit below.
    return (1, 1 << qubit, below | 1 << qubit) if second else (0, 1 << qubit, below)


def product(strings) -> tuple[int, int, int]:
    """Product of operators (phase, flip, sign), in the same form."""
    phase = flip = sign = 0
    for p, x, z in strings:
        # Moving Z^sign past X^x gives (-1)^(number of shared qubits).
        phase += p + 2 * (sign & x).bit_count()
        flip ^= x
        sign ^= z
    return phase % 4, flip, sign


def symmetry_class(n: int) -> str:
    """Random-matrix class of one block, for q divisible by 4 (Table 1 of arXiv:1611.04650)."""
    return {0: "GOE", 2: "GUE", 4: "GSE", 6: "GUE"}[n % 8]


@lru_cache
def _terms(n, q):
    """Flip, sign and coefficient of every term, in the order of itertools.combinations(range(n), q)."""
    strings = np.array([product(map(majorana, term)) for term in combinations(range(n), q)])
    return strings[:, 1], strings[:, 2], 1j ** (strings[:, 0] + q // 2) / 2 ** (q / 2)


@lru_cache
def _bases(n):
    """The states of the even and the odd block, and the position of each state in its block."""
    states = np.arange(2 ** (n // 2))
    parity = np.bitwise_count(states) & 1
    bases = np.stack([states[parity == 0], states[parity == 1]])
    index = np.empty_like(states)
    index[bases] = np.arange(len(states) // 2)
    return bases, index


def _signs(states, mask):
    return 1 - 2 * (jnp.bitwise_count(states & mask) & 1).astype(int)


def _need_double():
    if jnp.zeros(()).dtype != jnp.float64:
        raise RuntimeError("sykx needs 64-bit numbers. Run inside `with jax.enable_x64():`.")


@dataclass(frozen=True)
class SYK:
    """N Majorana operators with random interactions between q of them. N and q are even.

    `couplings` is an array of `n_couplings` numbers in the order of `itertools.combinations(range(n), q)`.
    `parity` is 0 for the even block and 1 for the odd block. Use `jax.vmap` for many sets of couplings.
    """

    n: int
    q: int = 4

    def __post_init__(self):
        if self.n % 2 or self.q % 2 or not 2 <= self.q <= self.n:
            raise ValueError(f"N and q must be even, with 2 <= q <= N; got N = {self.n}, q = {self.q}")

    @property
    def n_couplings(self) -> int:
        return len(_terms(self.n, self.q)[0])

    @property
    def block_dim(self) -> int:
        return 2 ** (self.n // 2 - 1)

    def sample(self, key, shape: tuple[int, ...] = ()):
        """Random couplings of shape `(*shape, n_couplings)`."""
        _need_double()
        return jnp.sqrt(variance(self.n, self.q)) * jax.random.normal(key, (*shape, self.n_couplings))

    @partial(jax.jit, static_argnums=(0, 3))
    def apply(self, couplings, vector, parity: int = 0):
        """H times a vector, or times the columns of a matrix, without storing H."""
        _need_double()
        flips, signs, coefficients = _terms(self.n, self.q)
        bases, index = _bases(self.n)
        basis, index = jnp.asarray(bases[parity]), jnp.asarray(index)

        def add(out, term):
            flip, sign, weight = term
            # The row of basis ^ flip receives the column of basis; the map is its own inverse.
            source = basis ^ flip
            values = weight * _signs(source, sign)
            return out + (values * vector[index[source]].T).T, None

        start = jnp.zeros(vector.shape, complex)
        return jax.lax.scan(add, start, (flips, signs, couplings * coefficients))[0]

    @partial(jax.jit, static_argnums=(0, 2))
    def block(self, couplings, parity: int = 0):
        """The matrix of H in one block."""
        _need_double()
        flips, signs, coefficients = _terms(self.n, self.q)
        bases, index = _bases(self.n)
        basis, index = jnp.asarray(bases[parity]), jnp.asarray(index)
        columns = jnp.arange(self.block_dim)

        def add(h, term):
            flip, sign, weight = term
            return h.at[index[basis ^ flip], columns].add(weight * _signs(basis, sign)), None

        start = jnp.zeros((self.block_dim, self.block_dim), complex)
        return jax.lax.scan(add, start, (flips, signs, couplings * coefficients))[0]

    def levels(self, couplings):
        """The energies of the even and the odd block, as two rows."""
        even = jnp.linalg.eigvalsh(self.block(couplings, 0))
        if self.q % 4 == 0 and self.n % 8 in (2, 6):  # an antiunitary symmetry exchanges the blocks
            return jnp.stack([even, even])
        return jnp.stack([even, jnp.linalg.eigvalsh(self.block(couplings, 1))])

    def apply_majorana(self, i: int, vector, parity: int = 0):
        r"""$\psi_i$ times a vector (or the columns of a matrix) in the given block. The result is in the other block."""
        phase, flip, sign = majorana(i)
        bases, index = _bases(self.n)
        source = bases[1 - parity] ^ flip
        values = 1j**phase / np.sqrt(2) * _signs(source, sign)
        return (values * vector[index[source]].T).T
