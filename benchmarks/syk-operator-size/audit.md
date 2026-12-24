# Independent audit

- **Audited commit:** `f14c4b669459f186715655aeeac08df70a53fc92`, branch `claude/syk-operator-size`.
- **Date:** 2026-12-24.
- **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`). I did not write the record, but it was written by the same model, so shared blind spots are possible.
- **Paper:** arXiv:1810.11958v3, the latest version listed on arXiv. I read the PDF and the ar5iv page through WebFetch, where a small model transcribes the page. I did not see the PDF itself. The two sources agree on the equations used here. The drawn curves could not be read.
- **Not read:** the mission/0.2 schema in LionSR/physics-missions. `gh` returned 403, and the web request was not approved.

**What I ran**

- `finite_n.py check 4 16 0`, and `infinite_n.py check` for `4 2`, `4 4` and `64 0`.
- `pytest` on `test_operator_size.py` and `test_conventions.py`: 38 passed. I also ran 12 mutations of a scratch copy of the library.
- My own code for:
  - every table cell of the results against `data/`;
  - four N = 12 samples in the paper's units;
  - an integral equation for $P_1$ at infinite N;
  - a separate solver for $G(\beta/2)$;
  - the large-q limit with q = 128 added;
  - all 64 values of $P_n$ for q = 4;
  - an exact identity for the smallest size.

No tracked file changed. Running `ruff check` wrote three files in the git-ignored `.ruff_cache/`.

## Checks

**1. Citations: yes for the ledger, no for one number in the prose.**
- All 14 ledger rows cite something that v3 prints, and the formulas agree with both sources.
- README.md:192 cites Eq. 3.23 for "the size added at t = 0 equals $\delta_\beta$". In the PDF this is Eq. 3.19; 3.23 is its ar5iv number. README.md:28 says that all numbers are those of the PDF.
- The same mix is in `src/sykx/operator_size.py:166` (3.21, PDF 3.17), `test/test_operator_size.py:116` (3.22, PDF 3.18) and `compare.py:245` (3.10 and 3.11, PDF 3.11 and 3.12).

**2. Independent references: yes.**
- Reference values come from closed formulas or printed numbers, never from the run.
- The 0.051 and 0.017 in README.md:12 are both formula values. The runs at large q cover only $\hat\mu$ = 1 and 2, so the record does not test the smallest size numerically. I did (check 7).

**3. Units: yes.**
- With $c = 2$ and $V = \mathcal{J}^2/(2q\binom{N-1}{q-1})$, the factor is $\sqrt{c^q V N^{q-1}/(q-1)!} = \sqrt{2^{q-1}N^{q-1}/(q!\binom{N-1}{q-1})}$. It is 1.61305 at N = 24 and tends to $\sqrt{2^{q-1}/q} = \sqrt2$ for q = 4. It equals the attribute stored in every `.nc` file.
- $\psi_\text{paper} = \sqrt2\,\psi_\text{library}$ gives the factor 2 in G. It is applied correctly at `infinite_n.py:118` and `operator_size.py:192` and `:195`.
- Building H directly from Eq. 4.1, without the library's conversion, reproduces the saved samples (check 5).

**4. Numbers: yes, with three small slips.**
- 303 cells in the results tables and 11 rows of the finite-N table: no mismatch. The ledger, sample counts, costs and total (3.2 h) agree with the files. The 3.5 min for $P_n$ is not stored anywhere.
- With a bootstrap instead of the jackknife, I get the same means and errors within 6% of the saved ones at four points.
- Slips:
  - README.md:192 says "to 1e-6"; the largest deviation is 2.1e-6.
  - README.md:192 says "to 4e-6"; it is 4.5e-6.
  - README.md:194 says "up to 6%"; the saved runs give 5.3%.

**5. Rerun: yes.**

| Point | Result |
|---|---|
| q = 4, N = 16, sample 0 | within 3e-8, which is single precision |
| Infinite N, q = 4, $\beta\mathcal{J}$ = 2 and 4, finer grids | added size within 3e-6 of its value |
| Own code, N = 12: q = 4 (samples 0, 17), q = 6 (3), q = 8 (5) | $P_n$ within 3e-8 |
| Own equation $C' = -\frac{2}{q}\int_0^t C(s)^{q-1}C(t-s)\,ds$, $P_1 = C^2$, q = 4 and 8 | within 6e-7 at all five times |
| Own solver for $G(\beta/2)$: q = 4 at $\beta\mathcal{J}$ = 10 and 100, q = 8 at 10 | within 1e-9 |

**6. Nothing hidden: no.**
- README.md:60 and :158 show the variance only at $\beta\mathcal{J} = 4$, where it changes least with N (table below). README.md does not mention the other temperatures. `reproduction.yaml:43` mentions only $\beta\mathcal{J} = 16$.
- README.md:155 shows Eq. 5.7 where it agrees to 0.1%. The worst point, $\beta = 0$ and $\mathcal{J}t = 4$, is off by −28.2 of 1490 (−1.9%). Only `reproduction.yaml:68` says so.
- All 1958 samples in `runs/` are complete, numbered without gaps, and merged. The 44 discarded solutions with the step 1e-5 are still in `runs/`. They differ from the kept ones only in the derivative at $\mu = 0$. Their cost (54 min) is not in the cost table. The N ≥ 20 runs with the overflow were not kept.

Variance of the size of $\rho^{1/2}$ divided by N, for q = 4 (`thermal_variance.csv`):

| $\beta\mathcal{J}$ | N = 12 | N = 24 | infinite N | N = 24 against infinite N |
|---|---|---|---|---|
| 1 | 0.105 | 0.100 | 0.095 | +5% |
| 2 | 0.279 | 0.252 | 0.233 | +8% |
| **4 (shown)** | 0.431 | 0.422 | 0.410 | **+3%** |
| 8 | 0.448 | 0.517 | 0.580 | −11% |
| 16 | 0.438 | 0.505 | 0.716 | −29% |

**7. Verdicts: no, for two rows and the overall outcome.**
- **The discrepancy is fair to the paper, and stronger than the record says.** Eq. 5.5 follows from the paper's Eq. 4.9 with $\alpha_\mu$. Independently, the weight of the smallest size is exactly $\sum_j |\mathrm{Tr}(\psi_j\psi_1(t)\rho^{1/2})|^2/|\mathrm{Tr}\rho^{1/2}|^2$, a two-point function at inverse temperature $\beta/2$. I checked this against the saved N = 12 data (agreement to 7 digits). At large q it equals Eq. 5.5 for $\hat\mu\to\infty$, and gives 0.0167 at $\beta\mathcal{J} = 8$, $\mathcal{J}t = 8$, q = 4. Eq. 5.11 gives 0.0514.
- **The ledger row omits the paper's condition.** The paper states Eq. 5.10 for the Lyapunov regime, $\log N \gg \alpha t \gg 1$. README.md:152 tests $\alpha t = 1.25$. The verdict still stands: at $\mathcal{J}t = 8$ ($\alpha t = 2.5$) the difference grows from −0.98 to −3.11.
- **"matched, to the printed digits" (README.md:150) is wrong.** 10.6%, tending to 10.7%, is not "at worst 10%". It agrees with the paper's own $c(4) = (2/\pi)^{1/4} = 0.893$, which the paper rounds to 0.9.
- **"matched at large N" for Eq. 5.4 (README.md:158) is not supported** by the finite-N data above $\beta\mathcal{J} = 4$. The infinite-N value is proportional to N by construction.
- **The other "matched" rows are justified.** With q = 64 and 128 the residuals of Eqs. 5.5 and 5.7 fall by about 4, as an error of order $1/q^2$ should. A quadratic fit leaves at most 4e-4 in q log G, and −0.03% instead of −1.9% for the added size.
- **"partial" for Figs. 7 to 9 is correct,** because the drawings were not read.
- **Overall outcome.** README.md gives no overall class. `reproduction.yaml:8` says `discrepancy`, which is not one of the five classes of protocol.yml. Under that protocol the paper is `partial`, with a discrepancy in one target. I cannot tell whether mission/0.2 allows `discrepancy`.

**8. Convergence: no, for one set of runs.**
- All 44 contour solutions store a last change below 1e-12.
- The 260 solutions for $P_n$ store none: `infinite_n.py:98` only prints it. My rerun for q = 4 gives 9.9e-13 and agrees with the table to 9e-10. I did not repeat q = 8.
- README.md:190 says "every run" is below 1e-12. The infinite-N values of Fig. 7 and c(4) come from `large_n.solve` with a tolerance of 1e-11 (largest change 9.9e-12).
- The error from the spacing is honest and conservative. README.md gives no error for the extrapolation in 1/q, on which six ledger verdicts rest.

**9. Tests: yes, with two gaps.**
- Nine of 12 mutations were caught, including the 8-bit overflow, $\alpha$ for $\alpha_\mu$, and a coupling wrong by 2%. The references are brute force, free fermions, a numerical solution of Liouville's equation and a second solver.
- A reversed sign of t survives, because $P_n$ was the same for t and −t in every tested case.
- Gap: a wrong variance or a wrong $c$ for `1810.11958` in `conventions.py:43` survives, because `test_energy_factor` takes both sides from the same entry. The entry is correct (checks 3 and 5).
- Gap: `test/test_operator_size.py:138` says that the condition fails for the angles at $\mu = 0$. The next line only checks that the two angles differ.

## Findings, by importance

1. **Eq. 5.4 is shown only at its most favorable temperature** (README.md:60, :158; `reproduction.yaml:40-43`). Fix: give all temperatures, and change the verdict to "agrees within 8% up to $\beta\mathcal{J} = 4$; N ≤ 24 is too small at 8 and 16".
2. **"matched, to the printed digits" is not true** (README.md:150, also :13 and `reproduction.yaml:36-39`). Fix: say that 10.7% agrees with the exact c(4) and is slightly above the printed 10%.
3. **No error for the extrapolation in 1/q, and the worst point is missing from README.md** (:142, :155). Fix: add q = 128 or state the error, and give the −1.9%.
4. **The discrepancy row omits the paper's condition and the best evidence** (README.md:12, :152). Fix: state $\alpha t \gg 1$, add $\mathcal{J}t = 8$, and add the identity with $\beta/2$. Say that 0.051 and 0.017 are formula values.
5. **The overall outcome does not use the protocol's classes** (`reproduction.yaml:8`, README.md:16).
6. **Convergence of the $P_n$ solutions is not stored, and "every run" is too strong** (`infinite_n.py:98`, README.md:190).
7. **Equation numbers of Section 3 mix the PDF and ar5iv** (README.md:192, `operator_size.py:166`, `test_operator_size.py:116`, `compare.py:245`).
8. **No test protects the convention of this paper** (`conventions.py:43`), and NOTATION.md has no row for it. Fix: test that `energy_factor` tends to $\sqrt{2^{q-1}/q}$ at large N.
9. **Small items:** the three slips in check 4, the missing cost of the discarded runs, and the comment at `test_operator_size.py:138`.

## Overall

The calculations are sound. Every number that I recomputed with independent code agrees with the saved data, and the README tables match the files. The main claims hold: the formulas are right at large q, and Eqs. 5.10, 5.11 and 5.14 give wrong weights for small sizes at finite temperature.

**The record is not yet accurate in how it reports some results.** Findings 1 and 2 are verdicts that the data do not support as written, and findings 3 to 5 leave out or misstate information that a reader needs. All can be fixed in the text without new runs, except the optional q = 128. I recommend correcting findings 1 to 5 before merge.
