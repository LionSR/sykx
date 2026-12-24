# The basic formulas of the SYK model

G. Sárosi, *AdS2 holography and the SYK model*, [arXiv:1711.08482](https://arxiv.org/abs/1711.08482) v6 (15 February 2019), Section 4. Task `syk-basics` of [mission.yaml](../../mission.yaml).

These lecture notes derive the large-N equations, the conformal limit, the limit of large q, the entropy, the Schwarzian action and the four-point function. Here every numbered formula of Section 4, Eqs. 87 to 194, is a row of the ledger, with a test that compares it with something that does not use it.

**Result.** The results that the section builds on hold: the equations and the action, the conformal solution, the thermodynamics at large q, the entropy at zero temperature, the eigenvalues of the ladder kernel, the operator dimensions, and the bulk equation. Fifteen rows of the ledger have a formula that is wrong as printed. Most are misprints in one step that the next step does not use. Two change a result that is stated:

- **The Schwarzian action (Eqs. 160 to 162) is too small by a factor of 2.** The coefficient in the short-time expansion is 1/(6q), not 1/(12q). The notes use the action only to estimate that it scales as 1/J, which holds.
- **The operator expansion (Eq. 186) is not the value of Eq. 184.** The contour also crosses a double pole at λ = 2. At cross ratios 0.2 and 0.5 its term is more than 90% of Eq. 184.

This record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code and audited by a separate session of the same model ([audit.md](audit.md)). No person has reviewed it yet. The author of the notes has not been asked about the list.

## Model

$$H = i^{q/2} \sum_{1 \le i_1 < \dots < i_q \le N} J_{i_1 \dots i_q}\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = \delta_{ij}, \qquad \langle J_{i_1 \dots i_q}^2 \rangle = \frac{(q-1)!\,J^2}{N^{q-1}} \qquad \text{(Eqs. 87, 94 and 101)}$$

This is the normalization of the library, with J = 1, so the energy factor is 1. The notes leave out $i^{q/2}$ in Eqs. 93 and 108. For q = 4 that changes the sign of H, and no average over the couplings. The coupling $\mathcal J = \sqrt q\,2^{(1-q)/2}J$ of Eq. 133 is `curly_j(q)`. The fermions are numbered from 1 in the notes and from 0 in the library.

The four-point function $\mathcal F$ of the notes is divided by $G(\tau_{12})G(\tau_{34})$ (Eq. 167). `sykx.four_point.ladder` returns it without this division, as arXiv:1604.07818 does.

**Equation numbers** are the running numbers of v6. They are the same in the PDF and in the HTML version at ar5iv.

## Ledger

"Ours" is the reference, which does not use the formula, and "printed" is the value of the formula. Differences are ours minus printed. Each row shows the comparison with the largest relative difference among its tests, and [data/ledger.csv](data/ledger.csv) has all of them. The tests are in `test/test_sarosi_model.py`, `test_sarosi_large_n.py`, `test_sarosi_schwarzian.py` and `test_sarosi_four_point.py`.

A formula that is wrong as printed has a test that must fail (`xfail(strict=True)`, with `printed` in its name) and one for the corrected form, which passes. A definition has no verdict. Then the test named is one that uses it.

<!-- ledger: written by compare.py -->

<!-- end of ledger -->

## Differences from the paper

"Correct form" is what our tests confirm. We read the notes through a web reader (see below), so each of these formulas was read twice, from the PDF and from the HTML version.

| Equation | As printed | Correct form | Where it matters |
| --- | --- | --- | --- |
| 88 | $c_i$ from $\psi_{2i}$ and $\psi_{2i+1}$, i = 1 ... K | $\psi_{2i-1}$ and $\psi_{2i}$ | nowhere |
| 93 | sum over all i, j, k, l | sum over i < j < k < l, as in Eq. 108 | the energy scale, by 4! if the couplings are antisymmetric |
| 145, 146, 147 | $-J^2/(2q)$ in front | $+J^2/(2q)$ | Eq. 148 |
| 148 | $\partial_q S_0/N = -J^2\pi^2b^q/q^2$ | $+J^2\pi^2b^q/q^2$ | not in Eq. 149, which is right and grows with q |
| 152, second line | $+\frac12\mathrm{Tr}[\partial_\tau G^\phi] - \dots$ | $-\frac12\mathrm{Tr}[\partial_\tau G^\phi] + \dots$ | not in the line after Eq. 159, where the arguments of G are exchanged, which restores the sign |
| after 155 | $\frac12\mathrm{sgn}\,\tau - \epsilon^2\pi\,\delta'(\tau)$ | $\frac12\mathrm{sgn}\,\tau - \epsilon^2\delta'(\tau)$ | nowhere: this term drops out of Eq. 162 |
| 158 | no factor b | b in front | Eq. 161 has it again |
| 160 | $\frac{1}{12q}S$ | $\frac{1}{6q}S$ | Eqs. 161 and 162 |
| 161, 162 | $\frac{1}{24q}$ | $\frac{1}{12q}$ | the size of the action, not its scaling in Eq. 163 |
| 165 | $z = \tau_{12}\tau_{24}/(\tau_{13}\tau_{24})$ | $\tau_{12}\tau_{34}/(\tau_{13}\tau_{24})$ | nowhere |
| 169, 172 | $G_*^{-2/q}$ | $\lvert G_*\rvert^{-q/2}$ | the relation of $\mathcal F$ to the kernel |
| 184 | residues | 2π times the residues, with the integral over ds of Eq. 183 | the weights are not given in the notes |
| 186 | the sum over $h_m$ | the sum over $h_m$ plus the residue at the double pole λ = 2 | the value of $\mathcal F$ at order $(\beta J)^0$ |
| 191 | $+k_c'/(2h_m - 1)$ | $-k_c'/(2h_m - 1)$, as Eq. 190 gives | the overall sign of the bulk action in Eq. 193 |

**Eq. 167.** The formula has the saddle point $G_*$, and the text does not mention corrections to it. At order 1/N the average of G is not $G_*$, because the fluctuations shift it. So $\mathcal F$ is N times the connected part, $\langle GG\rangle - \langle G\rangle\langle G\rangle$. With $G_*$ the same quantity has another limit. Exact diagonalization at βJ = 1, for times 3/4, 1/2, 1/4 and 0 (in units of β):

<!-- saddle -->

## Four-point function at finite N

SADDLE_TEXT

## Figures

The notes have two figures in this section. Both are drawings without numbers, which could not be read here, so they are partial.

**Figure 5.** The energies for q = 2 and q = 4 at N = 20, for one set of couplings. As the text says, the density has long tails for q = 2 and ends abruptly for q = 4. The notes do not give the bins or the units.

![Energies at N = 20](figures/figure5.png)

**Figure 6.** The entropy at large q (Eq. 143) against the temperature. The right panel is ours: the difference from the large-N equations. The formula is within 0.034 of the solution for q = 4 at $T = 0.02\mathcal J$, and within 0.005 for q = 8. As the caption says, a larger q has more entropy at zero temperature.

![Entropy](figures/figure6.png)

## What could not be compared

- arxiv.org was not reachable from the machine. The text and the equations were read through a web reader that uses a small language model, from https://ar5iv.labs.arxiv.org/html/1711.08482 and https://arxiv.org/pdf/1711.08482. The abstract page lists v6 as the current version. The text of the PDF has no version stamp.
- The curves of Figs. 5 and 6.
- The path integral for q = 4 at fixed couplings (Eq. 108), and the steps with delta functions (Eqs. 112 to 114), are tested only through their results.
- The weights α and β in Eq. 183 are not in the notes. We used those of arXiv:1604.07818 (Eqs. 3.78 to 3.84, read in the same way) and tested them: without the factor 1/(1 − k) they give the ladder without rungs within 1e-6.

## Methods

- **Second solver.** [test/reference.py](../../test/reference.py) solves the large-N equations in imaginary time as an integral equation, with Gauss-Legendre points and a polynomial of degree 80. `sykx.large_n` uses a Fourier series on a uniform grid. They agree within 1e-10 for q = 2, 4 and 6 and βJ = 1, 10 and 40. The error of `large_n` falls with the fourth power of the grid spacing for G and the energy, and with the third for log Z.
- **Large q.** Solutions at q = 32, 64 and 128, extrapolated with $a + b/q + c/q^2$.
- **Low temperature.** Solutions at βJ = 100, 200 and 400, or 200, 400 and 800, extrapolated in the temperature.
- **Four-point function.** `four_point.ladder` sums the ladders on a grid. Its error falls with the square of the spacing, and two grids are extrapolated. `four_point.thermal_average` is exact at finite N.
- **Conformal limit.** Numerical Fourier integrals with the singular ends treated by a change of variables. The spectral sum has an integral that oscillates without decay, so it is multiplied by a function that is 1 up to $|{\rm Im}\,\lambda| \approx 30$.
- **Tolerances** were set from the expected errors. Three were set after a first look: the statistical test of G at finite N (the ratio of differences changes by less than 6%), the 10% in the test of the ladder at finite N, and the order of the extrapolation there.

## Cost

Two CPU cores, 7 GB of memory, no GPU, 64-bit numbers. Compilation is included.

| Run | Wall time |
| --- | --- |
| The tests of this section, with the slow ones | about 3 minutes |
| Four-point function at finite N, 17 sizes and temperatures | COST |
| The other tables and the figures | under a minute |

An earlier version of the finite-N run, with the same samples, took about 25 minutes and was repeated, so that the data come from the script in this folder. Its values were the same.

## Run it again

```sh
uv pip install -e ".[test]" "matplotlib>=3.9"
pytest test/test_sarosi_*.py --ledger benchmarks/syk-basics/data/ledger.csv
cd benchmarks/syk-basics
python finite_n.py --beta 1 --rescale --n 8 --samples 100000 --out /tmp/check.csv   # 40 s; compare with data/
python compare.py compute && python compare.py figures && python compare.py ledger
```

The commands for all rows of `data/four_point_finite_n.csv` are `--beta 1 --rescale` and `--beta 2 --rescale` with `--n 8 10 12 14 16 18 --samples 100000 50000 20000 6000 1500 300`, and `--beta 1` with the same sizes up to 16.

## Open checks

- Ask the author about the list above, and look for a corrected version.
- Read Figs. 5 and 6 from the source of the notes.
- A review by a person who knows the model.
