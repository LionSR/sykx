# Audits

The reports are pasted as they were written, with the headings one level lower. Line numbers refer to the audited commit. The auditors are separate sessions of the model that wrote the record, so these audits do not count as independent reviews.

# First audit

## Audit of the syk-large-n record (arXiv:1604.07818v1)

**Commit audited:** `ff63e377fdaf3973cee85290f904818c3975bb1f`, branch `claude/syk-large-n`, path `benchmarks/syk-large-n/`.

**Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), a separate session that had not seen the work. It is the same model as the author, so under `PROTOCOL.md` this does not count as an independent review. No person took part.

### Summary

- **The numbers hold.** A solver written for this audit, which shares no code with `sykx`, gives the same energy, λ_L and α_G. Every table in `data/` that `compare.py` writes regenerates byte for byte from the saved runs.
- **No finding changes a printed-number comparison with the paper.** The overall outcome `partial` is right under `PROTOCOL.md`.
- **Several statements need correcting:**
  - The headline "Every printed number for q = 4 agrees" is contradicted by the ledger itself.
  - `matched` is used for rows that are not agreements within error.
  - The specific-heat fit contains a power of T that the data do not support. It causes nearly all of the 2.1e-4 difference reported for Eq. 5.181.
  - The note on the change of extrapolation tells only the favorable half, and its last clause is wrong as written.

### What I read

- **Record and code:** `README.md`, `reproduction.yaml`, all scripts and all CSV files. In `src/sykx`: `real_time.py`, `chaos.py`, `large_n.py`, `limits.py`, `conventions.py` and the first part of `four_point.py`. Also `NOTATION.md`, `CONTRIBUTING.md`, `test_real_time.py`, `test_chaos.py`, `reference.py`, both protocols, the last commits, the descriptions of pull requests #5 and #7, and Figures 9, 11, 13 and 16 as PNG.
- **Paper, PDF text:** offsets 0, 30000, 40000, 60000, 85000, 100000, 112000, 118000, 150000, 155000 and 160000.
- **Paper, ar5iv:** offsets 560000, 600000, 800000, 890000, 1200000 and 1300000.
- **arXiv:1812.08657:** Table I.
- **Limits of the reading:** the web reader paraphrases and garbles some formulas. The drawn curves could not be read, so I did not compare with them either.

### What I ran

All scripts were in a scratch directory, on a copy of the commit.

| Check | Result |
|---|---|
| Residuals in the five run tables (166 rows) | change < 1.0e-11; kernel eigenvalue − 1 ≤ 5.9e-13; ends of the grid ≤ 8.3e-13; energies of the two solvers within 3.9e-13 J |
| `compare.py` on the copy | all CSV files identical to the saved ones |
| Library from scratch, other grids: q = 4 at β𝒥 = 10 and 100, q = 6 and 20 at β𝒥 = 25 | λ_L within 1.3e-11 relative, energy within 1e-17 J |
| Own solver, q = 4, β𝒥 = 10, energy | −0.03977564545 J; saved −0.03977564545 J |
| Own solver, same point, λ_L from a kernel matrix in time with bisection, spacings 0.2 and 0.1 extrapolated | 0.316035 J; saved 0.3160352 J |
| Own solver, α_G, q = 4 and 6, β𝒥 = 50 to 400 | 0.1872458 and 0.1737596; saved 0.1872458 and 0.1737596 |
| −q k_c′(2) by numerical derivative of Eq. 3.73 | agrees with the closed form of Eq. 3.125 for q = 2.5, 4, 6 and 20 |
| N = 24, sample 0, own Hamiltonian from Pauli strings, dense diagonalization | all levels within 9e-8 J |
| N = 32, own matrix-free Hamiltonian, 60 Lanczos steps (not a full diagonalization) | extremes −1.4784 and 1.4763 J, still converging toward the saved −1.47868 and 1.47671 J; Tr H² agrees |
| `pairs` = 100, 200, 400 in `thermal_eigenvalue` at β𝒥 = 400 | 200 to 400 changes α_K by at most 1.2e-7 |
| `large_n.solve`, q = 8, β𝒥 = 400 | does not converge (change 0.079), as the README says |
| Tests of the two modules | 19 passed |
| The same tests with 8 deliberate errors, one at a time | every error made at least 2 tests fail |
| `reproduction.yaml` against its schema | valid |

