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
