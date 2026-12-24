"""The paper's own route to the averages: four replicas, bosonic modes and Eqs. 80 to 93, at small N.

Writes data/paper_algebra.csv (the 8 x 8 matrices), data/paper_method.csv (correlators and purities from the printed
Hamiltonian and vectors, next to those of sykx.brownian), data/paper_average.csv (S_AD averaged over the regions) and data/paper_quadratic.csv (Eqs. A6, A7 and A12).
Equation numbers are those of arXiv:1908.00775v2.
"""

from itertools import product
from math import comb, factorial

import jax
import numpy as np
from common import write_csv
from scipy.linalg import expm
from scipy.special import gammaln

from sykx.brownian import SizeChain, otoc, renyi2

PAIRS = ["ab", "ac", "ad", "bc", "bd", "cd"]
BASIS = ["", *PAIRS, "abcd"]

# Eq. 87, as printed: a_n = C_nm b_m / sqrt(8).
i = 1j
C = np.array(
    [
        [1, -1, -1, -1, 1, 1, 1, -1],
        [i, -i, i, i, i, -i, -i, -i],
        [1, 1, -1, 1, -1, 1, -1, -1],
        [i, i, i, -i, -i, -i, i, -i],
        [i, i, i, -i, i, i, -i, i],
        [-1, -1, 1, -1, -1, 1, -1, -1],
        [i, -i, i, i, -i, i, i, i],
        [-1, 1, 1, 1, 1, 1, 1, -1],
    ]
)


def replica_product(first, second):
    """Product of two ordered strings of the Majorana operators psi^a ... psi^d of one site: (sign, string)."""
    letters, sign = list(first + second), 1
    for end in range(len(letters), 1, -1):  # sort by exchanges, each of which gives a minus sign
        for k in range(end - 1):
            if letters[k] > letters[k + 1]:
                letters[k], letters[k + 1], sign = letters[k + 1], letters[k], -sign
    out = []
    for letter in letters:  # equal neighbours square to one
        if out and out[-1] == letter:
            out.pop()
        else:
            out.append(letter)
    return sign, "".join(out)


def bilinears_a():
    """X_r on the eight operators of one site, from the anticommutation relations: the content of Eqs. 81 to 86."""
    matrices = {}
    for pair in PAIRS:
        matrix = np.zeros((8, 8))
        for column, string in enumerate(BASIS):
            sign, result = replica_product(pair, string)
            matrix[BASIS.index(result), column] = sign
        matrices[pair] = matrix
    return matrices


def printed(terms, size=8):
    """A matrix from (coefficient, row, column) with modes counted from 1."""
    matrix = np.zeros((size, size), complex)
    for value, row, column in terms:
        matrix[row - 1, column - 1] += value
    return matrix


# Eqs. 88 to 93, as printed.
PRINTED_B = {
    "ab": i * printed([(1, 1, 2), (1, 2, 1), (1, 3, 4), (1, 4, 3), (-1, 5, 5), (1, 6, 6), (1, 7, 7), (-1, 8, 8)]),
    "ac": printed([(-1, 1, 2), (1, 2, 1), (1, 3, 4), (-1, 4, 3), (-1, 5, 6), (1, 6, 5), (1, 7, 8), (-1, 8, 7)]),
    "ad": -i * printed([(1, 1, 1), (-1, 2, 2), (-1, 3, 3), (1, 4, 4), (-1, 5, 6), (-1, 6, 5), (-1, 7, 8), (-1, 8, 7)]),
    "bc": -i * printed([(1, 1, 1), (-1, 2, 2), (-1, 3, 3), (1, 4, 4), (1, 5, 6), (1, 6, 5), (1, 7, 8), (1, 8, 7)]),
    "bd": printed([(1, 1, 2), (-1, 2, 1), (-1, 3, 4), (1, 4, 3), (-1, 5, 6), (1, 6, 5), (1, 7, 8), (-1, 8, 7)]),
    "cd": i * printed([(1, 1, 2), (1, 2, 1), (1, 3, 4), (1, 4, 3), (1, 5, 5), (-1, 6, 6), (-1, 7, 7), (1, 8, 8)]),
}
SIGN = {"ab": 1, "ad": 1, "bc": 1, "cd": 1, "ac": -1, "bd": -1}  # Eq. 36