One side effect: importing `sykx` once rewrote two git-ignored bytecode files in `src/sykx/__pycache__`. No tracked file changed.

### Answers

**1. Ledger rows cite the paper, and the paper values are what it prints: yes.** I confirmed 0.1872, 0.1737, 0.1522, 0.1336, 3.7735 (Section 3.3.2), 0.396 N/J, 4.28, 6.05, e^{0.33N}, e^{0.24N}, 0.3 J, "about one percent" and "roughly five percent". The equation numbers I checked are those of the PDF. The paper does not print 0.23242; it is Eq. 2.33 evaluated, and the README says "a formula".

**2. References independent, consistency checks labelled: no, for the labels.** The printed numbers are independent of the runs. In README.md:43 and 46 both sides come from our runs. They are different quantities, so they test the relations of the paper, but the verdict says `matched`. The section on Figure 12 does say "Both sides are ours".

**3. Units and conventions: yes.** The energy factor is 1. The caption of Fig. 11 says that its axis is β𝒥, and Figs. 15 and 16 are at plain βJ. 4.28 goes with 𝒥 and 6.05 with J. c = 4π²α_S N/𝒥 gives 0.396 N/J.

**4. Rerun matches: yes.** See the table above.

**5. Nothing hidden, choices disclosed: no, for two disclosures.** I found no dropped run that disagrees. The README discloses the bug in the first spectra, the failure of the imaginary-time solver for q ≥ 8 and the change of extrapolation. But README.md:141 is one-sided and partly wrong (finding 4), and README.md:180 does not say that the copied table is a subset (finding 6). I cannot verify "We chose the bands before we saw the result"; no dated record shows it.

**6. Verdicts and outcome: no, for some verdicts.** The overall `partial` follows `PROTOCOL.md`, and README and `reproduction.yaml` agree on it. The verdicts in README.md:34, 49, 54 and 56 do not meet the definition of `matched` in `protocol.yml`. That file also reserves `partial` for a missing or reduced calculation, while README.md:14 says that the calculation is complete. The README should name the protocol it uses.

**7. README numbers match `data/`: no, for three details.** These are README.md:110 (finding 7), README.md:43 (finding 8) and the last clause on digits in README.md:141 (finding 4). Every other table entry and number that I compared agrees.

**8. Stored convergence criterion: yes for every solution, cannot tell for one parameter.** The cutoff `pairs=200` of the imaginary-time kernel has no stored test (`large_n_runs.py:76`). My test shows that its effect is negligible.

**9. Tests independent and able to fail, docstrings correct: yes for the tests, no for one docstring.** The tests use quadrature, the exact q = 2 solution, a separate solver, printed numbers and a matrix in time. `chaos.py:106` cites the wrong equation (finding 13).

### Findings, by severity

**1. Medium. The headline claims more than the ledger. Changes a claim.**
README.md:9 says "Every printed number for q = 4 agrees". README.md:52 marks e^{0.24N} as partial: 0.246 ± 0.004, and 0.275 for the next band. `reproduction.yaml:9-11` repeats "The printed numbers ... agree".
*Fix:* name the numbers that agree (α_G, c, the slope of λ_L and the exponent at the center), and mention the edge exponent.

**2. Medium. `matched` is used for truncated formulas and for self-consistency. Changes the verdict of five rows.**
README.md:49, 54 and 56 compare the full solution with first-order formulas. The differences reach +0.139 in λ_Lβ/2π and +8.2% in G_R. They have the size expected of the next order, but they are not agreement within error. README.md:43 and 46 compare two of our own results.
*Fix:* use "consistent, difference of the expected order" and "consistency check".

**3. Medium. The fit of the specific heat has a wrong power. Weakens a stated precision.**
`compare.py:91` fits E(T) with the powers 2, 3 and h₁. The data do not support a T^{h₁} term:
- With five parameters each, powers (2, 3, 4, 5) fit all nine points 6 to 14 times better than (2, 3, h₁, 4), for each of the q = 3, 4, 6, 10 and 20 that I tried.
- With (2, 3, 4), c agrees with Eqs. 4.173 and 5.181 within 5e-6 at all 12 values of q. The README reports up to 2.1e-4 (README.md:10, 43 and 101).

