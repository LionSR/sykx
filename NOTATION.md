# Notation

## The model

$$H = i^{q/2} \sum_{i_1 < \dots < i_q} J_{i_1 \dots i_q}\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = \delta_{ij}, \qquad \overline{J_{i_1 \dots i_q}^2} = \frac{(q-1)!}{N^{q-1}} J^2$$

N and q are even, and the couplings are independent Gaussian numbers with mean zero. This is Eqs. 2.2 and 2.3 of [arXiv:1604.07818](https://arxiv.org/abs/1604.07818). The library sets $J = 1$, so energies are in units of $J$, and times and inverse temperatures in units of $1/J$.

- At large q, $\mathcal{J} = \sqrt{q}\, 2^{(1-q)/2} J$ is fixed.
- Majorana operators are numbered from 0. Operators $2k$ and $2k+1$ are X and Y on qubit $k$, after Z on the qubits below, divided by $\sqrt{2}$.
- Couplings are listed in the order of `itertools.combinations(range(N), q)`.
- $\log Z$ includes the factor $2^{N/2}$ from the trace. Entropies use the natural logarithm.
- $G(\tau) = \langle \psi(\tau) \psi(0) \rangle$ for $0 < \tau < \beta$, so $G(0^+) = 1/2$. In frequency, $G(\omega) = \int_0^\beta e^{i\omega\tau} G(\tau)\, d\tau$.

## Other papers

A paper with $\{\chi_i, \chi_j\} = c\, \delta_{ij}$ and variance $V$ has the energies of the library times $\sqrt{c^q V N^{q-1} / (q-1)!}$. Inverse temperatures and times are divided by the same factor. `conventions.energy_factor` computes it.

| Paper | $c$ | Variance of a coupling | Energy factor |
|---|---|---|---|
| [1604.07818](https://arxiv.org/abs/1604.07818), [1711.08482](https://arxiv.org/abs/1711.08482), [1804.00491](https://arxiv.org/abs/1804.00491), [1806.06840](https://arxiv.org/abs/1806.06840), [2507.07195](https://arxiv.org/abs/2507.07195) | 1 | $(q-1)!\,J^2/N^{q-1}$ | 1 |
| [1609.07832](https://arxiv.org/abs/1609.07832), [1610.03816](https://arxiv.org/abs/1610.03816), [1611.04650](https://arxiv.org/abs/1611.04650), [1807.03334](https://arxiv.org/abs/1807.03334), [2002.05725](https://arxiv.org/abs/2002.05725), [2002.12187](https://arxiv.org/abs/2002.12187), [2003.13147](https://arxiv.org/abs/2003.13147) (q = 4) | 1 | $6J^2/N^3$ | 1 |
| [2003.03916](https://arxiv.org/abs/2003.03916), [2609.28962](https://arxiv.org/abs/2609.28962) | 1 | $2^{q-1}(q-1)!\,\mathcal{J}^2/(q N^{q-1})$ | $\sqrt{2^{q-1}/q}$ |
| [1810.11958](https://arxiv.org/abs/1810.11958) | 2 | $\mathcal{J}^2/(2q\binom{N-1}{q-1})$ | $\sqrt{2^{q-1} N^{q-1}/(q!\binom{N-1}{q-1})}$ |
| [2607.18998](https://arxiv.org/abs/2607.18998) | 2 | $(q-1)!/(2^q N^{q-1})$ | 1 |
| [2610.18440](https://arxiv.org/abs/2610.18440) | 2 | $(q-1)!/N^{q-1}$ | $2^{q/2}$ |
| [2507.07530](https://arxiv.org/abs/2507.07530), [2610.05953](https://arxiv.org/abs/2610.05953) (q = 4) | 2 | $6J^2/N^3$ | 4 |
| [2609.35024](https://arxiv.org/abs/2609.35024) | 2 | 1 | $\sqrt{2^q N^{q-1}/(q-1)!}$ |
| [1801.10073](https://arxiv.org/abs/1801.10073), [2607.27185](https://arxiv.org/abs/2607.27185), [2608.03771](https://arxiv.org/abs/2608.03771) | 2 | $1/\binom{N}{q}$ | $\sqrt{2^q N^{q-1}/((q-1)!\binom{N}{q})}$ |
| [2407.09396](https://arxiv.org/abs/2407.09396) | 2 | $N\mathbb{J}^2/(2q^2\binom{N}{q})$ | $\sqrt{2^q N^q/(2 q^2 (q-1)!\binom{N}{q})}$ |

- In 1801.10073, 2607.27185 and 2608.03771 the average of $\mathrm{Tr}\,H^2/2^{N/2}$ is 1.
- In 2407.09396 the interaction order is called $p$, and $q$ is $e^{-\lambda}$, called `t` in `chords`.
- In 1609.07832, a chain, $J^2 = J_0^2 + J_1^2$ for the couplings within a site and between neighbors.
- In 2609.28962 the interaction order is called $p$, and $N$ counts the fermions that interact with each other.
- For q = 4 the factor $i^{q/2}$ is $-1$. These papers leave it out: 1609.07832, 1610.03816, 1611.04650, 1807.03334, 2002.05725, 2002.12187, 2003.13147, 2507.07530 and 2610.05953. Averages do not change. With the same couplings, their Hamiltonian is minus ours, so change the sign of the couplings before you compare with measured data.
- In [1908.00775](https://arxiv.org/abs/1908.00775) the couplings change randomly in time. It has $c = 2$ and the variance $\delta(t - t')/N^3$ for q = 4. With $c = 1$ the same model has the variance $\frac{8}{3} \cdot 3!\,\delta(t - t')/N^3$. Its times are in its own units, so the energy factor does not apply.
- [2503.18580](https://arxiv.org/abs/2503.18580) gives the variance $(q-1)!\,\mathcal{J}^2/N^{q-1}$. It does not state $c$. It writes the Majorana operators as Pauli strings without the factor $1/\sqrt{2}$, which suggests $c = 2$. Its reproduction has to settle this.
- The [wormhole experiment](https://doi.org/10.1038/s41586-022-05424-3) also prints its Hamiltonian without $i^{q/2}$. The comment [2302.07897](https://arxiv.org/abs/2302.07897) gives $c = 1$ for it.
- [1705.00117](https://arxiv.org/abs/1705.00117) and [2109.05037](https://arxiv.org/abs/2109.05037) use complex fermions. Their conventions are not fixed here yet.

## Formulas

Equation numbers are those of [arXiv:1604.07818](https://arxiv.org/abs/1604.07818).

| Quantity | Formula | Source |
|---|---|---|
| Large-N equations | $1/G(\omega) = -i\omega - \Sigma(\omega)$, $\Sigma(\tau) = G(\tau)^{q-1}$ | 2.6 |
| Energy | $E/N = -\frac{1}{q}\int_0^\beta G(\tau)^q\, d\tau$ | 2.27 |
| Low temperature | $G = b\,[\pi/(\beta \sin(\pi\tau/\beta))]^{2/q}$, $b^q \pi = (\frac{1}{2} - \frac{1}{q})\tan\frac{\pi}{q}$ | 2.9, 2.10 |
| Zero-temperature entropy | $S_0/N = \frac{1}{2}\log 2 - \int_0^{1/q} \pi(\frac{1}{2} - x)\tan(\pi x)\, dx$, which is 0.2324 for q = 4 | 2.33 |
| Large q | $\log Z/N = \frac{1}{2}\log 2 + \frac{\pi v}{q^2}[\tan\frac{\pi v}{2} - \frac{\pi v}{4}]$, $\beta\mathcal{J} = \pi v/\cos\frac{\pi v}{2}$ | 2.19, 2.30 |
| Random-matrix class, q = 4 | N mod 8 = 0: GOE. 2 and 6: GUE. 4: GSE | [1611.04650](https://arxiv.org/abs/1611.04650), Table 1 |
| Fourth moment at finite N | $\overline{\mathrm{Tr}\,H^4} / 2^{N/2} = \sigma^4 (2 + t_N)$, $\sigma^2 = \overline{\mathrm{Tr}\,H^2} / 2^{N/2}$, $t_N = \binom{N}{q}^{-1} \sum_m (-1)^m \binom{q}{m}\binom{N-q}{q-m}$ | [1610.03816](https://arxiv.org/abs/1610.03816) for q = 4 |
