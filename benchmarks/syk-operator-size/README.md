# Operator size at finite temperature

Qi and Streicher, *Quantum epidemiology: operator growth, thermal effects, and SYK*, [arXiv:1810.11958v3](https://arxiv.org/abs/1810.11958).

The paper defines the size of an operator at finite temperature as the size of $\psi_1(t)\rho^{1/2}$ compared with that of $\rho^{1/2}$. It solves the SYK model at infinite N and large q, and finds that temperature slows the growth by a factor that depends only on the size of $\rho^{1/2}$.

Here the formulas for large q are compared with two independent calculations: the large-N equations at q = 4, 6, 8, 32, 64 and 128, and exact diagonalization for N up to 24.

## Result

- **At large q the formulas hold.** The large-N equations at q = 32, 64 and 128, extrapolated to infinite q, agree with the mean size of $\rho^{1/2}$ (Eq. 5.2, Fig. 7), the effective coupling (Eq. 5.12, Fig. 9) and the generating function of the sizes (Eq. 5.5), within 0.03% or better.
- **The distribution of Fig. 8 (Eqs. 5.10, 5.11 and 5.14) is not right for small sizes at finite temperature.** These equations use $\alpha$ where Eq. 5.5 has $\alpha_\mu$. The paper states them for the Lyapunov regime, $\log N \gg \alpha t \gg 1$, without a reason for the replacement. Our calculation agrees with $\alpha_\mu$, and the difference at fixed $\mu$ grows with time. With $\alpha$, the mean is right, and at late times so are sizes near the mean. The weight of the smallest size is wrong: at q = 4, $\beta\mathcal{J} = 8$ and $\mathcal{J}t = 8$, Eq. 5.11 gives 0.051 and Eq. 5.5 gives 0.017. At infinite temperature the two agree.
- **At q = 4 and infinite N,** the mean size of $\rho^{1/2}$ is within 0.016 N, or 7.1%, of the formula. This confirms the error of "at worst 10%" that the paper gives. In $\delta_\beta$ the error tends to 1 − c(4) = 10.7%, with the paper's c(4) = $(2/\pi)^{1/4}$, which it rounds to 0.9. The growth is slower than the formula: the effective coupling starts at $\sqrt{1 - 2/q}\,\mathcal{J} = 0.71\mathcal{J}$ instead of $\mathcal{J}$.
- **At N = 24 and q = 4** the mean size of $\rho^{1/2}$ is up to 0.081 N above the formula, five times the difference at infinite N. The size that $\psi_1(t)$ adds is limited by N/2, so it falls behind infinite N from $\mathcal{J}t \approx 1$ on: at infinite temperature it is 3.0% smaller at $\mathcal{J}t = 1$ and 27% smaller at 2.

**Classification: partial, with a discrepancy** in Eqs. 5.10, 5.11 and 5.14 at finite temperature. Figures 7 to 9 are partial because the curves in the paper are drawings that could not be read here. The comparison is with the formulas named in their captions.

## Model

$$H = i^{q/2} \sum_{i_1 < \dots < i_q} J_{i_1 \dots i_q} \psi_{i_1} \cdots \psi_{i_q}, \qquad \langle J_{i_1 \dots i_q}^2 \rangle = \frac{\mathcal{J}^2}{2q \binom{N-1}{q-1}}, \qquad \{\psi_i, \psi_j\} = 2\delta_{ij} \qquad \text{(Eq. 4.1)}$$

Conversion to the library, where $\{\psi_i, \psi_j\} = \delta_{ij}$ and $J = 1$:

- Energies in units of $\mathcal{J}$ are the energies of the library times $f = \sqrt{2^{q-1} N^{q-1} / (q! \binom{N-1}{q-1})}$, which is `energy_factor("1810.11958", N, q)`. So $\beta = f\,\beta\mathcal{J}$ and $t = f\,\mathcal{J}t$ in the library. For q = 4, f is 1.6130 at N = 24 and $\sqrt 2$ at infinite N, where it equals $J/\mathcal{J} = \sqrt{2^{q-1}/q}$.
- $G$ of the paper is twice $G$ of the library. The sign $i^{q/2}$ is the same.
- Sizes do not depend on the normalization of $\psi$.

**Equation numbers** are those of the PDF of v3. The HTML version at ar5iv has other numbers: 3.12, 3.17, 3.19, 4.10, 4.11, 5.2, 5.11, 5.12, 5.13 and 5.14 here are 3.11, 3.21, 3.23, 4.16, 4.17, 5.1, 5.7, 5.8, 5.9 and 5.10 there. The equations themselves are the same in both.

## Size at finite temperature

Expand $O = \sum_I c_I \Gamma_I$ in products of different Majorana operators. Then $P_n[O] = \sum_{|I| = n} |c_I|^2$ for normalized $O$, and $\mathcal{Z}_\mu[O] = \sum_n e^{-\mu n} P_n[O]$ (Eqs. 2.18 and 2.20). At finite temperature

$$\mathcal{G}_\mu(t) = \frac{\mathcal{Z}_\mu[\psi_1(t)\rho^{1/2}]}{\mathcal{Z}_\mu[\rho^{1/2}]} = \sum_m e^{-\mu m} K^\beta_m[\psi_1(t)] \qquad \text{(Eqs. 3.10 to 3.13)}.$$

$\delta_\beta = G(\beta/2) = 1 - 2n[\rho^{1/2}]/N$ is the size that one fermion adds at t = 0, and $\hat\mu = q\mu\delta_\beta$.

## Results by figure

Every difference is **ours minus paper**. "Infinite N" is the solution of the large-N equations. At finite N, ± is the standard error of the mean over the couplings, with 400, 300, 60, 20 and 8 samples at N = 12, 16, 20, 22 and 24. All these tables are for q = 4, and `compare.py print` prints them. The files in `data/` also have N = 14 and 18, and q = 6 and 8.

### Figure 7: mean size of $\rho^{1/2}$

![Mean size of the square root of the thermal state](figures/figure7.png)

$n[\rho^{1/2}]/N$ against Eq. 5.2, $\frac{1}{2}(1 - (\alpha/\mathcal{J})^{2/q})$, by $\beta\mathcal{J}$:

| | 1 | 3.16 | 10 | 31.6 | 100 |
|---|---|---|---|---|---|
| formula | 0.0256 | 0.1152 | 0.2444 | 0.3472 | 0.4123 |
| infinite N | +0.0006 | +0.0074 | +0.0158 | +0.0138 | +0.0089 |
| N = 24 | +0.0018 ± 0.0001 | +0.0248 ± 0.0004 | +0.0654 ± 0.0006 | +0.0812 ± 0.0010 | +0.0682 ± 0.0010 |
| N = 22 | +0.0019 ± 0.0001 | +0.0264 ± 0.0003 | +0.0688 ± 0.0005 | +0.0839 ± 0.0008 | +0.0713 ± 0.0009 |
| N = 20 | +0.0021 ± 0.0001 | +0.0288 ± 0.0002 | +0.0738 ± 0.0004 | +0.0849 ± 0.0006 | +0.0631 ± 0.0010 |
| N = 16 | +0.0024 ± 0.0001 | +0.0348 ± 0.0002 | +0.0862 ± 0.0004 | +0.1002 ± 0.0006 | +0.0737 ± 0.0005 |
| N = 12 | +0.0028 ± 0.0001 | +0.0457 ± 0.0004 | +0.0924 ± 0.0006 | +0.0749 ± 0.0012 | +0.0515 ± 0.0016 |

- At infinite N the largest difference in the size is +0.0161 at $\beta\mathcal{J} = 13$ for q = 4, +0.0096 for q = 6 and +0.0065 for q = 8.
- Relative to $\delta_\beta = G(\beta/2)$, the difference for q = 4 grows to −10.1% at $\beta\mathcal{J} = 100$ and −10.6% at 800, and tends to c(4) − 1 = −10.7%. The paper prints c(4) ≈ 0.9 and an error of "at worst 10%", without naming the quantity. The size itself is off by at most 7.1% of the formula, at $\beta\mathcal{J} = 5.6$.

The variance of the size, divided by N, by $\beta\mathcal{J}$. Eq. 5.4 says that it does not depend on N at large N, and with Eq. 4.10 it gives the first row (`large_q_thermal_variance`):

| $\beta\mathcal{J}$ | 1 | 2 | 4 | 8 | 16 |
|---|---|---|---|---|---|
| large q, with q = 4 | 0.0864 | 0.1834 | 0.2629 | 0.3002 | 0.3131 |
| infinite N | 0.0949 | 0.2329 | 0.4104 | 0.5805 | 0.7159 |
| N = 24 | 0.1000 | 0.2522 | 0.4219 | 0.5167 | 0.5052 |
| N = 22 | 0.1005 | 0.2543 | 0.4232 | 0.5126 | 0.4973 |
| N = 20 | 0.1014 | 0.2572 | 0.4249 | 0.5072 | 0.4815 |
| N = 16 | 0.1028 | 0.2647 | 0.4273 | 0.4978 | 0.4568 |
| N = 12 | 0.1054 | 0.2795 | 0.4309 | 0.4477 | 0.4376 |

- Up to $\beta\mathcal{J} = 4$ it is within 9% of infinite N at N = 24. At 8 and 16 it is 11% and 29% too small, so N ≤ 24 does not show the behavior of large N there.
- At q = 4 the formula for large q is far from infinite N. At $\beta\mathcal{J} = 8$ the difference falls with q: the two values are 0.580 and 0.300 for q = 4, and 0.942 and 0.925 for q = 128.

### Figure 8: distribution of the added size

![Size distribution at infinite temperature](figures/figure8.png)

At infinite temperature $K^{\beta=0}_n$ is $P_n[\psi_1(t)]$. Eq. 5.11 puts the weight at sizes 1 + qk. At finite q a commutator with H adds at most q − 2 Majorana operators, so the sizes are 1 + (q − 2)k. We compare at equal k. By $\mathcal{J}t$, for k = 0 (one fermion):

| | 0.1 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| formula | 0.9950 | 0.6481 | 0.2658 | 0.0993 | 0.0366 |
| infinite N | -0.0000 | -0.0301 | -0.0960 | -0.0745 | -0.0349 |
| N = 24 | -0.0000 ± 0.0001 | -0.0332 ± 0.0033 | -0.0980 ± 0.0037 | -0.0681 ± 0.0015 | -0.0307 ± 0.0004 |
| N = 22 | -0.0000 ± 0.0000 | -0.0363 ± 0.0028 | -0.1020 ± 0.0034 | -0.0692 ± 0.0016 | -0.0307 ± 0.0005 |
| N = 20 | -0.0000 ± 0.0000 | -0.0345 ± 0.0015 | -0.0989 ± 0.0017 | -0.0664 ± 0.0008 | -0.0294 ± 0.0003 |
| N = 16 | -0.0000 ± 0.0000 | -0.0358 ± 0.0012 | -0.1010 ± 0.0014 | -0.0646 ± 0.0006 | -0.0278 ± 0.0002 |
| N = 12 | +0.0000 ± 0.0000 | -0.0369 ± 0.0017 | -0.1049 ± 0.0019 | -0.0599 ± 0.0008 | -0.0186 ± 0.0004 |

For k = 1 (size 3 for q = 4, and 5 in the formula):

| | 0.1 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| formula | 0.0049 | 0.1879 | 0.1235 | 0.0492 | 0.0183 |
| infinite N | +0.0000 | +0.0789 | +0.0992 | +0.0131 | -0.0091 |
| N = 24 | +0.0000 ± 0.0001 | +0.0903 ± 0.0020 | +0.1013 ± 0.0010 | +0.0101 ± 0.0013 | -0.0065 ± 0.0005 |
| N = 22 | +0.0001 ± 0.0000 | +0.0938 ± 0.0020 | +0.1046 ± 0.0010 | +0.0117 ± 0.0010 | -0.0052 ± 0.0005 |
| N = 20 | +0.0000 ± 0.0000 | +0.0937 ± 0.0010 | +0.1068 ± 0.0008 | +0.0154 ± 0.0006 | -0.0018 ± 0.0003 |
| N = 16 | +0.0000 ± 0.0000 | +0.1001 ± 0.0008 | +0.1250 ± 0.0007 | +0.0335 ± 0.0006 | +0.0170 ± 0.0002 |
| N = 12 | +0.0000 ± 0.0000 | +0.1124 ± 0.0012 | +0.1775 ± 0.0012 | +0.1029 ± 0.0008 | +0.1005 ± 0.0006 |

Total variation distance between the two distributions:

| $\mathcal{J}t$ | 0.1 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| infinite N | 0.0000 | 0.0789 | 0.2962 | 0.4485 | 0.5175 |
| N = 24 | 0.0000 | 0.0942 | 0.4433 | 0.7579 | 0.9132 |
| N = 22 | 0.0001 | 0.0984 | 0.4594 | 0.7656 | 0.9146 |
| N = 20 | 0.0000 | 0.0983 | 0.4709 | 0.7753 | 0.9155 |
| N = 16 | 0.0000 | 0.1039 | 0.4969 | 0.7958 | 0.9205 |
| N = 12 | 0.0000 | 0.1124 | 0.5474 | 0.8170 | 0.9242 |

At finite temperature the comparison is with $\mathcal{G}_\mu(t)$, because $K^\beta$ is not a distribution at finite N (see [Differences](#differences-from-the-paper)).

![Generating function at large q](figures/generating_function.png)

At large q, q log $\mathcal{G}_\mu(t)$ differs from Eq. 5.5 by at most 0.0002 for all $\beta\mathcal{J} = 0, 2, 8$, $\hat\mu = 1, 2$ and times. With $\alpha$ in place of $\alpha_\mu$ (Eq. 5.10) the difference grows with time, to −4.01 at $\beta\mathcal{J} = 8$, $\hat\mu = 2$, $\mathcal{J}t = 8$, where q log $\mathcal{G}$ is −17.59. The values for q = 4, 6 and 8 and for finite N are in `data/generating_function.csv`.

### Figure 9: effective coupling

![Effective coupling](figures/figure9.png)

Eqs. 5.7 and 5.12 give $\tilde{\mathcal{J}}(t) = \mathrm{arccosh}(r)/2t$, where r is the size that $\psi_1(t)$ adds, divided by the size it adds at t = 0. $\tilde{\mathcal{J}}/\mathcal{J}$ by $\beta\mathcal{J}$ and $\mathcal{J}t$:

| $\beta\mathcal{J}, \mathcal{J}t$ | 0, 0.5 | 0, 1 | 0, 2 | 0, 4 | 2, 0.5 | 2, 1 | 2, 2 | 2, 4 | 8, 0.5 | 8, 1 | 8, 2 | 8, 4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| formula | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.9829 | 0.9460 | 0.8787 | 0.8144 | 0.9661 | 0.8929 | 0.7509 | 0.5844 |
| infinite N | -0.2996 | -0.3144 | -0.3397 | -0.3595 | -0.2815 | -0.2598 | -0.2320 | -0.2225 | -0.2633 | -0.2046 | -0.1158 | -0.0590 |
| N = 24 | -0.3037 ± 0.0034 | -0.3320 ± 0.0028 | -0.4206 ± 0.0015 | -0.6150 ± 0.0003 | -0.2888 ± 0.0037 | -0.2836 ± 0.0030 | -0.3102 ± 0.0018 | -0.4352 ± 0.0005 | -0.2783 ± 0.0061 | -0.2431 ± 0.0051 | -0.2055 ± 0.0033 | -0.2212 ± 0.0016 |
| N = 22 | -0.3014 ± 0.0028 | -0.3315 ± 0.0022 | -0.4251 ± 0.0012 | -0.6240 ± 0.0002 | -0.2862 ± 0.0030 | -0.2829 ± 0.0025 | -0.3139 ± 0.0014 | -0.4432 ± 0.0004 | -0.2708 ± 0.0048 | -0.2385 ± 0.0041 | -0.2060 ± 0.0027 | -0.2258 ± 0.0014 |
| N = 20 | -0.3036 ± 0.0015 | -0.3346 ± 0.0012 | -0.4323 ± 0.0006 | -0.6346 ± 0.0001 | -0.2893 ± 0.0016 | -0.2870 ± 0.0013 | -0.3213 ± 0.0007 | -0.4534 ± 0.0002 | -0.2806 ± 0.0027 | -0.2489 ± 0.0023 | -0.2173 ± 0.0015 | -0.2368 ± 0.0008 |
| N = 16 | -0.3050 ± 0.0013 | -0.3401 ± 0.0010 | -0.4497 ± 0.0005 | -0.6597 ± 0.0001 | -0.2910 ± 0.0014 | -0.2925 ± 0.0012 | -0.3369 ± 0.0007 | -0.4766 ± 0.0002 | -0.2809 ± 0.0028 | -0.2537 ± 0.0024 | -0.2304 ± 0.0016 | -0.2553 ± 0.0008 |
| N = 12 | -0.3085 ± 0.0017 | -0.3501 ± 0.0014 | -0.4763 ± 0.0006 | -0.6936 ± 0.0001 | -0.2970 ± 0.0019 | -0.3038 ± 0.0016 | -0.3621 ± 0.0008 | -0.5094 ± 0.0002 | -0.2973 ± 0.0040 | -0.2736 ± 0.0034 | -0.2570 ± 0.0023 | -0.2866 ± 0.0012 |

- At large q the difference is at most 0.00002 for $\beta\mathcal{J} = 0, 2, 8$ and all times. The size itself, from 1 to 1490, is within 0.03%.
- At q = 4 and infinite N the coupling at short times is $\sqrt{1 - 2/q} = 0.7071$ at every temperature, because the first step adds q − 2 operators, not q. At infinite temperature this holds at every N.
- At low temperature and late times the formula is close at q = 4: for $\beta\mathcal{J} = 16$ and $\mathcal{J}t = 10$ the difference is −0.009 of 0.346 at infinite N.
- At finite N the coupling falls as 1/t once the size stops growing.

The size that $\psi_1(t)$ adds, against Eq. 5.6, by $\beta\mathcal{J}$ and $\mathcal{J}t$:

| $\beta\mathcal{J}, \mathcal{J}t$ | 0, 0.5 | 0, 1 | 0, 2 | 0, 4 | 2, 0.5 | 2, 1 | 2, 2 | 2, 4 | 8, 0.5 | 8, 1 | 8, 2 | 8, 4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| formula | 1.5431 | 3.7622 | 27.3082 | 1490.4792 | 1.3095 | 2.9159 | 14.4572 | 290.2077 | 0.8416 | 1.7157 | 5.6524 | 30.0186 |
| infinite N | -0.2876 | -1.6653 | -20.2581 | -1406.4417 | -0.2382 | -1.1258 | -8.7597 | -241.6677 | -0.1759 | -0.6000 | -2.2746 | -12.2970 |
| N = 24 | -0.2907 ± 0.0026 | -1.7290 ± 0.0099 | -22.1833 ± 0.0309 | -1479.5734 ± 0.0221 | -0.2625 ± 0.0009 | -1.2304 ± 0.0063 | -10.3467 ± 0.0216 | -281.4932 ± 0.0188 | -0.2905 ± 0.0038 | -0.8442 ± 0.0031 | -3.6680 ± 0.0086 | -25.9627 ± 0.0150 |
| N = 22 | -0.2890 ± 0.0022 | -1.7270 ± 0.0080 | -22.2735 ± 0.0230 | -1480.3345 ± 0.0160 | -0.2646 ± 0.0007 | -1.2341 ± 0.0047 | -10.4198 ± 0.0159 | -282.0589 ± 0.0142 | -0.3043 ± 0.0032 | -0.8632 ± 0.0027 | -3.7307 ± 0.0066 | -26.2249 ± 0.0126 |
| N = 20 | -0.2907 ± 0.0011 | -1.7382 ± 0.0042 | -22.4129 ± 0.0120 | -1481.1555 ± 0.0069 | -0.2669 ± 0.0004 | -1.2466 ± 0.0026 | -10.5372 ± 0.0082 | -282.6998 ± 0.0068 | -0.3096 ± 0.0020 | -0.8816 ± 0.0020 | -3.8205 ± 0.0042 | -26.5544 ± 0.0070 |
| N = 16 | -0.2917 ± 0.0010 | -1.7572 ± 0.0036 | -22.7355 ± 0.0093 | -1482.8367 ± 0.0039 | -0.2760 ± 0.0003 | -1.2752 ± 0.0021 | -10.7976 ± 0.0065 | -284.0128 ± 0.0043 | -0.3458 ± 0.0019 | -0.9446 ± 0.0016 | -4.0297 ± 0.0030 | -27.2307 ± 0.0051 |
| N = 12 | -0.2943 ± 0.0013 | -1.7915 ± 0.0047 | -23.1845 ± 0.0100 | -1484.6327 ± 0.0041 | -0.2899 ± 0.0005 | -1.3227 ± 0.0026 | -11.1707 ± 0.0066 | -285.4738 ± 0.0046 | -0.3796 ± 0.0033 | -1.0143 ± 0.0034 | -4.2744 ± 0.0049 | -27.9704 ± 0.0071 |

## Ledger

Verdicts follow the [protocol of gaussianx](https://sirui-lu.com/gaussianx/benchmarks/protocol/). A match needs a converged independent calculation at the settings of the claim. "Large q" is infinite N at q = 32, 64 and 128, extrapolated with $a + b/q + c/q^2$. The error after ± is the difference from the line through q = 64 and 128. It does not include the error from the spacing of the grids. In 10 of 165 rows of `large_q_limit.csv` the difference from the formula is larger than this error, by less than 0.0001. Tables are in `data/`.

| Target | Paper value, and where | Ours | Ours minus paper | Settings | Verdict |
|---|---|---|---|---|---|
| Eqs. 4.8 to 4.10, twisted solution at large q | closed formula | numerical solution of Eq. 4.5 | below 0.002 in σ | $\beta\mathcal{J} = 0.5, 3, 20$, $\hat\mu = 0.7$, 1500 steps; `test_large_q_boundary_value_problem` | matched |
| Eq. 5.2, the curve of Fig. 7 | q log δ_β = −2.32254 at $\beta\mathcal{J} = 8$ | −2.32254 ± 0.00003 | −0.0000004 | large q; `large_q_limit.csv` | matched |
| Fig. 7 at q = 4 | 0.2444 at $\beta\mathcal{J} = 10$ (Eq. 5.2) | 0.2602 | +0.0158 | infinite N; `figure7.csv` | partial: drawing, its q and its range not read |
| c(4) = $(2/\pi)^{1/4}$, after Eq. 5.3 | 0.8932, printed as ≈ 0.9 | 0.8928 | −0.0004 | $\delta_\beta(\beta\mathcal{J}/\pi)^{1/2}$ at $\beta\mathcal{J} = 800$, infinite N, still rising; `low_temperature.csv` | matched |
| Error of large q, after Eq. 5.3 | "at worst 10%" for q = 4; the paper does not name the quantity | mean size: at most 7.1%; $\delta_\beta$: 10.6% at $\beta\mathcal{J} = 800$, 10.7% in the limit | mean size: below the bound; $\delta_\beta$: +0.7 points | infinite N; `figure7.csv`, `low_temperature.csv` | matched at the printed precision |
| Eq. 5.4, variance proportional to N | variance/N constant at large N | 0.422 ± 0.001 at N = 24, 0.410 at infinite N for $\beta\mathcal{J} = 4$; 0.505 and 0.716 for 16 | +3%; −29% | q = 4, N = 24 against infinite N; `thermal_variance.csv` | partial: N ≤ 24 is too small at $\beta\mathcal{J}$ = 8 and 16 |
| Eq. 5.5, $\mathcal{G}_\mu(t)$ | −15.0679 for q log $\mathcal{G}$ at $\beta\mathcal{J} = 8$, $\hat\mu = 1$, $\mathcal{J}t = 8$ | −15.0679 ± 0.0017 | −0.0000005; at most 0.0002 anywhere | large q; `large_q_limit.csv` | matched |
| Eqs. 5.6 and 5.7, added size | 1490.48 at $\beta = 0$, $\mathcal{J}t = 4$, the largest | 1490.08 ± 6.95 | −0.40 (−0.03%) | large q; `large_q_limit.csv` | matched |
| Eqs. 5.10 and 5.11, infinite temperature | −13.3130 for q log $\mathcal{G}$ at $\hat\mu = 1$, $\mathcal{J}t = 4$ | −13.3130 ± 0.0019 | −0.00005 | large q; `large_q_limit.csv` | matched |
| Eqs. 5.10, 5.11 and 5.14, finite temperature | −11.9556 for q log $\mathcal{G}$ at $\beta\mathcal{J} = 8$, $\hat\mu = 1$, $\mathcal{J}t = 8$, where $\alpha t = 2.5$ | −15.0679 ± 0.0017 | −3.112; it was −0.981 at $\mathcal{J}t = 4$ | large q; `large_q_limit.csv` | discrepancy |
| Fig. 8 at q = 4 | $K_0$ = 0.2658 at $\mathcal{J}t = 2$, $\beta = 0$ (Eq. 5.11) | 0.1698 | −0.0960 | infinite N; `figure8.csv` | partial: drawing, its β and q not read |
| Eq. 5.12, the curves of Fig. 9 | 0.58444 at $\beta\mathcal{J} = 8$, $\mathcal{J}t = 4$ | 0.58444 ± 0.00004 | −0.000003 | large q; `large_q_limit.csv` | matched |
| Fig. 9 at q = 4 | 0.5844 at $\beta\mathcal{J} = 8$, $\mathcal{J}t = 4$ (Eq. 5.12) | 0.5254 | −0.0590 | infinite N; `figure9.csv` | partial: drawing not read, legend from the thesis |
| Eq. 5.9, $\lambda_L = 2\alpha$ | formula | — | — | the late rate was not fitted | not tested |

### Finite N against large q

This difference is a result of its own, not a test of the paper. For q = 4 at N = 24, with 8 samples:

| Quantity | $\beta\mathcal{J}$ | $\mathcal{J}t$ | Formula | N = 24 | N = 24 minus formula | Part from finite q (infinite N minus formula) |
|---|---|---|---|---|---|---|
| $n[\rho^{1/2}]/N$ | 1 | — | 0.0256 | 0.0273 ± 0.0001 | +0.0018 | +0.0006 |
| $n[\rho^{1/2}]/N$ | 10 | — | 0.2444 | 0.3098 ± 0.0006 | +0.0654 | +0.0158 |
| $n[\rho^{1/2}]/N$ | 100 | — | 0.4123 | 0.4805 ± 0.0010 | +0.0682 | +0.0089 |
| $K_0$ | 0 | 1 | 0.6481 | 0.6149 ± 0.0033 | -0.0332 | -0.0301 |
| $K_0$ | 0 | 2 | 0.2658 | 0.1678 ± 0.0037 | -0.0980 | -0.0960 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 0 | 1 | 1.0000 | 0.6680 ± 0.0028 | -0.3320 | -0.3144 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 0 | 2 | 1.0000 | 0.5794 ± 0.0015 | -0.4206 | -0.3397 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 2 | 1 | 0.9460 | 0.6624 ± 0.0030 | -0.2836 | -0.2598 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 2 | 2 | 0.8787 | 0.5685 ± 0.0018 | -0.3102 | -0.2320 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 8 | 2 | 0.7509 | 0.5454 ± 0.0033 | -0.2055 | -0.1158 |
| $\tilde{\mathcal{J}}/\mathcal{J}$ | 8 | 4 | 0.5844 | 0.3633 ± 0.0016 | -0.2212 | -0.0590 |

The formula is Eq. 5.2 for the mean size, Eq. 5.11 for $K_0$ and Eq. 5.12 for the coupling. The rest of the difference, N = 24 minus infinite N, is the effect of finite N.

## Differences from the paper

- **$\alpha_\mu$ and $\alpha$.** Eq. 5.10 is Eq. 5.5 with $\alpha_\mu$ replaced by its value at $\mu = 0$. The paper introduces it with "in the Lyapunov regime" ($\log N \gg \alpha t \gg 1$).
  - The replacement is harmless for $\hat\mu$ of order $\alpha^2/(\mathcal{J}\sinh\alpha t)^2$, which fixes the sizes near the mean. For $\beta\mathcal{J} = 8$ and that $\hat\mu$, q log $\mathcal{G}$ from Eq. 5.10 is off by 0.034 at $\mathcal{J}t = 4$ and 0.008 at 8 (`alpha_shift.csv`, from the formulas).
  - At fixed $\hat\mu$ the error grows with time, because $\alpha_\mu > \alpha$ is a different growth rate. At $\beta\mathcal{J} = 8$, $\alpha_\mu/\mathcal{J}$ goes from 0.313 at $\hat\mu = 0$ to 0.515 at infinity.
  - The limit $\hat\mu \to \infty$ is exact in another way. The weight of size 1 in $\psi_1(t)\rho^{1/2}$, divided by the weight of size 0 in $\rho^{1/2}$, is $\sum_j |\mathrm{Tr}(\psi_j \psi_1(t) \rho^{1/2})|^2 / |\mathrm{Tr}\,\rho^{1/2}|^2$. At large N only j = 1 remains, and this is the square of a two-point function at inverse temperature $\beta/2$. At large q its decay is set by $\alpha(\beta/2)$, which is 0.515 for $\beta\mathcal{J} = 8$, and not by $\alpha(\beta)$. Eq. 5.5 has this property and Eq. 5.11 does not. The audit found this argument and confirmed it with the solver at large q. `test_large_q_formulas` checks that Eq. 5.5 has the property.
  - So the statement that $K^\beta$ has the same form at every temperature holds for sizes near the mean at late times, and not for small sizes.
- **$K^\beta$ is not a probability at finite N.** The sizes of $\rho^{1/2}$ are even and those of $\psi_1\rho^{1/2}$ are odd, so m in Eq. 3.12 is at least 1. But at t = 0 the mean of m is $\delta_\beta < 1$, so some $K^\beta_m$ is negative. For N = 20, q = 4 and $\beta\mathcal{J} = 2$, $K_3 = 0.109$ and $K_5 = -0.109$ (`growth_kernel.csv`). The positive form in Eq. 5.11 has sizes $\delta_\beta(1 + qn)$, which are not integers. It is a statement about large N and large q.
- **Eq. 2.19** prints a factor 1/k! that the k-th moment does not have. It changes nothing here.

## Methods

- **Finite N.** `sykx.operator_size.thermal_sizes` diagonalizes both blocks of H and expands the operator in Majorana strings with a Hadamard transform. The couplings of sample i are `fold_in(key(1000 q + N), i)`. The operator is Majorana number 0. $P_n$ is averaged first, and $\mathcal{G}_\mu$, the added size and the coupling are computed from the averages, with jackknife errors.
- **Infinite N.** `sykx.operator_size.solve_growth` solves $G = G_0 + G_0 \Sigma G$ on a contour: the thermal circle with $e^{-\mu n}$ at $\beta/4$ and $3\beta/4$, and folds in real time on both sides of the first cut. Two spacings, at most 0.07 and 0.047 in $1/\mathcal{J}$, are extrapolated to zero. Every contour solution reached a last change below 1e-12, and `sykx.large_n`, used for Fig. 7 and c(4), below 1e-11. Both are stored with the results. The column `error` is the difference between the extrapolated value and the finer grid. A third, finer grid moves the extrapolated added size by less than 3e-6 of its value (`infinite_n.py check 4 2` and `check 4 4`).
- **$P_n$ at infinite N** comes from $\mathcal{G}_\mu$ at 65 complex values of $\mu$ by a discrete Fourier transform. It is known up to k = 63. At $\mathcal{J}t = 4$ this leaves out 21% of the weight for q = 4.
- **Checks between the methods.** $\delta_\beta$ on the contour agrees with `sykx.large_n`, which solves the equations in frequency, to 4.5e-6. The size added at t = 0 equals $\delta_\beta$ (Eq. 3.19) to 2.2e-6. For q = 2 the solver agrees with free fermions. At infinite temperature and $\mathcal{J}t = 1$, a fit $a + b/N + c/N^2$ to N = 12 to 24 agrees with infinite N within 1.1 standard errors for sizes 1, 3 and 5, and not for size 7 (4.0 standard errors). At $\mathcal{J}t = 2$ the fit fails for sizes 3 and above: these N are too small for it (`extrapolation.csv`).
- **Settings not in the paper.** The values of q, β and t in Figs. 7 to 9 could not be read in the paper. The legends of Figs. 8 and 9 were read in A. Streicher's [thesis](https://escholarship.org/content/qt9pf6p26d/qt9pf6p26d.pdf), where Figs. 4.8 and 4.9 have the same captions. All values read from print are in `data/paper_values.csv`.
- **Discarded runs.** Two errors of ours were found by these comparisons, and the runs were repeated: an 8-bit overflow in the sizes for N ≥ 20 (now a test), and a step in $\mu$ of 1e-5 for the derivative at $\mu = 0$, too large for q ≥ 32 at late times (up to 5% in the added size). `infinite_n.py` now chooses the step. The runs with the overflow were deleted. The 54 minutes of the others are in the cost table. No other run was left out.

## Cost

Two CPU cores, 64-bit numbers, no GPU. The runs shared the machine, so the times are upper bounds.

| Run | Points | Wall time |
|---|---|---|
| Finite N, q = 4, N = 12 | 400 samples | 0.2 min |
| Finite N, q = 4, N = 14 | 300 samples | 0.3 min |
| Finite N, q = 4, N = 16 | 300 samples | 1.7 min |
| Finite N, q = 4, N = 18 | 120 samples | 3.1 min |
| Finite N, q = 4, N = 20 | 60 samples | 13.1 min |
| Finite N, q = 4, N = 22 | 20 samples | 26.1 min |
| Finite N, q = 4, N = 24 | 8 samples | 75.9 min |
| Finite N, q = 6, N = 12 | 200 samples | 0.1 min |
| Finite N, q = 6, N = 16 | 200 samples | 1.1 min |
| Finite N, q = 6, N = 20 | 30 samples | 7.9 min |
| Finite N, q = 8, N = 12 | 200 samples | 0.1 min |
| Finite N, q = 8, N = 16 | 100 samples | 0.6 min |
| Finite N, q = 8, N = 20 | 20 samples | 5.8 min |
| Infinite N, q = 4 | 12 solutions at 6 temperatures | 30.5 min |
| Infinite N, q = 6 | 10 solutions at 5 temperatures | 5.3 min |
| Infinite N, q = 8 | 10 solutions at 5 temperatures | 5.6 min |
| Infinite N, q = 32 | 6 solutions at 3 temperatures | 5.4 min |
| Infinite N, q = 64 | 6 solutions at 3 temperatures | 5.2 min |
| Infinite N, q = 128 | 6 solutions at 3 temperatures | 3.1 min |
| Infinite N, $P_n$ for q = 4 and 8 | 260 solutions | 2.8 min |
| Infinite N, discarded, step 1e-5 | 44 solutions | 54.1 min |
| Total | | 4.1 h |

## Run it again

```sh
uv pip install -e ".[test]" "gaussianx[arrays,figures] @ git+https://github.com/LionSR/gaussianx"
cd benchmarks/syk-operator-size
python finite_n.py check 4 16 0      # one sample from scratch, seconds
python infinite_n.py check 4 2       # one point at infinite N on finer grids, a minute
python compare.py                    # the tables in data/ from the saved runs
python compare.py print              # the tables above
python figures.py
```

`finite_n.py run Q N SAMPLES` and `infinite_n.py run Q` repeat everything and resume.

## Open checks

- Read or digitize the curves of Figs. 7 to 9, and confirm the values of q, β and t in the paper.
- Fit the late rate of growth at infinite N for q = 4 and compare it with $2\alpha$ (Eq. 5.9) and with the ladder kernel (task syk-large-n).
- Compare the growth at finite N with the epidemic model of Eq. 5.15.
- Ask the authors about $\alpha$ in Eq. 5.10.

## Credit

Calculated and written by Claude Opus 5.6 (claude-opus-5-6) for Sirui Lu. The audit is in [audit.md](audit.md).
