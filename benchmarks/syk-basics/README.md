# The basic formulas of the SYK model

G. Sárosi, *AdS2 holography and the SYK model*, [arXiv:1711.08482](https://arxiv.org/abs/1711.08482) v6 (15 February 2019), Section 4. Task `syk-basics` of [mission.yaml](../../mission.yaml).

These lecture notes derive the large-N equations, the conformal limit, the limit of large q, the entropy, the Schwarzian action and the four-point function. Every numbered formula of Section 4, Eqs. 87 to 194, is in a row of the ledger. Formulas are compared with something that does not use them. The exceptions are marked in their rows: definitions (96 to 98, 101, 150, 151, 154, 156, 157, 159, 166 and 189) are only used in tests, the steps 112 to 114 are tested through their result, and 140 and 141 are consistency checks.

**Result.** The results of the section hold: the equations and the action, the conformal solution, the thermodynamics at large q, the entropy at zero temperature, the eigenvalues of the ladder kernel, the operator dimensions, the operator expansion, and the bulk equation. Fifteen rows of the ledger have a formula or a step that is wrong as printed: a sign, a factor, an index, an exponent, the range of a sum or a missing term. Most of them have no effect on the next step.

One changes a stated result. **The Schwarzian action (Eqs. 160 to 162) is too small by a factor of 2:** the coefficient in the short-time expansion is 1/(6q), not 1/(12q). The notes use the action only to estimate that it scales as 1/J, which holds.

This record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code and audited twice by one separate session of the same model ([audit.md](audit.md)). No person has reviewed it yet. The author of the notes has not been asked about the list.

## Model

$$H = i^{q/2} \sum_{1 \le i_1 < \dots < i_q \le N} J_{i_1 \dots i_q}\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = \delta_{ij}, \qquad \langle J_{i_1 \dots i_q}^2 \rangle = \frac{(q-1)!\,J^2}{N^{q-1}} \qquad \text{(Eqs. 87, 94 and 101)}$$

This is the normalization of the library, with J = 1, so the energy factor is 1. The notes leave out $i^{q/2}$ in Eqs. 93 and 108. For q = 4 that changes the sign of H, and no average over the couplings. The coupling $\mathcal J = \sqrt q\,2^{(1-q)/2}J$ of Eq. 133 is `curly_j(q)`. The fermions are numbered from 1 in the notes and from 0 in the library.

The four-point function $\mathcal F$ of the notes is divided by $G(\tau_{12})G(\tau_{34})$ (Eq. 167). `sykx.four_point.ladder` returns it without this division, as arXiv:1604.07818 does.

**Equation numbers** are the running numbers of v6. They are the same in the PDF and in the HTML version at ar5iv.

## Ledger

"Ours" is the reference, which does not use the formula, and "printed" is the value of the formula. Differences are ours minus printed. Each row shows the comparison with the largest relative difference among its tests, and [data/ledger.csv](data/ledger.csv) has all of them. The tests are in `test/test_sarosi_model.py`, `test_sarosi_large_n.py`, `test_sarosi_schwarzian.py` and `test_sarosi_four_point.py`.

A formula that is wrong as printed has a test that must fail (`xfail(strict=True)`, with `printed` in its name) and one for the corrected form, which passes. A definition has no verdict. The test in its row uses it.

<!-- ledger: written by compare.py -->
| Equation | Formula | Test | Reference | Ours − printed | Verdict |
| --- | --- | --- | --- | --- | --- |
| 87 | $\{\psi_i, \psi_j\} = \delta_{ij}$ | `test_eq87_anticommutators` | matrices of the library and of Eqs. 91 and 92, multiplied out | +2.2e-16 of 1 | matched |
| 88 | $c_i = (\psi_{2i} - i\psi_{2i+1})/\sqrt2$, $i = 1 \dots K$ | `test_eq88_printed_indices` | matrices of Eqs. 91 and 92 | For i = K it needs $\psi_{N+1}$. The pairs $(2i-1, 2i)$ work | **discrepancy** |
| 89, 90 | algebra and basis of the complex fermions | `test_eq88_to_90_complex_fermions` | matrices of Eqs. 91 and 92, N = 8 | holds | matched |
| 91, 92 | recursion for the matrices | `test_eq87_anticommutators`<br>`test_eq91_92_94_hamiltonian` | the algebra, and the energies of the library, which uses other matrices | +1.0e-15 of -0.1659 | matched |
| 93 | $H = \sum_{ijkl=1}^N J_{ijkl} \psi_i\psi_j\psi_k\psi_l$ | `test_eq93_printed_sum`<br>`test_eq93_ordered_sum` | the matrix of Eq. 94, for antisymmetric couplings; the largest energy is listed | -3.1e+01 of 31.9. The printed sum is 4! times Eq. 94. The notes do not say that the couplings are antisymmetric. With $i<j<k<l$, as in Eq. 108, it is minus Eq. 94 | **discrepancy** |
| 94 | $H = i^{q/2} \sum_{i_1<\dots<i_q} J_{i_1 \dots i_q} \psi_{i_1} \cdots \psi_{i_q}$ | `test_eq91_92_94_hamiltonian` | exact energies from the matrices of Eqs. 91 and 92, q = 2, 4, 6 | +1.0e-15 of -0.1659 | matched |
| 95, 127 | $\lim_\beta \lim_N S \sim N$, the limits do not commute | `test_eq95_127_order_of_limits` | exact diagonalization at N = 8 to 16 (S ≤ log 2), and the large-N entropy at βJ = 1000 | +3.9e-04 of 0.2324. The difference is $S/N$ at βJ = 1000 minus Eq. 149 | matched |
| 96 to 98 | $G(\tau) = \frac1N \sum_i \langle T\psi_i(\tau)\psi_i(0)\rangle$ | `test_eq96_two_point_function_by_definition`<br>`test_eq97_98_average_at_finite_n` | exact diagonalization, one sample at N = 8, and the average at N = 8, 10 and 12, extrapolated | +1.1e-04 of 0.4858. The extrapolated average is compared with the large-N solution at βJ = 1 | definition |
| 99, 100 | $G^{free} = \frac12 \mathrm{sgn}\,\tau$, $G^{free}(\omega) = -1/(i\omega)$ | `test_eq99_100_free_fermions` | exact diagonalization with J = 0, and a numerical integral | -1.5e-10 of 0.5 | matched |
| 101 | $\langle J^2 \rangle = 3!\,J^2/N^3$, in general $(q-1)!\,J^2/N^{q-1}$ | `test_eq101_variance` | 40000 samples of the library: mean, variance, kurtosis and independence | -1.5e-03 of 1. It defines the model, so this tests the sampler of the library. The notes call σ, the square root, the variance | definition |
| 102 to 104 | matrix product, sum of self-energies, inverse of the free G | `test_eq102_to_104_ladder_of_self_energies` | partial sums on a grid against the second solver at βJ = 3, and an integral | +5.6e-17 of 0.4067 | matched |
| 105 to 107 | $G = [\partial_\tau - \Sigma]^{-1}$, $\Sigma = J^2 G^{q-1}$ | `test_eq105_to_107_solution` | `test/reference.py`, a spectral solver in imaginary time, q = 2, 4, 6 and βJ = 1, 10, 40 | -1.0e-11 of 0.05205. G agrees within 1e-10 | matched |
| 108 | path integral for fixed couplings | `test_eq108_path_integral_for_two_body_couplings` | exact diagonalization at q = 2, N = 8, where it is a determinant | -1.5e-14 of 5.375. Not tested directly for q = 4. There the sign $i^{q/2}$ is left out, which does not change averages | partial |
| 109, 110 | average over the couplings | `test_eq109_110_average_over_the_couplings` | numerical average of Z at N = 4 with the library | -1.8e-15 of 4.304 | matched |
| 111 | $\sum_{i<j<k<l} (\psi\psi\psi\psi)(\tau)(\psi\psi\psi\psi)(\tau') = \frac{1}{4!}[\sum_i \psi_i(\tau)\psi_i(\tau')]^4$ | `test_eq111_quartic_term` | products of anticommuting numbers written out, N = 6, q = 2, 4, 6 | holds. Exact. For q = 2 and 6 it needs the factor $i^q$ from Eq. 94 | matched |
| 112 to 114 | G and Σ as fields, and the determinant | `test_eq112_to_116_135_action` | steps from Eq. 110 to Eq. 115 | +7.7e-09 of 0.4334. Tested only through the value of Eq. 116 | partial |
| 115, 116, 135 | $I = -\frac12\log\det(\partial_\tau - \Sigma) + \frac12\iint(\Sigma G - \frac{J^2}{q}G^q)$, $Z \sim e^{-NI}$ | `test_eq112_to_116_135_action` | log Z from the integral of the energy of the second solver, βJ = 4, q = 4, 6; the action is a determinant on a lattice, extrapolated | +7.7e-09 of 0.4334 | matched |
| 117 | $1/G(\omega) = -i\omega - \Sigma(\omega)$ | `test_eq117_frequency_form` | numerical transforms of the second solution, βJ = 10 | +5.4e-08 of 0.2839i | matched |
| 118, 121, 122 | $G_c = b\,\mathrm{sgn}\,\tau/\vert \tau\vert ^{2\Delta}$ solves the equations without $\partial_\tau$ | `test_eq118_121_122_125_conformal_solution` | numerical Fourier integrals, q = 4, 6, 8 | +1.9e-14 of -1 | matched |
| 119, 120 | $G \to [\phi'\phi']^\Delta G(\phi, \phi)$ is a symmetry | `test_eq119_120_reparametrization` | numerical integral of GΣ for a map that is not projective, q = 4, 6 | -2.5e-09 of 0. The integral relative to its parts, at different times. The coefficient −1 of the delta function is tested for one map, in Eq. 126 | matched |
| 123, 124 | $d_\Delta(\omega) = 2i\cos(\pi\Delta)\Gamma(1-2\Delta)\,\omega^{2\Delta-1}$ | `test_eq123_124_fourier_transform` | numerical integration, ω > 0 | +4.5e-14 of 1.772i | matched |
| 125 | $b^q = \frac{1}{\pi J^2}(\frac12 - \frac1q)\tan\frac\pi q$ | `test_eq118_121_122_125_conformal_solution`<br>`test_eq125_126_low_temperature` | numerical integrals, and solutions at βJ = 200 to 800, extrapolated, q = 4, 6 | +6.6e-06 of 0.6279 | matched |
| 126 | $G_c = b\,[\pi/(\beta\sin\frac{\pi\tau}{\beta})]^{2\Delta}$ | `test_eq126_solves_the_equations`<br>`test_eq125_126_low_temperature` | the same, and the equations at finite temperature | +6.6e-06 of 0.6279 | matched |
| 128, 129 | $G = \frac12 e^{g/(q-1)}$, $\Sigma = J^2 2^{1-q} e^g$ | `test_eq128_129_134_large_q` | large-N solutions at q = 32, 64, 128, extrapolated, β𝒥 = 2 and 10 | +6.4e-07 of 0.09092 | matched |
| 130 | 1/G(ω) to first order in 1/q | `test_eq130_expansion_of_the_inverse` | large-N solutions at q = 32 and 64 | -1.8e-04 of 0.25. The error falls by 4 from q = 32 to 64; the ratio is listed | matched |
| 131, 132 | $\Sigma(\omega) = -\frac{\omega^2}{2q}[\mathrm{sgn}\,g](\omega)$, $g'' = 2\mathcal J^2 e^g$ | `test_eq131_to_134_differential_equation`<br>`test_eq133_general_solution` | numerical integration of the differential equation | +9.4e-11 of 0 | matched |
| 133, 134 | $e^{g/2} = \cos\frac{\pi v}{2}/\cos[\pi v(\frac12 - \frac\tau\beta)]$, $\beta\mathcal J = \pi v/\cos\frac{\pi v}{2}$ | `test_eq128_129_134_large_q`<br>`test_eq131_to_134_differential_equation`<br>`test_eq133_general_solution` | the same, and large-N solutions, extrapolated in q | +9.4e-11 of 0 | matched |
| 136, 137 | $J\partial_J(-\beta F/N) = \frac{J^2\beta}{q}\int G^q$, and the slope of G at 0 | `test_eq136_to_138_energy` | differences of log Z, and the second solver, βJ = 6 | +3.3e-10 of 0.2206 | matched |
| 138 | $\partial_\tau G(0^+) = \frac1N\sum_i\langle[H,\psi_i]\psi_i\rangle$ | `test_eq138_commutator` | matrices: the sum is qH, N = 8, 10 | +8.3e-17 of -0.2056 | matched |
| 139 | $\partial_\tau G(0^+) = -\frac{\pi v}{\beta q}\tan\frac{\pi v}{2}$ | `test_eq139_to_143_thermodynamics_at_large_q` | large-N solutions at q = 32, 64, 128, extrapolated | +3.9e-07 of -1.707 | matched |
| 140, 141 | derivatives in β𝒥 and v | `test_eq140_141_derivatives` | numerical differences | +5.2e-10 of 0.05885. A consistency check: both sides follow from Eqs. 134 and 142 | matched |
| 142, 143 | $-\frac{\beta F}{N} = \frac12\log2 + \frac{\pi v}{q^2}(\tan\frac{\pi v}{2} - \frac{\pi v}{4})$, $\frac SN = \frac12\log2 - (\frac{\pi v}{2q})^2$ | `test_eq139_to_143_thermodynamics_at_large_q` | large-N solutions at q = 32, 64, 128, extrapolated, β𝒥 = 2 and 10 | +3.9e-07 of -1.707 | matched |
| 144 | expansion of Eq. 142 at strong coupling | `test_eq144_strong_coupling` | Eq. 142 at β𝒥 = 100 to 400 | +2.9e-03 of 0.25. The remainder falls as 1/(β𝒥)²; the ratio for a factor 2 is listed | matched |
| 145 | $\partial_q(-\frac{\beta F}{N}) = -\frac{J^2\beta}{2q}\int[\log G - \frac1q]G^q$ | `test_eq145_printed_sign` | differences of log Z at q = 4 ± 0.02 and 4 ± 0.04, βJ = 5 | -2.0e-01 of 0.0994. The sign should be +. Then the difference is below 1e-9 | **discrepancy** |
| 146, 147 | the same with the conformal G and a cutoff | `test_eq146_147_printed_sign`<br>`test_eq147_expansion` | S₀ from solutions at βJ = 100 to 400, and numerical integration of the bracket | +9.8e-02 of -0.04908. The sign should be +, as for Eq. 145. The expansion in brackets is right | **discrepancy** |
| 148 | $\partial_q(S_0/N) = -J^2\pi^2 b^q/q^2$ | `test_eq148_printed_sign` | S₀ from solutions at βJ = 100 to 400, q = 3.8 to 4.2 | +9.8e-02 of -0.04909. The sign should be + | **discrepancy** |
| 149 | $\frac{S_0}{N} = \frac12\log2 - \int_0^{1/q}\pi(\frac12 - x)\tan\pi x\,dx$ | `test_eq149_residual_entropy` | solutions at βJ = 100 to 400, extrapolated, q = 3.5 to 8 | +2.2e-06 of 0.3136 | matched |
| 150, 151, 154 | effective action, transformed Σ, regularized derivative | `test_eq152_first_line`<br>`test_eq154_155_regularized_derivative` | used in the tests of Eqs. 152 to 162 | — | definition |
| 152 | $I_{eff} = \frac12(\mathrm{Tr}[\partial_\tau G^\phi] - \mathrm{Tr}[\partial_\tau G])$, second line | `test_eq152_printed_sign` | G(ω) and Σ(ω) of the conformal solution, by numerical integration | +1.2e+00 of 0.6093i. By Eq. 118, $\Sigma^{-1} = -G$, so the sign should be −. The line after Eq. 159 is right again, because it has $G(\tau_1, \tau_2)$ where the trace has $G(\tau_2, \tau_1)$ | **discrepancy** |
| 152, first line | first order in the derivative | `test_eq152_first_line` | determinants of random antisymmetric matrices | +4.0e-08 of 2.699 | matched |
| 153 | $G \approx \frac12\mathrm{sgn}\,\tau$ at short times | `test_eq153_short_times` | second solver, βJ = 40 | -9.9e-04 of 0.5 | matched |
| 155 | $\delta_\epsilon = e^{-\vert \tau\vert /\epsilon}/(2\epsilon)$ | `test_eq154_155_regularized_derivative` | numerical integration | +1.9e-03 of 0.25. The error of the derivative falls as ε²; the ratio for a factor 2 is listed | matched |
| after 155 | $[\partial\delta_\epsilon]^{-1} = \frac12\mathrm{sgn}\,\tau - \epsilon^2\pi\,\delta'(\tau)$ | `test_inverse_after_eq155_printed` | applied to the regularized derivative of a Gaussian | -1.9e-01 of 1.078. Without the factor π it is the inverse. The same π is in Eq. 162, where it has no effect | **discrepancy** |
| 156, 157, 159 | regularized G and action | `test_eq161_162_with_one_sixth` | used in the direct evaluation of the action | — | definition |
| 158 | $G^{\phi,\epsilon} = [\phi'\phi'/(\phi-\phi)^2]^{1/q}\,\mathrm{sgn}_\epsilon$ | `test_eq158_printed` | Eq. 156 for φ = τ | -4.9e-01 of 1.054. The factor b is missing. Eq. 161 has it | **discrepancy** |
| 160 | coefficient of the Schwarzian, $\frac{1}{12q}$ | `test_eq160_printed_coefficient` | the left side for φ = sinh τ + 0.3 τ², extrapolated, q = 4, 6 | +8.3e-02 of 0.08333. It should be $\frac{1}{6q}$ | **discrepancy** |
| 161, 162 | $I_{eff} \approx -\frac{\epsilon}{24q}\int S$ and $-\frac{b}{24q}\Gamma(3-\frac2q)\epsilon^{1-2/q}\int S$ | `test_eq161_162_printed` | numerical integral of the line after Eq. 159 for φ = tan(πτ/β), q = 4, 6; the ratio is listed | +1.0e+00 of 1. Both are too small by 2, because of Eq. 160. Their dependence on ε, b and q is right | **discrepancy** |
| 163 | $I_{eff} \sim \frac1J\int S$ | `test_eq163_scaling` | large-N entropy at βJ = 100 to 800, q = 4, 6 | -2.5e-02 of 0.5. Only the scaling, which is all that the notes claim. $\beta(S - S_0)$ has a limit; the ratio of its steps is listed | matched |
| 164 | conformal blocks $z^h\,{}_2F_1(h,h,2h,z)$ | `test_eq164_block`<br>`test_eq164_free_fermions` | the Casimir equation by differences, and free fermions, q = 4, 6 | +1.8e-14 of 0 | matched |
| 165 | $z = \tau_{12}\tau_{24}/(\tau_{13}\tau_{24})$ | `test_eq165_printed` | a projective map must not change z | +9.2e-02 of -0.09157. The numerator should be $\tau_{12}\tau_{34}$ | **discrepancy** |
| 166 | four-point function as a correlator of G | `test_eq166_by_definition` | matrices with evolution and time ordering written out, N = 6 | -3.0e-16 of 0.225. `four_point.thermal_average` against the definition | definition |
| 167 | $G_*G_*[1 + \frac1N\mathcal F]$ | `test_eq166_167_173_ladder_at_finite_n` | exact diagonalization at N = 8, 10, 12, extrapolated, both time orders, βJ = 1 | -4.2e-04 of 0.01269. Holds for the connected part. With the saddle point $G_*$, as printed, the correction of G itself is of the same order (see below) | partial |
| 168, 170, 171 | quadratic action with $\tilde K^{-1} - 1$ | `test_eq168_170_171_quadratic_action` | second difference of Eq. 116, from the determinant, q = 4, 6; the relative error is listed | +2.7e-07 of 0 | matched |
| 169, 172 | $\mathcal F = G(\tau_{12})^{-2/q}G(\tau_{34})^{-2/q}Q^{-1}$ | `test_eq169_172_printed_exponent` | `four_point.ladder`, which agrees with exact diagonalization | +2.3e+00 of 0.1035. By Eq. 168 the exponent is $-q/2$, and there is a sign (see below). Eq. 172 also leaves out the constant $2/(J^2(q-1))$ | **discrepancy** |
| 173 to 176 | $Q^{-1} = \sum_n \tilde K^n \tilde K$ and its eigenvectors | `test_eq172_to_176_ladder`<br>`test_eq172_173_low_temperature`<br>`test_eq166_167_173_ladder_at_finite_n` | sum, inverse and eigenvectors of a matrix, and exact diagonalization | -4.2e-04 of 0.01269. The series converges only for βJ below about 9 at q = 4, where the lowest eigenvalue is −1. The inverse is tested up to βJ = 20 | matched |
| 177 to 180 | generators, Casimir operator and eigenfunctions | `test_eq177_algebra`<br>`test_eq178_to_180_eigenfunctions`<br>`test_eq177_178_commute_with_the_kernel` | automatic derivatives at a few points | +1.1e-14 of 4.421. With the statement that they commute with $\tilde K$ | matched |
| 181 | $k_c(\lambda)$ for q = 4, ∞ and 2 | `test_eq181_kernel_eigenvalue`<br>`test_eq181_printed_cases` | numerical Fourier integrals, q = 4, 6, 8; `four_point.kernel_eigenvalue` covers every q | +1.5e-13 of -2.361 | matched |
| 182, 183 | complete set $\lambda = \frac12 + is$ and $2n$ | `test_eq175_182_183_completeness` | the ladder without rungs, a product of two G, with the weights of arXiv:1604.07818 | -4.6e-09 of 0.2929. Without λ = 2 the sum fails | matched |
| 184 | the discrete sum as residues | `test_eq184_printed` | residues by a numerical contour integral, weights of arXiv:1604.07818 | +2.6e-07 of 4.881e-08. With the integral over ds of Eq. 183, the residues need a factor 2π | **discrepancy** |
| 185 | $k_c(h_m) = 1$ | `test_eq185_dimensions` | $h_1 = 3.7735$, printed in arXiv:1604.07818, and the limit of large q | +3.6e-05 of 3.773 | matched |
| 184 to 186 | the step from the integral to the sum over $h_m$ | `test_eq184_to_186_printed` | numerical integral of Eq. 184 at z = 0.2 and 0.5, q = 4, 6 | +1.2e-02 of 9.265e-05. The contour also crosses a double pole at λ = 2, which the notes do not mention. With its term the two sides agree within 1e-6 | **discrepancy** |
| 186 | $\mathcal F = \sum_m c_{h_m}^2 z^{h_m}{}_2F_1$ | `test_eq186_low_temperature` | the full sum of ladders at βJ = 32, 64 and 128, q = 4, as a function of the distance of the pairs | -5.1e-03 of 0.06105. The part without the modes λ = 2, for the order 1 > 2 > 3 > 4. The term of the double pole cancels in the full $\mathcal F$. Each factor 2 in βJ reduces the distance from the limit to less than 0.6 of its value | matched |
| 187 | $h_m \approx 2\Delta + 1 + 2m + \frac{3}{2\pi m}$ | `test_eq187_large_dimensions` | solutions of Eq. 185 up to m = 80 | -1.9e-03 of 0.5. The relative error of the shift falls as 1/m; the ratio for a factor 2 is listed | matched |
| 188 | $\mathcal O_m$ with 2m + 1 derivatives | `test_eq188_one_primary_for_odd_derivatives` | rank of the primary condition, up to 8 derivatives | holds. One operator for each odd number, none for even | matched |
| 189 | field peaked at λ = h | `test_eq189_191_peaked_field` | used with a narrow weight near $h_1$ | — | definition |
| 190 | expansion of $1/k_c$ at $h_m$ | `test_eq190_expansion_of_the_kernel` | `kernel_eigenvalue` for q = 4 | -3.0e-03 of 0.25. The error is of second order; the ratio for a factor 2 is listed | matched |
| 191 | $(\tilde K^{-1} - 1)g_m \approx \frac{k_c'(h_m)}{2h_m - 1}(C - M_m^2)g_m$ | `test_eq191_printed_sign` | eigenvalues of both sides near $h_2$; `test_eq189_191_peaked_field` has C as a differential operator | +1.2e+00 of -0.5862. The sign should be −, as in Eq. 190 | **discrepancy** |
| 192 | $\vert \tau_{12}\vert C\vert \tau_{12}\vert ^{-1} = z^2(-\partial_t^2 + \partial_z^2)$ | `test_eq192_laplacian` | automatic derivatives | -4.4e-16 of 1.03 | matched |
| 193 | action of a scalar field in AdS2 | `test_eq193_quadratic_action` | numerical integrals for two fields | +1.2e-05 of 0.5. Up to a constant factor 1/2, and the factor of Eq. 191, which the notes drop | matched |
| 194 | geodesic integral and operator product | `test_eq194_geodesic_integral` | numerical integrals for four choices of momentum and points | -9.9e-13 of 9.99. The ratio is the same for all four | matched |
<!-- end of ledger -->

## Differences from the paper

"Correct form" is what our tests confirm. We read the notes through a web reader (see below), and each of these formulas from both the PDF and the HTML version.

| Equation | As printed | Correct form | Where it matters |
| --- | --- | --- | --- |
| 88 | $c_i$ from $\psi_{2i}$ and $\psi_{2i+1}$, i = 1 ... K | $\psi_{2i-1}$ and $\psi_{2i}$ | nowhere |
| 93 | sum over all i, j, k, l | sum over i < j < k < l, as in Eq. 108 | the energy scale, by 4! if the couplings are antisymmetric, which the notes do not say |
| 145, 146, 147 | $-J^2/(2q)$ in front | $+J^2/(2q)$ | Eq. 148 |
| 148 | $\partial_q S_0/N = -J^2\pi^2b^q/q^2$ | $+J^2\pi^2b^q/q^2$ | not in Eq. 149, which is right and grows with q |
| 152, second line | $+\frac12\mathrm{Tr}[\partial_\tau G^\phi] - \dots$ | $-\frac12\mathrm{Tr}[\partial_\tau G^\phi] + \dots$ | not in the line after Eq. 159, where the arguments of G are exchanged, which restores the sign |
| after 155 | $\frac12\mathrm{sgn}\,\tau - \epsilon^2\pi\,\delta'(\tau)$ | $\frac12\mathrm{sgn}\,\tau - \epsilon^2\delta'(\tau)$ | nowhere: this term drops out of Eq. 162 |
| 158 | no factor b | b in front | Eq. 161 has it again |
| 160 | $\frac{1}{12q}S$ | $\frac{1}{6q}S$ | Eqs. 161 and 162 |
| 161, 162 | $\frac{1}{24q}$ | $\frac{1}{12q}$ | the size of the action, not its scaling in Eq. 163 |
| 165 | $z = \tau_{12}\tau_{24}/(\tau_{13}\tau_{24})$ | $\tau_{12}\tau_{34}/(\tau_{13}\tau_{24})$ | nowhere |
| 169, 172 | $G_*(\tau_{12})^{-2/q}\,G_*(\tau_{34})^{-2/q}$ | $\mathrm{sgn}(\tau_{12})\,\mathrm{sgn}(\tau_{34})\,\lvert G_*(\tau_{12})\rvert^{-q/2}\,\lvert G_*(\tau_{34})\rvert^{-q/2}$, and in Eq. 172 the constant $2/(J^2(q-1))$ | the relation of $\mathcal F$ to the kernel |
| 184 | residues | 2π times the residues, with the integral over ds of Eq. 183 | the weights are not given in the notes |
| 184 to 186 | the contour gives the sum over $h_m$ | the sum over $h_m$ plus the residue at a double pole at λ = 2 | not in Eq. 186, see below |
| 191 | $+k_c'/(2h_m - 1)$ | $-k_c'/(2h_m - 1)$, as Eq. 190 gives | not in Eq. 193, which drops this factor. With the right sign the factor is positive |

**From Eq. 184 to Eq. 186.** Without the term n = 1, the integral and the sum of Eq. 184 are not equal to the sum over $h_m$. Both $1/\tan(\pi\lambda/2)$ in the weight and $1/(1-k_c)$ have a pole at λ = 2, and its residue is more than 90% of Eq. 184 at the cross ratios 0.2 and 0.5. Still, Eq. 186 is the right conformal part of $\mathcal F$. arXiv:1604.07818 says in Section 3.4 that the double pole cancels against corrections to the modes with λ = 2. Our sum of ladders at βJ = 32, 64 and 128 confirms it: its dependence on the distance of the pairs approaches Eq. 186, and is far from the value with the double pole.

**Eq. 167.** The formula has the saddle point $G_*$, and the text does not mention corrections to it. At order 1/N the average of G is not $G_*$, because the fluctuations shift it. So $\mathcal F$ is N times the connected part, $\langle GG\rangle - \langle G\rangle\langle G\rangle$. With $G_*$ the same quantity has another limit. Exact diagonalization at βJ = 1, for times 3/4, 1/2, 1/4 and 0 (in units of β):

<!-- saddle: written by compare.py -->
| N | 8 | 10 | 12 | 14 | 16 | sum of ladders |
| --- | --- | --- | --- | --- | --- | --- |
| connected part | 0.0062 | 0.0075 | 0.0084 | 0.0091 | 0.0095 | 0.0127 |
| with $G_*$ | 0.0531 | 0.0557 | 0.0574 | 0.0583 | 0.0592 | 0.0127 |
<!-- end of saddle -->

## Four-point function at finite N

$\mathcal F$ is compared in the normalization of `sykx.four_point`, without the division by $G(\tau_{12})G(\tau_{34})$: N times the connected part of $\frac{1}{N^2}\sum_{ij}\langle T\psi_i\psi_i\psi_j\psi_j\rangle$. The sizes are N = 8 to 18, with 100000 to 300 samples.

At these sizes the corrections are large, and the limit depends on the form of the fit. Two exact facts help. The average self-energy at finite N is smaller by (1 − 1/N)(1 − 2/N)(1 − 3/N), which can be absorbed in β ("β scaled" in the table). The fourth cumulant of the energies is $-32R(N)/N$, with $R = (N-4)(N^2-11N+36)/((N-1)(N-2)(N-3))$ ([arXiv:1610.03816](https://arxiv.org/abs/1610.03816)). R is 0.23 at N = 8, 0.56 at N = 18 and 1 at infinite N.

The table has the relative difference of the extrapolation from the sum of ladders for five forms, with the statistical error and χ² per degree of freedom. We first used polynomials in 1/N of second degree on data up to N = 14, then a(1−R), then (1−R)(a + b/N) on the data shown here. The first audit found that the result depends on the form, so the table has all of these and two more.

<!-- four-point: written by compare.py -->
| βJ | β scaled | Times / β | Ladders | No rungs | a(1−R) | (1−R)(a + b/N) | (1−R)(a + b(1−R)) | 1/N, 1/N² | 1/N, 1/N², 1/N³ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | yes | 0.75, 0.5, 0.25, 0 | 0.0127 | 0.0034 | -2.5 ± 0.2% (14/4) | -1.1 ± 0.6% (6/3) | +0.2 ± 1.1% (7/3) | -2.3 ± 0.5% (6/3) | -2.0 ± 2.5% (6/2) |
| 1 | yes | 0.875, 0.5, 0.25, 0 | 0.0193 | 0.0051 | -2.4 ± 0.2% (15/4) | -0.9 ± 0.5% (6/3) | +0.5 ± 1.0% (7/3) | -2.1 ± 0.5% (6/3) | -1.9 ± 2.5% (6/2) |
| 1 | yes | 0.75, 0.25, 0.5, 0 | -0.4607 | -0.4788 | -0.2 ± 0.0% (13/4) | -0.1 ± 0.0% (7/3) | +0.0 ± 0.1% (7/3) | -0.2 ± 0.0% (6/3) | -0.2 ± 0.2% (6/2) |
| 1 | yes | 0.5, 0.125, 0.25, 0 | -0.4676 | -0.4814 | -0.1 ± 0.0% (10/4) | -0.1 ± 0.0% (7/3) | -0.0 ± 0.1% (7/3) | -0.1 ± 0.0% (6/3) | -0.1 ± 0.2% (6/2) |
| 2 | yes | 0.75, 0.5, 0.25, 0 | 0.0321 | 0.0099 | -19.6 ± 0.2% (1114/4) | -3.1 ± 0.5% (15/3) | +12.3 ± 1.0% (19/3) | -9.5 ± 0.5% (46/3) | +4.6 ± 2.3% (5/2) |
| 2 | yes | 0.875, 0.5, 0.25, 0 | 0.0502 | 0.0152 | -17.9 ± 0.2% (1085/4) | -2.3 ± 0.5% (12/3) | +12.3 ± 0.9% (24/3) | -8.2 ± 0.4% (37/3) | +3.8 ± 2.2% (5/2) |
| 2 | yes | 0.75, 0.25, 0.5, 0 | -0.3933 | -0.4330 | -4.2 ± 0.0% (728/4) | -0.6 ± 0.1% (8/3) | +2.8 ± 0.3% (20/3) | -2.0 ± 0.1% (25/3) | +0.7 ± 0.6% (5/2) |
| 2 | yes | 0.5, 0.125, 0.25, 0 | -0.4087 | -0.4409 | -2.9 ± 0.0% (444/4) | -0.6 ± 0.1% (8/3) | +1.6 ± 0.2% (12/3) | -1.6 ± 0.1% (21/3) | +0.4 ± 0.5% (5/2) |
| 1 | no | 0.75, 0.5, 0.25, 0 | 0.0127 | 0.0034 | +24.9 ± 0.1% (6877/3) | -6.1 ± 0.4% (19/2) | -38.6 ± 0.8% (332/2) | +3.5 ± 0.3% (6/2) | +1.0 ± 2.3% (5/1) |
| 1 | no | 0.875, 0.5, 0.25, 0 | 0.0193 | 0.0051 | +24.0 ± 0.1% (6770/3) | -6.4 ± 0.4% (21/2) | -38.2 ± 0.8% (334/2) | +3.1 ± 0.3% (6/2) | +1.1 ± 2.3% (5/1) |
| 1 | no | 0.75, 0.25, 0.5, 0 | -0.4607 | -0.4788 | +2.0 ± 0.0% (6547/3) | -0.6 ± 0.0% (22/2) | -3.2 ± 0.1% (330/2) | +0.2 ± 0.0% (6/2) | +0.1 ± 0.2% (5/1) |
| 1 | no | 0.5, 0.125, 0.25, 0 | -0.4676 | -0.4814 | +1.6 ± 0.0% (6391/3) | -0.5 ± 0.0% (22/2) | -2.6 ± 0.1% (326/2) | +0.2 ± 0.0% (6/2) | +0.1 ± 0.2% (5/1) |
<!-- end of four-point -->

- **At βJ = 1, with β scaled,** all forms agree with the ladders within 2.5% for the order 1 > 2 > 3 > 4 and within 0.2% for the crossed order.
- **At βJ = 2** the forms with two or three constants scatter between −10% and +12% for the first order, and between −2% and +3% for the crossed one. This spread, and not the statistical error, is the uncertainty. The ladders are inside it.
- **Without scaling β** only the polynomials in 1/N describe the data. They agree with the ladders within 3.5%. The polynomial of second degree is still 8 to 10 standard errors off, with an acceptable χ², so χ² does not bound the error of the form.
- The rungs are needed. Without them the values at the first order are a third to a quarter of the ladders, far outside the spread.
- The same couplings are used for all configurations and temperatures at one N, so the lines of the table are not independent.

![Four-point function against 1 - R(N)](figures/four_point.png)

## Figures

The notes have two figures in this section. Both are drawings without numbers, which could not be read here, so they are partial.

**Figure 5.** The energies for q = 2 and q = 4 at N = 20, for one set of couplings. As the text says, the density has long tails for q = 2 and ends abruptly for q = 4. The notes do not give the bins or the units.

![Energies at N = 20](figures/figure5.png)

**Figure 6.** The entropy at large q (Eq. 143) against the temperature. The right panel is ours: the difference from the large-N equations. The formula is within 0.034 of the solution for q = 4 at $T = 0.02\mathcal J$, and within 0.005 for q = 8. As the caption says, a larger q has more entropy at zero temperature.

![Entropy](figures/figure6.png)

## What could not be compared

- arxiv.org was not reachable from the machine. The text and the equations were read through a web reader that uses a small language model, from https://ar5iv.labs.arxiv.org/html/1711.08482 and https://arxiv.org/pdf/1711.08482. The abstract page lists v6 as the current version. The text of the PDF has no version stamp.
- The curves of Figs. 5 and 6.
- The path integral for q = 4 at fixed couplings (Eq. 108), and the steps with delta functions (Eqs. 112 to 114), are tested only through their results. The coefficient of the delta function in Eq. 120 is tested for one map, $\phi = \tan(\pi\tau/\beta)$.
- The weights α and β in Eq. 183 are not in the notes. We used those of arXiv:1604.07818 (Eqs. 3.78 to 3.84, read in the same way) and tested them: without the factor 1/(1 − k) they give the ladder without rungs within 1e-6.

## Methods

- **Second solver.** [test/reference.py](../../test/reference.py) solves the large-N equations in imaginary time as an integral equation, with Gauss-Legendre points and a polynomial of degree 80. `sykx.large_n` uses a Fourier series on a uniform grid. They agree within 1e-10 for q = 2, 4 and 6 and βJ = 1, 10 and 40. The error of `large_n` falls with the fourth power of the grid spacing for G and the energy, and with the third for log Z. The numbers here were computed with `mixing=1/2` for every q. That does not converge at large q and strong coupling: above β𝒥 of about 250 for q = 8, and about 30 for q = 32. `change` in the result shows this, and every solution used here has converged. Since pull request [#7](https://github.com/LionSR/sykx/pull/7) the default above q = 4 is 1/5, which converges there.
- **Large q.** Solutions at q = 32, 64 and 128, extrapolated with $a + b/q + c/q^2$.
- **Low temperature.** Solutions at βJ = 100, 200 and 400, or 200, 400 and 800, extrapolated in the temperature.
- **Four-point function.** `four_point.ladder` solves $\mathcal F = \mathcal F_0 + K\mathcal F$ on a grid with conjugate gradients. The series of Eq. 173 diverges for βJ above about 9 at q = 4. The error falls with the square of the spacing, and two grids are extrapolated. `four_point.thermal_average` is exact at finite N.
- **Conformal limit.** Numerical Fourier integrals with the singular ends treated by a change of variables. The spectral sum has an integral that oscillates without decay, so it is multiplied by a function that is 1 up to $|{\rm Im}\,\lambda| \approx 30$.
- **Tolerances** were set from the expected errors. These were set after a first look: the 6% in the test of G at finite N (`test_eq97_98_average_at_finite_n`), the 10% and the straight line in 1 − R in the test of the ladder at finite N (`test_eq166_167_173_ladder_at_finite_n`), the 10%, 0.6 and 3 in the test of Eq. 186 (`test_eq186_low_temperature`, where the largest difference is 8.4%), and the forms of the fits above.

## Cost

Two CPU cores, 7 GB of memory, no GPU, 64-bit numbers. Compilation is included.

| Run | Wall time |
| --- | --- |
| The tests of this section, with the slow ones | 2 minutes |
| Four-point function at finite N, 17 sizes and temperatures | 39 minutes |
| The other tables and the figures | under a minute |

The other processes on the machine shared the two cores. An earlier version of the finite-N run was stopped after about 25 minutes and started again, so that all data come from the script in this folder. The 13 sizes that it had finished gave the same values.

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
