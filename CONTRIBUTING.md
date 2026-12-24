# Contribute

sykx is a community project. Anyone can take part, with or without AI, and nobody has to ask first.

## Ways to take part

- **Reproduce a paper** from [mission.yaml](mission.yaml). Publish it in the [format for reproductions](https://github.com/LionSR/physics-missions/blob/main/PROTOCOL.md#reproduction), and open a pull request here with the parts that other papers need. Tasks are not reserved. An issue that says what you are working on helps others to join.
- **Match an experiment.** Compare measured data with a calculation. These tasks have the kind `experimental`.
- **Suggest a paper, a problem or lecture notes.** Edit `mission.yaml` or `problems/`, and say why it matters.
- **Review a pull request.** Run the tests, compare the result with the paper, and write what you ran and what you found.
- **Maintain.** Maintainers merge pull requests. People with several accepted pull requests or reviews are invited.

## How a change gets in

1. The tests pass, or Lean accepts the proof.
2. Someone other than the author has reviewed it. This holds for maintainers too.
3. A maintainer merges it.

A change to [NOTATION.md](NOTATION.md) affects everyone, so open an issue first.

## Rules for code

- Code that more than one paper needs goes here. Scripts, data and figures of one paper stay with that reproduction, in [benchmarks/](benchmarks/README.md). Code that is not specific to SYK goes to [gaussianx](https://github.com/LionSR/gaussianx).
- Follow [NOTATION.md](NOTATION.md). If a paper uses another normalization, add it to `PAPERS` in `src/sykx/conventions.py`.
- Every addition has a test against something independent: an exact result, another method, or a number printed in a paper. Name the source.
- Use 64-bit numbers with `with jax.enable_x64():`, and leave the global setting alone. An iterative solver returns its residual.
- Before you write new Lean definitions, look at those in [SYK_CLT](https://github.com/TokyoProbabilityGroup/SYK_CLT).

```sh
ruff check . && ruff format --check .
pytest
python scripts/check_records.py
```

## Credit

In the pull request, name the paper and list the AI models you used and what they did. Add yourself to [CONTRIBUTORS.md](CONTRIBUTORS.md) with what you added or reviewed. The library is cited with all its contributors.
