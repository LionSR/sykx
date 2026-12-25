# Large-N solution and chaos of the SYK model

Reproduction of J. Maldacena and D. Stanford, *Comments on the Sachdev-Ye-Kitaev model*, [arXiv:1604.07818v1](https://arxiv.org/abs/1604.07818) (26 April 2016, the only version), published as *Remarks on the Sachdev-Ye-Kitaev model*, [Phys. Rev. D 94, 106002](https://doi.org/10.1103/PhysRevD.94.106002).

The paper solves the SYK model at large N. It finds the two- and four-point functions, the thermodynamics at low temperature and the chaos exponent $\lambda_L$. One number, $\alpha_G$, sets the first correction at strong coupling to all of them.

## Result

- **The printed numbers of the large-N solution for q = 4 agree with our calculation**: $\alpha_G$ = 0.187246 (0.1872 in the paper), the specific heat c = 0.396017 N/J (0.396) and the slope of the chaos exponent, 4.27848/($\beta\mathcal{J}$) (4.28).
- **The relations between them hold.** We find $\alpha_G$ from G, and independently from the specific heat, from the chaos exponent and, for q = 3 to 6, from the kernel in imaginary time. For every q from 3 to 20 the values agree within 4 parts in $10^6$, and for q = 2.5 within 3.3 parts in $10^5$.
- **One digit differs.** For q = 6 the paper prints $\alpha_G \approx$ 0.1737. We find 0.173759, which rounds to 0.1738, by all four routes.
- **At finite N** the number of levels in a band of 0.3 J grows as $e^{0.331N}$ at the center (0.33 in the paper) and as $e^{0.246(4)N}$ at the edge (0.24). The paper does not say where its band at the edge is, and the next band gives 0.275, so the second comparison is only partial.
- **The numerical curves of Figs. 9, 11, 12, 13, 15 and 16 exist only as drawings, and we could not read them.** We compare with the printed numbers and with the formulas drawn in the same figures. These figures are therefore marked partial in [reproduction.yaml](reproduction.yaml).

**Outcome: partial**, in the sense of the [mission protocol](https://github.com/LionSR/physics-missions/blob/main/PROTOCOL.md): no claim differs, but the numerical curves of six figures have no comparison. The calculation itself covers every numerical figure for q = 4.

The record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code. Separate sessions of the same model audited it ([audit.md](audit.md)). No person has reviewed it yet.

## Model and units

$$H = i^{q/2} \sum_{i_1 < \dots < i_q} j_{i_1 \dots i_q}\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = \delta_{ij}, \qquad \langle j_{i_1 \dots i_q}^2 \rangle = \frac{J^2 (q-1)!}{N^{q-1}} \qquad \text{(Eqs. 2.2 and 2.3)}$$

- This is the normalization of the library with J = 1: `energy_factor("1604.07818", N, q)` is 1.
- The paper expands at strong coupling in $\beta\mathcal{J}$ with $\mathcal{J} = \sqrt{q}\, 2^{(1-q)/2} J$ (Eq. 2.16), which is $J/\sqrt 2$ for q = 4. So 4.28/($\beta\mathcal{J}$) and 6.05/($\beta J$) are the same number (Eq. 3.167). The axis of Fig. 11 is $\beta\mathcal{J}$. Figs. 15 and 16 are at the given values of $\beta J$.
- $G(\tau) = \langle T\psi(\tau)\psi(0)\rangle$, $\theta = 2\pi\tau/\beta$, $G_R(t) = \theta(t)\langle\{\psi(t), \psi(0)\}\rangle$ and $G_{lr}(t) = G(it + \beta/2)$, as in the paper.
- **Equation numbers** are those of the PDF. The HTML version at ar5iv has other numbers from Section 3.3 on: Eq. 3.166 here is 3.169 there, and G.237 is G.240.

## Ledger

Differences are ours minus paper. The numbers are in [data/ledger.csv](data/ledger.csv) and the files named below. For the large-N numbers ± estimates the error of our extrapolation to strong coupling, rounded up from the values in the tables (see Methods). For the counts of levels it is a statistical error, from the scatter between realizations.

- **matched**: two different calculations agree within one unit of the last digit that the paper prints or, if the reference is a formula, within our numerical errors. A statement of the paper such as "within about 1%" is matched if it holds at the precision of its words. We chose the tolerance of one unit after we saw the numbers. Half a unit is enough for every number except $\alpha_G$ at q = 6.
- **consistent**: we compare with a formula that is only the first order of an expansion, at strong coupling or in 1/q, and the difference has the size of the next order.
- **consistency check**: both sides are ours, from different quantities. This tests a relation of the paper, not a number.

| Target | Paper | Where printed | Ours | Ours − paper | Settings | Verdict |
|---|---|---|---|---|---|---|
| $\alpha_G$, q = 4 | 0.1872 | Fig. 9 caption, App. G | 0.1872458 ± 0.0000005 | +0.00005 | [figure9.csv](data/figure9.csv): fit of $G/G_c - 1$ to $f_0$ for $\pi/2 \le \theta \le \pi$, $\beta\mathcal{J}$ = 25 to 400 | matched |
| $\alpha_G$, q = 6 | 0.1737 | Fig. 9 caption, App. G | 0.1737592 ± 0.0000005 | +0.00006 | same | matched, but the last digit is 8 here |
| $\alpha_G$, q = 8 | 0.1522 | App. G | 0.1521586 ± 0.0000005 | −0.00004 | same | matched |
| $\alpha_G$, q = 10 | 0.1336 | App. G | 0.1336041 ± 0.0000005 | +0.000004 | same | matched |
| Padé formula for $\alpha_G$ | within about 1% of the numerical answer | Eq. G.237 | | formula/ours − 1 from −1.12% (q = 2.5) to +1.07% (q = 12) | 12 values of q from 2.5 to 20 | matched |
| $\alpha_K$ | within about 5% of 3 | Fig. 9 caption | 2.8416 (q = 5) to 2.9767 (q = 2.5) | −5.3% to −0.8% from 3 | same, with Eq. 3.125 | matched |
| $\alpha_K$ from the kernel, q = 4 | $-q k_c'(2)\alpha_G$ = 2.8516 with 0.1872 | Eqs. 3.124 and 3.125 | 2.852323 ± 0.000005 | +0.0007 | [figure9.csv](data/figure9.csv): $k(2,2)$ of the kernel with the exact G | matched: one unit of the last digit of $\alpha_G$ is 0.0015 here |
| $h_1$, q = 4 | 3.7735 | Section 3.3.2 | 3.773536 | +0.00004 | root of $k_c(h) = 1$, Eq. 3.73 | not tested: the same formula |
| c, q = 4 | 0.396 N/J | below Eq. 5.181 | 0.3960169 ± 0.0000005 | +0.00002 | [figure12.csv](data/figure12.csv): $E(T) = E_0 + cT^2/2 + \dots$ | matched |
| $S_0$, q = 4 | 0.23242385 | Eq. 2.33, a formula | 0.23242384 ± 0.000000004 | −1.2e-8 | same: entropy extrapolated to T = 0 with $S_0$ free | matched, up to a known grid error (see Fig. 12) |
| $\alpha_S$ from c and from $\alpha_G$ | equal | Fig. 12, Eqs. 4.173 and 5.181 | | relative −2.3e-6 to +1.0e-6 | 12 values of q | consistency check |
| Slope of $\lambda_L$, q = 4 | 4.28 | Eq. 3.167, for $\beta\mathcal{J}$ | 4.278484 ± 0.000005 | −0.0015 | [chaos_strong_coupling.csv](data/chaos_strong_coupling.csv): $(1 - \lambda_L\beta/2\pi)\,\beta\mathcal{J}$ at $\beta\mathcal{J} \to \infty$ | matched |
| Slope of $\lambda_L$, q = 4 | 6.05 | Eq. 3.167, for $\beta J$ | 6.050690 ± 0.00001 | +0.0007 | same number in other units | matched |
| Slope of $\lambda_L$, other q | Eq. 3.166 with our $\alpha_G$ | Eq. 3.166 | | relative −3.3e-6 to +3.9e-6, and +3.2e-5 for q = 2.5 | same, 11 values of q | consistency check |
| Fig. 11, left: large q | $\lambda_L = 2\pi v/\beta$ | Eq. 3.160 | | at most +0.00026 in $\lambda_L\beta/2\pi$ | [figure11_left.csv](data/figure11_left.csv): q = 32 and 64 extrapolated in 1/q, $\beta\mathcal{J}$ = 0.1 to 100 | consistent: the error at q = 64 is −0.0072 at most, and $1/q^2$ is 0.00024 |
| Fig. 11, right: circles | drawing | Fig. 11 | 25 values | | [figure11_right.csv](data/figure11_right.csv) | not tested: no reference |
| Fig. 11, right: curve | Eq. 3.166 | Fig. 11 | | +0.139, +0.019, +0.0021 at $\beta\mathcal{J}$ = 10, 31.6, 100 | same, with $\alpha_G$ = 0.1872 | consistent: times $(\beta\mathcal{J})^2$ these are 14, 19 and 21 |
| Fig. 13: spectrum | drawing, one realization | Fig. 13 | one realization, 300 bins | | [figure13.csv](data/figure13.csv) | not tested: no reference |
| Levels in a band of 0.3 J, center | $e^{0.33N}$ | Section 5 | 0.3314 ± 0.0007 | +0.0014 | [level_count_fits.csv](data/level_count_fits.csv): $\lvert E\rvert < 0.15 J$, N = 24, 26, 28, 30, 32 | matched |
| Levels in a band of 0.3 J, edge | $e^{0.24N}$ | Section 5 | 0.246 ± 0.004 | +0.006 | same, lowest and highest 0.3 J of each spectrum | partial: the paper does not say where the band is. The next 0.3 J gives 0.275 |
| Fig. 15: solid curves | drawing | Fig. 15 | curves | | [figure15.csv](data/figure15.csv) | not tested: no reference |
| Fig. 15: dashed curves | $G_c(1 - \alpha_G f_0/\beta\mathcal{J})$ | Eqs. 3.121 and 3.122 | | at most −2.0% ($\beta J$ = 10) and −0.11% ($\beta J$ = 50) for $\pi/2 \le \theta \le 3\pi/2$ | same, with $\alpha_G$ = 0.1872 | consistent: 19 times smaller at 5 times the coupling, where a term of second order alone gives 25 |
| Fig. 16: solid curves | drawing | Fig. 16 | curves | | [figure16.csv](data/figure16.csv) | not tested: no reference |
| Fig. 16: dashed curves | Eq. 3.161 | Fig. 16 | | $G_R$: at most +8.2% for $2 \le 2\pi t/\beta \le 6$ and +1.6% above 6. $G_{lr}$: at most +1.2% | same, with $\alpha_G$ = 0.1872 | consistent: a test in the library shows how the difference falls with $\beta$ |

## Results by figure

### Figure 9: $\alpha_G$ and $\alpha_K$

![alpha_G and alpha_K](figures/figure9.png)

At strong coupling $G = G_c\,(1 - \frac{\alpha_G}{\beta\mathcal{J}} f_0(\theta) + \dots)$ with $f_0 = 2 + (\pi - \theta)/\tan(\theta/2)$ (Eqs. 3.121 and 3.122). The shape $f_0$ is a result, not a fit: at infinite $\beta\mathcal{J}$ the measured shape differs from it by less than 2 parts in $10^6$ of its largest value at every q.

$\alpha_K$ sets the eigenvalue $k(2, n) = 1 - \alpha_K |n|/(\beta\mathcal{J})$ of the ladder kernel (Eq. 3.124). The paper derives it from $\alpha_G$ in perturbation theory (Eq. 3.125). The crosses do not use this: they are the largest eigenvalue of the kernel with the exact G.

| q | $\alpha_G$ | $\alpha_K$, Eq. 3.125 | $\alpha_K$ from $k(2,2)$ | from $k(2,3)$ |
|---|---|---|---|---|
| 3 | 0.164718 | 2.904431 | 2.904431 | 2.904430 |
| 4 | 0.187246 | 2.852322 | 2.852323 | 2.852320 |
| 5 | 0.183630 | 2.841607 | 2.841609 | 2.841604 |
| 6 | 0.173759 | 2.843673 | 2.843674 | 2.843665 |

### Figure 11: chaos exponent

![Chaos exponent](figures/figure11.png)

| $\beta\mathcal{J}$ | 0.1 | 1 | 3.16 | 10 | 31.6 | 100 |
|---|---|---|---|---|---|---|
| $\lambda_L/J$, q = 4 | 0.87612 | 0.82236 | 0.61521 | 0.31604 | 0.12412 | 0.042622 |
| $\lambda_L\beta/2\pi$, q = 4 | 0.01972 | 0.18510 | 0.43788 | 0.71133 | 0.88343 | 0.95933 |
| Eq. 3.166 | | | | 0.57226 | 0.86474 | 0.95723 |
| $\lambda_L\beta/2\pi$, large q | 0.03180 | 0.28671 | 0.59659 | 0.83195 | 0.94057 | 0.98044 |

Three checks do not use the paper:

- At infinite temperature a later paper, [arXiv:1812.08657](https://arxiv.org/abs/1812.08657), prints $\lambda_L/2\mathcal{J}$ = 0.454, 0.620, 0.799 and 0.863 for q = 3, 4, 7 and 10 (Table I). We find 0.45403, 0.61997, 0.79934 and 0.86336 ([infinite_temperature.csv](data/infinite_temperature.csv)).
- The size of an operator grows with the same exponent. The pull request syk-operator-size (#3) computes it from another set of equations with another solver. Fits to its growth at q = 4 give exponents that differ from ours by 0.02%, 0.01%, 0.15%, 0.19% and 0.5% at $\beta\mathcal{J}$ = 1, 2, 4, 8 and 16, and by up to 1.2% with one more point in the fit ([size_growth_comparison.csv](data/size_growth_comparison.csv)). The fits are the limit here: at low temperature the data end after a few times $1/\lambda_L$.
- A test in the library diagonalizes the kernel as a matrix in time, the method of Appendix G. Its eigenvalue at our $\lambda_L$ is 1 within $10^{-6}$, for q = 4 and $\beta J$ = 10.

### Figure 12: specific heat and the coefficient of the Schwarzian

![alpha_S](figures/figure12.png)

The circles of the paper test that $\alpha_S$ from $\alpha_G$ (Eq. 4.173) gives the specific heat $c = 4\pi^2\alpha_S N/\mathcal{J}$ (Eq. 5.181). Both sides are ours here, from different quantities: $G$ for $\pi/2 \le \theta \le \pi$ and the energy.

| q | 2.5 | 3 | 4 | 6 | 8 | 10 | 14 | 20 |
|---|---|---|---|---|---|---|---|---|
| $\alpha_S$ from c | 0.0116645 | 0.0098846 | 0.0070931 | 0.0040324 | 0.0025757 | 0.0017828 | 0.0009973 | 0.0005247 |
| relative difference from Eq. 4.173 | −3e-8 | 1e-7 | 8e-7 | 5e-7 | 2e-7 | −8e-7 | 1e-6 | −2e-6 |

For q up to 6 we also find c from the entropy, as the paper does. It agrees with c from the energy within 2.2e-5 relative. The entropy at T = 0 agrees with Eq. 2.33 within 1.3e-8 for q = 2.5 to 6. This rest is larger than the error of the fit. For q = 4 it comes from the grid: the entropy at $\beta\mathcal{J}$ = 400 is too small by 2e-9 ([entropy_grid.csv](data/entropy_grid.csv)), and the extrapolation enlarges this.

The energy at T = 0 for q = 4 is −0.0406303 N J, which the paper does not print.

### Figure 13: spectrum at N = 32

![Spectrum at N = 32](figures/figure13.png)

The left panel is one realization with N = 32, as in the paper, with our own random couplings. All 65536 levels are between −1.479 J and 1.477 J, and the fullest of the 300 bins holds 358. The axes of the paper go from −2 to 2 and to 400. It says that the density goes smoothly to zero at the edges, without a peak, and ours does.

The right panel counts the levels in bands of width 0.3 J. The best fits to N = 24, 26, 28, 30 and 32 are $e^{0.331N}$ at the center and $e^{0.246N}$ at the edge, against $e^{0.33N}$ and $e^{0.24N}$ in the paper. With only N = 24, 28 and 32 they are 0.331 and 0.245. We chose the bands before we saw the result. The expected values at large N are 0.35 and 0.23, so both fits still depend on the sizes.

For every spectrum $\mathrm{Tr}\,H^2$ agrees with the sum of the squared couplings within $6 \cdot 10^{-8}$ relative ([levels_moments.csv](data/levels_moments.csv)). This test found an error in our first version of `spectrum.py`: for N ≥ 24 it left parts of the matrix out, and the density had two false peaks. We corrected it, extended its comparison with `SYK.levels` to N = 26 ([levels_check.csv](data/levels_check.csv)), and computed all the spectra again. The wrong ones are not kept.

### Figures 15 and 16: two-point functions at q = 4

![G on the thermal circle](figures/figure15.png)

![Real-time two-point functions](figures/figure16.png)

Largest differences from the formulas drawn in the paper, ours minus formula, relative to the formula. This is a selection. [figures15_16_summary.csv](data/figures15_16_summary.csv) also has G closer to the ends (−3.1% and −1.0% with the correction), and $G_R$ at short times, where the formulas diverge:

| Curve | Range | Conformal | With the first correction |
|---|---|---|---|
| G, $\beta J$ = 10 | $\pi/2 \le \theta \le 3\pi/2$ | −11.3% | −2.0% |
| G, $\beta J$ = 50 | $\pi/2 \le \theta \le 3\pi/2$ | −2.0% | −0.11% |
| $G_R$, $\beta J$ = 10 | $2\pi t/\beta$ from 2 to 6 | +21.8% | +8.2% |
| $G_R$, $\beta J$ = 10 | from 6 to 12 | +36.8% | +1.6% |
| $G_{lr}$, $\beta J$ = 10 | from 0 to 2 | −6.2% | −1.0% |
| $G_{lr}$, $\beta J$ = 10 | from 6 to 12 | +27.8% | +1.2% |

The exact value is $G_R(0^+) = 1$. The paper says that its $G_R$ near t = 0 is "somewhat contaminated by finite-cutoff wiggles". Ours is not: it is 1 at t = 0 within $10^{-12}$.

## Methods

- **Real time** (`sykx.real_time.solve`). We iterate the spectral function $\rho(\omega)$ as in Appendix G. Sums over a uniform grid are exponentially accurate because $\rho$ and $G_R$ fall exponentially, and the one-sided transform from time to frequency is exact on the grid. The paper used cutoffs that it calls a difficulty. We start from the large-q solution.
- **Imaginary time** (`sykx.large_n.solve`). The solver on basic-parts, on $2^{18}$ points. For q ≤ 6 we ran it at every point, and its energies agree with those in real time within $4 \cdot 10^{-13}$ J. For larger q it does not converge at strong coupling, because it always mixes half of the new G into the old one: q = 8 and 10 fail at $\beta\mathcal{J}$ = 400 and q = 20 at 100 ([imaginary_time_convergence.csv](data/imaginary_time_convergence.csv)). We did not change it and use only real time for q ≥ 8. Pull request [#7](https://github.com/LionSR/sykx/pull/7) changes the mixing.
- **Chaos exponent** (`sykx.chaos.exponent`). With $\mathcal{F}(t_1, t_2) = e^{\lambda_L(t_1 + t_2)/2} f(t_{12})$ the kernel (Eq. 3.152) becomes, in frequency, a product of $|G_R(\omega + i\lambda_L/2)|^2$ and $(q-1)G_{lr}^{q-2}$. It is similar to a positive symmetric operator. Power iteration finds its largest eigenvalue, and Newton's method the $\lambda_L$ where it is 1. The paper discretized the same equation as a matrix and used a binary search.
- **Kernel in imaginary time** (`sykx.chaos.thermal_eigenvalue`). A dense matrix over 200 pairs of Matsubara frequencies. With 400 pairs $k(2,2)$ and $k(2,3)$ change by less than $10^{-9}$ at $\beta\mathcal{J}$ = 400 ([kernel_cutoff.csv](data/kernel_cutoff.csv)).
- **Extrapolation** ([compare.py](compare.py)). We fit powers of $1/(\beta\mathcal{J})$ through the points at strongest coupling, out of nine from $\beta\mathcal{J}$ = 25 to 400. For G, the kernel and $\lambda_L$ the corrections relative to the leading term have the powers 1, $h_1 - 2$, 2 and $h_1 - 1$, where $h_1$ (3.2 to 4) is the dimension of the first irrelevant operator. For the energy and the entropy the powers are integers, because this operator has no average in the thermal state. The error is the change when the next power and one more point are added. Such a change can be small by accident, and the extrapolation enlarges the tolerance of the iteration, $10^{-11}$. The second audit solved again with a tighter tolerance and up to $\beta\mathcal{J}$ = 800. $\alpha_G$ at q = 10 and c at q = 4 moved by $3 \cdot 10^{-7}$ and $1 \cdot 10^{-7}$, more than the errors in the tables, so the ledger gives larger ones.

**We changed the powers twice after we saw results.** The first version had only integers. Its output was not committed, so its rows below are computed again with the same powers. The version of the first audit had 1, $h_1 - 2$ and 2 for G, and also $T^{h_1}$ in the energy. The audit found that the data do not support $T^{h_1}$, and that our note on this choice told only where it helped. The final version has every power that the theory gives up to the next one. All three are in [extrapolation_choices.csv](data/extrapolation_choices.csv), and no digit that the paper prints depends on the choice:

| Relative difference | Version | q = 2.5 | 3 | 4 | 6 | 10 | 20 |
|---|---|---|---|---|---|---|---|
| $\lambda_L$, Eq. 3.166 | first version | −2e-5 | −6e-7 | 7e-6 | 1e-5 | −1e-5 | −9e-5 |
| $\lambda_L$, Eq. 3.166 | first audit | 1e-4 | 3e-5 | 1e-5 | 3e-6 | 4e-6 | 8e-6 |
| $\lambda_L$, Eq. 3.166 | final | 3e-5 | 4e-6 | 3e-7 | −3e-7 | −2e-6 | −3e-6 |
| c, Eq. 5.181 | first version | 5e-7 | 2e-6 | 8e-6 | 1e-5 | −1e-5 | −9e-5 |
| c, Eq. 5.181 | first audit | 2e-6 | 2e-6 | 7e-6 | 3e-5 | 9e-5 | 2e-4 |
| c, Eq. 5.181 | final | −3e-8 | 1e-7 | 8e-7 | 5e-7 | −8e-7 | −2e-6 |

- **Spectrum** ([spectrum.py](spectrum.py)). For N = 24 and 32 the Majorana operators are real matrices, so H is real. We reduce each parity block to a band in single precision and find the eigenvalues of the band in double precision. The error of a level is about $10^{-6}$ J. Up to N = 26 all levels agree with `SYK.levels` within $10^{-7}$ J.

Residuals: the last change of $\rho$ is below $10^{-11}$ in every run, the eigenvalue of the kernel is 1 within $6 \cdot 10^{-13}$, and $\rho$ and $G_R$ at the ends of the grid are below $10^{-12}$. Longer and finer grids change $\lambda_L$ by less than $1.3 \cdot 10^{-11}$ relative ([convergence.csv](data/convergence.csv)). No run used here failed to converge.

## Differences from the paper

- The paper does not state its grids, cutoffs, values of $\beta\mathcal{J}$ or numbers of points. We chose ours. The values of q are ours, too.
- The curves are smooth functions, so another choice of points should not matter. The couplings of Fig. 13 are random, and ours are different.
- The paper does not say where its bands of width 0.3 J are, or how many realizations it used. Our bands are the central 0.3 J, and the lowest and highest 0.3 J of each spectrum, with 16, 8, 2, 1 and 1 realizations at N = 24, 26, 28, 30 and 32.

## Cost

2 CPU cores, 8 GB of memory, no GPU, double precision except for the spectra. The runs shared the machine, so the times are upper bounds.

| Part | Points | Wall time |
|---|---|---|
| q = 2.5 to 20 at strong coupling | 108 | 25 min |
| Fig. 11 and its checks | 51 | 4.5 min |
| other large-N runs | about 30 | about 3 min |
| Spectra, N = 24 to 32 | 28 realizations | 72 min, and as much for the first version |

## Open checks

- Compare with the drawn curves: read the numerical curves of Figs. 9, 11, 12, 13, 15 and 16 from the PDF and add them to the tables. Until then the condition in `mission.yaml`, "every numerical figure for q = 4 is compared", is met only for the numbers and formulas of these figures.
- Find out where the band at the edge of the spectrum was in Section 5.
- A review by a person or by another model.

## Run it

```sh
uv pip install -e ".[test]" "gaussianx[benchmarks] @ git+https://github.com/LionSR/gaussianx" matplotlib
cd benchmarks/syk-large-n
for part in strong chaos checks hot sizes; do python large_n_runs.py $part 1e9; done
python large_n_runs.py curves && python large_n_runs.py limits && python large_n_runs.py collect
for n in 24 26 28 30 32; do python spectrum.py run $n 1e9; done
python spectrum.py check && python spectrum.py collect
python compare.py && python figures.py
```

`data/size_growth_pr3.csv` has the rows with q = 4 and $\beta$ > 0 of `infinite_n_growth.csv` in the pull request syk-operator-size at commit 7bd599b. The source has other q, too.