A likely reason is that a conformal operator has no thermal average, so it does not enter the energy at first order. It does enter G, where h₁ − 2 is right. For q = 4, c becomes 0.396017 instead of 0.396020. The agreement with 0.396 stays.
*Fix:* use integer powers for the energy, check the entropy fits (`compare.py:96-97`) in the same way, and update Figure 12 and its table. Record that this choice was made after the audit.

**4. Medium. The disclosure on the extrapolation is one-sided. Changes a claim.**
README.md:141 says that with h₁ the agreement between α_G and the chaos exponent improved from 1e-4 to 1e-5 at q = 20, "and no printed digit above changed". I repeated the fits with powers 1, 2, 3:
- The improvement at q = 20 is real: 9e-5 to 8e-6.
- At small q it got worse: 2e-5 to 1.2e-4 at q = 2.5, and 6e-7 to 3.1e-5 at q = 3.
- Digits in the README do change: α_G = 0.187244 instead of 0.187246 for q = 4, and 0.173757 instead of 0.173760 for q = 6. Only the digits that the paper prints stay the same.

The first version is not saved, so I assumed its powers.
*Fix:* give both results for all q, and write "no digit printed in the paper changes".

**5. Low to medium. α_G at q = 6 has no stated rule for a match.**
Our 0.1737596 is outside the rounding interval of 0.1737 (0.17365 to 0.17375) by 1e-5, far more than our error. My solver confirms our value. The README discloses this well, but README.md:34 says `matched to three digits` and `reproduction.yaml:21-25` says `reproduced`.
*Fix:* state a tolerance, such as one unit in the last printed digit, or make q = 6 a separate claim.

**6. Low. An undisclosed subset.**
README.md:180 says that `size_growth_pr3.csv` is copied from pull request #3. It has only q = 4 at β𝒥 = 4, 8 and 16. The source also has q = 4 at 0, 1 and 2, and other q. The omission does not flatter the result: with my own λ_L, the fits at β𝒥 = 1 and 2 agree within 0.03%, better than those shown.
*Fix:* say which rows were taken and why, or add the two temperatures.

**7. Low. Wrong upper edge.** README.md:110 says that all levels are below 1.476 J. The highest level is 1.47671 J (`level_counts.csv`, N = 32).
*Fix:* write 1.477 J.

**8. Low. Wrong sign.** README.md:43 gives "relative −0 to +2.1e-4". All 12 differences in `figure12.csv` are positive, and the smallest is +1.8e-6.

**9. Low. The meaning and size of ±.**
- README.md:29 defines ± as the extrapolation error in 1/(β𝒥). For the level counts (README.md:51-52) it is a statistical error, from the scatter at N = 24. Only a docstring says so.
- The error of α_G is somewhat too small. The next expected power is h₁ − 1, not 3. Adding it shifts α_G by up to 1.6 times the stated error.
- For S₀ at q = 4 the difference of −1.5e-8 is three times the error in `figure12.csv`, and at q = 6 it is 15 times. The offset is nearly the same for every q, which suggests the grid error of `large_n.solve`.
- 0.187246 ± 0.00000004 shows fewer digits than its error.

**10. Low. The audit was announced before it existed.** README.md:16 says that the record was audited and links to `audit.md`, which is not in this commit.
*Fix:* add the report in the same commit as the sentence, and list the audit under `ai` in `reproduction.yaml`.

**11. Low. Methods and code differ.** README.md:141 says that the errors come from adding the power 3. For the energy, `compare.py:91-93` adds T⁴, which is relative power 2.

**12. Low. Evidence not stored.** The convergence in `pairs` and the failed imaginary-time runs for q ≥ 8 have no row in `data/`.
*Fix:* add a few rows to `convergence.csv`.

**13. Low. Wrong equation in a docstring.** `src/sykx/chaos.py:106` cites Eq. 3.125 for k(2, n) = 1 − α_K|n|/(β𝒥). That is Eq. 3.124; Eq. 3.125 defines α_K.

