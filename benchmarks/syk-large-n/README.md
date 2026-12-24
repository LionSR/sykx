# Large-N solution and chaos of the SYK model

Reproduction of J. Maldacena and D. Stanford, *Comments on the Sachdev-Ye-Kitaev model*, [arXiv:1604.07818v1](https://arxiv.org/abs/1604.07818) (26 April 2016, the only version), published as *Remarks on the Sachdev-Ye-Kitaev model*, [Phys. Rev. D 94, 106002](https://doi.org/10.1103/PhysRevD.94.106002).

The paper solves the SYK model at large N. It finds the two- and four-point functions, the thermodynamics at low temperature and the chaos exponent $\lambda_L$. One number, $\alpha_G$, sets the first correction at strong coupling to all of them.

## Result

- **Every printed number for q = 4 agrees with our calculation**: $\alpha_G$ = 0.18725 (0.1872 in the paper), the specific heat c = 0.39602 N/J (0.396) and the slope of the chaos exponent, 4.2785/($\beta\mathcal{J}$) (4.28).
- **The relations between them hold.** We find $\alpha_G$ from G, and independently from the kernel in imaginary time, from the specific heat and from the chaos exponent. For q = 4 the four values agree to about 1 part in $10^5$. For 12 values of q from 2.5 to 20, Eq. 3.166 for $\lambda_L$ holds within 1.2 parts in $10^4$ and Eq. 5.181 for the specific heat within 2.1 parts in $10^4$. These differences are about as large as the errors of the extrapolations.
- **One digit differs.** For q = 6 the paper prints $\alpha_G \approx$ 0.1737. We find 0.17376, which rounds to 0.1738, by all four routes.
- **The numerical curves of Figs. 9, 11, 12, 13, 15 and 16 exist only as drawings, and we could not read them.** We compare with the printed numbers and with the formulas drawn in the same figures. These figures are therefore marked partial.

**Classification: partial.** The calculation covers every numerical figure for q = 4, but the reference curves are missing.

The record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code. A separate session of the same model audited it ([audit.md](audit.md)). No person has reviewed it yet.

## Model and units

$$H = i^{q/2} \sum_{i_1 < \dots < i_q} j_{i_1 \dots i_q}\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = \delta_{ij}, \qquad \langle j_{i_1 \dots i_q}^2 \rangle = \frac{J^2 (q-1)!}{N^{q-1}} \qquad \text{(Eqs. 2.2 and 2.3)}$$

- This is the normalization of the library with J = 1: `energy_factor("1604.07818", N, q)` is 1.
- The paper expands at strong coupling in $\beta\mathcal{J}$ with $\mathcal{J} = \sqrt{q}\, 2^{(1-q)/2} J$ (Eq. 2.16), which is $J/\sqrt 2$ for q = 4. So 4.28/($\beta\mathcal{J}$) and 6.05/($\beta J$) are the same number (Eq. 3.167). The axis of Fig. 11 is $\beta\mathcal{J}$. Figs. 15 and 16 are at the given values of $\beta J$.
- $G(\tau) = \langle T\psi(\tau)\psi(0)\rangle$, $\theta = 2\pi\tau/\beta$, $G_R(t) = \theta(t)\langle\{\psi(t), \psi(0)\}\rangle$ and $G_{lr}(t) = G(it + \beta/2)$, as in the paper.
- **Equation numbers** are those of the PDF. The HTML version at ar5iv has other numbers from Section 3.3 on: Eq. 3.166 here is 3.169 there, and G.237 is G.240.

## Ledger

Differences are ours minus paper. The numbers are in [data/ledger.csv](data/ledger.csv) and the files named below. ± is the error of our extrapolation in $1/(\beta\mathcal{J})$.

| Target | Paper | Where printed | Ours | Ours − paper | Settings | Verdict |
|---|---|---|---|---|---|---|
| $\alpha_G$, q = 4 | 0.1872 | Fig. 9 caption, App. G | 0.187246 ± 0.00000004 | +0.00005 | [figure9.csv](data/figure9.csv): fit of $G/G_c - 1$ to $f_0$ for $\pi/2 \le \theta \le \pi$, $\beta\mathcal{J}$ = 25 to 400 | matched |
| $\alpha_G$, q = 6 | 0.1737 | Fig. 9 caption, App. G | 0.173760 ± 0.0000003 | +0.00006 | same | matched to three digits; the last digit is 8 here |
| $\alpha_G$, q = 8 | 0.1522 | App. G | 0.152159 ± 0.0000002 | −0.00004 | same | matched |
| $\alpha_G$, q = 10 | 0.1336 | App. G | 0.133604 ± 0.00000002 | +0.000004 | same | matched |
| Padé formula for $\alpha_G$ | within about 1% | Eq. G.237 | formula/ours − 1 from −1.12% (q = 2.5) to +1.07% (q = 12) | | 12 values of q from 2.5 to 20 | matched |
| $\alpha_K$ | within about 5% of 3 | Fig. 9 caption | 2.8416 to 2.9767 | −5.3% to −0.8% from 3 | same, with Eq. 3.125 | matched |
| $\alpha_K$ from the kernel, q = 4 | $-q k_c'(2)\alpha_G$ = 2.8516 with 0.1872 | Eq. 3.125 | 2.85231 ± 0.00001 | +0.0007 | [figure9.csv](data/figure9.csv): $k(2,2)$ of the kernel with the exact G | matched; the difference is that of $\alpha_G$ |
| $h_1$, q = 4 | 3.7735 | Section 3.3.2 | 3.773536 | +0.00004 | root of $k_c(h) = 1$, Eq. 3.73 | not tested (their formula) |
| c, q = 4 | 0.396 N/J | below Eq. 5.181 | 0.396020 ± 0.000002 | +0.00002 | [figure12.csv](data/figure12.csv): $E(T) = E_0 + cT^2/2 + \dots$ | matched |
| $S_0$, q = 4 | 0.23242 | Eq. 2.33 (a formula) | 0.2324238 | −1.5e-8 | same: entropy extrapolated to T = 0 with $S_0$ free | matched |
| $\alpha_S$ from c and from $\alpha_G$ | equal | Fig. 12, Eqs. 4.173 and 5.181 | | relative −0 to +2.1e-4 | 12 values of q; 7e-6 for q = 4 | matched |
| Slope of $\lambda_L$, q = 4 | 4.28 | Eq. 3.167, for $\beta\mathcal{J}$ | 4.27853 ± 0.00004 | −0.0015 | [chaos_strong_coupling.csv](data/chaos_strong_coupling.csv): $(1 - \lambda_L\beta/2\pi)\,\beta\mathcal{J}$ at $\beta\mathcal{J} \to \infty$ | matched |
| Slope of $\lambda_L$, q = 4 | 6.05 | Eq. 3.167, for $\beta J$ | 6.05075 ± 0.00005 | +0.0008 | same | matched |
| Slope of $\lambda_L$, other q | Eq. 3.166 | Eq. 3.166 | | relative +3e-6 to +1.2e-4 | same, 11 values of q, with our $\alpha_G$ | matched |
| Fig. 11, left: large q | $\lambda_L = 2\pi v/\beta$ | Eq. 3.160 | | at most +0.00026 in $\lambda_L\beta/2\pi$ | [figure11_left.csv](data/figure11_left.csv): q = 32 and 64 extrapolated in 1/q, $\beta\mathcal{J}$ = 0.1 to 100 | matched |
| Fig. 11, right: circles | drawing | Fig. 11 | 25 values | | [figure11_right.csv](data/figure11_right.csv) | not tested: no reference |
| Fig. 11, right: curve | Eq. 3.166 | Fig. 11 | | +0.139, +0.019, +0.0021 at $\beta\mathcal{J}$ = 10, 31.6, 100 | same, with $\alpha_G$ = 0.1872 | matched: the rest falls as $21/(\beta\mathcal{J})^2$ |
| Fig. 13: spectrum | drawing, one realization | Fig. 13 | one realization, 300 bins | | [figure13.csv](data/figure13.csv) | not tested: no reference |
| Levels in a band of 0.3 J, center | $e^{0.33N}$ | Section 5 | 0.3314 ± 0.0007 | +0.0014 | [level_count_fits.csv](data/level_count_fits.csv): $|E| < 0.15 J$, N = 24, 26, 28, 30, 32 | matched |
| Levels in a band of 0.3 J, edge | $e^{0.24N}$ | Section 5 | 0.246 ± 0.004 | +0.006 | same, lowest and highest 0.3 J of each spectrum | partial: the paper does not say where the band is. The next 0.3 J gives 0.275 |
| Fig. 15: solid curves | drawing | Fig. 15 | curves | | [figure15.csv](data/figure15.csv) | not tested: no reference |
| Fig. 15: dashed curves | $G_c(1 - \alpha_G f_0/\beta\mathcal{J})$ | Eqs. 3.121 and 3.122 | | at most −2.0% ($\beta J$ = 10) and −0.11% ($\beta J$ = 50) for $\pi/2 \le \theta \le 3\pi/2$ | same, with $\alpha_G$ = 0.1872 | matched: second order in $1/(\beta\mathcal{J})$ |
| Fig. 16: solid curves | drawing | Fig. 16 | curves | | [figure16.csv](data/figure16.csv) | not tested: no reference |
| Fig. 16: dashed curves | Eq. 3.161 | Fig. 16 | | $G_R$: at most +8.2% for $2 \le 2\pi t/\beta \le 6$, +1.6% above. $G_{lr}$: at most +1.2% | same, with $\alpha_G$ = 0.1872 | matched: see below |

## Results by figure

### Figure 9: $\alpha_G$ and $\alpha_K$

![alpha_G and alpha_K](figures/figure9.png)

At strong coupling $G = G_c\,(1 - \frac{\alpha_G}{\beta\mathcal{J}} f_0(\theta) + \dots)$ with $f_0 = 2 + (\pi - \theta)/\tan(\theta/2)$ (Eqs. 3.121 and 3.122). The shape $f_0$ is a result, not a fit: at infinite $\beta\mathcal{J}$ the measured shape differs from it by less than 1 part in $10^5$ of its largest value at every q.

$\alpha_K$ sets the eigenvalue $k(2, n) = 1 - \alpha_K |n|/(\beta\mathcal{J})$ of the ladder kernel (Eq. 3.124). The paper derives it from $\alpha_G$ in perturbation theory (Eq. 3.125). The crosses do not use this: they are the largest eigenvalue of the kernel with the exact G.

| q | $\alpha_G$ | $\alpha_K$, Eq. 3.125 | $\alpha_K$ from $k(2,2)$ | from $k(2,3)$ |
|---|---|---|---|---|
| 3 | 0.164717 | 2.90443 | 2.90443 | 2.90441 |
| 4 | 0.187246 | 2.85232 | 2.85231 | 2.85228 |
| 5 | 0.183630 | 2.84161 | 2.84159 | 2.84154 |
| 6 | 0.173760 | 2.84368 | 2.84365 | 2.84357 |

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
- The size of an operator grows with the same exponent. The pull request syk-operator-size (#3) computes it from another set of equations with another solver. Fits to its growth at q = 4 give exponents that differ from ours by 0.15%, 0.19% and 0.5% at $\beta\mathcal{J}$ = 4, 8 and 16, and by up to 1.2% with one more point in the fit ([size_growth_comparison.csv](data/size_growth_comparison.csv)). The fits are the limit here.
- A test in the library diagonalizes the kernel as a matrix in time, the method of Appendix G.

### Figure 12: specific heat and the coefficient of the Schwarzian

![alpha_S](figures/figure12.png)

The circles of the paper test that $\alpha_S$ from $\alpha_G$ (Eq. 4.173) gives the specific heat $c = 4\pi^2\alpha_S N/\mathcal{J}$ (Eq. 5.181). Both sides are ours here, from different quantities: $G$ for $\pi/2 \le \theta \le \pi$ and the energy.

| q | 2.5 | 3 | 4 | 6 | 8 | 10 | 14 | 20 |
|---|---|---|---|---|---|---|---|---|
| $\alpha_S$ from c | 0.0116645 | 0.0098846 | 0.0070932 | 0.0040325 | 0.0025758 | 0.0017830 | 0.0009975 | 0.0005248 |
| relative difference from Eq. 4.173 | 2e-6 | 2e-6 | 7e-6 | 3e-5 | 6e-5 | 9e-5 | 1.5e-4 | 2.1e-4 |
| relative error of c | 4e-7 | 2e-7 | 5e-6 | 3e-5 | 6e-5 | 9e-5 | 1.4e-4 | 1.9e-4 |

For q up to 6 we also find c from the entropy, as the paper does. It agrees with c from the energy within 8e-5 relative. The energy at T = 0 for q = 4 is −0.0406303 N J, which the paper does not print.

### Figure 13: spectrum at N = 32

![Spectrum at N = 32](figures/figure13.png)

The left panel is one realization with N = 32, as in the paper, with our own random couplings. All 65536 levels are between −1.479 J and 1.476 J, and the fullest of the 300 bins holds 358. The axes of the paper go from −2 to 2 and to 400. It says that the density goes smoothly to zero at the edges, without a peak, and ours does.

The right panel counts the levels in bands of width 0.3 J. The best fits to N = 24, 26, 28, 30 and 32 are $e^{0.331N}$ at the center and $e^{0.246N}$ at the edge, against $e^{0.33N}$ and $e^{0.24N}$ in the paper. With only N = 24, 28 and 32 they are 0.331 and 0.245. We chose the bands before we saw the result. The expected values at large N are 0.35 and 0.23, so both fits still depend on the sizes.

For every spectrum $\mathrm{Tr}\,H^2$ agrees with the sum of the squared couplings within $6 \cdot 10^{-8}$ relative ([levels_moments.csv](data/levels_moments.csv)). This test found an error in our first version of `spectrum.py`: for N ≥ 24 it left parts of the matrix out, and the density had two false peaks. We corrected it, extended its comparison with `SYK.levels` to N = 26 ([levels_check.csv](data/levels_check.csv)), and computed all the spectra again. The wrong ones are not kept.

### Figures 15 and 16: two-point functions at q = 4

![G on the thermal circle](figures/figure15.png)

![Real-time two-point functions](figures/figure16.png)

Largest differences from the formulas drawn in the paper, ours minus formula, relative to the formula ([figures15_16_summary.csv](data/figures15_16_summary.csv)):

| Curve | Range | Conformal | With the first correction |
|---|---|---|---|
| G, $\beta J$ = 10 | $\pi/2 \le \theta \le 3\pi/2$ | −11.3% | −2.0% |
| G, $\beta J$ = 50 | $\pi/2 \le \theta \le 3\pi/2$ | −2.0% | −0.11% |
| $G_R$, $\beta J$ = 10 | $2\pi t/\beta$ from 2 to 6 | +21.8% | +8.2% |
| $G_R$, $\beta J$ = 10 | from 6 to 12 | +36.8% | +1.6% |
| $G_{lr}$, $\beta J$ = 10 | from 0 to 2 | −6.2% | −1.0% |
| $G_{lr}$, $\beta J$ = 10 | from 6 to 12 | +27.8% | +1.2% |

At short times $G_R(0^+) = 1$, and both formulas diverge. The paper says that its $G_R$ near t = 0 is "somewhat contaminated by finite-cutoff wiggles". Ours is not: it is 1 at t = 0 within $10^{-12}$.

## Methods

- **Real time** (`sykx.real_time.solve`). We iterate the spectral function $\rho(\omega)$ as in Appendix G. Sums over a uniform grid are exponentially accurate because $\rho$ and $G_R$ fall exponentially, and the one-sided transform from time to frequency is exact on the grid. The paper used cutoffs that it calls a difficulty. We start from the large-q solution.
- **Imaginary time** (`sykx.large_n.solve`). The solver on basic-parts, on $2^{18}$ points. For q ≤ 6 we ran it at every point, and its energies agree with those in real time within $4 \cdot 10^{-13}$ J. For q ≥ 8 it does not converge at strong coupling, because it always mixes half of the new G into the old one. We did not change it and use only real time there.
- **Chaos exponent** (`sykx.chaos.exponent`). With $\mathcal{F}(t_1, t_2) = e^{\lambda_L(t_1 + t_2)/2} f(t_{12})$ the kernel (Eq. 3.152) becomes, in frequency, a product of $|G_R(\omega + i\lambda_L/2)|^2$ and $(q-1)G_{lr}^{q-2}$. It is similar to a positive symmetric operator. Power iteration finds its largest eigenvalue, and Newton's method the $\lambda_L$ where it is 1. The paper discretized the same equation as a matrix and used a binary search.
- **Kernel in imaginary time** (`sykx.chaos.thermal_eigenvalue`). A dense matrix over 200 pairs of Matsubara frequencies.
- **Extrapolation** ([compare.py](compare.py)). Nine values of $\beta\mathcal{J}$ from 25 to 400. The corrections to a leading coefficient are powers 1, 2, 3 of $1/(\beta\mathcal{J})$ and the power $h_1 - 2$ of the first irrelevant operator, between 1.2 and 2. A first version had only integer powers. With $h_1$ the agreement between $\alpha_G$ and the chaos exponent improved from $10^{-4}$ to $10^{-5}$ at q = 20, and no printed digit above changed. The error is the change when the power 3 and one more point are added.
- **Spectrum** ([spectrum.py](spectrum.py)). For N = 24 and 32 the Majorana operators are real matrices, so H is real. We reduce each parity block to a band in single precision and find the eigenvalues of the band in double precision. The error of a level is about $10^{-6}$ J. Up to N = 26 all levels agree with `SYK.levels` within $10^{-7}$ J.

Residuals: the last change of $\rho$ is below $10^{-11}$ in every run, the eigenvalue of the kernel is 1 within $6 \cdot 10^{-13}$, and $\rho$ and $G_R$ at the ends of the grid are below $10^{-12}$. Longer and finer grids change $\lambda_L$ by less than $1.3 \cdot 10^{-11}$ relative ([convergence.csv](data/convergence.csv)). No run failed to converge, except the solver in imaginary time for q ≥ 8 as said above.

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
| other large-N runs | 8 | 1 min |
| Spectra, N = 24 to 32 | 28 realizations | 72 min, and as much for the first version |

## Open checks

- Compare with the drawn curves: read the numerical curves of Figs. 9, 11, 12, 15 and 16 from the PDF and add them to the tables.
- The correction of $1/N$ is not part of these figures.

## Run it

```sh
uv pip install -e ".[test]" "gaussianx[benchmarks] @ git+https://github.com/LionSR/gaussianx" matplotlib
cd benchmarks/syk-large-n
for part in strong chaos checks hot sizes; do python large_n_runs.py $part 1e9; done
python large_n_runs.py curves && python large_n_runs.py collect
for n in 24 26 28 30 32; do python spectrum.py run $n 1e9; done
python spectrum.py check && python spectrum.py collect
python compare.py && python figures.py
```

`data/size_growth_pr3.csv` is copied from the pull request syk-operator-size at commit 7bd599b.
