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

## Second audit, commit 31c0879

> # Second independent audit
>
> - **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), a separate session of the model that wrote the record. No person took part.
> - **Commit:** 31c08790287e1481612ccf66f82bec0e7d0276c6
> - **Paper:** v3 PDF text and ar5iv, read through a web reader that uses a small model, so quotations are second-hand.
> - **Verdict: pass with corrections.** The levels, form factors, correlators and saddle points are right. One number is wrong, some fit errors are far too small, and several disagreements in `data/` are missing or softened.
>
> Paths are relative to `benchmarks/syk-form-factor/`.
>
> ## Answers
>
> **1. Citations: no** (README.md:109 and the GOE/GSE rows 81, 83, 85, 87, 89, 91). Every other printed value and equation number I checked agrees.
> - c2 = -0.419 is in the main text of Section 4. Footnote 13 only gives its basis.
> - The GOE and GSE rows cite Eq. 42, which has only the GUE form. Mehta is named at line 186, not in the ledger.
>
> **2. Independent references: no** (README.md:135, 138). For N = 14 and 22 the odd block is built by time reversal (`src/sykx/form_factor.py`:138), so the zero plateau follows by construction, yet it is "matched". My code without that symmetry also gives zero at N = 14 (2e-30). The other references are independent or labeled.
>
> **3. Units and signs: yes.** I built H from Kronecker products, without the library's Hamiltonian.
> - For sample 0 at N = 14, 16, 18 and 20, the saved levels equal minus those of the paper's H within 1e-14.
> - With my own couplings at N = 12 and 14, g agrees at 42 points (β = 0, 1, 5), all within 2.3 errors.
>
> **4. Rerun: yes.**
>
> | Quantity | Mine | Saved |
> |---|---|---|
> | Gap ratio, N = 16 | 0.5302(7) | 0.53084(12) |
> | Plateau of G, N = 18, β = 0 | 0.007552(3) | 0.007556(1) |
> | G over 150 < tJ < 600, N = 20, β = 0 | 5.4(9)e-5 | 5.0(6)e-5 |
> | Same, β = 5 | 2.9(6)e-4 | 2.8(4)e-4 |
> | Saddles n = 0, 3, 5 at βJ = 200 | 0.54588, 2.36732, 3.54931 | 0.54589, 2.36741, 3.54947 |
>
> - The N = 20 signal is therefore real.
> - g, energy and entropy recomputed from the raw levels at N = 24 to 30 agree to about 7 digits.
> - `compare.py` and `ledger.py` reproduce the committed files exactly.
>
> **5. Nothing hidden: no.**
> - **Eq. 42** (README.md:7, 9, 186). "4% to 22% near the dip" depends on the cut tJ > 100, which is not explained. In the bin at tJ = 71, `ramp.csv` has 1.26(3), 1.62(5) and 1.89(15) at β = 5 for N = 22, 24 and 26. The dips are at 92, 124 and 122. At β = 0 the ratio is 1.06 at tJ = 71 (N = 24) and 1.32 at tJ = 40 (N = 26), so "within 4%" also needs the cut.
> - **Eq. 58** (README.md:11, 204). -⟨Z(4β)⟩ does not explain "the rest". At N = 16, β = 2.5, the remainder is 3.1 to 4.6 errors for dt ≥ 8 (`autocorrelation.csv`). A second term is missing: the variance of Z(2β) between samples. I find 0.239(2)% of the value at dt = 0, and the remainder is 0.18 to 0.25%. It vanishes at β = 0, as the data do.
> - **Fig. 7** (README.md:198). The exact g is about 4 times above Eq. 47 for 10 ≤ tJ ≤ 60 at N = 26, 28 and 30. The figure shows it, but the text and `comparison.csv` do not mention it. The paper calls the agreement reasonably good, apart from the ramp and plateau. It gives no β for this figure. β = 5 is our choice (`scripts/large_n_curves.py`:18) and is not disclosed.
> - **Ramp exponents at β = 1** (README.md:195) are omitted: 0.926(2), 0.930(6), 0.929(7) and 0.97(3) for N = 18, 22, 26 and 30.
> - **Eqs. 21 and 22** (README.md:221, 222). The ranges hold only at the ledger temperatures. On the saved grid for 0.1 ≤ T ≤ 0.3, Eq. 22 is off by up to 0.024 J (4.5 errors), and Eq. 21 by up to 3.5 errors. With equal weights the energy is 0.0006 to 0.0009 J below Eq. 21, which is not mentioned.
>
> **6. Verdicts: no.**
> - **Errors of fits** (README.md:40, 110–112, 118, 125–127). The parabolas in 1/N do not fit at low T. χ² per degree of freedom for energy and entropy is 20 and 76 at T = 0.02, 9 and 43 at T = 0.05, and 1.6 and 4.2 at T = 0.1. The quoted errors ignore this. The entropy fit already fails at T = 0.1, not only "below T = 0.05" (line 13).
> - **Definition of ±** (README.md:40). "Two rows are different" is wrong. The growth rates (103–106) use a 5% floor and are scaled by χ² (`scripts/compare.py`:104). For the plateau time at β = 5, χ² per degree of freedom is 28, which is not stated. Rows 168, 169 and 171 use the scatter over times.
> - **README.md:179** is "matched", but footnote 7 prints no N, β or sample number. The README's own rule makes it partial.
> - **reproduction.yaml:32** marks Fig. 2 as reproduced, although its curve was not read and its sample number is not printed.
> - The overall outcome, `partial`, is right.
>
> **7. Figures: no** (README.md:198, 199).
> - The slope in Fig. 7, as above.
> - "N = 12 has a peak of 0.008 at tJ = 73" is wrong. `two_point.nc` has 0.0128(3) at tJ = 93 for β = 0 and 0.0144(4) at tJ = 65 for β = 5. My run gives 0.0129(5) at tJ = 93.
> - The other PNG files agree with the text.
>
> **8. Tests: yes, with one gap.** All 59 pass, and they caught all 16 deliberate errors, including the four that the first audit found missing. A wrong coupling variance (N-1 for N) passes both files, because `test/test_spectrum.py`:84 takes the variance from the library. `test/test_sarosi_model.py` catches it.
>
> **First audit.** Its corrections were made, except that the definition of ± (its item 5) is still incomplete.
>
> ## Required corrections
>
> 1. Correct the N = 12 peak.
> 2. Give the Eq. 42 ratios below tJ = 100, or justify the cut, in README.md:7, 9, 186 and in reproduction.yaml.
> 3. Add the variance term for Eq. 58, or say that -⟨Z(4β)⟩ leaves up to 4.6 errors.
> 4. State the factor of 4 in the slope of Fig. 7, and that β = 5 is our choice.
> 5. Report χ² for the fits in N, enlarge or qualify the errors, and correct the definition of ±.
> 6. Add the β = 1 exponents. Correct the ranges for Eqs. 21 and 22, and give the equal-weight result for Eq. 21.
> 7. Correct the sources of c2 and of the GOE/GSE rows.
> 8. Mark row 179 partial and rows 135 and 138 as consistency checks. Separate Fig. 2 from Eqs. 30, 35 and 42 in reproduction.yaml.
>
> ## Optional
>
> - Test Tr H² against a typed number, so that a wrong variance fails here.
> - Give the plateau-time rate from the GUE sizes alone, 0.238(9), and the paper's theoretical 0.27.
> - Rows 79 and 80 say "minus 1" but give the paper's value as 1.
> - Say that the paper gives no β for its ramp fit.
> - Say that the gap-ratio verdicts add the reference error of 0.0001.
>
> ## Cannot tell
>
> - The drawn curves.
> - The gap ratios of arXiv:1212.5611, whose Table I I did not read. The record's own random matrices agree with them.
> - The cause of the N = 20 signal.