**14. Low. A loose test.** `test_quadrature_in_time` (`test/test_chaos.py:60`) is the only test of λ_L at finite coupling by another method, and its tolerance is 2%. An error of 0.7% in the rung factor passed it, although other tests caught it.
*Fix:* use two spacings and extrapolate. In my check this gave agreement within about 3e-7 relative.

**15. Low. Ranges left out.** The table at README.md:124-131 omits three kinds of rows that are in `figures15_16_summary.csv`: G closer to the ends (−3.1% and −1.0% with the correction), G_R from 0 to 2 (−85%) and G_lr from 2 to 6 (+0.6%).
*Fix:* say that the table is a selection.

**16. Low. The main README is out of date.** The module table (`README.md:53-58` at the root) lacks `real_time` and `chaos`, and line 29 still lists this paper as one to do.

### Still open

- The curves drawn in Figs. 9, 11, 12, 13, 15 and 16 have not been compared by anyone. The task in `mission.yaml` asks for every numerical figure for q = 4 to be compared, so it is not finished.
- The exponent at the edge depends on where the paper put its band, which it does not say.

Model: Claude Opus 5.6 (`claude-opus-5-6`)

# What changed after the first audit

By the author of the record, by finding:

1. The headline names the numbers that agree, and the exponent at the edge as partial.
2. The ledger defines its verdicts. Comparisons with first-order formulas are now "consistent", and those between two of our results "consistency check".
3. The energy is fitted with integer powers only. The entropy, too.
4. The README shows the results of all three choices of powers, and says when and why they changed. G, the kernel and the chaos exponent now have the powers 1, h₁ − 2, 2 and h₁ − 1.
5. "Matched" allows one unit of the last printed digit, and q = 6 is a claim of its own in `reproduction.yaml`.
6. The table copied from #3 now has every temperature above zero for q = 4, and the README says so.
7. and 8. Corrected.
9. The README says what ± means in each case. The error of the extrapolation now comes from the next power, 3. The rest in S₀ at q = 4 is the grid error of the entropy, enlarged by the extrapolation (`data/entropy_grid.csv`).
10. This file is in the same commit as the sentence.
11. Corrected.
12. `data/kernel_cutoff.csv` and `data/imaginary_time_convergence.csv` are new.
13. Corrected.
14. The test uses two spacings and has a tolerance of 1e-6.
15. The README says that the table is a selection and names the rest.
16. The README of the repository is left to the maintainer, because the task allows no change to it. The pull request lists what to add.

# Second audit

## Second audit of the syk-large-n record (arXiv:1604.07818v1)

**Commit audited:** `7cdc678340704786dd321db622c68f0040e614a7`, branch `claude/syk-large-n`.

**Scope:** the changes since `ff63e37` in `benchmarks/syk-large-n/`, `src/sykx/chaos.py` and `test/test_chaos.py`.

**Auditor:** Claude Opus 5.6 (`claude-opus-5-6`), the same session as the first audit and the same model as the author. I proposed several of the changes that I check here, the integer powers and a tolerance of one digit among them. This is not an independent review.

### Summary

- **All four medium findings of the first audit are resolved or nearly so.** Of the 16 findings, 13 are resolved, 2 partly, and 1 is not.
- **All numbers I compared in `README.md` and `reproduction.yaml` match `data/`**, and the tables regenerate byte for byte.
- **The new powers are right.** New points at stronger coupling confirm the extrapolated values.
- **No remaining finding changes a comparison with a printed number.** Two findings change a claim about the record itself: where the "first version" results come from, and the size of some stated errors.

### What I ran

Everything ran in a scratch directory on a copy of the commit. No file in the repository changed.

