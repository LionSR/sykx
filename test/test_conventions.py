"""Each paper's definition of H against the one here, with matrices from gaussianx."""

from itertools import combinations
from math import comb

import numpy as np
import pytest
from gaussianx.fock import FermionFock

from sykx.conventions import PAPERS, energy_factor, variance


def hamiltonian(n, q, couplings, clifford):
    """H from N matrices with {a_i, a_j} = clifford * delta_ij, written out in full."""
    first, second = FermionFock(n // 2).majorana_ops()  # these have {a_i, a_j} = 2 delta_ij
    a = [np.sqrt(clifford / 2) * np.asarray(x) for pair in zip(first, second, strict=True) for x in pair]
    terms = zip(couplings, combinations(range(n), q), strict=True)
    return 1j ** (q // 2) * sum(value * np.linalg.multi_dot([a[i] for i in term]) for value, term in terms)


@pytest.mark.parametrize("paper", PAPERS)
def test_energy_factor(paper):
    n, q = 8, 4
    clifford, paper_variance = PAPERS[paper]
    x = np.random.default_rng(0).normal(size=comb(n, q))
    theirs = hamiltonian(n, q, np.sqrt(paper_variance(n, q)) * x, clifford)
    ours = hamiltonian(n, q, np.sqrt(variance(n, q)) * x, 1)
    assert np.allclose(ours, ours.conj().T)
    assert np.allclose(theirs, energy_factor(paper, n, q) * ours)


@pytest.mark.parametrize("paper", ["1801.10073", "2607.27185", "2608.03771"])
def test_unit_variance(paper):
    """These papers scale H so that the average of Tr H^2 is the dimension."""
    n, q = 12, 4
    square = variance(n, q) * comb(n, q) / 2**q
    assert np.isclose(energy_factor(paper, n, q) ** 2 * square, 1)