class Bosons:
    """N bosons in the modes b_1 to b_4. The vectors W have no other modes, and H does not mix them with others."""

    def __init__(self, n, first=None):
        """With `first`, only the states with n_1 + n_2 = first, which H does not leave (Eq. 48)."""
        self.n = n
        pairs = range(n + 1) if first is None else [first]
        self.states = [(a, k - a, b, n - k - b) for k in pairs for a in range(k + 1) for b in range(n - k + 1)]
        self.index = {s: k for k, s in enumerate(self.states)}

    def bilinear(self, matrix):
        """Sum of matrix[j, k] b_j^dagger b_k on normalized states."""
        out = np.zeros((len(self.states),) * 2, complex)
        for column, state in enumerate(self.states):
            for j, k in product(range(4), repeat=2):
                if matrix[j, k] and state[k]:
                    target = list(state)
                    amplitude = np.sqrt(target[k])
                    target[k] -= 1
                    target[j] += 1
                    out[self.index[tuple(target)], column] += matrix[j, k] * amplitude * np.sqrt(target[j])
        return out

    def hamiltonian(self):
        """Eq. 80."""
        n, one = self.n, np.eye(len(self.states))
        total = -2 * comb(n, 4) * one.astype(complex)
        for pair in PAIRS:
            x = self.bilinear(PRINTED_B[pair][:4, :4])
            x2 = x @ x
            total += SIGN[pair] * (x2 @ x2 - (8 - 6 * n) * x2 + 3 * n * (n - 2) * one) / 24
        return total / n**3

    def quadratic(self):
        """The Hamiltonian for q = 2 in its two printed forms, Eqs. A6 and A7."""
        n, one = self.n, np.eye(len(self.states))
        squares = [np.linalg.matrix_power(self.bilinear(PRINTED_B[pair][:4, :4]), 2) for pair in PAIRS]
        first = ((-2 * comb(n, 2) - 3 * n) * one - sum(squares) / 2) / n
        # b_1 b_3 - b_2 b_4 removes two bosons, so its square needs the states with n - 2.
        less = Bosons(n - 2)
        pair = np.zeros((len(less.states), len(self.states)))
        for column, (a, b, c, d) in enumerate(self.states):
            if a and c:
                pair[less.index[a - 1, b, c - 1, d], column] += np.sqrt(a * c)
            if b and d:
                pair[less.index[a, b - 1, c, d - 1], column] -= np.sqrt(b * d)
        return first, -4 / n * pair.T @ pair

    def power(self, *factors):
        """Product of (c . b^dagger)^k over the factors (c, k), applied to the vacuum."""
        poly = {(0, 0, 0, 0): 1.0}
        for coefficients, repeat in factors:
            for _ in range(repeat):
                new = {}
                for state, value in poly.items():
                    for mode, c in enumerate(coefficients):
                        if c:
                            target = tuple(s + (k == mode) for k, s in enumerate(state))
                            new[target] = new.get(target, 0) + c * value
                poly = new
        vector = np.zeros(len(self.states))
        for state, value in poly.items():
            vector[self.index[state]] = value * np.sqrt(np.prod([float(factorial(s)) for s in state]))
        return vector