What changed: all eight corrections and the five optional ones. For Eq. 42 the record now gives the ratios at tJ = 71 next to those for tJ > 100. With both missing terms, Eq. 58 agrees within 2 errors at every point.

## Third audit, commit ebe6c1e

This audit covered the claims that changed after the second one.

> # Third independent audit
>
> - **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), a separate session of the model that wrote the record. No person took part.
> - **Commit:** ebe6c1e81d6c9c079bda590f91b75cacf6be2c42
> - **Paper:** v3 PDF, read through a web reader that uses a small model, so quotations are second-hand.
> - **Verdict: pass with corrections.** The numbers and the new Eq. 58 result are right. Some sentences and four verdict labels are not.
>
> Paths are relative to `benchmarks/syk-form-factor/`.
>
> ## Answers
>
> **1. Second audit's corrections: yes, all eight were made.** Two of them introduced new wording errors, listed under 2 and 4.
>
> **2. Numbers follow from `data/`: no** (README.md:14).
> - `compare.py` and `ledger.py` reproduce `comparison.csv` and the ledger exactly. I recomputed most of the prose numbers and compared the rest with the files by eye.
> - README.md:14 says the parabola does not fit the energies "below about T = 0.05 J". In `extrapolation.csv`, χ² per degree of freedom is already 9.0 at 0.05, 6.4 at 0.06, 4.4 at 0.07 and 3.1 at 0.08. The limit is about 0.08 J.
> - README.md:7 says the β = 0 ramp agrees "at our sizes, N = 10 to 30". `ramp.csv` covers only N = 16 to 26. My own check for tJ > 100 (up to 2250) gives at most 11% ± 8% at N = 28 and 13% ± 10% at N = 30. That is consistent, but does not show 4%.
>
> **3. Eq. 58: yes.** For distinct levels with random phases, each with degeneracy d, I get
>
> h = d²⟨|Z(2β, dt)|²⟩ − d³⟨Z(4β)⟩ + d² Var Z(2β).
>
> This is the README's formula, with the same factors. I tested it on raw levels with my own code and other random times:
>
> | Remainder over h(0) | Eq. 58 alone | with −⟨Z(4β)⟩ | with both terms |
> |---|---|---|---|
> | N = 16, β = 2.5, dt = 20, 50000 samples | −1.46% (27 errors) | +0.21% (3.9) | −0.03% (0.5) |
> | N = 16, β = 0, dt = 8, 50000 samples | −0.45% (12) | −0.06% (1.4) | −0.06% (1.4) |
> | N = 18, β = 2.5, dt = 20, samples 10000 to 19999 | −1.8% (16) | +0.11% (1.0) | −0.07% (0.6) |
>
> - The variance term is 0.24% of h(0) at N = 16, β = 2.5, and zero at β = 0.
> - Without the factors of d, N = 18 is off by 75% at dt = 0.
> - On samples 20000 to 39999 alone, N = 16 reaches 2.8 errors. With all 50000 samples it stays within 1.4.
>
> **4. Nothing hidden: no** (README.md:9, 228; reproduction.yaml:50).
> - `ramp.csv` has ratios of 2.18(3), 3.38(22) and 4.93(46) at tJ = 40, β = 5 for N = 22, 24 and 26. The record does not mention them.
> - The yaml introduces tJ = 71 as "closer to the dip". The dips are at 92, 124 and 122, so tJ = 71 lies before them. For N = 24 and 26 the bin at tJ = 127 is the one at the dip.
> - The opening is otherwise fair. But README.md:11 lists Eq. 58 as a disagreement because it holds "only for short time differences", and the paper itself restricts it to small dt.
>
> **5. Verdicts follow the rule: no** (README.md:104, 110, 111, 183; `scripts/ledger.py`:90).
> - These rows say only "the error is 3%", "5%", "15%" and "19%". The differences are 3.9, 12.9, 5.9 and 8.1 errors. The labels make the largest disagreements look like noise.
> - README.md:50 does not list an error above 3% as a reason for "partial".
> - `reproduction.yaml` is otherwise consistent with the ledger, and the outcome `partial` is right.
>
> **6. Citations: yes.** c2 is in the text of Section 4 ("we believe it should be"), with its basis in footnote 13. The GOE and GSE rows now name Mehta's book, which is reference [36]. I did not check the formulas against the book.
>
> All 59 tests pass.
>
> ## Required corrections
>
> 1. README.md:14: change the limit for the energies to about T = 0.08 J.
> 2. README.md:7: say that the ramp was tested for N = 16 to 26.
> 3. reproduction.yaml:50: write "before the dip". There and at README.md:228, say that the deviation keeps growing at earlier times, up to a ratio of 4.9 at tJ = 40.
> 4. `scripts/ledger.py`:90: give the difference in errors when it is above 3, also for rows with a large error. Add the case of a large error to README.md:50.
> 5. README.md:11: say that the paper claims Eq. 58 only for small dt.
>
> ## Optional
>
> - Add the ramp exponents at β = 1 and 5 to the opening list. README.md counts them among the differences.
> - The rise of the exponent with N (README.md:229) is 3.6 errors at β = 0 and 2.7 at β = 5, but only 1.1 at β = 1.
> - With the reference error that the README says it counts, the gap ratio at N = 22 is 2.7 errors high, not 3.0 (README.md:215, reproduction.yaml:27).
> - For the GOE and GSE rows, also cite footnote 21, which tells the reader to replace the ramp function and gives the factor d².
> - `gap_ratios.csv` starts at N = 16. My values for N = 10, 12 and 14 are 0.5994(4), 0.6743(2) and 0.5995(4), which support README.md:7.
>
> ## Cannot tell
>
> - The drawn curves.
> - The eight values of N behind Figs. 5 and 6, beyond the largest, 32.
> - The gap ratios printed in arXiv:1212.5611.

What changed: all five corrections and the optional ones. They concern sentences, labels and three more gap ratios, for N = 10, 12 and 14. No claim was added, so there was no further audit.
