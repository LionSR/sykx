# Chaos in the Brownian SYK model

Reproduction of C. Sünderhauf, L. Piroli, X.-L. Qi, N. Schuch and J. I. Cirac, *Quantum chaos in the Brownian SYK model with large finite N: OTOCs and tripartite information*, [arXiv:1908.00775](https://arxiv.org/abs/1908.00775) v2 (5 November 2019), [JHEP 11 (2019) 038](https://doi.org/10.1007/JHEP11(2019)038).

The couplings of the model change randomly in time. The paper uses the permutation symmetry of the averaged dynamics to compute out-of-time-order correlators (OTOCs) up to N = 10^6 and the second Rényi tripartite information up to N of about 400, exactly at each N.

**Result.** The printed numbers and formulas in the ledger agree with our calculation. One sentence about Fig. 10 does not: for N from 40 to 400 the average of S_AD stops decreasing before the scrambling time, and the gap grows with N. The curves of the figures could not be read here, so the figures without a formula are marked partial. Our largest sizes are N = 10^6 for the correlators, N = 10^4 for the entropies of a region of 10 fermions, and N = 2000 for equal regions.

The record was written by Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code and checked by two separate sessions of the same model ([audit.md](audit.md)). No person has reviewed it yet.

## Model and units

Eqs. 1 to 3 of the paper, for q = 4:

$$H(t) = i^{q/2} \sum_{i_1 < \dots < i_q} J_{i_1 \dots i_q}(t)\, \psi_{i_1} \cdots \psi_{i_q}, \qquad \{\psi_i, \psi_j\} = 2\delta_{ij}, \qquad \overline{J_A(t) J_{A'}(t')} = \delta_{AA'}\, \delta(t - t')\, \frac{1}{N^3}.$$

For q = 2 (Appendix A, Eq. A1) the variance is δ(t - t')/N.

- **Time.** All times are in the unit of the paper, which this variance fixes. In this unit a single fermion becomes a product of three at the rate 2/3 for large N. The energy factor of [NOTATION.md](../../NOTATION.md) does not apply.
- **Operators.** The library has {ψ_i, ψ_j} = δ_ij, so its operators are smaller by √2. `BrownianSYK.increments` multiplies the integrated couplings by 2^(q/2), which is 4 for q = 4, before they enter `SYK`. The correlators and entropies here do not depend on this choice.
- **Correlators.** F_(p,n,m) = 2^(-N/2) tr[X(t) Y X(t) Y], where the products X and Y of fermions share p operators, n others are only in X and m others only in Y (Eqs. 51 to 53). F_xx is (1,0,0) and F_xy is (0,1,1).
- **Entropies.** In nats. The region A has ℓ fermions at time 0 and B has ℓ̄ = N - ℓ. C and D are the same sets at time t. The entropy is minus the logarithm of the averaged purity (Eq. 16), and I₃ = (N/2) ln 2 - S_AC - S_AD (Eq. 17).

The equation numbers are those of the PDF. The HTML version at ar5iv numbers the appendices on from the main text: A1 is 131, A8 is 138 and A13 is 143.

## Ledger

Differences are ours minus paper. [data/ledger.csv](data/ledger.csv) has the same table with all digits.

The tolerances behind the verdicts are in [analyze.py](analyze.py). We set them after a first look at the data, so judge the differences and not only the verdicts. The fit windows for Eqs. 69 and 73 are our choice, because the paper does not give them. The row without a fit takes every time from 0.5 to 2. It divides by 1 - exp(-2t), which is not in the paper: it accounts for the weight that stays on x, and without it the value runs from 1.26 to 1.96 instead of 2.

<!-- ledger: written by analyze.py -->
| Target | Paper | Where printed | Ours | Ours - paper | Settings | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Fig. 5(a): limit of F_xx, largest difference | -1 + 2 exp(-2t/3) | Eq. 65 |  | 1.10e-04 | N = 1e6, 0 <= t <= 3 | matched |
| Fig. 5(b): limit of F_xy, largest difference | -1 | Eq. 66 |  | 1.09e-04 | N = 1e6, 0 <= t <= 3 | matched |
| Fig. 6(a): growth rate lambda_xy | 1.3333 | Eq. 69 | 1.3322 | -0.0012 | N = 1e+05, straight-line fit for 2.5 <= t <= 3.5 | matched |
| Fig. 6(a): prefactor c_xy | 2 | Eq. 69 | 1.9908 | -0.0092 | N = 1e+05, straight-line fit for 2.5 <= t <= 3.5 | matched |
| Fig. 6(a): growth rate lambda_xy | 1.3333 | Eq. 69 | 1.3324 | -9.58e-04 | N = 1e+06, straight-line fit for 2.5 <= t <= 5.2 | matched |
| Fig. 6(a): prefactor c_xy | 2 | Eq. 69 | 1.9996 | -3.51e-04 | N = 1e+06, straight-line fit for 2.5 <= t <= 5.2 | matched |
| Fig. 6(a): prefactor and rate together | 2 | Eq. 69 | 1.9998 | -2.29e-04 | N (1 + F_xy) exp(-4t/3)/(1 - exp(-2t)) at every time in 0.5 <= t <= 2, N = 1e6; no fit. The factor 1/(1 - exp(-2t)) is ours; without it the value runs from 1.26 to 1.96 | matched |
| t*(N)/ln N | 0.7500 | text after Eq. 69 | 0.7496 | -4.40e-04 | time where F_xy = -1/2, N = 1e4 and 1e6 | matched |
| Fig. 6(b): collapse at N = 800 | perfect for N >= 800 | text on Eq. 70 |  | -0.0037 | F_xy at N = 800 minus N = 1e6, both shifted by t*(N); -0.0067 for N = 400 | matched |
| Fig. 5(c): F_xx and F_xy | coincide after the scrambling time | caption and text on Fig. 5(c) |  | 0.0216 | largest F_xx - F_xy for t >= 7, N = 100 to 1e6; at t*(N) it is 0.214 (N = 1e+02), 0.020 (N = 1e+04), 0.002 (N = 1e+06) | partial |
| Fig. 7(b): decay time tau_N, same fit | 1.53 +- 0.04 | text on Eq. 73 | 1.5380 | 0.0080 | N = 1e5, fit for 10 <= t <= 40. Six windows that end at t >= 20 give 1.520 to 1.543, three that end at t <= 16 give 1.469 to 1.592 | partial |
| Fig. 7(b): decay time tau_N, exact | 1.53 +- 0.04 | text on Eq. 73 | 1.5001 | -0.0299 | N = 1e5, slowest eigenvalue of the generator | matched |
| Fig. 7(a): strings of length 3 | same curve | caption of Fig. 7 |  | 5.62e-04 | N = 1e4, (3,0,0), (2,1,1), (1,2,2), (0,3,3): spread at t* + 2; it is 2.0 at t = 0 | partial |
| Fig. 8(a): limit of S_AC, largest difference | ℓ̄ ln[2/(1 + exp(-2t/3))] | Eq. 74 |  | -0.0036 | ℓ̄ = 10, 0 <= t <= 15, N = 1e4; N = 400 gives -0.0912, so it falls as 1/N | matched |
| Fig. 8(b): S_AD at t = 0 | (N/2) ln 2 | text on Fig. 8(b) |  | -5.68e-14 | N = 400, every ℓ̄; it follows from U(0) = 1 | not tested (consistency check) |
| Fig. 8(c): largest I3 at short times | positive | text on Fig. 8(c) | 0.7889 |  | ℓ̄ = 10, N = 400; N = 50 gives 0.113 and N = 1e4 1.153 | matched |
| Fig. 9(a): Haar average at late times | dashed line | Eqs. 66 and 70 of Ref. 9 |  | -0.0072 | S_AC minus the line, N = 200, t = 15, every ℓ̄; the line is 68.62 at ℓ̄ = N/2 | matched |
| Fig. 10(b): Haar average at late times | dashed line | Eqs. 66 and 70 of Ref. 9 |  | -0.0024 | S_AD minus the line, N = 200, t = 15, every ℓ̄; the line is 68.62 at ℓ̄ = N/2 | matched |
| Fig. 9(c): Haar average at late times | dashed line | Eqs. 66 and 70 of Ref. 9 |  | 0.0141 | I3 minus the line, N = 400, t = 15, every ℓ̄; the line is -137.2 at ℓ̄ = N/2 | matched |
| Figs. 9 and 10: exchange of ℓ̄ and N - ℓ̄ | 0 | text on Fig. 9 | 9.95e-14 | 9.95e-14 | N = 200, ℓ̄ = 120, 160, 190; our code with itself | not tested (consistency check) |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 2.25 | text on Fig. 10 | 3.2000 | 0.9532 | N = 20, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 2.77 | text on Fig. 10 | 2.1000 | -0.6667 | N = 40, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 2.93 | text on Fig. 10 | 1.9000 | -1.0340 | N = 50, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 3.45 | text on Fig. 10 | 1.6000 | -1.8539 | N = 100, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 3.97 | text on Fig. 10 | 1.5000 | -2.4737 | N = 200, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 10: time where S_AD stops decreasing | t* = 3 ln(N)/4, which is 4.49 | text on Fig. 10 | 1.4000 | -3.0936 | N = 400, S_AD averaged over ℓ̄ = 0 ... N, grid of 0.1 in t | discrepancy |
| Fig. 11: F_xx and F_xy for q = 2 | Eqs. A8, A9 | Eqs. A8 and A9 |  | -9.77e-15 | N = 10, 20, 50, 100, 0 <= t <= 3 | matched |
| Fig. 12(a): limit of S_AC for q = 2 | ℓ̄ ln[2/(1 + exp(-4t))] | Eq. A13 |  | -0.0991 | ℓ̄ = 10, 0 <= t <= 3, N = 1000; N = 400 gives -0.244, so it falls as 1/N | matched |
| Fig. 12(c): I3 for q = 2 | always positive | caption of Fig. 12 | 0.0025 |  | smallest value for t > 0, ℓ̄ = 10 for N = 20 to 1000 and ℓ̄ = 1 ... 100 for N = 200 | matched |
| Fig. 13(a): late entropy for q = 2 | below the Haar average at finite ℓ̄/N (68.62) | text on Fig. 13 | 31.6544 | -36.9671 | S_AC at N = 200, ℓ̄ = 100, t = 15. The ratio to the line is 0.993 at ℓ̄ = 1, 0.931 at 10 and 0.867 at 20. Criterion: below 0.9 for every ℓ̄ >= 20, at this N only | matched |
| Eqs. 50, 56, 59, 60, 80, 88-93 | printed formulas | the same equations |  | -4.65e-13 | N = 4, 8, 12, 16, 216 values, 0 <= t <= 4 | matched |
| Eq. A6, H for q = 2 | printed formula | Eq. A6 |  | 8.88e-15 | N = 4, 8, 12, 36 values, 0 <= t <= 2 | matched |
| Eq. A7, H for q = 2 | printed formula | Eq. A7 |  | -2.66e-15 | N = 4, 8, 12, 36 values, 0 <= t <= 2 | matched |
| Eq. A12, mean size | printed formula | Eq. A12 |  | 2.65e-13 | mean size against our F_xx and F_xy; q = 2 and 4, N = 50 and 400, 12 values, 0 <= t <= 2 | not tested (consistency check) |
| Figs. 5 to 10, 12 and 13: the curves | drawn | figures |  |  | not readable here; only the captions of Figs. 9 and 10 give N and t | not tested |
<!-- end of ledger -->

## Results by figure

- **Fig. 5, correlators of single fermions.** F_xx and F_xy follow their limits (Eqs. 65 and 66) until the size of the operator, about exp(4t/3), is a visible fraction of N. The distance from the limits at t = 3 is 2 exp(4t/3)/N, as expected. The difference F_xx - F_xy falls as 2 exp(-2t/3), which is 2/√N at t*(N): 0.21 for N = 100, 0.02 for N = 10^4 and 0.002 for N = 10^6. The caption says that the two curves coincide after the scrambling time. That holds in a plot for large N, but at N = 100 they still differ by 0.21 at t*. The paper gives no threshold. We tried "below 0.02 from t = 7", which N = 100 and 200 miss by up to 0.002, and we leave the row partial. ![Fig. 5](figures/fig5.png)
- **Fig. 6, growth and collapse.** The growth rate and the prefactor of Eq. 69 come out within 0.001 at N = 10^6. The collapse is not exact at N = 800: the largest distance from N = 10^6 is 0.004 on a scale of 1, too small to see in a plot. The points in panel b are a closed formula for infinite N that we derived (see Methods). It is not in the paper. ![Fig. 6](figures/fig6.png)
- **Fig. 7, late times.** (a) Strings of the same length end on one curve. The labels (p, n, m) in the paper could not be read, so these are our choice. (b) The paper finds τ = 1.53 ± 0.04 at N = 10^5. The exact slowest rate gives τ = 1.5001, inside this error, and 3/2 for infinite N. The fit of the paper depends on the window ([data/decay_fits.csv](data/decay_fits.csv)): six windows that end at t ≥ 20 give 1.520 to 1.543, and three earlier ones give 1.592 (5 to 15), 1.469 (8 to 16) and 1.487 (10 to 15), outside the error. The late fits are higher because -F_xy decays as t exp(-2t/3) at intermediate times. ![Fig. 7](figures/fig7.png)
- **Fig. 8, a region of 10 fermions.** S_AC approaches Eq. 74 as 1/N. I₃ is positive at short times, as the text says. ![Fig. 8](figures/fig8.png)
- **Fig. 9, all regions.** The parameters are those of the captions. At t = 15 the curves are within 0.015 of the Haar average, and for N = 200 the distance falls to 4e-7 at t = 30. ![Fig. 9](figures/fig9.png)
- **Fig. 10, S_AD for all regions.** Panels a and b have the parameters of the captions. Panel c is ours and tests a sentence of the text; see below. ![Fig. 10](figures/fig10.png)
- **Figs. 11 to 13, q = 2.** The closed forms for the correlators agree to rounding. I₃ is positive for every N, region and time that we computed. For regions that are a finite fraction of N the entropies stay below the Haar average, as the text says: 31.7 instead of 68.6 for equal regions at N = 200. For one fermion they almost reach it, 0.688 instead of 0.693. ![Fig. 11](figures/fig11.png) ![Fig. 12](figures/fig12.png) ![Fig. 13](figures/fig13.png)

The captions also give the order of the curves. [data/caption_order.csv](data/caption_order.csv) tests it at every point: nine of the twelve statements hold everywhere. The exceptions are Fig. 8(c) at late times, by at most 0.002; Fig. 9(c) for ℓ̄ ≤ 85, where I₃ rises above zero until t = 0.4, and for ℓ̄ ≤ 10 until t = 1, as the text says for short times; and one point of Fig. 10(b), ℓ̄ = 1, by 0.03.

## Differences from the paper

1. **When S_AD stops decreasing (Fig. 10).** The text says that the average of S_AD over ℓ̄ decreases up to the scrambling time t*(N) and increases later. In our data the minimum moves to earlier times as N grows, while t*(N) = (3/4) ln N moves to later times:

   | N | 20 | 40 | 50 | 100 | 200 | 400 |
   |---|---|---|---|---|---|---|
   | Average of S_AD is lowest at t | 3.2 | 2.1 | 1.9 | 1.6 | 1.5 | 1.4 |
   | t*(N) | 2.25 | 2.77 | 2.93 | 3.45 | 3.97 | 4.49 |

   So at N = 20 the average decreases beyond t*, and from N = 40 on it turns before t*. The printed equations of the paper (Eqs. 58, 60 and 80) give the same curves as our chain at N = 20 and 40 ([data/paper_average.csv](data/paper_average.csv)). The caption of Fig. 10(b) agrees with us: it orders the curves for N = 200 upwards from t = 2. The sentence says that the average "appears to be decreasing", so it may mean t* only as an order of magnitude. No other result that we checked depends on it.
2. **Collapse in Fig. 6(b).** The text calls it perfect for N ≥ 800. The exact distance is given above.

## What could not be compared

arxiv.org and the figure files were not reachable from the machine that ran this work. The text, equations and captions were read through a web reader that uses a small language model, from https://ar5iv.labs.arxiv.org/html/1908.00775 and https://arxiv.org/pdf/1908.00775. The abstract page lists v2 as the latest version. The extracted text of the PDF has no version stamp.

- The curves in Figs. 5 to 13 exist only as drawings. We did not read any value from them. The captions of Figs. 5 to 8 and 11 to 13 do not give N, and those of Fig. 13 do not give the times. Those parameters are our choice.
- The dashed lines for the Haar average are drawn from another paper, Ref. 9, [arXiv:1511.04021](https://arxiv.org/abs/1511.04021). We compare with its Eqs. 66 and 70, not with the drawn line. The library function `haar_renyi2` agrees with these equations to 1e-13 and is tested against sampled Haar-random matrices.
- The fit windows for Eqs. 69 and 73 are not given.
- We did not test the limits of the bosonic Hamiltonian in Section V.C (Eqs. 121 to 130) or the relations between entropies and correlators in Appendix B.

## Methods

- **Exact averages.** [src/sykx/brownian.py](../../src/sykx/brownian.py) follows the average weight of each product of fermions in an evolved operator. Only the number of its members in each group of equivalent fermions matters, which leaves a Markov chain with about N states for the correlators and ℓℓ̄ states for the entropies. All terms are positive, so purities of 2^-1000 keep their relative accuracy. The paper gives two reasons why its method stops at N of about 400 for equal regions: the number of states grows as N², and large entropies need high precision.
- **The method of the paper.** [paper_method.py](paper_method.py) evaluates the printed equations for four replicas and bosonic modes (Eqs. 50, 56, 59, 60, 80 and 87 to 93). It agrees with the chain to 5e-13 up to N = 16. The matrices in Eqs. 88 to 93 also follow from the anticommutation relations and Eq. 87 without any difference. The same script tests Eqs. A6 and A7 for q = 2, checks that our mean size is consistent with Eq. A12, and it is the second calculation for the sentence on Fig. 10, up to N = 40.
- **Sampled couplings.** `python run.py trajectories` draws random couplings at N = 8 and N = 12, multiplies the time steps and computes the correlators and purities from dense matrices. It uses no symmetry. The 144 averages agree with the exact ones: the largest deviation is 2.3 standard errors ([data/trajectory_check.csv](data/trajectory_check.csv)). ![Trajectories](figures/check_trajectories.png)
- **Infinite N.** At early times the size of an operator is a branching process, where each member becomes three at the rate 2/3. When it is a finite fraction u of N, it follows du/dt = (4/3) u (1 - u)(1 - 2u). Together, with x = t - (3/4) ln N and w = exp(-4x/3)/16, this gives F_xy = -√(2w/π) e^w K₀(w). The data at N = 10^6 are within 7e-6 of it. We did not search the literature for this formula.
- **Accuracy.** Sizes up to 10^4 use a sum of positive terms with error below 1e-13. Larger sizes, and the late times of Fig. 7(b), use implicit steps of 0.05. Doubling the step changes no value by more than 5e-12 at N = 10^6 (data/convergence/). At N = 10^4 the two methods agree to 8e-13.

## Run it again

```sh
pip install -e ".[test]" matplotlib      # in the root of the repository
cd benchmarks/syk-brownian
python paper_method.py
for part in otoc entropy average quadratic trajectories convergence; do python run.py $part; done
python analyze.py                        # the ledger
python plot.py                           # the figures
```

Finished points are skipped. Delete a file in data/ to compute it again.

## Cost

The saved points took 1.8 hours of wall time on one core of a shared machine with 2 cores and 7 GB of memory, in 64-bit arithmetic on the CPU, including compilation. Points that were computed twice by mistake add 0.6 hours. [data/costs.csv](data/costs.csv) has every point, with repeated runs. The most expensive ones:

| Calculation | Wall time |
|---|---|
| F_xx and F_xy at N = 10^6, 241 times up to t = 24 | 456 s |
| The same with steps of 0.1 | 274 s |
| Equal regions at N = 2000, 8 times | 247 s |
| A region of 10 at N = 10^4, 151 times | 168 s |
| S_AD for all regions on a grid in time, N = 50 to 400 | 3253 s |
| Sampled couplings, N = 8 and 12 | 953 s |
| All regions at the times of Figs. 9 and 10 | 608 s |

One check was stopped after 9 minutes: the sum of positive terms at N = 10^5, which needs 80,000 products. The check at N = 10^4 replaces it.

## Open checks

- Read the N values, the labels and the curves of Figs. 5 to 13 from the source of the paper, and compare them with data/.
- Ask the authors what the sentence on Fig. 10 refers to, and which window they fitted in Fig. 7(b).
- Find out whether the formula for infinite N is known.
