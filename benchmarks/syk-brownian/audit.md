# Audits

Each audit was made by a separate session that had not seen the work. It was given the paper, the branch, this folder and a list of checks, and it could not edit any file. The reports are pasted as they came.

## First audit, commit 9320369

> # Independent audit: Brownian SYK, arXiv:1908.00775v2
>
> - **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), the model named as the record's author, in a separate session.
> - **Commit:** 9320369.
> - **Verdict: pass with corrections.** The calculation is right. The corrections concern statements and verdicts.
> - **Limit:** I also read the paper through a web reader, so I could not see the drawn curves.
>
> ## Answers
>
> 1. **Citations: yes.** Eqs. 1–3, 50, 56, 59, 60, 64–74, 80, 88–93, A1, A8, A9 and A13, the captions, 1.53 ± 0.04, N ≳ 800, and Eqs. 66 and 70 of 1511.04021 say what the ledger states. The "Paper" values 2.93–4.49 (Fig. 10) are not printed. They are 3 ln(N)/4, evaluated.
>
> 2. **Independence: no**, for these rows:
>    - Fig. 8(b), S_AD at t = 0, is fixed by the initial state. The exchange of ℓ̄ and N − ℓ̄ compares the code with itself. Both are consistency checks.
>    - Fig. 5(c) has a hard-coded "matched" (`analyze.py:98`).
>    - Tolerances were set "after a first look at the data" (`analyze.py:57`). README.md does not say so.
>
> 3. **Units and conventions: yes.** I averaged four replicas at N = 8 for q = 4 and q = 2, with dense operators, {ψ,ψ} = 2δ, variance 1/N^(q−1) and no permutation symmetry. F_xx, F_xy, S_AC and S_AD agree with a chain I wrote myself to about 1e-15.
>
> 4. **Rerun: yes.** F_xx and F_xy at N = 1000 (241 times) match the saved data to 6e-16. The entropies at N = 200, ℓ̄ = 50 match to 5e-14. My own chain gives the same values, for example F_xy(5) = −0.6475898103 and S_AD(2) = 62.780297. `analyze.py` reproduces the ledger unchanged.
>
> 5. **Nothing hidden: no.**
>    - **Fig. 10.** The discrepancy is real: my code gives minima at 1.9, 1.6 and 1.5 for N = 50, 100 and 200. But `data/paper_average.csv` also has N = 20, where the minimum is at t = 3.2, *later* than t* = 2.25. README.md:76 names N = 20 but gives only the N = 40 minimum.
>    - **Decay time.** "1.520 to 1.543" holds for six chosen windows, all starting at t ≥ 10. At N = 10^5 the same fit gives 1.592 for 5–15, 1.469 for 8–16 and 1.487 for 10–15, all outside ± 0.04.
>    - **Costs.** "The most expensive ones" omits the averages over regions: 5467 s including repeats, the largest item in `costs.csv`.
>    - The caption-order statements are correct. The other prose numbers I recomputed agree.
>
> 6. **Verdicts: no**, for the rows in answer 2. The others are fair. "Matched" for Eqs. 74 and A13 is supported: extrapolating in 1/N leaves 3e-5 and 0.002. "Discrepancy" for Fig. 10 is acceptable, but it concerns one sentence, which says "appears to be decreasing". The paper's own caption order agrees with the data.
>
> 7. **Figures: no**, for one part. I viewed all except Fig. 11, and they show what is stated. The choices of N, times and labels are marked. The fit windows for Eq. 69 and all tolerances are not marked as the authors' choices.
>
> 8. **Tests: yes.** They compare with sampled couplings, sampled Haar unitaries, closed forms and limits. All 15 pass. I introduced six errors (rate, coupling variance, sign, S_AD region, Haar formula, scaling function), and each made at least two tests fail.
>
> **`brownian.py`:** I found no mathematical error. I rederived the rate 4/N^(q−1), the N/12 estimate, the Haar formula and the K₀ scaling function.
>
> ## Required corrections
>
> 1. README.md:76: give the N = 20 result, and limit "well before the scrambling time" to N ≥ 40 (README.md:7 and `reproduction.yaml`).
> 2. State in README.md that tolerances were set after seeing the data, and that the windows for Eqs. 69 and 73 are the authors' choice. Add the τ values for earlier windows.
> 3. Label the two identities in answer 2 as consistency checks.
> 4. Replace the hard-coded Fig. 5(c) verdict with a criterion, and give the smaller sizes: the difference at t* is 0.21 for N = 100.
> 5. README.md:7: "Every number and closed formula" is too broad. Eqs. A6, A7 and A12 are not in the ledger. I checked them at small N and they hold. Add them or narrow the sentence.
> 6. README.md:89: the paper gives two reasons for N ≈ 400, precision and the quadratic growth of the space. Name both.
> 7. Add the averages over regions to the cost table.
>
> ## Optional
>
> 1. Test Eq. 69 without a window: N(1+F_xy)e^(−4t/3)/(1−e^(−2t)) is 1.9998 at t = 2 for N = 10^6.
> 2. README.md:92: 8e-5 is mostly interpolation error. At the saved times the distance is 6e-6.
> 3. README.md:93: `otoc_late` uses implicit steps at N = 10^3 and 10^4 too (`run.py:78`).
> 4. Mark the Fig. 10 "Paper" values as evaluated from 3 ln(N)/4.

