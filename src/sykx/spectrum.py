r"""All energies of the random Hamiltonian in each symmetry class, and the statistics of neighboring levels.

For q divisible by 4, H commutes with the antiunitary $T = U K$, where K is complex conjugation and
$U = 2^{N/4} \psi_0 \psi_2 \cdots \psi_{N-2}$. This is the operator P of arXiv:1611.04650, Eq. 14 and Appendix A.

| N mod 8 | T | A block is | Independent blocks | Degeneracy |
|---|---|---|---|---|
| 0 | keeps the blocks, $T^2 = 1$ | GOE | 2 | 1 |
| 2, 6 | exchanges the blocks | GUE | 1 | 2 |
| 4 | keeps the blocks, $T^2 = -1$ | GSE | 2 | 2 |
"""

import jax
import jax.numpy as jnp
import numpy as np

from .model import SYK, _bases, _terms, majorana, product, symmetry_class

DYSON = {"GOE": 1, "GUE": 2, "GSE": 4}


def sectors(n: int, q: int = 4) -> tuple[int, int]:
    """The number of blocks with independent levels, and how often each level appears in the full spectrum."""
    if q % 4:
        raise ValueError(f"The classes of Table 1 hold for q divisible by 4; got q = {q}")
    return {"GOE": (2, 1), "GUE": (1, 2), "GSE": (2, 2)}[symmetry_class(n)]


def time_reversal(n: int, parity: int = 0) -> np.ndarray:
    r"""The signs s in $T|z\rangle = s(z)|\bar z\rangle$ for the states z of one block, where $\bar z$ flips every qubit.

    The state $\bar z$ of the k-th state is the k-th state from the end, in the same block if N/2 is even and in the
    other block if N/2 is odd.
    """
    phase, _, sign = product(majorana(i) for i in range(0, n, 2))
    states = _bases(n)[0][parity]
    return (1 - phase) * (1 - 2 * (np.bitwise_count(states & sign) & 1).astype(int))


def real_block(block, signs) -> np.ndarray:
    r"""The block as a real symmetric matrix, for N mod 8 = 0. `signs` is `time_reversal(n, parity)`.

    The basis is $(|z\rangle + T|z\rangle)/\sqrt{2}$ and $i(|z\rangle - T|z\rangle)/\sqrt{2}$, on which T acts as K.
    """
    block, half = np.asarray(block), len(signs) // 2
    a = block[..., :half, :half]
    b = block[..., :half, : half - 1 : -1] * signs[:half]
    cross = b.imag - a.imag
    return np.block([[a.real + b.real, cross], [np.swapaxes(cross, -1, -2), a.real - b.real]])


def draw(model: SYK, samples) -> jax.Array:
    """Couplings of the samples with the given integer labels. A label always gives the same couplings."""
    key = jax.random.fold_in(jax.random.key(model.n), model.q)
    return jax.vmap(lambda label: model.sample(jax.random.fold_in(key, label)))(jnp.atleast_1d(jnp.asarray(samples)))


def blocks(model: SYK, couplings, parity: int = 0) -> np.ndarray:
    """The matrices of H in one block, with shape (..., dimension, dimension), as in `SYK.block`.

    The terms that flip the same qubits fill the same entries, so they are summed with one matrix product. For many
    samples this is 8 to 20 times faster than `jax.vmap(model.block)`, and a large N needs no second copy of the matrix.
    """
    couplings, size = np.asarray(couplings), model.block_dim
    flips, signs, coefficients = _terms(model.n, model.q)
    bases, index = _bases(model.n)
    order = np.argsort(flips, kind="stable")
    groups = np.split(order, np.flatnonzero(np.diff(flips[order])) + 1)
    values = np.empty((*couplings.shape[:-1], len(groups), size), complex)
    for k, terms in enumerate(groups):
        sign = 1.0 - 2.0 * (np.bitwise_count(bases[parity] & signs[terms, None]) & 1)
        weights = couplings[..., terms] * coefficients[terms]
        values[..., k, :].real, values[..., k, :].imag = weights.real @ sign, weights.imag @ sign
    rows = index[bases[parity] ^ np.array([flips[terms[0]] for terms in groups])[:, None]]
    entries = rows * size + np.arange(size)
    out = np.zeros((*couplings.shape[:-1], size, size), complex)
    for matrix, value in zip(out.reshape(-1, size**2), values.reshape(-1, *entries.shape), strict=True):
        matrix[entries] = value
    return out