| Check | Result |
|---|---|
| `compare.py` on the copy | all files in `data/` identical |
| Run tables against the cached runs (168 rows) | identical |
| `figures.py` on the copy | all six PNG files identical |
| `size_growth_pr3.csv` against its source at 7bd599b | exactly the rows with q = 4 and β > 0 |
| Tests of the two modules | 19 passed |
| `test_quadrature_in_time` with a rung factor wrong by 0.7% | fails now; it passed before |
| First report in `audit.md` | identical to the author's copy of my report, apart from heading levels |
| **New point from scratch:** q = 8, β𝒥 = 25, own solver without `sykx` | E = −0.0037232333986 J, saved −0.0037232333994 J; λ_L = 0.05668776308 J, saved 0.05668776443 J (2.4e-8 relative) |
| New points at β𝒥 = 566 and 800, and those from 71 to 400 again, for q = 2.5, 4, 6 and 10, iterated to a change of 2e-14 instead of 1e-11 | see finding 2 |
| Grid error of the entropy at q = 4, carried through the extrapolation | −1.0e-8 of the −1.2e-8 in S₀ |

Two attempts failed first. My solver reached a wrong solution at q = 8 until I started it from a decaying function. New points with the default tolerance were too noisy to use, and those for q = 20 did not finish in time.

### 1. The 16 findings

| Finding | Status | Evidence |
|---|---|---|
| 1. Headline | resolved | README.md:9 names the numbers; the edge exponent is given as partial |
| 2. Use of `matched` | resolved, with gaps in the definitions | README.md:32-34; finding 4 below |
| 3. Power T^{h₁} in the energy | resolved | `compare.py:105`; Eq. 5.181 now holds within 2.3e-6 instead of 2.1e-4 |
| 4. One-sided disclosure | partly | all choices are shown, good and bad; the origin of the "first version" is not stated (finding 1 below) |
| 5. α_G at q = 6 | resolved | a rule and a separate claim; see finding 3 below |
| 6. Undisclosed subset | resolved | data and README agree |
| 7. Upper edge | resolved | 1.477 J |
| 8. Sign | resolved | −2.3e-6 to +1.0e-6 |
| 9. Meaning and size of ± | partly | the meaning is clear; some errors are still too small (finding 2 below) |
| 10. `audit.md` missing | resolved | |
| 11. Methods and code differ | resolved | |
| 12. Evidence not stored | resolved | `kernel_cutoff.csv`, `imaginary_time_convergence.csv` |
| 13. Docstring | resolved | cites Eq. 3.124 |
| 14. Loose test | resolved | tolerance 1e-6, two spacings |
| 15. Ranges left out | resolved | the README says that the table is a selection |
| 16. Main README | not resolved | see finding 5 below |

### 2. The new fits

**The reason is right.** A conformal operator other than the identity has no average in the thermal state, so the first irrelevant operator enters E and S only at second order. It enters G at first order. The powers 1, h₁ − 2, 2 and h₁ − 1 are then all those below 3.

**The choices are reported fairly.** The README says that the powers changed twice after results were seen. The table also shows where the first version did better, at q = 2.5 and 3. "No digit that the paper prints depends on the choice" is true. The one problem is the origin of the first version (finding 1).

**The errors are mostly plausible.** With points up to β𝒥 = 800 the difference in Eq. 3.166 at q = 2.5 falls from 3.2e-5 to 2.3e-6. It was an error of the extrapolation, as the stated error said. Some other errors are too small (finding 2).

### 3. Numbers against the data

**Yes.** I checked the ledger, every table, the prose and `reproduction.yaml`.

### 4. The rules for the verdicts

**Sound in substance, with gaps.** They separate a match with the paper from a comparison with a first-order formula and from a test between two of our results. The verdict on the edge exponent is stricter than the rule requires, for a stated reason. The gaps are in findings 3 and 4. README and `reproduction.yaml` agree on the outcome and on every number, and differ in the word for Fig. 11, left.

### 5. Rerun

**Yes, it matches.** See the q = 8 point above.

### 6. Findings, by severity

**1. Low to medium. The "first version" is a reconstruction. Changes a claim about the record.**
README.md:149 and `extrapolation_choices.csv` present its results as those of an earlier version. No commit contains it: every version of `compare.py` that I found, including ac6d889 and unreachable commits, already has h₁ − 2 and T^{h₁}. Its rows are computed now (`compare.py:169`), and its energy fit is the same as in the final version, (2, 3, 4, 5). So the row "c, first version" at README.md:156 differs from the final row only through α_G. I cannot tell which powers the first version used for the energy.
*Fix:* say that the rows were recomputed with integer powers and that the original output was not kept.

