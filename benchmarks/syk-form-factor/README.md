# Black holes and random matrices

Reproduction of J. S. Cotler, G. Gur-Ari, M. Hanada, J. Polchinski, P. Saad, S. H. Shenker, D. Stanford, A. Streicher and M. Tezuka, *Black Holes and Random Matrices*, [arXiv:1611.04650](https://arxiv.org/abs/1611.04650) v3 (28 August 2018), [JHEP 05 (2017) 118](https://doi.org/10.1007/JHEP05(2017)118).

The paper diagonalizes the SYK Hamiltonian for many random couplings. It shows that the spectral form factor falls, dips, grows linearly (the ramp) and becomes constant (the plateau), as for random matrices, and it compares the ramp in the two-point function.

**Result.** At our sizes, N = 10 to 30, the levels have the random-matrix class and the degeneracy that the paper gives for each N. The plateaus agree with its formulas. So does the ramp at β = 0, within 4% for tJ > 100, which we tested for N = 16 to 26. The largest sizes of the paper, N = 32 and 34, are missing here, and we have 6 samples at N = 30 instead of 914. So everything that the paper states for N = 34 is compared by extrapolation only. These points do not agree, or not fully:

- Eq. 42, which gives the ramp from the density of levels, fails near the dip at β = 5. For N = 18 to 26 it is off by 4% to 22% for tJ > 100. Before the dip the deviation keeps growing: at N = 26 the ratio is 1.9 at tJ = 71 and 4.9 at tJ = 40.
- The ramp grows more slowly than t¹ at β = 1 and 5 for our N. The paper reports t¹ within a few percent at N = 34.
- The two-point function at N = 20 has a small signal where the paper has no ramp for this class.
- Eq. 58, for the correlation of the form factor in time, holds for short time differences, as the paper says. Even there it is off by 0.3% to 1.6% at N = 16. Two terms that the paper leaves out explain this and the failure at longer differences.
- Eq. 108, a formula for subleading saddle points that the authors call approximate, is not exact. It is off by up to 2.4% for the cases they tested.
- Our version of the large-N estimate in Fig. 7 is 4 times below the exact slope and 11 to 17 times below the exact ramp.
- A parabola in 1/N, as in the paper, does not fit our entropies below about T = 0.1 J and our energies below about T = 0.08 J, so the extrapolation to infinite N fails there.
- The printed fit for the 1/N part of the energy (Eq. 22) depends on a fit range that the paper does not state.

The drawn curves could not be read here, so no figure is compared point by point.

The record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code and checked by separate sessions of the same model ([audit.md](audit.md)). No person has reviewed it yet.

## Model and units

Eq. 6 of the paper, for q = 4:

$$H = \sum_{a<b<c<d} J_{abcd}\, \psi_a \psi_b \psi_c \psi_d, \qquad \{\psi_a, \psi_b\} = \delta_{ab}, \qquad \overline{J_{abcd}^2} = \frac{3!}{N^3} J^2.$$

- **Conversion.** `conventions.energy_factor("1611.04650", N)` is 1, so energies in units of J, and times and β in units of 1/J, are the same here and in the library.
- **Sign.** The paper leaves out the factor i^(q/2) = -1 of [NOTATION.md](../../NOTATION.md). With the same couplings its Hamiltonian is minus ours. The couplings are symmetric around zero, so no average changes.
- **Form factor.** g = <|Z(β,t)|²>/<Z(β)>², g_d = |<Z(β,t)>|²/<Z(β)>² and g_c = g - g_d with Z(β,t) = Tr exp(-βH - iHt) (Eqs. 10 to 12). The averages of numerator and denominator are separate, as in the paper. L = 2^(N/2).
- **Two-point function.** Eq. 49, G(t) = (1/N) Σ_i <Tr[exp(-βH) ψ_i(t) ψ_i]>/<Z(β)>, so G(0) = 1/2.
- **Thermodynamics.** Energies and entropies are per fermion, with natural logarithms. The entropy includes the degeneracy of the levels.

Equation numbers are those of the PDF of v3. The HTML version at ar5iv has higher numbers:

| Eqs. of the PDF | 5 to 35 | 42 to 51 | 55, 56 | 58 to 70 | 104 to 118 |
|---|---|---|---|---|---|
| Added at ar5iv | 1 | 2 | 3 | 4 | 5 |

## Ledger

Differences are ours minus paper. ± is one standard error of our value. All rows, with those that the ledger leaves out, are in [data/comparison.csv](data/comparison.csv). The errors come from

- differences between samples for most rows: the scatter of single samples, or leaving out one group of samples at a time;
- the scatter over late times for the plateaus of g and of the GUE matrices, and over times for the GUE rows on Eq. 42;
- the fit for the values extrapolated in N and the growth rates. These errors are multiplied by the square root of χ² per degree of freedom where it is above 1. For the growth rates, 5% is added to the error of every point first, or the half width of the error bar of Appendix H is used for the dip.

The gap ratios also count the error of 0.0001 of the reference, and the row for Fig. 3 that of our random matrices.

- **Matched**: the settings of the claim, a difference of at most 3 errors, and an error of at most 3%.
- **Partial**: N, the number of samples or another setting differs from the paper or is not printed, the difference is larger than 3 errors, or the error is larger than 3%. "Fewer samples, agrees" means a difference of at most 3 errors.
- **Consistency check**: the two sides are not independent.

The rule of 3 errors, the cut tJ > 100 for Eq. 42 and the other verdicts were written after we saw the numbers, so judge the differences.

<!-- ledger: written by scripts/ledger.py -->
| Target | Paper | Where printed | Ours | Ours - paper | Settings | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Largest difference between the levels of the two blocks, N = 10 (GUE) | 0 | App. A: two-fold degeneracy | 9.99e-16 J | +1e-15 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.004 | matched |
| Largest difference between the levels of the two blocks, N = 14 (GUE) | 0 | App. A: two-fold degeneracy | 3e-15 J | +3e-15 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.002 | matched |
| Largest difference between the levels of the two blocks, N = 18 (GUE) | 0 | App. A: two-fold degeneracy | 1.1e-14 J | +1.1e-14 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.0003 | matched |
| Largest difference between the levels of the two blocks, N = 22 (GUE) | 0 | App. A: two-fold degeneracy | 2.72e-14 J | +2.7e-14 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.0001 | matched |
| Largest difference between the levels of the two blocks, N = 26 (GUE) | 0 | App. A: two-fold degeneracy | 4.15e-14 J | +4.1e-14 J | 1 samples, full complex blocks. The smallest gap between other levels is 3e-05 | matched |
| Largest difference between the levels of the two blocks, N = 30 (GUE) | 0 | App. A: two-fold degeneracy | 1.37e-13 J | +1.4e-13 J | 1 samples, full complex blocks. The smallest gap between other levels is 5e-06 | matched |
| Largest split of the pairs in a block, N = 12 (GSE) | 0 | App. A: two-fold degeneracy | 1.67e-15 J | +1.7e-15 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.02 | matched |
| Largest split of the pairs in a block, N = 20 (GSE) | 0 | App. A: two-fold degeneracy | 1.31e-14 J | +1.3e-14 J | 20 samples, full complex blocks. The smallest gap between other levels is 0.0008 | matched |
| Mean gap ratio at N = 10 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59967 ± 0.00025 | +7.3e-05 | 200000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 12 (GSE) | 0.6744 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.67428 ± 0.00022 | -0.00012 | 100000 samples, middle half of each block. Our random matrices give 0.6744 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 14 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59963 ± 0.00016 | +3.4e-05 | 100000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 16 (GOE) | 0.5307 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.53084 ± 0.00012 | +0.00014 | 50000 samples, middle half of each block. Our random matrices give 0.5306 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 18 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59959 ± 0.00013 | -1.3e-05 | 40000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 20 (GSE) | 0.6744 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.67426 ± 0.00021 | -0.00014 | 6000 samples, middle half of each block. Our random matrices give 0.6744 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 22 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.6002 ± 0.0002 | +0.0006 | 4000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 24 (GOE) | 0.5307 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.53092 ± 0.00024 | +0.00022 | 800 samples, middle half of each block. Our random matrices give 0.5306 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 26 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.60057 ± 0.00045 | +0.00097 | 200 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 28 (GSE) | 0.6744 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.67304 ± 0.00066 | -0.0014 | 20 samples, middle half of each block. Our random matrices give 0.6744 +- 0.0002 | partial: fewer samples, agrees |
| Mean gap ratio at N = 30 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59967 ± 0.0013 | +6.6e-05 | 6 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | partial: fewer samples, agrees |
| Fig. 3: P(s) minus random matrices, largest bin, N = 30 (GUE) | excellent agreement | Fig. 3 and text: excellent agreement | -0.036094 ± 0.018 | -0.036 | bins of 0.05 with P > 0.01, matrices with L = 2048. Mean square deviation 1.35 errors^2 over 48 bins, at s = 0.975 | partial: fewer samples, no N = 32 |
| Plateau of g at N = 10, beta = 0 | 0.0625 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.062497 ± 1e-05 | -3.2e-06 | 200000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 12, beta = 0 | 0.03125 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.031261 ± 8.2e-06 | +1.1e-05 | 100000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 14, beta = 0 | 0.015625 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.015632 ± 3.8e-06 | +7.3e-06 | 100000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 16, beta = 0 | 0.0039062 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0039044 ± 1.7e-06 | -1.8e-06 | 50000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 18, beta = 0 | 0.0039062 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0039093 ± 1.7e-06 | +3e-06 | 40000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 20, beta = 0 | 0.0019531 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0019512 ± 2.3e-06 | -1.9e-06 | 6000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 22, beta = 0 | 0.00097656 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00097631 ± 1.3e-06 | -2.5e-07 | 4000 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 24, beta = 0 | 0.00024414 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00024503 ± 7.4e-07 | +8.9e-07 | 800 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 26, beta = 0 | 0.00024414 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00024481 ± 1.5e-06 | +6.7e-07 | 200 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 28, beta = 0 | 0.00012207 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00012191 ± 2.2e-06 | -1.6e-07 | 20 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Plateau of g at N = 30, beta = 0 | 6.1035e-05 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 5.9349e-05 ± 2.1e-06 | -1.7e-06 | 6 samples, 3e5 < tJ < 1e6 | partial: fewer samples, agrees |
| Late g over N_E Z(2 beta)/Z(beta)^2, minus 1, beta = 1: largest in units of its error | 0, from the same samples | Eq. 5 and Fig. 4 caption: 0 | 0.0065135 ± 0.0031 | +0.0065 | N = 24 | consistency check |
| Late g over N_E Z(2 beta)/Z(beta)^2, minus 1, beta = 5: largest in units of its error | 0, from the same samples | Eq. 5 and Fig. 4 caption: 0 | 0.0020325 ± 0.00098 | +0.002 | N = 20 | consistency check |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 16, beta = 0 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 0.99809 ± 0.0011 | -0.0019 | 20000 samples, at tJ = 711. The other two ensembles deviate by up to 0.54 and 1.56 | matched |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 18, beta = 0 | 1 | Eq. 42 | 0.99577 ± 0.0015 | -0.0042 | 20000 samples, at tJ = 225. The other two ensembles deviate by up to 0.42 and 0.78 | matched |
| g_c over Eq. 42 for GSE, largest deviation for tJ > 100, N = 20, beta = 0 | 1 | Eq. 42 and footnote 21, with the formula for GSE from Mehta's book | 1.0118 ± 0.0023 | +0.012 | 6000 samples, at tJ = 711. The other two ensembles deviate by up to 0.43 and 0.66 | partial: 1.2% off, 5.0 errors |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 22, beta = 0 | 1 | Eq. 42 | 1.0049 ± 0.0024 | +0.0049 | 4000 samples, at tJ = 2250. The other two ensembles deviate by up to 0.47 and 0.92 | matched |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 24, beta = 0 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 1.0171 ± 0.0056 | +0.017 | 800 samples, at tJ = 4001. The other two ensembles deviate by up to 0.95 and 2.79 | partial: 1.7% off, 3.1 errors |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 26, beta = 0 | 1 | Eq. 42 | 1.0379 ± 0.021 | +0.038 | 200 samples, at tJ = 127. The other two ensembles deviate by up to 0.48 and 1.04 | matched |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 16, beta = 1 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 0.99807 ± 0.0025 | -0.0019 | 20000 samples, at tJ = 225. The other two ensembles deviate by up to 0.50 and 1.40 | matched |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 18, beta = 1 | 1 | Eq. 42 | 0.9938 ± 0.0035 | -0.0062 | 20000 samples, at tJ = 127. The other two ensembles deviate by up to 0.40 and 0.72 | matched |
| g_c over Eq. 42 for GSE, largest deviation for tJ > 100, N = 20, beta = 1 | 1 | Eq. 42 and footnote 21, with the formula for GSE from Mehta's book | 1.0139 ± 0.0032 | +0.014 | 6000 samples, at tJ = 400. The other two ensembles deviate by up to 0.41 and 0.64 | partial: 1.4% off, 4.3 errors |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 22, beta = 1 | 1 | Eq. 42 | 0.98927 ± 0.0037 | -0.011 | 4000 samples, at tJ = 225. The other two ensembles deviate by up to 0.46 and 0.87 | matched |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 24, beta = 1 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 1.0263 ± 0.015 | +0.026 | 800 samples, at tJ = 127. The other two ensembles deviate by up to 0.94 and 2.70 | matched |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 26, beta = 1 | 1 | Eq. 42 | 1.0723 ± 0.035 | +0.072 | 200 samples, at tJ = 127. The other two ensembles deviate by up to 0.47 and 1.07 | partial: agrees, but the error is 3% |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 16, beta = 5 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 0.99202 ± 0.004 | -0.008 | 20000 samples, at tJ = 127. The other two ensembles deviate by up to 0.27 and 0.67 | matched |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 18, beta = 5 | 1 | Eq. 42 | 0.96458 ± 0.0072 | -0.035 | 20000 samples, at tJ = 127. The other two ensembles deviate by up to 0.32 and 0.41 | partial: 3.5% off, 4.9 errors |
| g_c over Eq. 42 for GSE, largest deviation for tJ > 100, N = 20, beta = 5 | 1 | Eq. 42 and footnote 21, with the formula for GSE from Mehta's book | 1.0457 ± 0.011 | +0.046 | 6000 samples, at tJ = 225. The other two ensembles deviate by up to 0.29 and 0.48 | partial: 4.6% off, 4.2 errors |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 22, beta = 5 | 1 | Eq. 42 | 0.93927 ± 0.0086 | -0.061 | 4000 samples, at tJ = 225. The other two ensembles deviate by up to 0.41 and 0.61 | partial: 6.1% off, 7.1 errors |
| g_c over Eq. 42 for GOE, largest deviation for tJ > 100, N = 24, beta = 5 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 1.1247 ± 0.032 | +0.12 | 800 samples, at tJ = 127. The other two ensembles deviate by up to 0.93 and 2.31 | partial: 12% off, 3.9 errors |
| g_c over Eq. 42 for GUE, largest deviation for tJ > 100, N = 26, beta = 5 | 1 | Eq. 42 | 1.2175 ± 0.075 | +0.22 | 200 samples, at tJ = 127. The other two ensembles deviate by up to 0.44 and 1.17 | partial: agrees, but the error is 7% |
| g_c over Eq. 42 for GUE at tJ = 71, N = 22, beta = 0 | 1 | Eq. 42 | 1.0216 ± 0.0055 | +0.022 | 4000 samples | partial: 2.2% off, 3.9 errors |
| g_c over Eq. 42 for GOE at tJ = 71, N = 24, beta = 0 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 1.0579 ± 0.015 | +0.058 | 800 samples | partial: 5.8% off, 3.8 errors |
| g_c over Eq. 42 for GUE at tJ = 71, N = 26, beta = 0 | 1 | Eq. 42 | 1.0286 ± 0.025 | +0.029 | 200 samples | matched |
| g_c over Eq. 42 for GUE at tJ = 71, N = 22, beta = 5 | 1 | Eq. 42 | 1.2547 ± 0.025 | +0.25 | 4000 samples | partial: 25% off, 10.0 errors |
| g_c over Eq. 42 for GOE at tJ = 71, N = 24, beta = 5 | 1 | Eq. 42 and footnote 21, with the formula for GOE from Mehta's book | 1.6177 ± 0.048 | +0.62 | 800 samples | partial: 62% off, 12.9 errors |
| g_c over Eq. 42 for GUE at tJ = 71, N = 26, beta = 5 | 1 | Eq. 42 | 1.8873 ± 0.15 | +0.89 | 200 samples | partial: 89% off, 5.9 errors |
| Ramp exponent at N = 18, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.96043 ± 0.00095 | -0.04 | 40000 samples | partial: smaller N |
| Ramp exponent at N = 22, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.96568 ± 0.001 | -0.034 | 4000 samples | partial: smaller N |
| Ramp exponent at N = 26, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.96434 ± 0.0037 | -0.036 | 200 samples | partial: smaller N |
| Ramp exponent at N = 30, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.9812 ± 0.014 | -0.019 | 6 samples | partial: smaller N |
| Ramp exponent at N = 18, beta = 1 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.92589 ± 0.0017 | -0.074 | 40000 samples | partial: smaller N |
| Ramp exponent at N = 22, beta = 1 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.93019 ± 0.006 | -0.07 | 4000 samples | partial: smaller N |
| Ramp exponent at N = 26, beta = 1 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.92898 ± 0.0067 | -0.071 | 200 samples | partial: smaller N |
| Ramp exponent at N = 30, beta = 1 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.96882 ± 0.028 | -0.031 | 6 samples | partial: smaller N |
| Ramp exponent at N = 18, beta = 5 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.74437 ± 0.024 | -0.26 | 40000 samples | partial: smaller N |
| Ramp exponent at N = 22, beta = 5 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.81886 ± 0.015 | -0.18 | 4000 samples | partial: smaller N |
| Ramp exponent at N = 26, beta = 5 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.84572 ± 0.038 | -0.15 | 200 samples | partial: smaller N |
| Ramp exponent at N = 30, beta = 5 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.8444 ± 0.12 | -0.16 | 6 samples | partial: smaller N |
| Plateau time at N = 34, beta = 5, from GUE sizes only | about 3e4 | Fig. 1 caption: 3e4 | 26114 ± 2.5e+03 1/J | -3.9e+03 1/J | extrapolated from N = 18, 22, 26, 30 | partial: extrapolated |
| Plateau time at N = 34, beta = 5 | about 3e4 | Fig. 1 caption: 3e4 | 19819 ± 5.9e+03 1/J | -1e+04 1/J | extrapolated from N = 10 to 30; chi^2 per degree of freedom 28, from the pattern in N mod 8 | partial: extrapolated |
| Growth of the plateau time with N at beta = 5 | 0.249 +- 0.014 | Appendix H: 0.249 +- 0.014 | 0.231 ± 0.019 | -0.018 | N = 10 to 30 | partial: smaller N |
| Growth of the plateau time with N at beta = 5, from GUE sizes only | 0.249 +- 0.014 | Appendix H: 0.249 +- 0.014 | 0.23788 ± 0.0094 | -0.011 | N = 18, 22, 26, 30 | partial: smaller N |
| Growth of the dip time with N at beta = 0 | no number | no printed number | 0.14952 ± 0.013 |  | N = 10 to 30 | partial: nothing printed |
| Growth of the dip time with N at beta = 1 | no number | no printed number | 0.1146 ± 0.0038 |  | N = 10 to 30 | partial: nothing printed |
| Growth of the dip time with N at beta = 5 | no number | no printed number | 0.098962 ± 0.009 |  | N = 10 to 30 | partial: nothing printed |
| Large-N equations: e0 | -0.0406 | Eq. 19 | -0.04063 J | -3e-05 J | sykx.large_n, fit for T <= 0.025 | matched |
| Large-N equations: half_c | 0.198 | Eq. 19 | 0.19802 J | +2e-05 J | sykx.large_n, fit for T <= 0.025 | matched |
| Large-N equations: c2 | -0.419 | text of Section 4, with its basis in footnote 13 | -0.4232 J | -0.0042 J | sykx.large_n, fit for T <= 0.025 | partial: a conjecture in the paper |
| Fig. 5: E/N at T = 0.02, extrapolated | no number | no printed number | -0.041198 ± 0.00079 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.04055; ours minus that is -0.00064; chi^2 per degree of freedom 20.2 | partial |
| Fig. 5: E/N at T = 0.05 | -0.039635 | Eq. 21, fit to its extrapolation | -0.039339 ± 0.0005 J | +0.0003 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 9.0 | partial: smaller N |
| Fig. 5: E/N at T = 0.05, extrapolated |  | no printed number | -0.039339 ± 0.0005 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.04018; ours minus that is +0.00085; chi^2 per degree of freedom 9.0 | partial: smaller N |
| Fig. 5: E/N at T = 0.1 | -0.038507 | Eq. 21, fit to its extrapolation | -0.038776 ± 0.0002 J | -0.00027 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.6 | partial: smaller N |
| Fig. 5: E/N at T = 0.1, extrapolated |  | no printed number | -0.038776 ± 0.0002 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.03902; ours minus that is +0.00025; chi^2 per degree of freedom 1.6 | partial: smaller N |
| Fig. 5: E/N at T = 0.2 | -0.035003 | Eq. 21, fit to its extrapolation | -0.035425 ± 0.00014 J | -0.00042 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.0 | partial: smaller N |
| Fig. 5: E/N at T = 0.2, extrapolated |  | no printed number | -0.035425 ± 0.00014 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.03547; ours minus that is +0.00005; chi^2 per degree of freedom 1.0 | partial: smaller N |
| Fig. 5: E/N at T = 0.3 | -0.031037 | Eq. 21, fit to its extrapolation | -0.031287 ± 0.00013 J | -0.00025 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.1 | partial: smaller N |
| Fig. 5: E/N, largest difference for 0.05 <= T <= 0.3 | -0.03689 | Eq. 21 | -0.037405 ± 0.00015 J | -0.00051 J | N = 16, 18, 20, 22, 24, 26, 28, 30. At T = 0.15 | partial: smaller N |
| Fig. 5: E/N with equal weights for all N, largest difference for 0.05 <= T <= 0.3 | -0.037241 | Eq. 21 | -0.03814 J | -0.0009 J | N = 16, 18, 20, 22, 24, 26, 28, 30. At T = 0.14 | partial: smaller N |
| 1/N part of the energy at T = 0.05 | -0.15814 | Eq. 22 | -0.17322 ± 0.019 J | -0.015 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 9.0 | partial: smaller N |
| 1/N part of the energy at T = 0.1 | -0.1011 | Eq. 22 | -0.088681 ± 0.0074 J | +0.012 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.6 | partial: smaller N |
| 1/N part of the energy at T = 0.2 | -0.0228 | Eq. 22 | -0.0016446 ± 0.0052 J | +0.021 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.0 | partial: smaller N |
| 1/N part of the energy at T = 0.3 | 0.0223 | Eq. 22 | 0.037889 ± 0.0048 J | +0.016 J | N = 16, 18, 20, 22, 24, 26, 28, 30. Chi^2 per degree of freedom 1.1 | partial: smaller N |
| 1/N part of the energy, largest difference for 0.05 <= T <= 0.3 | -0.056712 | Eq. 22 | -0.032305 ± 0.0055 J | +0.024 J | N = 16, 18, 20, 22, 24, 26, 28, 30. At T = 0.15 | partial: smaller N |
| 1/N part of the energy with equal weights for all N, largest difference for 0.05 <= T <= 0.3 | -0.056712 | Eq. 22 | -0.017629 J | +0.039 J | N = 16, 18, 20, 22, 24, 26, 28, 30. At T = 0.15 | partial: smaller N |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 22 (1.6; theory 3/2) | 3.1579 | +1.6 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.05 <= T <= 0.3 | partial: depends on the range |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 22 (1.6; theory 3/2) | 2.2151 | +0.62 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.05 <= T <= 0.5 | partial: depends on the range |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 22 (1.6; theory 3/2) | 1.6099 | +0.0099 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.1 <= T <= 0.5 | partial: depends on the range |
| Fig. 6: S/N at T = 0.02, extrapolated | no number | no printed number | 0.19668 ± 0.014 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.24010; ours minus that is -0.04342; chi^2 per degree of freedom 75.9 | partial |
| Fig. 6: S/N at T = 0.05, extrapolated | no number | no printed number | 0.25766 ± 0.005 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.25075; ours minus that is +0.00692; chi^2 per degree of freedom 43.0 | partial |
| Fig. 6: S/N at T = 0.1, extrapolated | no number | no printed number | 0.26791 ± 0.00088 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.26637; ours minus that is +0.00154; chi^2 per degree of freedom 4.2 | partial |
| Fig. 7: exact g over the slope of Eq. 47, N = 26, 10 <= tJ <= 60 | reasonably good | text: reasonably good agreement, at N = 34 | 4.1359 |  | beta = 5 is our choice, 200 samples. Median; the range is 3.8 to 4.3 | partial: settings not printed |
| Fig. 7: exact g over the slope of Eq. 47, N = 28, 10 <= tJ <= 60 | reasonably good | text: reasonably good agreement, at N = 34 | 3.9925 |  | beta = 5 is our choice, 20 samples. Median; the range is 3.8 to 4.1 | partial: settings not printed |
| Fig. 7: exact g over the slope of Eq. 47, N = 30, 10 <= tJ <= 60 | reasonably good | text: reasonably good agreement, at N = 34 | 4.072 |  | beta = 5 is our choice, 6 samples. Median; the range is 3.9 to 4.2 | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 26, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 11.291 |  | beta = 5 is our choice, 200 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 26, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.846 |  | beta = 5 is our choice, 200 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 28, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 16.603 |  | beta = 5 is our choice, 20 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 28, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.8577 |  | beta = 5 is our choice, 20 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 30, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 13.229 |  | beta = 5 is our choice, 6 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 30, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.9005 |  | beta = 5 is our choice, 6 samples | partial: settings not printed |
| Plateau of G(t) at N = 18, beta = 0 | about 0.0075 | Sec. 7: about 0.0075 | 0.0075562 ± 1.3e-06 | +5.6e-05 | 10000 samples. Late average 0.00755 +- 4e-06 | partial: agrees, but beta = 0 is inferred |
| Plateau of G(t) at N = 14, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.952e-34 ± 3.7e-37 | +3e-34 | 10000 samples. Late average 4.19e-06 +- 4e-05 | consistency check: built in |
| Plateau of G(t) at N = 16, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 0 ± 0 | +0 | 10000 samples. Late average -1.13e-05 +- 8e-06 | matched |
| Plateau of G(t) at N = 20, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 0 ± 0 | +0 | 1000 samples. Late average 6.44e-06 +- 3e-05 | matched |
| Plateau of G(t) at N = 22, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.2024e-34 ± 6.8e-37 | +2.2e-34 | 100 samples. Late average 3.67e-05 +- 4e-05 | consistency check: built in |
| Plateau of G(t) at N = 24, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.5143e-10 ± 2.5e-10 | +2.5e-10 | 50 samples. Late average -3.71e-05 +- 2e-05 | partial: fewer samples and fermions |
| G(t) averaged over 150 < tJ < 600 at N = 16, beta = 0 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | 3.5049e-06 ± 5.4e-06 | +3.5e-06 | 10000 samples | matched |
| G(t) averaged over 150 < tJ < 600 at N = 16, beta = 5 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | -1.9105e-06 ± 1.4e-05 | -1.9e-06 | 10000 samples | matched |
| G(t) averaged over 150 < tJ < 600 at N = 20, beta = 0 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | 4.975e-05 ± 5.8e-06 | +5e-05 | 1000 samples | partial: not 0, 8.6 errors |
| G(t) averaged over 150 < tJ < 600 at N = 20, beta = 5 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | 0.00028026 ± 4.1e-05 | +0.00028 | 1000 samples | partial: not 0, 6.9 errors |
| G(t) averaged over 150 < tJ < 600 at N = 24, beta = 0 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | -3.8103e-07 ± 4.2e-06 | -3.8e-07 | 50 samples | partial: fewer samples and fermions |
| G(t) averaged over 150 < tJ < 600 at N = 24, beta = 5 | no ramp | Sec. 7 and Fig. 9 caption: no ramp for N mod 8 = 0 and 4 | 1.2863e-05 ± 2e-05 | +1.3e-05 | 50 samples | partial: fewer samples and fermions |
| Lowest G(t) at N = 14, beta = 0 | -0.0078125 | Eq. 55 with G_p = 0: -1/L, as an estimate | -0.01195 ± 3.3e-05 | -0.0041 | 10000 samples, at tJ = 37 | partial: an estimate |
| Lowest G(t) at N = 22, beta = 0 | -0.00048828 | Eq. 55 with G_p = 0: -1/L, as an estimate | -0.0011294 ± 1.2e-05 | -0.00064 | 100 samples, at tJ = 87 | partial: an estimate |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 0 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.99699 ± 0.001 | -0.003 | 20000 samples, 1e6 < tJ < 1e8 | matched |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 1 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.99637 ± 0.00093 | -0.0036 | 20000 samples, 1e6 < tJ < 1e8 | partial: 0.36% off, 3.9 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 2 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.99407 ± 0.0016 | -0.0059 | 20000 samples, 1e6 < tJ < 1e8 | partial: 0.59% off, 3.8 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 4 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.81952 ± 0.027 | -0.18 | 20000 samples, 1e6 < tJ < 1e8 | partial: 18% off, 6.8 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 8 | 1 | Eq. 58, for small dt and levels without degeneracy | -0.52914 ± 0.19 | -1.5 | 20000 samples, 1e6 < tJ < 1e8 | partial: 1.5e+02% off, 8.1 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 0 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.98696 ± 0.0015 | -0.013 | 20000 samples, 1e6 < tJ < 1e8 | partial: 1.3% off, 8.5 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 1 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.98611 ± 0.0016 | -0.014 | 20000 samples, 1e6 < tJ < 1e8 | partial: 1.4% off, 8.8 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 2 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.98384 ± 0.0017 | -0.016 | 20000 samples, 1e6 < tJ < 1e8 | partial: 1.6% off, 9.7 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 4 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.97334 ± 0.0019 | -0.027 | 20000 samples, 1e6 < tJ < 1e8 | partial: 2.7% off, 14.2 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 8 | 1 | Eq. 58, for small dt and levels without degeneracy | 0.92118 ± 0.0031 | -0.079 | 20000 samples, 1e6 < tJ < 1e8 | partial: 7.9% off, 25.6 errors |
| Action of the saddle with n = 0 flipped, q = 4 | 0.5 | Eq. 108: (n + 1)/2, within a percent or so | 0.50669 per N | +0.0067 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 1 flipped, q = 4 | 1 | Eq. 108: (n + 1)/2, within a percent or so | 1.0163 per N | +0.016 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 2 flipped, q = 4 | 1.5 | Eq. 108: (n + 1)/2, within a percent or so | 1.5285 per N | +0.028 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 3 flipped, q = 4 | 2 | Eq. 108: (n + 1)/2, within a percent or so | 2.047 per N | +0.047 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 4 flipped, q = 4 | 2.5 | Eq. 108: (n + 1)/2, within a percent or so | 2.5403 per N | +0.04 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 5 flipped, q = 4 | 3 | Eq. 108: (n + 1)/2, within a percent or so | 2.9918 per N | -0.0081 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 6 flipped, q = 4 | 3.5 | Eq. 108, beyond the n = 0 to 5 of the paper | 3.4051 per N | -0.095 per N | extrapolated from beta J = 800, 1600, 3200 | not in the paper |
| Action of the saddle with n = 7 flipped, q = 4 | 4 | Eq. 108, beyond the n = 0 to 5 of the paper | 3.7875 per N | -0.21 per N | extrapolated from beta J = 800, 1600, 3200 | not in the paper |
| GUE near the center over Eq. 35: ramp, t < 1.8 L | 1 | Eq. 35 | 1.007 ± 0.0034 | +0.007 | L = 1024, 2000 samples, window 0.1 | matched |
| GUE near the center over Eq. 35: plateau, t > 2.2 L | 1 | Eq. 35 | 0.9946 ± 0.0044 | -0.0054 | L = 1024, 2000 samples, window 0.1 | matched |
| GUE g_c over Eq. 42, average for t > 100, beta = 0 | 1 | Eq. 42 with the semicircle, Eq. 29 | 0.99893 ± 0.0026 | -0.0011 | L = 4096, 600 samples. Rms deviation 1.06 errors | matched |
| GUE g_c over Eq. 42, average for t > 100, beta = 5 | 1 | Eq. 42 with the semicircle, Eq. 29 | 0.99605 ± 0.0026 | -0.004 | L = 4096, 600 samples. Rms deviation 1.07 errors | matched |
| GUE slope minus [J1(2t)/t]^2, largest for 0.2 < t < 3 | 0 | Eq. 30 | 2.0621e-06 ± 5.8e-06 | +2.1e-06 | L = 4096 | matched |
| GUE plateau times L at beta = 0 | 1 | Eq. 5 with Z(0) = L: 1 | 0.99927 ± 0.004 | -0.00073 | L = 4096 | matched |
| F(2,2) - 1 at N = 10 | 0.0095238 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0095664 ± 3.1e-05 | +4.3e-05 | 200000 samples | consistency check |
| F(2,2) - 1 at N = 12 | 0.0040404 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0040669 ± 1.8e-05 | +2.6e-05 | 100000 samples | consistency check |
| F(2,2) - 1 at N = 14 | 0.001998 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0020034 ± 8.9e-06 | +5.4e-06 | 100000 samples | consistency check |
| F(2,2) - 1 at N = 16 | 0.0010989 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0010891 ± 6.9e-06 | -9.8e-06 | 50000 samples | consistency check |
| F(2,2) - 1 at N = 18 | 0.00065359 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.00065578 ± 4.6e-06 | +2.2e-06 | 40000 samples | consistency check |
| F(2,2) - 1 at N = 20 | 0.0004128 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.00042355 ± 7.6e-06 | +1.1e-05 | 6000 samples | consistency check |
| Quenched over annealed g, minus 1, at N = 16, beta = 5, tJ = 100 | well within a percent | footnote 7: well within a percent | -0.0086804 ± 0.00065 |  | 20000 samples | partial: 0.9% |
| Quenched over annealed g, minus 1, at N = 22, beta = 5, tJ = 100 | well within a percent | footnote 7: well within a percent | -0.0041203 ± 0.0011 |  | 4000 samples | partial: settings not printed |
<!-- end of ledger -->

## Results by figure

- **Table in Section 3.1 and Appendix A, classes and degeneracies.** Each block has the class that the paper gives for N mod 8, for every N from 10 to 30. The mean gap ratio is within 0.0014 of its class, and the classes are 0.07 apart. N = 22 is 0.0006 high, 2.7 errors with that of the reference. The production runs use the degeneracy: they diagonalize one of the two blocks for N mod 8 = 2 and 6. We tested it with both full complex blocks, for 20 samples at each N from 10 to 24 and one sample at N = 26 and 30. The levels are equal within 1.4e-13 J where the paper has a two-fold degeneracy, and different for N mod 8 = 0 ([data/degeneracy.csv](data/degeneracy.csv)). N = 32 and 34 were not computed.
- **Fig. 3, gaps between levels.** The paper shows N = 30 and 32. Our N = 30 agrees with random matrices in all 48 bins within 3.0 errors. The mean square deviation is 1.4 errors², and 1.7 is expected for errors estimated from 6 samples. The other N from 16 to 28 cover all classes, with mean squares of 0.6 to 1.3. The largest deviation is 3.7 errors, in one of 57 bins at N = 24. ![Fig. 3](figures/figure3_gaps.png)
- **Fig. 4 and Fig. 12, the form factor and its parts.** Shown for N = 16 to 30 at β = 0, 1 and 5. The heights of the plateaus at β = 0 are 2/L, and 1/L for N mod 8 = 0. The ramp ends in a kink at N = 20 and 28, as the text says for GSE, and joins the plateau smoothly at N = 16 and 24. Eq. 42 predicts the ramp from the density of levels, with no free parameter. The formulas for GOE and GSE are from Mehta's book, because the paper prints only GUE. The table has the deviation of g_c in averages over a quarter of a decade: the largest one for tJ > 100, and the one at tJ = 71, which is before the dip for N ≥ 22 at β = 5.

   | N (class) | 16 (GOE) | 18 (GUE) | 20 (GSE) | 22 (GUE) | 24 (GOE) | 26 (GUE) |
   |---|---|---|---|---|---|---|
   | β = 0, tJ > 100 | -0.2% ± 0.1% | -0.4% ± 0.1% | +1.2% ± 0.2% | +0.5% ± 0.2% | +1.7% ± 0.6% | +3.8% ± 2.1% |
   | β = 1, tJ > 100 | -0.2% ± 0.2% | -0.6% ± 0.4% | +1.4% ± 0.3% | -1.1% ± 0.4% | +2.6% ± 1.5% | +7.2% ± 3.5% |
   | β = 5, tJ > 100 | -0.8% ± 0.4% | -3.5% ± 0.7% | +4.6% ± 1.1% | -6.1% ± 0.9% | +12.5% ± 3.2% | +21.8% ± 7.5% |
   | β = 0, tJ = 71 | +0.3% ± 0.3% | -0.2% ± 0.3% | +0.8% ± 0.5% | +2.2% ± 0.5% | +5.8% ± 1.5% | +2.9% ± 2.5% |
   | β = 1, tJ = 71 | -0.4% ± 0.3% | -0.5% ± 0.4% | +2.4% ± 0.7% | +5.2% ± 1.0% | +15.1% ± 1.8% | +14.9% ± 4.4% |
   | β = 5, tJ = 71 | -1.3% ± 0.6% | -2.6% ± 0.8% | +10.3% ± 1.4% | +25.5% ± 2.5% | +61.8% ± 4.8% | +88.7% ± 15.0% |

   The other two classes miss by 40% or more at β = 0. The deviations grow towards earlier times and for larger β. At β = 5 the ratio at tJ = 40 is 2.2, 3.4 and 4.9 for N = 22, 24 and 26. There a few levels at the lower edge dominate, and their positions vary from sample to sample, which Eq. 42 does not describe ([data/ramp.csv](data/ramp.csv)). ![Fig. 4](figures/figure4_form_factor.png) ![Fig. 12](figures/figure12_parts.png)
- **Fig. 1 and Fig. 10, N = 34.** Not computed at N = 34. We show N = 26 and 30 at β = 5. The paper prints a plateau time of about 3 × 10⁴ for N = 34. Our plateau times extrapolate to 2.6(3) × 10⁴ from the sizes in the same class (N = 18, 22, 26, 30) and to 2.0(6) × 10⁴ from all sizes. The text says that the ramp at N = 34 grows as t¹ within a few percent. It does not say at which β. Our exponents for N = 18, 22, 26 and 30 are 0.960(1), 0.966(1), 0.964(4) and 0.98(1) at β = 0, 0.926(2), 0.930(6), 0.929(7) and 0.97(3) at β = 1, and 0.74(2), 0.82(2), 0.85(4) and 0.84(12) at β = 5. At β = 5 they rise with N. We cannot confirm 1 for β > 0. One sample follows the average up to the dip and fluctuates by its own size after it, as the text says. ![Figs. 1 and 10](figures/figure1_10_samples.png)
- **Fig. 2, random matrices.** 600 samples with L = 4096 follow the semicircle formula before the dip and Eq. 42 after it, within the errors. The paper does not state its number of samples. ![Fig. 2](figures/figure2_gue.png)
- **Fig. 5 and Fig. 6, thermodynamics.** As in the paper, a parabola in 1/N goes through eight values of N at each temperature. Ours are 16 to 30, and the largest N of the paper is 32. For T ≥ 0.1 J the extrapolated energy is within 0.0003 J of the large-N equations and the entropy within 0.002. Below that the extrapolation gets worse: the entropy is 0.007 too high at T = 0.05 J and 0.043 too low at T = 0.02 J, and the energy 0.0009 J too high and 0.0006 J too low. The parabola stops fitting: χ² per degree of freedom for the energy and the entropy is 1.0 and 1.1 at T = 0.2 J, 1.6 and 4.2 at 0.1 J, 9 and 43 at 0.05 J, and 20 and 76 at 0.02 J. ![Figs. 5 and 6](figures/figure5_6_thermodynamics.png)
- **Fig. 7, the large-N estimate.** Eq. 42 with the large-N entropy, and Eq. 47, at our sizes. The slope is about 4 times higher in the exact levels for 10 ≤ tJ ≤ 60, the plateau 1.8 to 1.9 times and the ramp 11 to 17 times. The paper calls the agreement at N = 34 reasonably good, with order-one factors for the ramp and the plateau. We could not find its β or its extrapolation of the density. β = 5 and the leading order in N are our choices. The paper also uses a corrected version of Eq. 47 for the slope, and we use Eq. 47 as printed. ![Fig. 7](figures/figure7_estimate.png)
- **Fig. 8 and Fig. 9, two-point functions.** For N = 18 the paper prints a plateau of about 0.0075, and we find 0.00756 at β = 0. β is not stated next to the number. At β = 5 we find 0.0122, and the plateau of the form factor that is printed with it, about 0.004, also fits only β = 0 (0.0039). A plateau appears only for N mod 8 = 2, as in Section 7. A clear ramp appears for 2 and 6. For 6 it comes from below: G is negative at the dip and returns to 0, as Eq. 55 says without a plateau. For 0 and 4 the paper has no ramp. We find none at N = 16 and 24, but a small positive signal at N = 20: the average of G over 150 < tJ < 600 is 5.0(6) × 10⁻⁵ at β = 0 and 2.8(4) × 10⁻⁴ at β = 5. This is 8 to 70 times smaller than the changes of G on the ramps at N = 18 and 22. N = 12, in the same class, has a peak of 0.0128(3) at tJ = 93 for β = 0, where N = 16 has decayed to less than 3 × 10⁻⁵. We do not know the cause. The sample numbers of Fig. 9 are those of the paper for N = 14 to 22. N = 24 has 50 samples instead of 100 and 8 of the 24 fermions, and N = 26 in Fig. 8 has 6 samples and 4 fermions. ![Figs. 8 and 9](figures/figure8_9_two_point.png)
- **Fig. 11, subleading saddle points.** See below. ![Fig. 11](figures/figure11_saddles.png)
- **Fig. 13, dip time and plateau time.** The definitions are those of Appendix H, applied to g averaged over 1/16 of a decade in time. At β = 5 the plateau time grows as exp(0.231(19) N), and the paper has 0.249 ± 0.014 from its fit and 0.27 from the entropy (Eq. 118). A single exponential does not fit our points (χ² per degree of freedom 28), because the plateau time depends on N mod 8. For N = 18, 22, 26 and 30 alone the rate is 0.238(9). The dip time grows more slowly, with rates 0.10 to 0.15. As the paper says, a power law in N describes the dip time as well as an exponential. Our rates for the dip decrease with β, 0.150(13), 0.115(4) and 0.099(9) for β = 0, 1 and 5, while the paper sees no clear dependence. For N ≥ 14 ours are 0.104(15), 0.095(7) and 0.085(11), without a clear dependence. The dip of a run with few samples is uncertain: at N = 30 and β = 5 it is at tJ = 157 with the average over 1/16 of a decade and at 355 without it. ![Figs. 13 and 14](figures/figure13_14_times.png)
- **Fig. 14, height of the plateau.** N_E Z(2β)/Z(β)² for β up to 20 and N = 10 to 30, with the pattern in N mod 8. The late average of g agrees with it within 2.1 errors at every N. Both sides use the same samples, so this checks the degeneracies and the times, not the levels.
- **Fig. 15, density of levels.** N = 10 to 30 with the bins of the caption. The paper prints no number for it. The second and fourth moments agree with the exact averages within 1.9 errors at every N (`Tr H^2` and `Tr H^4` in the comparison file). ![Fig. 15](figures/figure15_density.png)
- **Section 8, Eq. 58.** For times on the plateau, the correlation of |Z|² at t and t + dt should be <Z(2β)>² g(dt; 2β), for small dt and levels without degeneracy. At N = 16 this holds within 0.6% at β = 0 and 1.6% at β = 2.5 for dt ≤ 2/J. It fails for larger dt: at β = 0 the ratio is 0.82 at dt = 4/J and negative from 8/J on. The formula counts the pairs with all four levels equal twice, and it leaves out that Z(2β) differs between samples. With the two missing terms, -<Z(4β)> and the variance of Z(2β), the formula agrees within 1.7 errors at every dt up to 40/J, for β = 0 and 2.5. For levels with degeneracy d the first and the last term get a factor d² and the middle one d³. N = 18 agrees with that within 2.0 errors ([data/autocorrelation.csv](data/autocorrelation.csv)).
- **Footnote 7.** The paper says that annealed and quenched averages of g stay well within a percent of each other and that the difference seems to fall with N. The largest difference in our tests, at β = 5, is 0.9% at N = 16, 0.7% at N = 18, 0.5% at N = 20 and 0.4% at N = 22.
- **Appendix F.** f_2 = 1/binomial(N, 4) agrees with the fluctuations of Tr H² in our samples for N = 10 to 20, and the two printed forms of f_k agree with each other. Tr H² is a sum of squared couplings in every sample, so this is only a consistency check.

## Differences from the paper

Eqs. 42 and 58, the ramp exponent and the signal at N = 20 are described above. The others are:

1. **Eq. 108, subleading saddle points at q = 4.** The paper gives the difference of the action to the main saddle as N[iπ + (n + 1)/2 + O(1/βJ)], says that it agrees "within a percent or so" with numerics for n = 0 to 5, and is not sure that it is exact. Our real parts for βJ → ∞ are

   | n | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
   |---|---|---|---|---|---|---|---|---|
   | Ours | 0.5067 | 1.0163 | 1.5285 | 2.0470 | 2.5403 | 2.9919 | 3.4051 | 3.7875 |
   | (n + 1)/2 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 |
   | Relative difference | +1.3% | +1.6% | +1.9% | +2.4% | +1.6% | -0.3% | -2.7% | -5.3% |

   The corrections fall as 1/βJ up to βJ = 6400, and grids of 2^14 to 2^17 points agree within 3 × 10⁻⁵ ([data/saddle_checks.csv](data/saddle_checks.csv)). So the formula is a good approximation for small n and not exact. At the βJ of Fig. 11 the differences from it are larger, for example 0.596 for n = 0. The conclusion of the paper, that these saddles are suppressed by about exp(-N/2) or more, is not affected.
2. **Eq. 22, the 1/N part of the energy.** Our values are 0.012 to 0.024 J above the printed fit for 0.1 ≤ T/J ≤ 0.3, two to 4.5 errors. They depend on the method: with equal weights for all N they are up to 0.039 J above it. The coefficient of T, 1.6 in the paper with 3/2 expected, is 1.6, 2.2 or 3.2 in our fits, depending on the range of T. The paper does not state its range or weights, so its agreement with 3/2 cannot be confirmed from our data.
3. **Eq. 21, the extrapolated energy.** Our values are within 0.0005 J of the printed fit for 0.05 ≤ T/J ≤ 0.3, which is up to 3.5 of our errors. With equal weights for all N they are up to 0.0009 J below it. The fit itself is 0.0005 J above the large-N equations for 0.05 ≤ T/J ≤ 0.2.
4. **Fig. 6, entropy at low temperature.** The text says that the extrapolation captures the entropy at zero temperature. With our N it does not: the parabola in 1/N stops fitting below about T = 0.1 J, because the entropy at finite N falls towards zero. The figure may not go so low.
5. **Fig. 7.** Our version of the estimate is about 4 times below the exact slope and 11 to 17 times below the exact ramp at N = 26 to 30, more than the text suggests for N = 34. See above.

## What could not be compared

arxiv.org and the figure files were not reachable from the machine that ran this work. The text, equations and captions were read through a web reader that uses a small language model, from https://ar5iv.labs.arxiv.org/html/1611.04650 and https://arxiv.org/pdf/1611.04650v3.

- The curves in Figs. 1 to 15 exist only as drawings. We read no value from them.
- Not calculated: N = 32 and 34; the holographic limit of the slope and the ramp (Eqs. 43 to 46 and 48); the decay time of the autocorrelation in Section 8; the double-scaled limit (Appendix B); the integral of Appendix C; the ramp at q = 2 (Appendix E). Section 9 is about super-Yang-Mills theory.

## Sizes and samples

| N | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 | 26 | 28 | 30 | 32 | 34 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Paper, spectrum | 21,600,000 | 10,800,000 | 5,400,000 | 1,200,000 | 600,000 | 240,000 | 120,000 | 48,000 | 10,000 | 3,000 | 914 | 516 | 90 |
| Ours, spectrum | 200,000 | 100,000 | 100,000 | 50,000 | 40,000 | 6,000 | 4,000 | 800 | 200 | 20 | 6 | - | - |
| Ours, minutes | 0.3 | 0.4 | 0.5 | 1.5 | 3 | 5 | 9 | 10 | 25 | 36 | 34 | | |
| Paper, two-point function | | not shown | 10,000 | 10,000 | 10,000 | 1,000 | 100 | 100 | not stated | | | | |
| Ours, two-point function | | 10,000 | 10,000 | 10,000 | 10,000 | 1,000 | 100 | 50 | 6 | | | | |
| Ours, minutes | | 1 | 2 | 6 | 20 | 16 | 9 | 17 | 9 | | | | |

## Methods

- **Levels.** `sykx.spectrum` builds each block from `SYK` and uses the time reversal of Appendix A: real matrices for N mod 8 = 0, one of the two blocks for 2 and 6, and one level of each pair for 4. A sample is fixed by N and its label. Tr H = 0 and Tr H² = 2^(N/2-4) Σ J² hold for every sample to 1e-11. Its matrices agree bit by bit with those of `SYK.block`. The scripts call LAPACK from MKL if it is installed, which is five times faster here than OpenBLAS and agrees to 4e-14.
- **Averages.** g_d from M samples is too large by g_c/M on average. `sykx.form_factor` subtracts this. The paper does not, so the late noise in its g_d is positive.
- **Dip and plateau time.** The dip is the smallest g, and its error bar is the range with g < 1.04 times the smallest. The ramp is a power law fitted from 5 dip times, or from 0.4 times the plateau if g is already above 0.7 times it, up to 0.7 times the plateau. These are the rules of Appendix H. The average of g over 1/16 of a decade and a floor of 5% on the errors of the fits in N are our choices. Without the average, noise moves the dip, and both dips are in [data/times.csv](data/times.csv). At N = 10 and β = 1 the window of the rule is empty, so there is no plateau time.
- **Test of Eq. 42.** The density of levels comes from the first half of the samples and g_c from the second half. The errors include both.
- **Large N.** `sykx.large_n` solves the Schwinger-Dyson equations on the same temperatures.
- **Saddle points.** The solutions start from q = 2 with G- at the frequencies n and -n-1 (Eq. 105) and follow q to 4 in 40 steps. With 120 steps they are the same. The iteration of the paper diverged for us from n = 2 on, so we use Newton steps, with residuals below 1e-9.

## Cost

2 CPU cores, 7 GB of memory, no GPU, 64-bit numbers. The times are wall times on both cores: 124 minutes for the levels, 80 for the two-point functions, about 15 for the averages, 7 for the random matrices, 7 for the saddle points, 7 for the degeneracies and 4 for the other tests. That is about 4 hours. The averages were computed twice, because the first errors of the runs with few samples were too small. Two failed attempts are not included: one reduction that ran out of memory and one run of the saddle points that diverged, about 5 minutes together.

## Run it again

```sh
pip install -e ".[test]" matplotlib xarray netCDF4 mkl     # in the root of the repository; mkl is optional
cd benchmarks/syk-form-factor/scripts
python levels.py 16 50000            # N and samples, as in the table; continues from saved files
python correlators.py 18 10000 --group 250
python correlators.py 24 50 --group 5 --fermions 8
python correlators.py 26 6 --group 1 --fermions 4
python random_matrices.py
python reduce.py 16 18               # each N
python reduce.py --collect
python collect_correlators.py
python correlation_tests.py
python degeneracy.py && python degeneracy.py --large
python large_n_curves.py
python saddles.py
python compare.py && python ledger.py && python figures.py
```

The raw levels are in `runs/`, which is not in git. The levels for N = 26, 28 and 30 are also in [data/](data/) as 32-bit numbers, because they take long to compute.

## Open checks

- N = 32 and more samples at N = 28 and 30. N = 32 needs real 32768 × 32768 matrices, 8.6 GB each in 64 bits, and N = 34 complex 65536 × 65536 matrices, 69 GB.
- The curves of the figures, from the arXiv source, to compare point by point.
- The temperature range and the weights behind Eqs. 21 and 22, and the density of levels behind Fig. 7.
- The gap ratio at N = 22 with more samples, to see if the 2.7 errors stay.
