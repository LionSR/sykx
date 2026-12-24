# Black holes and random matrices

Reproduction of J. S. Cotler, G. Gur-Ari, M. Hanada, J. Polchinski, P. Saad, S. H. Shenker, D. Stanford, A. Streicher and M. Tezuka, *Black Holes and Random Matrices*, [arXiv:1611.04650](https://arxiv.org/abs/1611.04650) v3 (28 August 2018), [JHEP 05 (2017) 118](https://doi.org/10.1007/JHEP05(2017)118).

The paper diagonalizes the SYK Hamiltonian for many random couplings. It shows that the spectral form factor falls, dips, grows linearly (the ramp) and becomes constant (the plateau), as for random matrices, and it compares the ramp in the two-point function.

**Result.** At our sizes, N = 10 to 30, the levels follow the random-matrix class that the paper gives for each N, and the shape of the ramp, the plateaus and the late two-point functions agree with its formulas. The largest sizes of the paper, N = 32 and 34, are missing here, and we have 6 samples at N = 30 instead of 914. So everything that the paper states for N = 34 is compared by extrapolation only. Three things need attention:

- Eq. 113, a formula for subleading saddle points that the authors call approximate, is not exact. It is off by up to 2.4% for the cases they tested.
- The extrapolation of the entropy to infinite N fails below T = 0.05 J in our data.
- The printed fit for the 1/N part of the energy (Eq. 23) depends on a fit range that the paper does not state.

The drawn curves could not be read here, so no figure is compared point by point.

The record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code and checked by a separate session of the same model ([audit.md](audit.md)). No person has reviewed it yet.

## Model and units

Eq. 7 of the paper, for q = 4:

$$H = \sum_{a<b<c<d} J_{abcd}\, \psi_a \psi_b \psi_c \psi_d, \qquad \{\psi_a, \psi_b\} = \delta_{ab}, \qquad \overline{J_{abcd}^2} = \frac{3!}{N^3} J^2.$$

- **Conversion.** `conventions.energy_factor("1611.04650", N)` is 1, so energies in units of J, and times and β in units of 1/J, are the same here and in the library.
- **Sign.** The paper leaves out the factor i^(q/2) = -1 of [NOTATION.md](../../NOTATION.md). With the same couplings its Hamiltonian is minus ours. The couplings are symmetric around zero, so no average changes.
- **Form factor.** g = <|Z(β,t)|²>/<Z(β)>², g_d = |<Z(β,t)>|²/<Z(β)>² and g_c = g - g_d with Z(β,t) = Tr exp(-βH - iHt) (Eqs. 11 to 13). The averages of numerator and denominator are separate, as in the paper. L = 2^(N/2).
- **Two-point function.** Eq. 51, G(t) = (1/N) Σ_i <Tr[exp(-βH) ψ_i(t) ψ_i]>/<Z(β)>, so G(0) = 1/2.
- **Thermodynamics.** Energies and entropies are per fermion, with natural logarithms. The entropy includes the degeneracy of the levels.

Equation numbers are those of ar5iv, which shows v3: its text has the "Note added" on the corrected plots and their sample numbers.

## Ledger

Differences are ours minus paper. ± is one standard error of our value from leaving out one group of samples at a time. All rows, with those that the ledger leaves out, are in [data/comparison.csv](data/comparison.csv).

"Matched" means that the calculation has the settings of the claim and agrees within its error. "Partial" means that N, the number of samples or a setting differs from the paper or is not printed. A consistency check compares our run with itself. The verdicts were written after we saw the numbers, so judge the differences.

<!-- ledger: written by scripts/ledger.py -->
| Target | Paper | Where printed | Ours | Ours - paper | Settings | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Mean gap ratio at N = 16 (GOE) | 0.5307 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.53084 ± 0.00012 | +0.00014 | 50000 samples, middle half of each block. Our random matrices give 0.5306 +- 0.0002 | matched |
| Mean gap ratio at N = 18 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59959 ± 0.00013 | -1.3e-05 | 40000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | matched |
| Mean gap ratio at N = 20 (GSE) | 0.6744 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.67426 ± 0.00021 | -0.00014 | 6000 samples, middle half of each block. Our random matrices give 0.6744 +- 0.0002 | matched |
| Mean gap ratio at N = 22 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.6002 ± 0.0002 | +0.0006 | 4000 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | matched |
| Mean gap ratio at N = 24 (GOE) | 0.5307 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.53092 ± 0.00024 | +0.00022 | 800 samples, middle half of each block. Our random matrices give 0.5306 +- 0.0002 | matched |
| Mean gap ratio at N = 26 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.60057 ± 0.00045 | +0.00097 | 200 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | matched |
| Mean gap ratio at N = 28 (GSE) | 0.6744 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.67304 ± 0.00064 | -0.0014 | 20 samples, middle half of each block. Our random matrices give 0.6744 +- 0.0002 | matched |
| Mean gap ratio at N = 30 (GUE) | 0.5996 | class: table in Sec. 3.1; value: arXiv:1212.5611, Table I | 0.59967 ± 0.0012 | +6.6e-05 | 6 samples, middle half of each block. Our random matrices give 0.5997 +- 0.0002 | matched |
| Fig. 3: P(s) minus random matrices, largest bin, N = 30 (GUE) | excellent agreement | Fig. 3 and text: excellent agreement | -0.036094 ± 0.017 | -0.036 | bins of 0.05 with P > 0.01, matrices with L = 2048. Mean square deviation 1.52 errors^2 over 48 bins, at s = 0.975 | partial: no N = 32 |
| Plateau of g at N = 10, beta = 0 | 0.0625 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.062497 ± 1e-05 | -3.2e-06 | 200000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 12, beta = 0 | 0.03125 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.031261 ± 8.2e-06 | +1.1e-05 | 100000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 14, beta = 0 | 0.015625 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.015632 ± 3.8e-06 | +7.3e-06 | 100000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 16, beta = 0 | 0.0039062 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0039044 ± 1.7e-06 | -1.8e-06 | 50000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 18, beta = 0 | 0.0039062 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0039093 ± 1.7e-06 | +3e-06 | 40000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 20, beta = 0 | 0.0019531 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.0019512 ± 2.3e-06 | -1.9e-06 | 6000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 22, beta = 0 | 0.00097656 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00097631 ± 1.3e-06 | -2.5e-07 | 4000 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 24, beta = 0 | 0.00024414 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00024503 ± 7.4e-07 | +8.9e-07 | 800 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 26, beta = 0 | 0.00024414 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00024481 ± 1.5e-06 | +6.7e-07 | 200 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 28, beta = 0 | 0.00012207 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 0.00012191 ± 2.2e-06 | -1.6e-07 | 20 samples, 3e5 < tJ < 1e6 | matched |
| Plateau of g at N = 30, beta = 0 | 6.1035e-05 | Sec. 3.1: 2/L, or 1/L for N mod 8 = 0 | 5.9349e-05 ± 2.1e-06 | -1.7e-06 | 6 samples, 3e5 < tJ < 1e6 | matched |
| Late g over N_E Z(2 beta)/Z(beta)^2, minus 1, beta = 1: largest in units of its error | 1, from the same samples | Eq. 6 and Fig. 4 caption | 0.0065135 ± 0.0031 | +0.0065 | N = 24 | consistency check |
| Late g over N_E Z(2 beta)/Z(beta)^2, minus 1, beta = 5: largest in units of its error | 1, from the same samples | Eq. 6 and Fig. 4 caption | 0.0020325 ± 0.00098 | +0.002 | N = 20 | consistency check |
| g_c over Eq. 44 for GOE, largest deviation for tJ > 100, N = 16, beta = 0 | 1 | Eq. 44, with the density of separate samples | 0.99812 ± 0.0012 | -0.0019 | 20000 samples, at tJ = 711. The other two ensembles deviate by up to 0.54 and 1.56 | matched |
| g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 18, beta = 0 | 1 | Eq. 44, with the density of separate samples | 0.9951 ± 0.0015 | -0.0049 | 20000 samples, at tJ = 127. The other two ensembles deviate by up to 0.42 and 0.78 | partial: 0.5% off, 3.3 errors |
| g_c over Eq. 44 for GSE, largest deviation for tJ > 100, N = 20, beta = 0 | 1 | Eq. 44, with the density of separate samples | 1.0119 ± 0.0024 | +0.012 | 6000 samples, at tJ = 711. The other two ensembles deviate by up to 0.43 and 0.66 | partial: 1.2% off, 4.9 errors |
| g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 22, beta = 0 | 1 | Eq. 44, with the density of separate samples | 0.99377 ± 0.0032 | -0.0062 | 4000 samples, at tJ = 225. The other two ensembles deviate by up to 0.47 and 0.92 | matched |
| g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 18, beta = 5 | 1 | Eq. 44, with the density of separate samples | 0.96352 ± 0.0011 | -0.036 | 20000 samples, at tJ = 127. The other two ensembles deviate by up to 0.32 and 0.41 | partial: 3.6% off, 32.1 errors |
| g_c over Eq. 44 for GUE, largest deviation for tJ > 100, N = 22, beta = 5 | 1 | Eq. 44, with the density of separate samples | 0.93683 ± 0.0029 | -0.063 | 4000 samples, at tJ = 225. The other two ensembles deviate by up to 0.41 and 0.61 | partial: 6.3% off, 21.9 errors |
| Ramp exponent at N = 26, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.96434 ± 0.0037 | -0.036 | 200 samples | partial: smaller N |
| Ramp exponent at N = 30, beta = 0 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.9812 ± 0.014 | -0.019 | 6 samples | partial: smaller N |
| Ramp exponent at N = 30, beta = 5 (GUE) | 1 | Sec. 3.1: 1 within a few percent, at N = 34 | 0.8444 ± 0.12 | -0.16 | 6 samples | partial: smaller N |
| Plateau time at N = 34, beta = 5, from GUE sizes only | about 3e4 | Fig. 1 caption: 3e4 | 26114 ± 2.5e+03 1/J | -3.9e+03 1/J | extrapolated from N = 18, 22, 26, 30 | partial: extrapolated |
| Plateau time at N = 34, beta = 5 | about 3e4 | Fig. 1 caption: 3e4 | 19819 ± 5.9e+03 1/J | -1e+04 1/J | extrapolated from N = 10 to 30 | partial: extrapolated |
| Growth of the plateau time with N at beta = 5 | 0.249 +- 0.014 | Appendix H: 0.249 +- 0.014 | 0.231 ± 0.019 | -0.018 | N = 10 to 30 | partial: smaller N |
| Growth of the dip time with N at beta = 0 | no number | no printed number | 0.14952 ± 0.013 |  | N = 10 to 30 | partial: nothing printed |
| Growth of the dip time with N at beta = 1 | no number | no printed number | 0.1146 ± 0.0038 |  | N = 10 to 30 | partial: nothing printed |
| Growth of the dip time with N at beta = 5 | no number | no printed number | 0.098962 ± 0.009 |  | N = 10 to 30 | partial: nothing printed |
| Large-N equations: e0 | -0.0406 | Eq. 20 | -0.04063 J | -3e-05 J | sykx.large_n, fit for T <= 0.025 | matched |
| Large-N equations: half_c | 0.198 | Eq. 20 | 0.19802 J | +2e-05 J | sykx.large_n, fit for T <= 0.025 | matched |
| Large-N equations: c2 | -0.419 | footnote 13 | -0.4232 J | -0.0042 J | sykx.large_n, fit for T <= 0.025 | partial: a conjecture in the paper |
| Fig. 5: E/N at T = 0.05 | -0.039635 | Eq. 22, fit to its extrapolation | -0.039339 ± 0.00017 J | +0.0003 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| Fig. 5: E/N at T = 0.05, extrapolated |  | no printed number | -0.039339 ± 0.00017 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.04018; ours minus that is +0.00085 | partial: smaller N |
| Fig. 5: E/N at T = 0.1 | -0.038507 | Eq. 22, fit to its extrapolation | -0.038776 ± 0.00015 J | -0.00027 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| Fig. 5: E/N at T = 0.1, extrapolated |  | no printed number | -0.038776 ± 0.00015 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.03902; ours minus that is +0.00025 | partial: smaller N |
| Fig. 5: E/N at T = 0.2 | -0.035003 | Eq. 22, fit to its extrapolation | -0.035425 ± 0.00014 J | -0.00042 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| Fig. 5: E/N at T = 0.2, extrapolated |  | no printed number | -0.035425 ± 0.00014 J |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give -0.03547; ours minus that is +0.00005 | partial: smaller N |
| Fig. 5: E/N at T = 0.3 | -0.031037 | Eq. 22, fit to its extrapolation | -0.031287 ± 0.00012 J | -0.00025 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| 1/N part of the energy at T = 0.05 | -0.15814 | Eq. 23 | -0.17322 ± 0.0063 J | -0.015 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| 1/N part of the energy at T = 0.1 | -0.1011 | Eq. 23 | -0.088681 ± 0.0058 J | +0.012 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| 1/N part of the energy at T = 0.2 | -0.0228 | Eq. 23 | -0.0016446 ± 0.0051 J | +0.021 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| 1/N part of the energy at T = 0.3 | 0.0223 | Eq. 23 | 0.037889 ± 0.0046 J | +0.016 J | N = 16, 18, 20, 22, 24, 26, 28, 30 | partial: smaller N |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 23 (1.6; theory 3/2) | 3.1579 | +1.6 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.05 <= T <= 0.3 | partial: depends on the range |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 23 (1.6; theory 3/2) | 2.2151 | +0.62 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.05 <= T <= 0.5 | partial: depends on the range |
| Coefficient a of T in the 1/N energy | 1.6 | Eq. 23 (1.6; theory 3/2) | 1.6099 | +0.0099 | N = 16, 18, 20, 22, 24, 26, 28, 30; cubic on 0.1 <= T <= 0.5 | partial: depends on the range |
| Fig. 6: S/N at T = 0.02, extrapolated | no number | no printed number | 0.19668 ± 0.0017 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.24010; ours minus that is -0.04342 | partial |
| Fig. 6: S/N at T = 0.05, extrapolated | no number | no printed number | 0.25766 ± 0.00077 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.25075; ours minus that is +0.00692 | partial |
| Fig. 6: S/N at T = 0.1, extrapolated | no number | no printed number | 0.26791 ± 0.00043 |  | N = 16, 18, 20, 22, 24, 26, 28, 30. Large-N equations give 0.26637; ours minus that is +0.00154 | partial |
| Fig. 7: exact g_c over the large-N estimate, N = 26, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 11.291 |  | beta = 5, 200 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 26, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.846 |  | beta = 5, 200 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 28, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 16.603 |  | beta = 5, 20 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 28, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.8577 |  | beta = 5, 20 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 30, ramp, tJ = 1000 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 13.229 |  | beta = 5, 6 samples | partial: settings not printed |
| Fig. 7: exact g_c over the large-N estimate, N = 30, plateau, tJ = 3e5 | order-one factors | text: ramp and plateau differ by order-one factors, at N = 34 | 1.9005 |  | beta = 5, 6 samples | partial: settings not printed |
| Plateau of G(t) at N = 18, beta = 0 | about 0.0075 | Sec. 7: about 0.0075 | 0.0075562 ± 1.3e-06 | +5.6e-05 | 10000 samples. Late average 0.00755 +- 4e-06 | matched |
| Plateau of G(t) at N = 14, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.952e-34 ± 3.7e-37 | +3e-34 | 10000 samples. Late average 4.19e-06 +- 4e-05 | matched |
| Plateau of G(t) at N = 16, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 0 ± 0 | +0 | 10000 samples. Late average -1.13e-05 +- 8e-06 | matched |
| Plateau of G(t) at N = 20, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 0 ± 0 | +0 | 1000 samples. Late average 6.44e-06 +- 3e-05 | matched |
| Plateau of G(t) at N = 22, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.2024e-34 ± 6.8e-37 | +2.2e-34 | 100 samples. Late average 3.67e-05 +- 4e-05 | matched |
| Plateau of G(t) at N = 24, beta = 5 | 0 | Sec. 7: zero unless N mod 8 = 2 | 2.5143e-10 ± 2.5e-10 | +2.5e-10 | 50 samples. Late average -3.71e-05 +- 2e-05 | partial: fewer samples and fermions |
| Lowest G(t) at N = 14, beta = 0 | -0.0078125 | Eq. 58 with G_p = 0: -1/L, as an estimate | -0.01195 ± 3.3e-05 | -0.0041 | 10000 samples, at tJ = 37 | partial: an estimate |
| Lowest G(t) at N = 22, beta = 0 | -0.00048828 | Eq. 58 with G_p = 0: -1/L, as an estimate | -0.0011294 ± 1.2e-05 | -0.00064 | 100 samples, at tJ = 87 | partial: an estimate |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 0 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.99699 ± 0.001 | -0.003 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | matched |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 1 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.99637 ± 0.00093 | -0.0036 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | partial: 0.4% off, 3.9 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 0, dt = 2 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.99407 ± 0.0016 | -0.0059 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | partial: 0.6% off, 3.8 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 0 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.98696 ± 0.0015 | -0.013 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | partial: 1.3% off, 8.5 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 1 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.98611 ± 0.0016 | -0.014 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | partial: 1.4% off, 8.8 errors |
| h(t, dt; beta) over <Z(2 beta)>^2 g(dt; 2 beta), N = 16, beta = 2.5, dt = 2 | 1 | Eq. 62, for levels without degeneracy: 1 | 0.98384 ± 0.0017 | -0.016 | 20000 samples, 1e6 < tJ < 1e8. Degeneracy 1 multiplies the right side by 1 | partial: 1.6% off, 9.7 errors |
| Action of the saddle with n = 0 flipped, q = 4 | 0.5 | Eq. 113: (n + 1)/2, within a percent or so | 0.50669 per N | +0.0067 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 1 flipped, q = 4 | 1 | Eq. 113: (n + 1)/2, within a percent or so | 1.0163 per N | +0.016 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 2 flipped, q = 4 | 1.5 | Eq. 113: (n + 1)/2, within a percent or so | 1.5285 per N | +0.028 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 3 flipped, q = 4 | 2 | Eq. 113: (n + 1)/2, within a percent or so | 2.047 per N | +0.047 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 4 flipped, q = 4 | 2.5 | Eq. 113: (n + 1)/2, within a percent or so | 2.5403 per N | +0.04 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 5 flipped, q = 4 | 3 | Eq. 113: (n + 1)/2, within a percent or so | 2.9918 per N | -0.0081 per N | extrapolated from beta J = 800, 1600, 3200 | partial: up to 2.4% off, see text |
| Action of the saddle with n = 6 flipped, q = 4 | 3.5 | Eq. 113, beyond the n = 0 to 5 of the paper | 3.4051 per N | -0.095 per N | extrapolated from beta J = 800, 1600, 3200 | not in the paper |
| Action of the saddle with n = 7 flipped, q = 4 | 4 | Eq. 113, beyond the n = 0 to 5 of the paper | 3.7875 per N | -0.21 per N | extrapolated from beta J = 800, 1600, 3200 | not in the paper |
| GUE near the center over Eq. 36: ramp, t < 1.8 L | 1 | Eq. 36 | 1.007 ± 0.0034 | +0.007 | L = 1024, 2000 samples, window 0.1 | matched |
| GUE near the center over Eq. 36: plateau, t > 2.2 L | 1 | Eq. 36 | 0.9946 ± 0.0044 | -0.0054 | L = 1024, 2000 samples, window 0.1 | matched |
| GUE g_c over Eq. 44, average for t > 100, beta = 0 | 1 | Eq. 44 with the semicircle, Eq. 30 | 0.99893 ± 0.0026 | -0.0011 | L = 4096, 600 samples. Rms deviation 1.06 errors | matched |
| GUE g_c over Eq. 44, average for t > 100, beta = 5 | 1 | Eq. 44 with the semicircle, Eq. 30 | 0.99605 ± 0.0026 | -0.004 | L = 4096, 600 samples. Rms deviation 1.07 errors | matched |
| GUE slope minus [J1(2t)/t]^2, largest for 0.2 < t < 3 | 0 | Eq. 31 | 2.0621e-06 ± 5.8e-06 | +2.1e-06 | L = 4096 | matched |
| GUE plateau times L at beta = 0 | 1 | Eq. 6 with Z(0) = L: 1 | 0.99927 ± 0.004 | -0.00073 | L = 4096 | matched |
| F(2,2) - 1 at N = 10 | 0.0095238 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0095664 ± 3.1e-05 | +4.3e-05 | 200000 samples | matched |
| F(2,2) - 1 at N = 12 | 0.0040404 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0040669 ± 1.8e-05 | +2.6e-05 | 100000 samples | matched |
| F(2,2) - 1 at N = 14 | 0.001998 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0020034 ± 8.9e-06 | +5.4e-06 | 100000 samples | matched |
| F(2,2) - 1 at N = 16 | 0.0010989 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.0010891 ± 6.9e-06 | -9.8e-06 | 50000 samples | matched |
| F(2,2) - 1 at N = 18 | 0.00065359 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.00065578 ± 4.6e-06 | +2.2e-06 | 40000 samples | matched |
| F(2,2) - 1 at N = 20 | 0.0004128 | App. F: 2 f_2 = 2/binomial(N, 4) | 0.00042355 ± 7.6e-06 | +1.1e-05 | 6000 samples | matched |
| Quenched over annealed g, minus 1, at N = 16, beta = 5, tJ = 100 | about a percent | footnote 7: about a percent | -0.0086804 ± 0.00065 |  | 20000 samples | matched |
<!-- end of ledger -->

## Results by figure

- **Table in Section 3.1, classes and degeneracies.** Each block has the class that the paper gives for N mod 8, for every N from 16 to 30. The mean gap ratio is within 0.0014 of its class, and the classes are 0.07 apart. N = 22 is 3.0 errors high, by 0.0006. The degeneracies (none for N mod 8 = 0, two for the others) hold in every sample. N = 32 and 34 were not computed.
- **Fig. 3, gaps between levels.** The paper shows N = 30 and 32. Our N = 30 agrees with random matrices in all 48 bins within 3.0 errors. The mean square deviation is 1.5 errors², and 1.7 is expected for errors estimated from 6 samples. The other N from 16 to 28 cover all classes, with mean squares of 0.6 to 1.3. The largest deviation is 3.7 errors, in one of 57 bins at N = 24. ![Fig. 3](figures/figure3_gaps.png)
- **Fig. 4 and Fig. 12, the form factor and its parts.** Shown for N = 16 to 30 at β = 0, 1 and 5. The heights of the plateaus at β = 0 are 2/L, and 1/L for N mod 8 = 0. The ramp ends in a kink at N = 20 and 28, as the text says for GSE, and joins the plateau smoothly at N = 16 and 24. At β = 0, Eq. 44 with the formula of the right class describes g_c for tJ > 100 within 0.2% at N = 16, 0.5% at 18 and 1.2% at 20, with no free parameter. The other two classes miss by 40% or more. The formulas for GOE and GSE are from Mehta's book, because the paper prints only GUE. At β = 5 the deviation grows to 4% at N = 18 and 6% at N = 22, and it is larger closer to the dip: there a few levels at the lower edge dominate, and their positions vary from sample to sample ([data/ramp.csv](data/ramp.csv)). ![Fig. 4](figures/figure4_form_factor.png) ![Fig. 12](figures/figure12_parts.png)
- **Fig. 1 and Fig. 10, N = 34.** Not computed at N = 34. We show N = 26 and 30 at β = 5. The paper prints a plateau time of about 3 × 10⁴ for N = 34. Our plateau times extrapolate to 2.6(3) × 10⁴ from the sizes in the same class (N = 18, 22, 26, 30) and to 2.0(6) × 10⁴ from all sizes. One sample follows the average up to the dip and fluctuates by its own size after it, as the text says. ![Figs. 1 and 10](figures/figure1_10_samples.png)
- **Fig. 2, random matrices.** 600 samples with L = 4096 follow the semicircle formula before the dip and Eq. 44 after it, within the errors. The paper does not state its number of samples. ![Fig. 2](figures/figure2_gue.png)
- **Fig. 5 and Fig. 6, thermodynamics.** As in the paper, a parabola in 1/N goes through eight values of N at each temperature. Ours are 16 to 30, and the largest N of the paper is 32. For T ≥ 0.1 J the extrapolated energy is within 0.0003 J of the large-N equations and the entropy within 0.002. Below that the extrapolation gets worse: the entropy is 0.007 too high at T = 0.05 J and 0.043 too low at T = 0.02 J. ![Figs. 5 and 6](figures/figure5_6_thermodynamics.png)
- **Fig. 7, the large-N estimate.** Eq. 44 with the large-N entropy, and Eq. 49, at our sizes. The plateau is 1.8 to 1.9 times higher in the exact levels, and the ramp 11 to 17 times. The paper speaks of order-one factors at N = 34, but it does not state its extrapolation, and our choice (only the leading order in N) may differ. ![Fig. 7](figures/figure7_estimate.png)
- **Fig. 8 and Fig. 9, two-point functions.** For N = 18 the paper prints a plateau of about 0.0075, and we find 0.00756 at β = 0. β is not stated next to the number. At β = 5 we find 0.0122, and the plateau of the form factor that is printed with it, about 0.004, also fits only β = 0 (0.0039). A plateau appears only for N mod 8 = 2 and a ramp only for 2 and 6, as in Section 7. For N mod 8 = 6 the ramp comes from below: G is negative at the dip and returns to 0, as Eq. 58 says without a plateau. The sample numbers of Fig. 9 are those of the paper for N = 14 to 22. N = 24 has 50 samples instead of 100 and 8 of the 24 fermions, and N = 26 in Fig. 8 has 6 samples and 4 fermions. ![Figs. 8 and 9](figures/figure8_9_two_point.png)
- **Fig. 11, subleading saddle points.** See below. ![Fig. 11](figures/figure11_saddles.png)
- **Fig. 13, dip time and plateau time.** The definitions are those of Appendix H, applied to g averaged over 1/16 of a decade in time. At β = 5 the plateau time grows as exp(0.231(19) N), and the paper has 0.249 ± 0.014. The dip time grows more slowly, with rates 0.10 to 0.15. As the paper says, a power law in N describes the dip time as well as an exponential. Our rates for the dip decrease with β, 0.150(13), 0.115(4) and 0.099(9) for β = 0, 1 and 5, while the paper sees no clear dependence. For N ≥ 14 ours are 0.104(15), 0.095(7) and 0.085(11), without a clear dependence. The dip of a run with few samples is uncertain: at N = 30 and β = 5 it is at tJ = 157 with the average over 1/16 of a decade and at 355 without it. ![Figs. 13 and 14](figures/figure13_14_times.png)
- **Fig. 14, height of the plateau.** N_E Z(2β)/Z(β)² for β up to 20 and N = 10 to 30, with the pattern in N mod 8. The late average of g agrees with it within 2.1 errors at every N. Both sides use the same samples, so this checks the degeneracies and the times, not the levels.
- **Fig. 15, density of levels.** N = 10 to 30 with the bins of the caption. The figure in the paper has no printed number. The second and fourth moments agree with the exact averages within 1.9 errors at every N (`Tr H^2` and `Tr H^4` in the comparison file). ![Fig. 15](figures/figure15_density.png)
- **Section 8, Eq. 62.** The correlation of |Z|² at two late times is within 0.6% of the formula at β = 0 and N = 16, and within 1.6% at β = 2.5. The deviations are larger than our errors, and the paper calls the formula approximate. The formula assumes levels without degeneracy, as the text says. For N mod 8 ≠ 0 the right side needs a factor d² = 4: we find 3.99 at N = 18.
- **Appendix F.** f_2 = 1/binomial(N, 4) agrees with the fluctuations of Tr H² in our samples for N = 10 to 20, and the two printed forms of f_k agree with each other.

## Differences from the paper

1. **Eq. 113, subleading saddle points at q = 4.** The paper gives the difference of the action to the main saddle as N[iπ + (n + 1)/2 + O(1/βJ)], says that it agrees "within a percent or so" with numerics for n = 0 to 5, and is not sure that it is exact. Our real parts for βJ → ∞ are

   | n | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
   |---|---|---|---|---|---|---|---|---|
   | Ours | 0.5067 | 1.0163 | 1.5285 | 2.0470 | 2.5403 | 2.9919 | 3.4051 | 3.7875 |
   | (n + 1)/2 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 |
   | Relative difference | +1.3% | +1.6% | +1.9% | +2.4% | +1.6% | -0.3% | -2.7% | -5.3% |

   The corrections fall as 1/βJ up to βJ = 6400, and grids of 2^14 to 2^17 points agree within 3 × 10⁻⁵ ([data/saddle_checks.csv](data/saddle_checks.csv)). So the formula is a good approximation for small n and not exact. At the βJ of Fig. 11 the differences from it are larger, for example 0.596 for n = 0. The conclusion of the paper, that these saddles are suppressed by about exp(-N/2) or more, is not affected.
2. **Eq. 23, the 1/N part of the energy.** Our values are 0.012 to 0.021 J above the printed fit for 0.1 ≤ T/J ≤ 0.3, two to four errors. They depend on the method: with equal weights for all N they are 0.03 to 0.036 J above it. The coefficient of T, 1.6 in the paper with 3/2 expected, is 1.6, 2.2 or 3.2 in our fits, depending on the range of T. The paper does not state its range or weights, so its agreement with 3/2 cannot be confirmed from our data.
3. **Eq. 22, the extrapolated energy.** Our values are within 0.0005 J of the printed fit, which is up to 3.1 of our errors. The fit itself is 0.0005 J above the large-N equations for 0.05 ≤ T/J ≤ 0.2.
4. **Fig. 6, entropy at low temperature.** The text says that the extrapolation captures the entropy at zero temperature. With our N it does not below T = 0.05 J, where the entropy at finite N falls towards zero. The figure may not go so low.
5. **Fig. 7.** Our version of the estimate is further from the exact ramp than the text suggests. See above.

## What could not be compared

arxiv.org and the figure files were not reachable from the machine that ran this work. The text, equations and captions were read through a web reader that uses a small language model, from https://ar5iv.labs.arxiv.org/html/1611.04650 and https://arxiv.org/pdf/1611.04650v3.

- The curves in Figs. 1 to 15 exist only as drawings. We read no value from them.
- Not calculated: N = 32 and 34; the holographic limit of the slope and the ramp (Eqs. 45 to 48 and 50); the decay time of the autocorrelation in Section 8; the double-scaled limit (Appendix B); the integral of Appendix C; the ramp at q = 2 (Appendix E). Section 9 is about super-Yang-Mills theory.

## Sizes and samples

| N | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 | 26 | 28 | 30 | 32 | 34 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Paper, spectrum | 21,600,000 | 10,800,000 | 5,400,000 | 1,200,000 | 600,000 | 240,000 | 120,000 | 48,000 | 10,000 | 3,000 | 914 | 516 | 90 |
| Ours, spectrum | 200,000 | 100,000 | 100,000 | 50,000 | 40,000 | 6,000 | 4,000 | 800 | 200 | 20 | 6 | - | - |
| Ours, minutes | 0.3 | 0.4 | 0.5 | 1.5 | 3 | 5 | 9 | 10 | 25 | 36 | 34 | | |
| Paper, two-point function | | | 10,000 | 10,000 | 10,000 | 1,000 | 100 | 100 | not stated | | | | |
| Ours, two-point function | | | 10,000 | 10,000 | 10,000 | 1,000 | 100 | 50 | 6 | | | | |
| Ours, minutes | | | 2 | 6 | 20 | 16 | 9 | 17 | 9 | | | | |

## Methods

- **Levels.** `sykx.spectrum` builds each block from `SYK` and uses the time reversal of Appendix A: real matrices for N mod 8 = 0, one of the two blocks for 2 and 6, and one level of each pair for 4. A sample is fixed by N and its label. Tr H = 0 and Tr H² = 2^(N/2-4) Σ J² hold for every sample to 1e-11. The scripts call LAPACK from MKL if it is installed, which is five times faster here than OpenBLAS and agrees to 4e-14.
- **Averages.** g_d from M samples is too large by g_c/M on average. `sykx.form_factor` subtracts this. The paper does not, so the late noise in its g_d is positive.
- **Dip and plateau time.** The dip is the smallest g, and its error bar is the range with g < 1.04 times the smallest. The ramp is a power law fitted from 5 dip times, or from 0.4 times the plateau if g is already above 0.7 times it, up to 0.7 times the plateau. These are the rules of Appendix H. The average of g over 1/16 of a decade and a floor of 5% on the errors of the fits in N are our choices. Without the average, noise moves the dip, and both dips are in [data/times.csv](data/times.csv). At N = 10 and β = 1 the window of the rule is empty, so there is no plateau time.
- **Test of Eq. 44.** The density of levels comes from the first half of the samples and g_c from the second half.
- **Large N.** `sykx.large_n` solves the Schwinger-Dyson equations on the same temperatures.
- **Saddle points.** The solutions start from q = 2 with G- at the frequencies n and -n-1 (Eq. 110) and follow q to 4 in 40 steps. With 120 steps they are the same. The iteration of the paper diverged for us from n = 2 on, so we use Newton steps, with residuals below 1e-9.

## Cost

2 CPU cores, 7 GB of memory, no GPU, 64-bit numbers. The times are wall times on both cores: 124 minutes for the levels, 80 for the two-point functions, about 15 for the averages, 7 for the random matrices, 7 for the saddle points and 4 for the other tests. That is about 4 hours. Two failed attempts are not included: one reduction that ran out of memory and one run of the saddle points that diverged, about 5 minutes together.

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
python large_n_curves.py
python saddles.py
python compare.py && python ledger.py && python figures.py
```

The raw levels are in `runs/`, which is not in git. The levels for N = 26, 28 and 30 are also in [data/](data/) as 32-bit numbers, because they take long to compute.

## Open checks

- N = 32 and more samples at N = 28 and 30. N = 32 needs real 32768 × 32768 matrices, 8.6 GB each in 64 bits, and N = 34 complex 65536 × 65536 matrices, 69 GB.
- The curves of the figures, from the arXiv source, to compare point by point.
- The temperature range and the weights behind Eqs. 22 and 23, and the density of levels behind Fig. 7.
- The gap ratio at N = 22 with more samples, to see if the 3.0 errors stay.
