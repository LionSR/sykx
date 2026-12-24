# Reproductions

Each folder here repeats the calculations of one paper, one task of [mission.yaml](../mission.yaml). This page says how a reproduction is done, how it is checked, and which files it has. It follows the [protocol of gaussianx](https://sirui-lu.com/gaussianx/benchmarks/protocol/) and the [mission protocol](https://github.com/LionSR/physics-missions/blob/main/PROTOCOL.md).

To start, copy [_template/](_template/) to `benchmarks/<task-id>/`. Open runs and checks are in [queue.yml](queue.yml).

## Principles

1. **Traceable claims.** Tie each comparison to an equation, a figure, a table or a printed number of a stated version of the paper.
2. **Independent references.** Compare with published values, an exact solution or a different method. Two evaluations of one formula are a consistency check, not a match.
3. **Comparisons that can fail.** Never build a reference from the run that it tests. Never change a tolerance or a setting to make a comparison agree. For a check of an identity, include an input for which it must fail.
4. **Fixed baselines.** Keep the settings of the paper as the baseline. Give the reason for any other choice and record both results.
5. **Complete results.** Give units, errors, convergence and changed settings. Keep the runs that disagree or did not converge, and say so next to the number.

## Scope, before computing

- Name the version of the paper. List its figures, tables and printed numbers, and say which ones you calculate and which you leave out.
- Separate the curves that the authors calculated from those that they show for comparison. The first are targets. The second can be read from their source.
- Write down the Hamiltonian with its equation number and the conversion to the library ([NOTATION.md](../NOTATION.md)). Two results are comparable only if state, temperature, size and observable agree.
- Fix the parameters, the points, the stopping rule and the error measure before you look at the agreement. If a choice came from the results, say so.
- Time a small case, estimate the full run and set a stopping point. Runs that need more than the machine has go to [queue.yml](queue.yml).

## Verdict of each claim

| Verdict in the ledger | When to use it | `outcome` in reproduction.yaml |
| --- | --- | --- |
| matched | A converged independent calculation at the stated settings agrees within the numerical error and the precision of the printed value. | `reproduced` |
| partial | The system, the sample or the range is smaller than in the paper, a setting is guessed, or a curve exists only as a drawing. Give both settings. | `partial` |
| discrepancy | The calculation differs by more than the errors. | `discrepancy` |
| not tested | No calculation, or only a consistency check. | `failed` if it was tried, otherwise leave the claim out |

- Differences are **ours minus paper**, with their sign. A difference without the size of the printed value or an error says nothing.
- If only the error of the paper is published, show it. Never compute a reference value from a published error and our own result.
- A definition has no verdict. Name the test that uses it.
- A formula that is wrong as printed gets a test marked `xfail(strict=True)` with the reason, next to the test of the corrected formula.

**The paper as a whole** (`outcome` of the reproduction) is `discrepancy` if any claim differs, `reproduced` if every claim matches, `failed` if none could be tested, and `partial` otherwise. Judge each paper on its own. A missing audit does not change the outcome.

A discrepancy alone does not mean that the paper is wrong. Say what else could explain it and what check would settle it. Rate its effect on the claims of the paper separately from the strength of the evidence. Before anyone reports an error in public, there is a second independent calculation and the authors have been asked.

## Files

```
benchmarks/<task-id>/
  README.md            the record
  reproduction.yaml    the same in the format of the mission protocol
  audit.md             the report of the auditor, unchanged, and the commit it audited
  *.py or scripts/     what produced the data and the figures
  data/                CSV and NetCDF, each file under 10 MB
  figures/             PNG for the page and PDF for print
```

**README.md** has these parts, in this order:

1. What the paper computes, with its title and version, and the result in a few sentences.
2. Model: the Hamiltonian with its equation number, and the conversion to the library.
3. Results by figure or table.
4. **Ledger**: target | value in the paper and where it is printed | our value | difference, ours minus paper | settings | verdict. For lecture notes, where the targets are formulas: equation | formula | test | reference | difference | verdict. A script writes the table from the data.
5. Differences from the paper, and what could not be compared.
6. Methods, with the convergence of each run.
7. Cost.
8. How to run it again. Finished points are skipped, and one fast point can be computed from scratch.
9. Open checks. The same entries go to [queue.yml](queue.yml).

**reproduction.yaml** follows the [schema](https://github.com/LionSR/physics-missions/blob/main/schema/reproduction.schema.json). Paths in `evidence` start at the root of the repository. `python scripts/check_records.py` checks the fields, the outcomes, the tasks and the paths. CI runs it.

Code that a second paper needs goes to `src/sykx/`, with a test. Neither `src/` nor `test/` imports from `benchmarks/`.

## Independent audit

Someone who did not write the code or the record checks it against the paper before the pull request is ready, and again when claims or data change. The auditor edits nothing and answers `yes`, `no` or `cannot tell` to each question, with file and line for a `no`:

1. Does each row cite something that this version of the paper prints?
2. Is every reference independent of the code that it tests, and taken from the source that is named?
3. Are the conventions, units and factors right?
4. Do the numbers in the text agree with the files in `data/`?
5. Did every run converge, or is it marked if it did not?
6. Does the record say which settings were guessed or chosen after seeing results?
7. Was anything that disagreed left out?
8. Does one fast point, computed from scratch, give the saved value? Does a short script written by the auditor confirm one result?

Paste the report into `audit.md` without changes, with the commit it audited. Then fix what it found, say in the pull request what changed, and audit again if a claim changed. An audit is about the accuracy of the record, so it can pass when the calculation disagrees with the paper.

**An audit by the same model as the author is not an independent review by a person.** It finds slips, but it can share the blind spots of the author. Say which model did it. A person still reviews the pull request ([CONTRIBUTING.md](../CONTRIBUTING.md)).

## Cost

Record the cost of every substantial run next to its result:

- the size, the number of samples or steps, and the stopping rule;
- the hardware, the precision and the wall time, and whether it includes compilation;
- failed, stopped and repeated runs, listed separately.

Leave out private paths and names of machines. If a cost was not measured, say so.
