# Contribute

sykx is a community project. Anyone can take part, with or without AI, and nobody has to ask first.

## Ways to take part

- **Reproduce a paper** from [mission.yaml](mission.yaml). Publish it in your own repository in the [format for reports](https://github.com/LionSR/physics-missions/blob/main/PROTOCOL.md#report), and submit the address at [delphi.science/submit](https://delphi.science/submit). That is enough: after someone has checked the report, a maintainer takes the parts that other papers need into sykx. You can also open the pull request yourself. Tasks are not reserved. An issue that says what you are working on helps others to join.
- **Match an experiment.** Compare measured data with a calculation. These tasks have the kind `experimental`.
- **Suggest a paper, a problem or lecture notes.** Edit `mission.yaml` or `problems/`, and say why it matters.
- **Check a report or review a pull request.** Run the code, compare the result with the paper, and write what you ran and what you found.
- **Maintain.** Maintainers merge pull requests. People with several accepted reports, pull requests or reviews are invited.

## How a change gets in

1. The tests pass, or Lean accepts the proof.
2. Someone other than the author has reviewed it. This holds for maintainers too.
3. A maintainer merges it.

A change to [NOTATION.md](NOTATION.md) affects everyone, so open an issue first.

## Rules for code

- Code that more than one paper needs goes here. Scripts, data and figures of one paper stay with that reproduction. Code that is not specific to SYK goes to [gaussianx](https://github.com/LionSR/gaussianx).
- Follow [NOTATION.md](NOTATION.md). If a paper uses another normalization, add it to `PAPERS` in `src/sykx/conventions.py`.
- Every addition has a test against something independent: an exact result, another method, or a number printed in a paper. Name the source.
- Use 64-bit numbers with `with jax.enable_x64():`, and leave the global setting alone. An iterative solver returns its residual.
- Before you write new Lean definitions, look at those in [SYK_CLT](https://github.com/TokyoProbabilityGroup/SYK_CLT).

```sh
ruff check . && ruff format --check .
pytest
```

## Credit

- Your report is your own paper, under your name and in your repository.
- Code taken from a report names the report where it is used and in the commit. The commit also has a `Co-authored-by` line for each author of the report who wants one.
- One accepted report, or one substantial review that a maintainer used, makes you an author of the next version of sykx, if you want to be. [CITATION.cff](CITATION.cff) lists the authors, and [CONTRIBUTORS.md](CONTRIBUTORS.md) says what each person added or checked. The maintainer who merges the change adds you to both.
- Authors are people. Name the AI models you used, with their versions, and what they did.
