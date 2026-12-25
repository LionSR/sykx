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

---

# Second audit

- **Audited commit:** `7fee4165aeb7d6dd1e11b0e429510f0bab1ea7e7`, branch `claude/syk-operator-size`.
- **Date:** 2026-12-24.
- **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), the same auditor as in the first report, and the same model as the author.
- **Paper:** v3, read again through WebFetch, which gives a transcription by a small model.

**What I ran**, with my own code except for the solver and the test suite:

- All 165 rows of `large_q_limit.csv`, recomputed from the three values of q and from my own formulas.
- The 303 table cells, the finite-N table, the new variance table, and the costs.
- q = 128 at $\beta\mathcal{J}$ = 0, 2 and 8, on grids with spacing 0.08 instead of 0.07.
- The weight of size 1 at large q, from q = 32, 64 and 128 at $\hat\mu = 14$.
- The test suite (40 passed), and 7 mutations of a scratch copy.

The repository is unchanged.

## The nine findings

| | Finding | Status |
|---|---|---|
| 1 | Eq. 5.4 shown at one temperature | fixed: all temperatures, verdict "partial" |
| 2 | "at worst 10%" | **changed, but still not right** (see below) |
| 3 | Error of the extrapolation in 1/q | fixed: q = 128, an error, and the worst point |
| 4 | Condition and evidence for the discrepancy | fixed |
| 5 | Overall classification | fixed: "partial, with a discrepancy" is correct under protocol.yml |
| 6 | Stored convergence of $P_n$ | fixed: 9.9e-13 for q = 4 and 8; $P_n$ is unchanged |
| 7 | Equation numbers | fixed, and they agree with the PDF |
| 8 | Test of the convention, row in NOTATION.md | fixed: the test is new, and the row is on `main` |
| 9 | Small items | fixed |

## Checks

**Numbers: yes.**
- I found no mismatch between README.md, `reproduction.yaml` and `data/`. The rows for the other values of q did not change.
- My q = 128 values agree with the saved ones to 1.1e-5 in q log $\mathcal{G}$ and to 6e-6 of the added size, at all points compared.

**Verdicts: yes, except "at worst 10%".**
- c(4), Eq. 5.2, Eqs. 5.5 to 5.7, 5.10 and 5.11 at infinite temperature, and 5.12: "matched" is justified.
- Eq. 5.4: "partial" is right.
- Eqs. 5.10, 5.11 and 5.14 at finite temperature: "discrepancy" is right.

**Size 1 and $\alpha(\beta/2)$: yes.** The numerical solution at large q confirms it, at $\beta\mathcal{J} = 8$:

| q log(weight of size 1) at $\mathcal{J}t$ = | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| numerical, infinite q | −1.4759 | −3.7833 | −8.0911 | −16.3598 |
| formula with $\alpha(\beta/2)$ | −1.4758 | −3.7832 | −8.0910 | −16.3597 |
| formula with $\alpha(\beta)$, Eq. 5.11 | −1.4191 | −3.4279 | −6.6155 | −11.8698 |

**Lyapunov regime: fair to the paper.** The text states the paper's condition, gives $\alpha t = 2.5$ for the latest time, and says where the replacement is harmless. The error at fixed $\hat\mu$ grows with time, so later times do not remove the discrepancy.

**New tests: they can fail.**
- All 7 mutations were caught: the variance, $c$ and the binomial of this paper, $\alpha$ at infinite $\hat\mu$ off by 0.3%, the angles without the twist, a wrong temperature of $\rho^{1/2}$, and the test that must fail when it is given the right angles.
- The new assertion on size 1 in `test_thermal_sizes` restates the definition of $P_1$ and $P_0$. The test of $\alpha(\beta/2)$ is the one in `test_large_q_formulas`.

## Findings, by importance

1. **The error of "at worst 10%" is given for the wrong quantity, and "discrepancy" is too strong** (README.md:13, :16 and :164, `reproduction.yaml:40-43`).
   - README.md:13 speaks of the mean size of $\rho^{1/2}$, then says "its error" is 10.7%. That number is the error of $\delta_\beta$. The mean size itself is off by at most 7.1% at q = 4 and infinite N (at $\beta\mathcal{J} = 5.6$), and by 0.7% at $\beta\mathcal{J} = 800$.
   - The paper does not name the quantity. Its text is about the mean size and the factor c(q), with c(4) ≈ 0.9. For the mean size the statement is true. For $\delta_\beta$ the error is 1 − c(4) = 10.7%, which is 10% only at the one digit that the paper prints for c(4).
   - My first report missed this. It called the verdict wrong without asking which quantity is meant, and this correction followed it.
   - Fix: use "matched at the printed precision", give both numbers with their quantities, and remove "and a small one in 'at worst 10%'" from the classification.
2. **The error after ± is not always "cautious"** (README.md:156). In 10 of the 165 rows of `large_q_limit.csv` the difference from the formula is larger than the column `error`, by up to 25 times at $t > 0$, because the error from the spacing is not included. These differences are all below 7e-5, and no ledger row is affected. Fix: say that the spacing is not included.
3. **"The square of a two-point function" is exact only at large N** (README.md:200). The weight is a sum over j. In my samples at $\beta\mathcal{J} = 8$ and $\mathcal{J}t = 2$, the terms with $j \ne 1$ are 24%, 15% and 6% of it at N = 8, 12 and 16. The decay with $\alpha(\beta/2)$ also needs large q. Fix: add "at large N and large q".
4. **Cosmetic:** the docstring at `compare.py:269` has a line of 172 characters. README.md:28 says that ar5iv "numbers fewer equations", but its numbers in Sections 3 and 4 are mostly higher.

## Overall

**The record is accurate apart from finding 1.** The data, the new runs, the tables and the main discrepancy hold up under independent recomputation. Finding 1 is a wrong statement in the summary and an unfair verdict on a minor claim of the paper, so it should be corrected before merge. It needs no new runs. Findings 2 to 4 are small changes of wording.

---

# Third audit

- **Audited commit:** `36a539d8a5e4b7e4015bec9fa1592fa59406e010`, branch `claude/syk-operator-size`.
- **Date:** 2026-12-24.
- **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), the same auditor as before, and the same model as the author.
- **Checked:**
  - the full difference from `7fee416`: README.md, `reproduction.yaml`, one docstring in `compare.py`, and `audit.md`. No data, figure, test or library file changed;
  - the changed numbers against `data/`, and the 7.1% also with my own solver between the saved temperatures;
  - `audit.md` against the text of my first two reports.
- I did not run the test suite again.

**Outcome: all four findings of the second audit are fixed, and I found no new problem.**

1. **"At worst 10%".** README.md:13, :59 and :164 and `reproduction.yaml:40-45` now give both quantities. The mean size is off by at most 7.1% (at $\beta\mathcal{J} = 5.6$; my solver gives the same maximum), and the error of $\delta_\beta$ is 10.6% at $\beta\mathcal{J} = 800$ and tends to 10.7%. "Matched at the printed precision" is justified, and the classification names only the discrepancy in Eqs. 5.10, 5.11 and 5.14.
2. **Error after ±.** The text now says that the spacing is not included. The count is right: 10 of 165 rows, with differences up to 6.9e-5.
3. **Weight of size 1.** The conditions "at large N" and "at large q" are stated, and the text names the test that checks the property.
4. **Docstring and ar5iv numbers.** Both are corrected.

`audit.md` contains my first two reports word for word.

**The record is accurate at this commit.** The limits that it states remain: the drawn curves of Figs. 7 to 9 were not read, and Eq. 5.9 was not tested. The paper was read only through a web reader, by the author and by me.