**2. Low to medium. Some stated errors are too small. Changes the ± of two ledger rows.**

| Quantity | Stated | With tighter convergence and points up to β𝒥 = 800 |
|---|---|---|
| α_G, q = 10 (README.md:41) | 0.1336041 ± 0.0000001; 1.2e-8 in `figure9.csv` | 0.1336038 |
| c, q = 4 (README.md:46) | 0.3960169 ± 0.0000001 | 0.3960168 |
| α_G, q = 2.5 (`figure9.csv`) | 0.11992909 ± 0.00000001 | 0.11992913 |

- α_G for q = 4 and 6, and the slope of λ_L for q = 2.5, 4 and 10, stay within their errors. The slope for q = 6 moves by 1.2 times its error.
- The change between two fits is sometimes small by accident: `figure9.csv` gives 6.6e-10 for q = 12.
- For q = 4 the tolerance of the iteration, 1e-11, matters. It alone moves c by 1.4e-7, more than the stated error, because the extrapolation enlarges it.
- For q = 4 to 6 the two values of c, from the energy and from the entropy, differ by about twice the stated error.

*Fix:* state ± as an estimate that can be too small by a factor of a few, quote at least 5e-7 for α_G, or converge the runs further.

**3. Low. The tolerance was chosen after the comparison.** README.md:32 allows one unit of the last printed digit. Every other printed number with verdict `matched` agrees within half a unit, so only q = 6 needs this. The README is open about the digit, but not about when the rule was made.
*Fix:* add one sentence.

**4. Low. The definitions do not cover three rows.**
- README.md:42 and 43 (Padé formula, α_K) test statements such as "within about 1%". They are neither a printed digit nor a formula tested within our errors.
- README.md:52 (Fig. 11, left) is "consistent", which is defined for formulas of first order at strong coupling. Its formula is the limit of large q. `reproduction.yaml:50` calls the same comparison `reproduced`.

*Fix:* extend the definitions to approximate statements of the paper and to the limit of large q.

**5. Low. The main README is still out of date, and the reason given is not yet true.** `audit.md:163` says that the pull request lists what to add. When I checked, the description of #5 was still the one of the first commit.
*Fix:* update the description.

**6. Low. Not every route covers every q.** README.md:10 lists four routes to α_G and then says "For every q from 3 to 20 the values agree". The kernel in imaginary time was used only for q = 3 to 6.

**7. Low. A verdict without its yardstick.** README.md:59 calls Fig. 15 consistent because the difference is 19 times smaller at 5 times the coupling. It does not say what is expected. A term of second order gives 25.

**8. Low. The list of open checks is incomplete.** README.md:183 leaves out Fig. 13. It also does not say that the condition in `mission.yaml`, every numerical figure for q = 4 compared, is not met yet.

**9. Low. The next power of the energy.** For q ≥ 8 it is 2h₁ − 1 (5.4 to 5.9), from the irrelevant operator at second order, and not 6 (`compare.py:105`). At q = 20 this raises the estimated error of c from 7.6e-7 to 1.0e-6. No quoted digit changes.

### Still open

- Nobody has compared the drawn curves of Figs. 9, 11, 12, 13, 15 and 16. The outcome `partial` is right.
- The position of the band at the edge is unknown.
- No person and no other model has reviewed the record.

Model: Claude Opus 5.6 (`claude-opus-5-6`)

# What changed after the second audit

By the author of the record, by finding. These changes weaken or explain statements and change no result, so there was no third audit.

1. The README says that the output of the first version was not committed and that its rows are computed again. Its powers were 1, 2, 3 for G and 2, 3, 4, 5 for the energy.
2. The ledger gives larger errors, and the README says why the ones in the tables can be too small. The tables keep the change between two fits.
3. and 4. The definitions of the verdicts say when the tolerance was chosen, and cover approximate statements and the limit of large q.
5. The description of the pull request lists what to add to the README of the repository.
6., 7. and 8. Corrected.
9. The error of c uses the power 2h₁ − 1 where it is below 6.
