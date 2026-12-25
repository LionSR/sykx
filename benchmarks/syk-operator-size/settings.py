"""Grids and units shared by the scripts. The paper sets curly J = 1; the library sets J = 1."""

from pathlib import Path

from sykx.conventions import curly_j, energy_factor

PAPER = "1810.11958"
HERE = Path(__file__).parent
DATA, FIGURES, RUNS = HERE / "data", HERE / "figures", HERE / "runs"

# Legends of Figs. 4.8 and 4.9 of A. Streicher's thesis (escholarship.org/uc/item/9pf6p26d), which have the captions of
# Figs. 8 and 9 of the paper. The legends of the paper itself could not be read.
BETAS = (0.0, 1.0, 2.0, 4.0, 8.0, 16.0)
FIGURE_8_TIMES = (0.1, 1.0, 2.0, 3.0, 4.0)
TIMES = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
# Fig. 7 has a logarithmic axis of beta curly J. Its range could not be read.
THERMAL_BETAS = tuple(10 ** (k / 8 - 1) for k in range(25))
MU_HATS = (0.25, 0.5, 1.0, 2.0)


def scale(q: int, n: int | None = None) -> float:
    """Library units per paper unit: beta J = scale * (beta curly J), and the same for times. No n means infinite N."""
    return 1 / curly_j(q) if n is None else energy_factor(PAPER, n, q)
