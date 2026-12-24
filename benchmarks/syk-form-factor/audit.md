# Audits

Each audit was made by a separate session that had not seen the work. It was given the paper, the branch, this folder and a list of checks, and it could not edit any file. The reports are pasted as they came. Equation numbers in the first report are those of ar5iv, which the record used then.

## First audit, commit 12c76fa

> # Independent audit
>
> - **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), a separate session of the model that wrote the record. No person took part.
> - **Commit:** 12c76fa53ad1e9c315f8838a81d9009a50c6a31c
> - **Paper:** read through a web reader that uses a small model (ar5iv and the v3 PDF text), so quotations are second-hand.
> - **Verdict: pass with corrections.** The levels, form factors and saved numbers are right. Several verdicts, one error definition and some omitted disagreements are not.
>
> Paths are relative to `benchmarks/syk-form-factor/`.
>
> ## Answers
>
> **1. Citations: no** (equation numbers, footnote 7). The printed values I checked agree: Eqs. 20, 22, 23, 0.0075, 0.249 ± 0.014, 3 × 10⁴, sample numbers.
> - The ar5iv equation numbers are not those of the v3 PDF. README.md:29 does not say so. As read from the PDF:
>
> | ar5iv | 6 | 7 | 20 | 22 | 23 | 31 | 36 | 44 | 49 | 58 | 62 | 113 |
> |---|---|---|---|---|---|---|---|---|---|---|---|---|
> | PDF | 5 | 6 | 19 | 21 | 22 | 30 | 35 | 42 | 47 | 55 | 58 | 108 |
>
> - README.md:137 quotes footnote 7 as "about a percent". The paper says "well within a percent".
>
> **2. Independent references: no** (README.md:131–136).
> - Tr H² = 2^(N/2-4) Σ J² holds for every sample, so F(2,2) - 1 = 2/binomial(N,4) tests only the random couplings. It is an identity marked "matched".
> - For N mod 8 = 2 and 6 only one block is diagonalized (`src/sykx/spectrum.py`:89) and the factor 2 is put in by hand. The β = 0 plateau rows and "hold in every sample" (README.md:142) therefore do not test that degeneracy. The unit tests do, for single samples.
>
> **3. Units and signs: yes.** I built H from my own Kronecker-product Majorana operators.
> - With the same couplings, the saved levels at N = 10, 12 and 16 equal those of minus the paper's H within 7 × 10⁻¹⁵.
> - With 12 samples of my own at N = 18, the plateau of G is 0.00757 ± 0.00004 at β = 0 (saved: 0.007556) and 0.01206 at β = 5 (saved: 0.01216).
>
> **4. Rerun: yes.**
> - My own code gives the saved g, g_c and plateau at 30 points (N = 16, 18, 24, 26, 30) to about 6 digits, and the N = 20 energies.
> - My own saddle solver gives 0.511527, 1.031536 and 2.085136 for n = 0, 1, 3 at βJ = 1600 (saved: 0.511538, 1.031569, 2.085220).
> - `compare.py` and `ledger.py` reproduce comparison.csv and the README exactly.
>
> **5. Nothing hidden: no.**
> - **Eq. 44** (README.md:144, reproduction.yaml:42). The text stops at "6% at N = 22". For the same criterion (β = 5, tJ > 100), comparison.csv has 13.5% at N = 24 and 22% at N = 26. At β = 0 it has 1.7% and 3.8%, also not mentioned.
> - **Ramp exponent.** At β = 5 the only ledger row is N = 30, 0.84 ± 0.12 (README.md:70). The omitted rows are 0.744 ± 0.024 (N = 18), 0.819 ± 0.015 (N = 22) and 0.846 ± 0.038 (N = 26), which are 4 to 12 errors below 1.
> - **Eq. 62** (README.md:154). "Within 0.6%" and "1.6%" hold only for dt ≤ 2. In autocorrelation.csv the ratio at β = 0 is 0.82 at dt = 4 and negative from dt = 8. The paper requires small dt. The cause is the omitted term -⟨Z(4β)⟩: with it the ratio is 1.001 to 1.002 at β = 0 and 1.004 at β = 2.5, for dt ≤ 2.
> - **Two-point function** (README.md:149). "A ramp only for 2 and 6" disagrees with N = 20 (class 4). Averaged over 150 < tJ < 600, G is (5.0 ± 0.6) × 10⁻⁵ at β = 0 and (2.8 ± 0.4) × 10⁻⁴ at β = 5. The bump is visible in the figure.
> - Choices made after seeing the data are mostly disclosed. The threshold of 3 errors is not (question 6).
>
> **6. Verdicts: no.**
> - README.md:35 says that a different number of samples means "partial". The gap ratios and plateaus of g (README.md:40–59) have far fewer samples than the paper (6 instead of 914 at N = 30) but are "matched". The protocol also says partial.
> - README.md:35 says "agrees within its error". The rule is 3 errors, with 0.0001 added for gap ratios (`scripts/ledger.py`:77–78).
> - README.md:103 is "matched", but β = 0 was inferred. The protocol calls this inferred.
> - README.md:33 defines ± as leaving out groups of samples. The Eq. 44 rows use the scatter over times (`scripts/correlation_tests.py`:76). My sample errors at β = 5 are about 0.007 (N = 18), 0.009 (N = 22) and 0.075 (N = 26), against 0.0011, 0.0029 and 0.0079. "32.1 errors" is about 5, and "21.9 errors" about 7.
> - reproduction.yaml: `partial` is right overall. Lines 9–13 say that the formulas agree except Eqs. 113 and 23, which omits Eq. 44 at β = 5, Eq. 62 and the ramp of Fig. 7. The outcomes `reproduced` at lines 43, 71, 105 and 109 have the problems above.
>
> **7. Figures: no** (the N = 20 curve in `figures/figure8_9_two_point.png`, against README.md:149). The other PNG files show what the README says.
>
> **8. Tests: no** (`test/test_form_factor.py`:43 and 81). All 55 pass, and the references are independent. Of 16 deliberate errors, 12 were caught. Four in `src/sykx/form_factor.py` were missed:
> - d² replaced by d in `ramp_and_plateau` (line 123)
> - the number of blocks dropped (line 123)
> - the factor M/(M-1) dropped (line 84)
> - errors twice too large (line 91)
>
> The saved ramp data tend to 1 on the plateau, so line 123 is right as it stands.
>
> ## Required corrections
>
> 1. Give the v3 PDF equation numbers, or state that ar5iv differs and by how much.
> 2. Report N = 24 and 26 for Eq. 44 and the omitted ramp exponents, in the README and reproduction.yaml.
> 3. State dt ≤ 2 for Eq. 62 and that it fails at larger dt.
> 4. Report the N = 20 signal in G(t) and correct "only for 2 and 6".
> 5. Correct the definition of ±, and use sample errors in the Eq. 44 rows and verdicts.
> 6. State the 3-error rule. Mark rows with fewer samples as partial, the 0.0075 row as inferred, and F(2,2) as a consistency check. Say that the degeneracy is imposed for N mod 8 = 2 and 6.
> 7. Quote footnote 7 correctly.
> 8. Bring the coverage and outcomes in reproduction.yaml into line.
>
> ## Optional
>
> - Add tests for the four missed errors.
> - Mention the -⟨Z(4β)⟩ term.
> - README.md:143: with `std` as used (`scripts/reduce.py`:136), 6 samples give an expected mean square of 2.0, not 1.7.
> - Say that the extrapolated energy also fails at low T (0.0006 J too low at T = 0.02 J).
>
> ## Cannot tell
>
> - The drawn curves, and the β of the paper's ramp fit.
> - The v3 date (README.md:3).

What changed: all eight corrections and the four optional ones. The record and the library now use the equation numbers of the PDF. The degeneracy is tested on both full blocks (data/degeneracy.csv). The errors of single samples now divide by M - 1, which matters for N = 28 and 30.
