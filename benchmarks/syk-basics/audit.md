# Audits

The reports below are unchanged. The auditor is one separate session of Claude Opus 5.6, the model that wrote the record. It got the paper, the branch and the questions, and for the second audit its own first report. It is not an independent review by a person.

| Audit | Commit | What followed |
| --- | --- | --- |
| [First](#first-audit) | `da04a9cb8a910ebb97bedcb063b9975ab48df5ed` | All nine findings were confirmed and fixed. `four_point.ladder` works at low temperature now. The statement on Eq. 186 is corrected. |
| [Second](#second-audit) | `28378cbd491f74f7a0f3f9986a833d713ebcac5a` | All nine remaining findings are fixed: wording, two tests with a better reference, and an error if `ladder` does not converge. No verdict changed. After it, the README also says where `large_n.solve` converges, and four functions of the library no longer overflow in extreme cases. The changes after the second audit were not audited. |

## First audit

# Audit of `benchmarks/syk-basics` (arXiv:1711.08482v6, Section 4)

- **Commit audited:** `da04a9cb8a910ebb97bedcb063b9975ab48df5ed` (`basic-parts`, also the head of PR 4 when I finished)
- **Date:** 24 December 2026
- **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`). This is the same model that wrote the record, so shared blind spots are possible. No person took part.

## What I read and ran

**Paper**
- I read it only through WebFetch, which answers through a small model.
- From ar5iv I read Eqs. 87 to 194. The long ones (183, 184, 193) were shortened at first; I asked again for 183 and 184.
- From the PDF I read:
  - 87, 88, 91 to 94, 101, 108, 110, 111, 125, 145 to 163, 183, 184, 190 and 191 as formulas
  - 164 to 175 and 181 to 194 as descriptions
- From `pdf/1711.08482v6` I re-read the signs and coefficients of 145, 148, 160, 162, 165, 172 and 191. The abstract page gives v6, 15 February 2019.
- I also read parts of arXiv:1604.07818 (called MS below), and the conventions of 1609.07832, 1810.11958, 2003.03916, 2003.13147 and 2609.28962.

**Repository**
- I read all files of the record, the four test files, `reference.py`, `conftest.py`, and `git diff e5cd941 -- src`.

**Runs**
- The test suite with `--ledger`, using my copy of the library (`sykx.__file__` checked).
- `compare.py compute` and `compare.py ledger` in a separate copy.
- `ruff check` and `ruff format --check`: both clean.
- My own scripts in `/home/claude/audit/scripts`. `sympy` and `mpmath` went into `/home/claude/audit/pydeps`, not into the shared environment.

## Answers

### 1. Does each row cite a printed equation, with the formula as printed? **Yes**
- The rows cover every number from 87 to 194, with none missing.
- All 15 discrepancy rows (88, 93, 145, 146–147, 148, 152, after 155, 158, 160, 161–162, 165, 169/172, 184, 186, 191) are printed as the record says, in ar5iv and in the PDF. For 169 and 186 the PDF reading was a description, not a formula.
- The other rows agree with ar5iv.

### 2. Is each reference independent? **No**
The main references are independent: the second solver, exact diagonalization, numerical integrals and determinants. These parts are not:
- `test_sarosi_model.py:106-108` (`test_eq93_ordered_sum`) compares Tr H² of a sum with Tr H² of minus the same sum. It cannot fail, and it cannot see the sign it is cited for.
- `test_sarosi_large_n.py:461`, `:499` and `:544-545` compare library functions with the same formula typed again. Other comparisons in the first and third of these tests are real.
- `test_sarosi_model.py:119` (Eq. 101) tests the library's sampler, not the paper. Eq. 101 is a definition, but the row says "matched".
- `test_sarosi_four_point.py:292` (`test_eq178_commutes_with_the_kernel`) only checks that C commutes with the generators, which follows from Eq. 177. The kernel does not appear in it.
- `test_sarosi_large_n.py:389` (Eqs. 119, 120) tests only that GΣ vanishes for τ ≠ τ′. The coefficient −1 of the delta function is not tested, and the ledger does not say so.

### 3. Are conventions, signs and factors right? **No** (Eq. 186 and the corrected form of Eqs. 169/172)

All 15 printed formulas are wrong as printed. By my own derivation:

| Eq. | Result |
| --- | --- |
| 88 | N = 2K is stated in the notes, so i = K needs ψ_(N+1). |
| 93 | 4! too large if J is antisymmetric. The notes do not say that it is. |
| 145 | −I contains +J²G^q/(2q), so the sign is +. |
| 148 | The derivative of Eq. 149 is exactly +π²J²b^q/q². |
| 152 | Eq. 118 gives Σ⁻¹ = −G. The exchange of arguments after Eq. 159 restores the sign. |
| after 155 | The inverse transform is i/ω + iε²ω, so there is no π. |
| 158 | b is missing. |
| 160 | A series for a general φ gives 1 + S d²/6, so 1/(6q). Eqs. 161 and 162 are then 1/(12q). |
| 165 | τ₂₄ cancels as printed. |
| 169, 172 | The exponent is (2−q)/2 − 1 = −q/2. |
| 184 | ∫ds needs 2π Res. |
| 186 | Not equal to Eq. 184. |
| 191 | The ratio is −k′/(2h−1). |

The errors are in what the record says about two of them: findings 1 and 5.

### 4. Tests and numbers? **Yes**
- **145 passed, 23 xfailed, 0 failed, in 111 s.**
- The new ledger has the same 516 rows as `data/ledger.csv`, with no difference above 1e-7 relative.
- `compare.py compute` and `ledger` reproduce `README.md` and the CSV files byte for byte.
- The times in `four_point_finite_n.csv` add up to 39.1 minutes, as stated. The Fig. 6 numbers (0.034 and 0.005) agree.
- The numbers in `equations.py` and `reproduction.yaml` agree with these.
- Six ledger rows have "ours" and "printed" exchanged: finding 4.

### 5. Own scripts, without `sykx` or `test/reference.py`: **Yes, they agree**
- **Eq. 160** (`algebra.py`): coefficient 1/(6q), exact.
- **Eq. 145** (`sd.py`, own large-N solver, βJ = 5): the derivative is −0.09943 and the printed right side is +0.09940. The step in q is 0.05, so the last digit is not significant.
- **Eqs. 184 and 186** (`spectral.py`, mpmath, q = 4):

| z | Eq. 184 with 2π | Eq. 186 | Double pole |
| --- | --- | --- | --- |
| 0.2 | 0.0121428 | 0.0000926 | 0.0120502 |
| 0.5 | 0.09228 | 0.00666 | 0.08555 |

- **Finite N** (`ed.py`, own matrices and random numbers), first time configuration:

| Point | Mine | Record |
| --- | --- | --- |
| N = 8, βJ = 1, rescaled | 0.0144805 ± 0.0000079 | 0.0144777 ± 0.0000073 |
| N = 8, βJ = 1, not rescaled | 0.0062160 ± 0.0000057 | 0.0062090 ± 0.0000032 |
| N = 8, βJ = 2, rescaled | 0.046750 ± 0.000041 | 0.046711 ± 0.000022 |
| N = 10, βJ = 2, rescaled | 0.043992 ± 0.000028 | 0.043982 ± 0.000017 |

  The other three time configurations also agree within the errors.
- **Sum of ladders** (`sd.py`, linear solve): all eight values of `four_point.csv` agree to 6 decimals.

### 6. Nothing left out or played down, tolerances fair, statements supported? **No**
- See findings 1, 3, 6, 7 and 8.
- The tolerances look reasonable. The three set after a first look are disclosed.
- The finite-N ladder test allows 10% of the rungs and uses 4.5%.

### 7. Is the library right and well documented? **No**
- `four_point.ladder` fails at low temperature and is documented as valid at any temperature: finding 2.
- The docstring of `conformal_ladder` has the omission of finding 1.
- The rest is right:
  - The error orders stated in `large_n.solve` hold. I measured 4 for G and the energy, and 3 for log Z and the entropy.
  - `conformal_b`, `reparametrized_g`, `schwarzian`, `large_q_entropy`, `kernel_eigenvalue`, `kernel_slope`, `ope_coefficients` and `thermal_average` are right.
  - The new entries in `conventions.py` agree with the papers. For 2609.28962 the anticommutator is inferred, not printed.

## Findings, most important first

**1. The conclusion drawn from Eq. 186 is wrong, and the source the record uses says so.**
- *Where:* `README.md:10` and `:122`, `equations.py:146-148`, `reproduction.yaml:108`, `src/sykx/four_point.py:190-191`.
- *What:* README line 122 gives "the sum over h_m plus the residue at the double pole" as the correct form, and says it matters for "the value of F at order (βJ)⁰". As an identity between Eqs. 184 and 186 the double pole is real. In the complete F it cancels against other order-one terms of the h = 2 modes. MS says this just after its Eq. 3.90 ("this piece cancels against other contributions"), and its final result, Eq. 3.149, has only the h = 2 term that does not depend on the distance of the pairs, plus the sum over h₁, h₂, … The record cites MS Eqs. 3.78 to 3.84 and does not mention this.
- *Check:* `doublepole2.py` and `doublepole3.py`, using my own ladder solver, q = 4 and order 1 > 2 > 3 > 4. The table shows the change of F/(GG) relative to z = 0.5.

| | z = 0.520 | z = 0.586 | z = 0.723 |
| --- | --- | --- | --- |
| βJ = 40 | 0.0013 | 0.0073 | 0.0326 |
| βJ = 80 | 0.0015 | 0.0091 | 0.0497 |
| βJ = 160 | 0.0016 | 0.0097 | 0.0577 |
| Sum over h_m only (Eq. 186) | 0.0016 | 0.0098 | 0.0611 |
| With the double pole | 0.0101 | 0.0519 | 0.2105 |

  The run at βJ = 240 did not finish in the time limit.
- *Fix:* Keep the row as an error in the step from 184 to 186. Remove "the value of F" from line 122. Say on line 10 and in the docstring that the term cancels in the complete F, so that the sum over h_m is the right conformal part. Then only the factor 2 of the Schwarzian action changes a stated result.

**2. `four_point.ladder` returns NaN above βJ of about 6.5.**
- *Where:* `src/sykx/four_point.py:13-14` ("`ladder` solves this at any temperature"), `:47-53` and `:70-81`.
- *What:* It iterates F ← F₀ + KF, which diverges when an eigenvalue of K is below −1. Rounding errors in the symmetric part grow first: it works at 6.25 and gives NaN at 6.75 for every grid, and at 6.5 for 128 and 256 points. On antisymmetric functions the lowest eigenvalue passes −1 near βJ = 10 (−1.04 there, −1.37 at 20), and its conformal limit is −3π/4. The function raises no error. The tests stop at βJ = 6.
- *Consequence for the ledger:* the sum in Eq. 173 does not converge at low temperature either. The row "173 to 176" (`README.md:87`, tested at βJ = 6 and 1) says "matched" with no range.
- *Fix:* Antisymmetrize each step and damp it. With F ← F + 0.55(F₀ + KF − F) I got convergence up to βJ = 160. A linear solve also works. Raise an error without convergence, add a test at βJ ≥ 20, and state the range of the row.

**3. The finite-N extrapolation is less certain than stated, and one claim about it is false.**
- *Where:* `README.md:138` and `:143-153`.
- *What:* I refitted the committed data (`fits.py`).
  - "A polynomial in 1/N misses the limit" holds for second degree (4 to 21 standard errors off). A third-degree polynomial agrees with the ladders within 2 standard errors for all eight rows, and at βJ = 2 it has χ² of 5.0 to 5.4 for 2 degrees of freedom, better than the chosen form.
  - The equally simple form F + (1−R)(a + b(1−R)) misses by +12% at βJ = 2 for the first two rows, where the chosen form misses by −3.1% and −2.3%. The quoted ± is only statistical, and the choice of form matters 10 times more.
  - The data without rescaling (20 of 68 rows) are used only for the G\* table. The chosen form gives −6% for the order 1 > 2 > 3 > 4 there, 16 standard errors off, with χ² of about 20 for 2 degrees of freedom. The README does not say this.
  - `finite_n.py:34` makes the random key from the seed and N only. So all four time configurations and all temperatures use the same couplings, and the eight rows are not independent evidence.
- *Fix:* Correct the sentence, give the spread between forms as a systematic error, report the fit without rescaling, and state that the samples are shared.

**4. "Ours" and "printed" are exchanged in six ledger rows.**
- *Where:* `README.md:26` defines them. The calls are at `test_sarosi_model.py:108,115` (Eq. 93), `test_sarosi_large_n.py:226` (108), `test_sarosi_schwarzian.py:95,99,104` (after 155), `test_sarosi_four_point.py:76` (165), `:227` (169/172) and `:316` (181).
- *What:* Three discrepancy rows show the wrong value as printed:
  - `README.md:37` shows "+5.8e+02 of 1". The printed sum gives 576 and the reference is 1.
  - `README.md:75` shows "of 0.8847", which is the exact value. The printed formula gives 1.078.
  - `README.md:86` shows "−2.3 of 2.418", where 2.418 is the reference. The printed formula gives 0.1035.
- *Fix:* Exchange the arguments and write the ledger again.

**5. The corrected form of Eqs. 169 and 172 lacks a sign.**
- *Where:* `README.md:120`.
- *What:* ⟨gg⟩ is antisymmetric under 1 ↔ 2, and F of Eq. 167 is symmetric. The factor is sgn(τ₁₂) sgn(τ₃₄) |G|^(−q/2) |G|^(−q/2). With the times exchanged, the record's form gives −0.1485 instead of +0.1485 (`sign172.py`). The test uses only τ₁₂ > 0 and τ₃₄ > 0.
- *Fix:* Add the signs, and the constant 2/(J²(q−1)) that the ledger row already mentions.

**6. The statement of coverage is too strong.**
- *Where:* `README.md:5` ("every numbered formula … with a test that compares it with something that does not use it") and `reproduction.yaml:10`.
- *What:* Eq. 189 has no test. 150, 151, 154, 156, 157 and 159 are only used in other tests. 112 to 114 are tested only through 116. 140 and 141 are consistency checks. The rows themselves say this. `reproduction.yaml` has no claim for 96 to 98, 150, 151, 156, 157, 159, 166 and 189. The task asks for a test of every formula, so 189 is open.
- *Fix:* Change both sentences and list the exceptions.

**7. Eqs. 146 and 147 have no failing test.**
- *Where:* `README.md:28` and `:67`, `equations.py:91`.
- *What:* The README says each wrong formula has a test that must fail, with `printed` in its name. This row names only `test_eq146_147_cutoff_integral`, which passes and checks only the bracket. The discrepancy is inferred from Eq. 145.
- *Fix:* Add the test, or say so in the row.

**8. The audit was reported before it was done.**
- *Where:* `README.md:12`, `reproduction.yaml:22`.
- *What:* `audit.md` does not exist at this commit.
- *Fix:* Add it, and say which findings were fixed.

**9. Small points.**
- `equations.py:138`, `README.md:88`: the points are fixed, not random (`test_sarosi_four_point.py:275,287,294`).
- The notes also state that the generators and the Casimir commute with K̃. This is not tested and not marked.
- Rename or extend the tests listed under check 2.

## What I could not check

- The typeset pages. All formulas came through WebFetch. I read only part of the PDF as formulas.
- Whether ar5iv renders v6. Where I read both, they agree.
- The drawings in Figs. 5 and 6.
- The rows of `four_point_finite_n.csv` for N ≥ 12, and the statement that 13 sizes gave the same values in an earlier run.
- MS beyond the parts named above. My reading of its Eq. 3.149 is supported by the numerical check in finding 1.

## Second audit

# Second audit of `benchmarks/syk-basics` (arXiv:1711.08482v6, Section 4)

- **Commit audited:** `28378cbd491f74f7a0f3f9986a833d713ebcac5a` (`basic-parts`, also the head of the branch when I finished)
- **Date:** 24 to 25 December 2026
- **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`). I am the same session that wrote the first audit, and the same model that wrote the record. Several changes follow my own suggestions, so this is a weaker check than a new auditor would give.

**Result.** Eight of the nine findings are resolved and one is partly resolved. The new solver is right, and the new tests can fail. The remaining findings are about wording and disclosure. None changes a physics result.

## What I ran

- The tests of this section with `--ledger`, and the other four test files.
- `compare.py compute` and `compare.py ledger` in a separate copy, `ruff`, and the schema check of `reproduction.yaml` (valid).
- The README command for N = 8, βJ = 1. It took 26 s and gave the four committed rows digit for digit.
- My own scripts in `/home/claude/audit/scripts`:
  - `newladder.py` compares the new solver with my own.
  - `eq186.py` measures how close the new Eq. 186 test is to its limits.
  - `mutate.py` puts ten errors into a copy, to see whether the tests catch them.
  - `last.py` computes log Z from the energy.
- I did not read the paper again. I used my readings from the first audit.

## 1. The nine findings

| # | Finding | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Eq. 186 and the double pole | Resolved | `README.md:92-93`, `:122`, `:125`, `equations.py:149-154`, `reproduction.yaml:113-120`, docstring at `four_point.py:189`. My calculation at βJ = 256 agrees with Eq. 186 within 2.3%. |
| 2 | `ladder` returns NaN | Resolved | `four_point.py:48-83`. See part 2. It still raises no error without convergence (finding 8). |
| 3 | Finite-N extrapolation | Partly resolved | The table, the spread, the data without scaling and the shared couplings are now stated (`README.md:142-165`). The history of the fits is not told correctly (finding 1). |
| 4 | "Ours" and "printed" exchanged | Resolved | All six rows are right in `data/ledger.csv` and in `README.md:36,44,74,81,85,88`. |
| 5 | Sign in Eqs. 169/172 | Resolved | `README.md:120`. The test covers only one of the two signs (finding 5). |
| 6 | Coverage too strong | Resolved | `README.md:5`, `reproduction.yaml:10` and `:38-41`. Eq. 189 now has a test. |
| 7 | No failing test for 146, 147 | Resolved | `test_eq146_147_printed_sign` fails as it should. The corrected form passes. |
| 8 | Audit reported before it was done | Resolved | `audit.md` is there. Reading it, I found no change to my report. The new text says "sessions" too early (finding 3). |
| 9 | Small points | Resolved | "A few points" at `README.md:87`. The commutation with K̃ is tested. The tests that could not fail are now plain assertions or compare something real. |

## 2. What is new

**Solver.** The equation, the symmetric form and the residual are right.
- For βJ = 1 to 80 and q = 2, 4, 6, 8 it agrees with my own solver within 1e-10.
- The residual is below 1e-12 there, and 3e-14 at βJ = 200 and 400.
- The lowest eigenvalue reaches −1 at βJ = 9.2 for q = 4, so "about 9" is right.

**New and changed tests**

| Test | Independent? | Can it fail? |
| --- | --- | --- |
| `test_eq172_173_low_temperature` | Yes: a dense linear solve with G from the second solver | Yes. It fails with the old iteration, and with q instead of q − 1 in the kernel. |
| `test_eq186_low_temperature` | Yes: `ladder` does not use the conformal formulas | Yes. It fails without h₁, and with the sum times 0.9 or 1.1. |
| `test_eq177_178_commute_with_the_kernel` | Yes: automatic derivatives of the kernel | Yes. It fails with a wrong generator. |
| `test_eq189_191_peaked_field` | Partly: C is a differential operator, but K̃⁻¹ enters through its eigenvalue. The docstring says so. | Yes. It fails with the other sign, and with a slope 2% too large. |
| `test_eq146_147_*`, `test_eq147_expansion` | Yes: S₀ from solutions, and numerical integration | Yes. Both fail when the subtracted term has the wrong sign. |
| `test_eq93_ordered_sum`, `_printed_sum` | Yes: matrices | Yes. The first now sees the sign. |
| `test_eq169_172_*` | Yes for the exponent, partly for the sign (finding 5) | Yes |

**The Eq. 186 test in numbers.** The largest relative distance from the limit is 0.58, 0.26 and 0.084 at βJ = 32, 64 and 128. The ratios are 0.45 and 0.32, and the test asks for less than 0.6. At βJ = 128 the tolerance is 10%. The values with the double pole are 3.8 to 6.4 times the ladders.

**Numbers.** The table of fits, `four_point.csv` and the text agree with each other and with my own fits. `reproduction.yaml` agrees apart from finding 7.

## 3. Tests

- **This section: 151 passed, 24 xfailed, 0 failed, in 121 s.**
- The other four files: 70 passed.
- The new ledger has the same 510 rows as `data/ledger.csv`, with no difference above 1e-7 relative.
- `compare.py compute` and `ledger` reproduce the README and the CSV files byte for byte.

## 4. README read from start to end, and remaining findings

**1. The history of the fits is not told correctly.**
- *Where:* `README.md:142` and `:195`.
- *What:*
  - Line 142 says the forms other than a(1−R) and (1−R)(a + b/N) came "after the audit asked for them". The version before the audit said "a polynomial in 1/N misses the limit" (`README.md:138` at `da04a9cb`), so a polynomial had been tried. I asked for the spread between forms, not for these forms.
  - Line 195 no longer lists "the order of the extrapolation" in the finite-N ladder test. The earlier version listed it as set after a first look (`:183` at `da04a9cb`).
  - The new limits in `test_eq186_low_temperature` (10%, 0.6 and 3; `test_sarosi_four_point.py:472-474`) are not mentioned. The measured value is 8.4%, and the first audit had already printed nearby values.
- *Fix:* Say which forms were tried, and when. Put the item back. Say how the new limits were chosen.

**2. The effect of the sign in Eq. 191 is described wrongly.** I missed this in the first audit.
- *Where:* `README.md:123`.
- *What:* It says the sign matters for "the overall sign of the bulk action in Eq. 193". Eq. 193 as printed drops the factor of Eq. 191. k_c′(h_m) is negative, so the corrected factor −k_c′/(2h_m − 1) is positive (0.68 for h₁). Eq. 193 therefore has the right sign as printed.
- *Fix:* "Not in Eq. 193, which drops this factor. With the right sign the factor is positive."

**3. "Separate sessions" is not right.**
- *Where:* `README.md:11`, `reproduction.yaml:22`.
- *What:* One auditor session did both audits. At this commit `audit.md` has only the first.
- *Fix:* "Audited twice by one separate session of the same model."

**4. The reference for the value of the action uses the same action.** I missed this too.
- *Where:* `test_sarosi_large_n.py:297`, `README.md:47-48`.
- *What:* The lattice value of Eq. 116 is compared with `large_n.solve(...).log_z`, which evaluates the same action in frequency space. The value is right: from the integral of the energy I get 0.433357 (q = 4) and 0.363933 (q = 6), as in the ledger.
- *Fix:* Compare with `reference_log_z(4.0, q)`, which is already in the file.

**5. The sign of τ₃₄ in Eqs. 169/172 is not tested.**
- *Where:* `test_sarosi_four_point.py:220-232`, `README.md:106` and `:120`.
- *What:* τ₃₄ is always positive in the test. For τ₁₂ < 0 the formula is not evaluated: its values for τ₁₂ > 0 are used again. So the test shows that F is symmetric, and the rest is argument. Line 106 says the correct form "is what our tests confirm".
- *Fix:* Evaluate Q⁻¹ for both orders with the sign written out, or say that the sign of τ₃₄ follows from symmetry.

**6. The summary of the errors is incomplete.**
- *Where:* `README.md:7`.
- *What:* "By a sign, a factor or an index" does not cover the exponent in Eqs. 169/172, the range of the sum in Eq. 93, or the missing term in the step from 184 to 186.
- *Fix:* Add "an exponent, a range or a missing term".

**7. A condition is missing in `reproduction.yaml`.**
- *Where:* `reproduction.yaml:102`.
- *What:* "By 2.5% at beta J = 1" holds only with β scaled. Without scaling the forms go from −39% to +25%. At βJ = 2 the table has up to +12% for two constants, and −20% for one, not "about 10%".
- *Fix:* Add "with β scaled" and "about 12%".

**8. Nothing stops when `ladder` does not converge.**
- *Where:* `four_point.py:81-83`, `compare.py:55`.
- *What:* With `max_steps=5` it returns a residual of 0.009 and no error. The docstring says to check the residual, but `compare.py` does not. The committed values are not affected.
- *Fix:* Add an assertion in `compare.py`, or raise an error in `ladder`.

**9. One line on the fits needs a number.**
- *Where:* `README.md:163`.
- *What:* "They agree with the ladders within 3.5%" is right. But the second-degree polynomial is 8 to 10 standard errors off with an acceptable χ² (about 6 for 2). This shows best that χ² does not bound the error of the form.
- *Fix:* Say so in that line.

I found no other statement in the README that is wrong or unsupported.

**Correction to my first report.** I wrote that the third-degree polynomial agrees with the ladders within 2 standard errors for all eight rows. For the first configuration at βJ = 2 it is 2.04.

## What I could not check

- The paper itself this time, and the statement that each formula was read from both sources (`README.md:106`).
- The drawings in Figs. 5 and 6.
- The rows of `four_point_finite_n.csv` for N ≥ 12, and the 13 sizes of the earlier run (`README.md:207`).
- When the tolerances were chosen. I can only compare the two versions of the text.
