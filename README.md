# sykx

An open library for the Sachdev-Ye-Kitaev model, built by the community from scratch.

It grows by reproducing papers. Each reproduction adds the code or proofs that the next ones need, until the library is strong enough for open problems. The papers and problems are listed in order in [mission.yaml](mission.yaml).

## Read first

Start with these two lecture notes:

- [Rosenhaus, An introduction to the SYK model](https://arxiv.org/abs/1807.03334): a short overview.
- [Sárosi, AdS2 holography and the SYK model](https://arxiv.org/abs/1711.08482): Section 4 derives the large-N equations, the conformal limit, large q, the entropy and the four-point function. The first part of the library is this section turned into code.

Then, for the topic you work on:

- [Trunin, Pedagogical introduction to SYK model and 2D dilaton gravity](https://arxiv.org/abs/2002.12187): two- and four-point functions with every step.
- [Mertens and Turiaci, Solvable models of quantum black holes](https://arxiv.org/abs/2210.10846): the gravity side, wormholes and random matrices.
- [Chowdhury, Georges, Parcollet and Sachdev, Sachdev-Ye-Kitaev models and beyond](https://arxiv.org/abs/2109.05037): complex fermions, lattices of SYK dots and strange metals.
- [Gu, Kitaev, Sachdev and Tarnopolsky, Notes on the complex Sachdev-Ye-Kitaev model](https://arxiv.org/abs/1910.14099): the model with a conserved charge.
- [Berkooz and Mamroud, A cordial introduction to double scaled SYK](https://arxiv.org/abs/2407.09396): chord diagrams and the exact spectrum when q grows with N.
- [Jha, Introduction to Sachdev-Ye-Kitaev model](https://arxiv.org/abs/2507.07195): a textbook from the side of condensed matter, with real time and transport.

## Start here

So far the library has the [notation](NOTATION.md) and a few [basic modules](#modules). They follow Section 4 of Sárosi's notes, and [benchmarks/syk-basics](benchmarks/syk-basics/README.md) compares each formula with an independent calculation. These papers come next, and anyone can take one:

| Paper | What it adds |
|---|---|
| [Remarks on the Sachdev-Ye-Kitaev model](https://arxiv.org/abs/1604.07818) | The large-N equations in real time and the chaos exponent |
| [Black holes and random matrices](https://arxiv.org/abs/1611.04650) | The full spectrum in each symmetry class and the spectral form factor |
| [Spectrum of SYK model](https://arxiv.org/abs/1801.10073) | The Majorana matrices, the Hamiltonian and its moments, in Lean |

To take part, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Layout

- `mission.yaml`, `problems/`: the papers to reproduce and the open problems.
- `src/sykx/`: Python code in JAX. Fock spaces and time evolution come from [gaussianx](https://github.com/LionSR/gaussianx).
- `lean/`: proofs in Lean 4 with Mathlib. The first proof starts it.
- `test/`: tests.
- `benchmarks/`: one folder for each reproduced paper, with the [protocol](benchmarks/README.md) and the [open runs and checks](benchmarks/queue.yml).
- `scripts/check_records.py`: checks the records in `benchmarks/`.

```sh
git clone https://github.com/LionSR/sykx
cd sykx
pip install -e ".[test]"   # Python 3.13 or later
pytest
```

## Modules

| Module | Contents |
|---|---|
| `SYK` | The random Hamiltonian for even N and even q: couplings, both parity blocks, energies, and its action on a vector without storing it |
| `large_n` | The Schwinger-Dyson equations in imaginary time: G, energy, entropy and free energy |
| `limits` | Closed formulas: conformal G, zero-temperature entropy, large q, and q = 2 |
| `four_point` | The four-point function at order 1/N: the sum of ladders at any temperature, exact values at finite N, and the kernel in the conformal limit |
| `chords` | Moments and density of the energies in the double-scaled limit |
| `conventions` | The factor between the energies here and in each paper |

The free energy at N = 16 and at infinite N:

```python
import jax
import jax.numpy as jnp
from sykx import SYK, large_n

with jax.enable_x64():
    beta = 2.0
    model = SYK(16)
    couplings = model.sample(jax.random.key(0), (100,))
    levels = jax.vmap(model.levels)(couplings)
    log_z = jax.scipy.special.logsumexp(-beta * levels, axis=(1, 2)) / 16
    print(jnp.mean(log_z), large_n.solve(beta).log_z)
```

For time evolution, pass `model.block(couplings)` to `evolve` in gaussianx.