def averages(n, times, strings, regions):
    """Correlators (p, n, m) from Eqs. 55 and 56 and entropies from Eqs. 57 to 60."""
    space = Bosons(n)
    # The part of Eq. 50 in the first four modes, without the factor sqrt(8)^-N, which cancels that of the W.
    start = space.power(((1, -1, -1, -1), n)) / factorial(n)
    h = space.hamiltonian()
    assert np.allclose(h, h.real)
    states = [expm(h.real * t) @ start for t in times]
    vectors = {}
    for p, l, m in strings:
        sign = (-1) ** (m * (m - 1) // 2 + l * (l - 1) // 2 + l * m)
        factors = (((0, 0, -1, 0), p), ((0, -1, 0, 0), l), ((0, 0, 0, -1), m), ((1, 0, 0, 0), n - p - l - m))
        vectors["otoc", p, l, m] = sign * space.power(*factors)
    for bar in regions:
        vectors["ac", bar] = space.power(((1, -1, 0, 0), n - bar), ((1, 0, 0, -1), bar)) / 2**n
        vectors["ad", bar] = space.power(((1, 0, 0, 0), n - bar), ((1, -1, 1, -1), bar)) / 2 ** (n / 2 + bar)
    return {key: [float(w @ s) for s in states] for key, w in vectors.items()}


def main():
    from_algebra = bilinears_a()
    rows = []
    for pair in PAIRS:
        rotated = C.conj().T @ from_algebra[pair] @ C / 8
        rows.append([f"X_{pair}", np.abs(rotated - PRINTED_B[pair]).max()])
    rows.append(["C^dagger C / 8 - 1", np.abs(C.conj().T @ C / 8 - np.eye(8)).max()])
    write_csv("paper_algebra.csv", ["quantity", "largest_difference_from_printed"], rows)

    times = [0.0, 0.5, 1.5, 4.0]
    strings = [(1, 0, 0), (0, 1, 1), (0, 1, 2), (0, 2, 2), (1, 1, 1), (2, 1, 0)]
    rows = []
    for n in (4, 8, 12, 16):
        chosen = [s for s in strings if sum(s) <= n]
        regions = [1, n // 4, n // 2, n - 1]
        paper = averages(n, times, chosen, sorted(set(regions)))
        with jax.enable_x64():
            for key, values in paper.items():
                if key[0] == "otoc":
                    p, l, m = key[1:]
                    ours = np.asarray(otoc(n, times, shared=p, left=l, right=m))
                else:
                    values = -np.log(values)
                    ours = np.asarray(getattr(renyi2(n, n - key[1], times), key[0]))
                name = key[0] if key[0] == "otoc" else f"S_{key[0].upper()}"
                label = " ".join(map(str, key[1:]))
                rows += [[n, name, label, t, a, b, a - b] for t, a, b in zip(times, ours, values, strict=True)]
    write_csv(
        "paper_method.csv", ["N", "quantity", "p_n_m_or_lbar", "t", "ours", "paper_eqs", "ours_minus_paper"], rows
    )
    print("largest difference:", max(abs(row[-1]) for row in rows), "of", len(rows), "values")


def quadratic_model():
    """Eqs. A6 and A7 for q = 2, and Eq. A12 for the mean size of an evolved fermion, for q = 2 and q = 4."""
    rows = []
    times = np.array([0.0, 0.2, 0.7, 2.0])
    with jax.enable_x64():
        for n in (4, 8, 12):
            space = Bosons(n)
            start = space.power(((1, -1, -1, -1), n)) / factorial(n)
            for name, h in zip(("A6", "A7"), space.quadratic(), strict=True):
                assert np.allclose(h, h.real)
                for p, l, m in ((1, 0, 0), (0, 1, 1), (0, 2, 1)):
                    sign = (-1) ** (m * (m - 1) // 2 + l * (l - 1) // 2 + l * m)
                    factors = (
                        ((0, 0, -1, 0), p),
                        ((0, -1, 0, 0), l),
                        ((0, 0, 0, -1), m),
                        ((1, 0, 0, 0), n - p - l - m),
                    )
                    w = sign * space.power(*factors)
                    ours = np.asarray(otoc(n, times, shared=p, left=l, right=m, q=2))
                    paper = [float(w @ expm(h.real * t) @ start) for t in times]
                    rows += [[f"Eq. {name} F_{p}_{l}_{m}", 2, n, *x] for x in zip(times, ours, paper, strict=True)]
        for q, n in ((2, 50), (4, 50), (4, 400)):
            first = np.zeros(n + 1)
            first[1] = 1
            size = np.asarray(SizeChain((n,), q).evolve(first, times, np.arange(n + 1.0)[None]))[:, 0]
            same = np.asarray(otoc(n, times, shared=1, left=0, right=0, q=q))
            other = np.asarray(otoc(n, times, q=q))
            paper = (n + same + (n - 1) * other) / 2
            rows += [["Eq. A12 mean size", q, n, *x] for x in zip(times, size, paper, strict=True)]
    rows = [[*row, row[-2] - row[-1]] for row in rows]
    write_csv("paper_quadratic.csv", ["quantity", "q", "N", "t", "ours", "paper_eqs", "ours_minus_paper"], rows)
    print("Eqs. A6, A7 and A12: largest difference", max(abs(row[-1]) for row in rows), "of", len(rows), "values")


def average_entropy():
    """S_AD averaged over all regions, from Eqs. 58 and 60 with the printed Hamiltonian. The text on Fig. 10 is about it.

    H keeps n_1 + n_2 and n_3 + n_4 (Eq. 48), so each value of n_1 + n_2 is a separate problem. Rounding errors grow
    as 2^N relative to the purity, which limits this direct form to N of about 40.
    """
    times, out = np.arange(41) / 10, []
    for n in (20, 40):
        purities = np.zeros((n + 1, len(times)))
        for first in range(n + 1):
            space = Bosons(n, first)
            occupations = np.array(space.states)
            logs = gammaln(occupations + 1.0).sum(axis=1)
            sign = (-1.0) ** occupations[:, 1:].sum(axis=1)
            start = sign * np.exp(-logs / 2)  # (b_1 - b_2 - b_3 - b_4)^N / N! on normalized states
            energies, vectors = np.linalg.eigh(space.hamiltonian().real)
            states = vectors @ (np.exp(np.outer(energies, times)) * (vectors.T @ start)[:, None])
            for bar in range(n + 1):
                # (b_1)^l (b_1 - b_2 + b_3 - b_4)^lbar by the multinomial theorem
                free = occupations[:, 0] - (n - bar)
                j = np.maximum(free, 0)
                size = gammaln(bar + 1.0) - gammaln(j + 1.0) - gammaln(occupations[:, 1:] + 1.0).sum(axis=1)
                w = np.where(free >= 0, (-1.0) ** (occupations[:, 1] + occupations[:, 3]) * np.exp(size + logs / 2), 0)
                purities[bar] += w @ states / 2 ** (n / 2 + bar)
        paper = -np.log(purities)
        with jax.enable_x64():
            ours = np.array([np.asarray(renyi2(n, max(n - bar, bar), times).ad) for bar in range(n + 1)])
        print(f"N = {n}: largest difference for one region {np.abs(ours - paper).max():.1e}")
        mean = np.stack([ours.mean(axis=0), paper.mean(axis=0)], axis=1)
        print("lowest at t =", times[mean.argmin(axis=0)], "and t* =", 0.75 * np.log(n))
        out += [[n, t, a, b, a - b] for t, (a, b) in zip(times, mean, strict=True)]
    write_csv("paper_average.csv", ["N", "t", "ours", "paper_eqs", "ours_minus_paper"], out)


if __name__ == "__main__":
    main()
    quadratic_model()
    average_entropy()