What changed: all seven corrections and the four optional ones. For Fig. 5(c) we tried a criterion, a difference below 0.02 from t = 7. N = 100 misses it by 0.002. The paper gives no threshold, so the row is now partial and shows the numbers. The fit for the decay time is now partial too, because its window is our choice. Eqs. A6, A7 and A12 are new rows.

## Second audit, commit 3714be3

> # Second audit: Brownian SYK, arXiv:1908.00775v2
>
> - **Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), the same model as the record's author.
> - **Commit:** 3714be3.
> - **Verdict: pass with corrections.** The calculations are right. Some statements are not.
> - **Limit:** I read the papers through a web reader and could not see the drawn curves.
>
> ## Answers
>
> 1. **Citations: yes.** The papers state what the rows cite.
> 2. **Independence: no**, for Eq. A12. Its "paper" value is computed from the library's own F_xx and F_xy (`paper_method.py:230-232`). This is an unlabelled identity.
> 3. **Units: yes.** A dense two-copy average at N = 4, with {ψ,ψ} = 2δ, variance 1/N^(q−1) and no permutation symmetry, gives the saved correlators for q = 2 (Eqs. A6, A7) and q = 4 within 4e-15.
> 4. **Rerun: yes.** I wrote a separate chain.
>    - F_xy at N = 10^5, t ≤ 3, agrees to 4e-13.
>    - The average S_AD agrees to 7e-14, with minima at t = 3.2, 2.1, 1.9 and 1.6 for N = 20, 40, 50 and 100. This confirms the discrepancy.
>    - Eq. 69 without a fit: the largest deviation from 2 is −0.022 at N = 10^4 and −0.0023 at 10^5. The saved value at 10^6 is −0.00023.
> 5. **Nothing hidden: no.** No disagreement was dropped, but README.md:28, 72 and 78 are wrong (corrections 1 to 3). The other prose numbers I recomputed agree.
> 6. **Verdicts: no**, for Eq. A12 ("matched" against a local value) and Fig. 13(a) (correction 5). `discrepancy` is the right outcome for the paper.
> 7. **Choices: no**, for the factor in correction 3. Others are marked.
> 8. **First audit: yes.** All its corrections were made. Errors 1, 3 and 4 are in text and rows added then.
>
> ## Required corrections
>
> 1. README.md:72 and `analyze.py:114` say that the paper gives no time for Fig. 5(c). Its caption says that the curves coincide after the scrambling time. N = 200 also misses the 0.02 criterion (0.0202 at t = 7).
> 2. README.md:78: "far below the Haar average" fails for small regions. At N = 200, t = 15, S_AC is 0.688 against 0.693 for ℓ̄ = 1. Limit it to finite ℓ̄/N, as the paper does.
> 3. README.md:28: the row without a fit has a window, 0.5 ≤ t ≤ 2. Say that the factor 1 − e^(−2t) is not in the paper. Without it the value runs from 1.26 to 1.96.
> 4. Label Eq. A12 a consistency check in the ledger and `reproduction.yaml:44-47`.
> 5. README.md:62: the text says that the q = 2 entropies do not reach the Haar values at finite ℓ̄/N. Cite this and give a verdict.
>
> ## Optional
>
> README.md:80: I₃ also rises from t = 0.4 to 1 for ℓ̄ ≤ 10.

What changed: all five corrections and the optional one.

## Check of the corrections, commit db221e7

> ### Check of the corrections, commit db221e7
>
> By the second auditor, Claude Opus 5.6 (`claude-opus-5-6`).
>
> - **Corrections: yes.** All five and the optional one are made, and their numbers agree with the saved data.
> - **Quotation: yes.** The report is quoted without change.
> - **Rerun: yes.** `analyze.py` reproduces the ledger, and `reproduction.yaml` passes its schema.
> - **New errors: none found.**
> - **Verdicts: no**, for one part. README.md:66 still marks Eq. A12 `matched`, while `reproduction.yaml` says `partial`. The protocol says that repeating a formula is "a consistency check, not a match". The same holds for README.md:47 and 52, which were there before. My report should have said so.
>
> **Required:** in these three rows, replace `matched` with a verdict such as `consistency check`.
>
> **Optional:** README.md:62 should state the criterion behind its new verdict: a ratio below 0.9 for every ℓ̄ ≥ 20, tested only at N = 200. At ℓ̄ = 10 the ratio is 0.931.

What changed: the three rows now say "not tested (consistency check)", and the row for Fig. 13(a) states its criterion. No data or other claim changed after this check.

## Later change to the library, not audited

The automatic Codex review of the pull request found that `renyi2` gave an infinite S_AD for a region with more than about 1070 fermions, because 2^-|A| is below the smallest double. No saved result was affected: the scripts had already passed the smaller region. `renyi2` now takes the smaller of the region and its complement, and refuses more than 1000 fermions. The row on the exchange of ℓ̄ and N - ℓ̄ was computed again with `SizeChain` for the larger region. It changed by less than 1e-13, and the ledger did not change.