def distinct_levels(model: SYK, couplings, eigvalsh=np.linalg.eigvalsh) -> np.ndarray:
    """The levels without their degeneracy, in increasing order, with shape (..., independent blocks, levels).

    `couplings` may have leading axes for many samples. `eigvalsh` takes a Hermitian matrix, with the same leading axes.
    It runs on the CPU through LAPACK, which is faster than `SYK.levels` for one large matrix.
    """
    out = []
    for parity in range(sectors(model.n, model.q)[0]):
        block = blocks(model, couplings, parity)
        if symmetry_class(model.n) == "GOE":
            block = real_block(block, time_reversal(model.n, parity))
        levels = eigvalsh(block)
        if symmetry_class(model.n) == "GSE":  # every level appears twice in a block
            levels = (levels[..., ::2] + levels[..., 1::2]) / 2
        out.append(levels)
    return np.stack(out, axis=-2)


def random_matrix_levels(ensemble: str, size: int, samples: int, rng: np.random.Generator) -> np.ndarray:
    r"""Levels of Gaussian random matrices with density $\sqrt{4-\lambda^2}/2\pi$ at large size, each level once.

    For GUE the weight is $\exp(-\frac{L}{2} \mathrm{Tr} M^2)$ (Eq. 25 of arXiv:1611.04650). The levels are those of a
    random tridiagonal matrix (Dumitriu and Edelman, arXiv:math-ph/0206043), so no dense matrix is needed.
    """
    from scipy.linalg import eigvalsh_tridiagonal

    beta = DYSON[ensemble]
    diagonal = rng.normal(scale=np.sqrt(2 / (beta * size)), size=(samples, size))
    off = np.sqrt(rng.chisquare(beta * np.arange(size - 1, 0, -1), size=(samples, size - 1)) / (beta * size))
    return np.stack([eigvalsh_tridiagonal(d, e) for d, e in zip(diagonal, off, strict=True)])


def middle(levels, fraction: float = 0.5) -> np.ndarray:
    """The given fraction of the levels, from the middle of the spectrum."""
    levels = np.asarray(levels)
    size = levels.shape[-1]
    drop = round(size * (1 - fraction) / 2)
    return levels[..., drop : size - drop]


def gap_ratios(levels) -> np.ndarray:
    """The smaller of two neighboring gaps divided by the larger one, for every pair (arXiv:1212.5611, Eq. 2)."""
    gaps = np.diff(levels, axis=-1)
    return np.minimum(gaps[..., 1:], gaps[..., :-1]) / np.maximum(gaps[..., 1:], gaps[..., :-1])


def unfold(levels, degree: int = 9) -> np.ndarray:
    """Levels on a scale where the mean gap is 1, from a polynomial fit to the number of levels below each energy."""
    levels = np.asarray(levels)
    size = levels.shape[-1]
    count = np.arange(size) + 0.5
    out = [np.polynomial.Chebyshev.fit(x, count, degree)(x) for x in levels.reshape(-1, size)]
    return np.reshape(out, levels.shape)


def wigner_surmise(s, ensemble: str):
    """Density of the gap s between neighboring levels of 2 x 2 matrices, with mean gap 1. Within 2% of large matrices."""
    s = np.asarray(s, float)
    if ensemble == "GOE":
        return np.pi / 2 * s * np.exp(-np.pi * s**2 / 4)
    if ensemble == "GUE":
        return 32 / np.pi**2 * s**2 * np.exp(-4 * s**2 / np.pi)
    return 2**18 / (3**6 * np.pi**3) * s**4 * np.exp(-64 * s**2 / (9 * np.pi))
