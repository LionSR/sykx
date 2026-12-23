# sykx

An open library for the Sachdev-Ye-Kitaev model, built by the community from scratch.

It grows by reproducing papers. Each reproduction adds the code or proofs that the next ones need, until the library is strong enough for open problems. The full list of papers and problems is the [SYK mission](https://github.com/LionSR/physics-missions/blob/main/missions/syk.yaml).

So far it has only the [notation](NOTATION.md), and the factor between the energies here and in each paper. The first four papers are open to anyone:

| Paper | What it adds |
|---|---|
| [Remarks on the Sachdev-Ye-Kitaev model](https://arxiv.org/abs/1604.07818) | The large-N equations, thermodynamics and the chaos exponent |
| [Black holes and random matrices](https://arxiv.org/abs/1611.04650) | The random Hamiltonian, its spectrum and the spectral form factor |
| [Traversable wormhole dynamics on a quantum processor](https://doi.org/10.1038/s41586-022-05424-3) | Time evolution, the teleportation protocol, and comparison with measured data |
| [Spectrum of SYK model](https://arxiv.org/abs/1801.10073) | The Majorana matrices, the Hamiltonian and its moments, in Lean |

To take part, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Layout

- `src/sykx/`: Python code in JAX. Fock spaces and time evolution come from [gaussianx](https://github.com/LionSR/gaussianx).
- `lean/`: proofs in Lean 4 with Mathlib. The first proof starts it.
- `test/`: tests.

```sh
git clone https://github.com/LionSR/sykx
cd sykx
pip install -e ".[test]"   # Python 3.13 or later
pytest
```

## Lecture notes

- [Sárosi, AdS2 holography and the SYK model](https://arxiv.org/abs/1711.08482): the model, the large-N equations and large q.
- [Trunin, Pedagogical introduction to SYK model and 2D dilaton gravity](https://arxiv.org/abs/2002.12187): two- and four-point functions with full derivations.
- [Jha, Introduction to Sachdev-Ye-Kitaev model](https://arxiv.org/abs/2507.07195): a textbook that starts from condensed matter, with real time and transport.
- [Berkooz and Mamroud, A cordial introduction to double scaled SYK](https://arxiv.org/abs/2407.09396): the double-scaled limit.
- [Rosenhaus, An introduction to the SYK model](https://arxiv.org/abs/1807.03334): a short overview.
- [Chowdhury, Georges, Parcollet and Sachdev, Sachdev-Ye-Kitaev models and beyond](https://arxiv.org/abs/2109.05037): complex fermions and strange metals.
