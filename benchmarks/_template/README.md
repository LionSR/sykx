# <Short title of the reproduction>

<Authors>, *<Title>*, [arXiv:<0000.00000>](https://arxiv.org/abs/<0000.00000>) v<1> (<date of this version>). Task `<task-id>` of [mission.yaml](../../mission.yaml).

<What the paper computes, in two or three sentences.>

**Result.** <What agrees, what does not, and the largest sizes used.>

This record was written by <exact model and version, or name> and audited by <who> ([audit.md](audit.md)). <Whether a person has reviewed it.>

## Model

$$H = <\text{the Hamiltonian as printed}> \qquad \text{(Eq. <n>)}$$

Conversion to the library ([NOTATION.md](../../NOTATION.md)): <normalization of the fermions, variance of the couplings, energy factor, sign for q = 4>.

## Results

### Figure <n>: <what it shows>

<What was calculated, at which settings, and how it compares.>

## Ledger

Differences are ours minus paper.

| Target | Paper, and where it is printed | Ours | Difference | Settings | Verdict |
| --- | --- | --- | --- | --- | --- |
| <Fig. 1> | <value (Eq. 2)> | <value ± error> | <signed> | <N, q, beta, samples> | matched / partial / discrepancy / not tested |

## Differences from the paper

<Each discrepancy: what the paper says, what we find, what else could explain it, and what would settle it. Also other settings that we used.>

## What could not be compared

<Curves that exist only as drawings, settings that are not stated, and sizes out of reach.>

## Methods

<The calculation, its references, and the convergence of each run.>

## Cost

| Run | Settings | Hardware | Wall time |
| --- | --- | --- | --- |

## Run it again

```sh
pip install -e ".[benchmarks]"      # in the root of the repository
python benchmarks/<task-id>/<script>.py
```

## Open checks

- <What would settle a partial result or a discrepancy. Add it to benchmarks/queue.yml too.>
