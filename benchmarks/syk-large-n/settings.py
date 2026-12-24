r"""Numbers, formulas and grids of arXiv:1604.07818v1 that the scripts share.

The paper keeps J and measures strong coupling with $\beta\mathcal{J}$, where $\mathcal{J} = \sqrt{q}\,2^{(1-q)/2} J$ (Eq. 2.16). The library
sets J = 1, so $\beta = \beta\mathcal{J}\,/\,$`curly_j(q)`. Its Hamiltonian is that of the paper (energy factor 1).
"""

from pathlib import Path

import numpy as np
from scipy.special import digamma, gamma

from sykx import limits
from sykx.conventions import curly_j, energy_factor

PAPER = "1604.07818"
HERE = Path(__file__).parent
DATA, FIGURES, RUNS = HERE / "data", HERE / "figures", HERE / "runs"
assert energy_factor(PAPER, 32, 4) == 1

# Printed in the caption of Fig. 9 (q = 4, 6) and in Appendix G (all).
ALPHA_G = {4: 0.1872, 6: 0.1737, 8: 0.1522, 10: 0.1336}
SPECIFIC_HEAT = 0.396  # c J/N for q = 4, below Eq. 5.181
CHAOS_COEFFICIENT = 4.28  # Eq. 3.167, for beta curly J; the paper also prints 6.05 for beta J
CHAOS_COEFFICIENT_J = 6.05

# The figures have q from 2 to 20. The numbers of points in the paper could not be read.
QS = (2.5, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20)
STRONG = tuple(25 * 2 ** (k / 2) for k in range(9))  # beta curly J from 25 to 400
CHAOS_BETAS = tuple(10 ** (k / 8 - 1) for k in range(25))  # the axis of Fig. 11, 0.1 to 100
LARGE_QS = (32, 64)
LARGE_Q_BETAS = tuple(10 ** (k / 2 - 1) for k in range(7))
FIGURE_15 = (10.0, 50.0)  # beta J, not beta curly J
FIGURE_16 = 10.0

# lambda_L/(2 curly J) at infinite temperature, printed in Table I of arXiv:1812.08657 (version of October 2019)
HOT = {3: 0.454, 4: 0.620, 7: 0.799, 10: 0.863}


def alpha_g_pade(q):
    """Eq. G.237, said to stay within about one percent of the numerical answer."""
    x = np.asarray(q) - 2
    return 2 * x / (16 / np.pi + 6.18 * x + x**2)


def alpha_0(q):
    """Eq. 3.50."""
    return 2 * np.pi * q / ((q - 1) * (q - 2) * np.tan(np.pi / q))


def k_c(h, q):
    """Eigenvalue of the conformal kernel (Eq. 3.73), with k_c(2) = 1 and k_c(0) = 1 - q."""
    prefactor = gamma(1.5 - 1 / q) * gamma(1 - 1 / q) / (gamma(0.5 + 1 / q) * gamma(1 / q))
    ratio = gamma(1 / q + h / 2) * gamma(0.5 + 1 / q - h / 2) / (gamma(1.5 - 1 / q - h / 2) * gamma(1 - 1 / q + h / 2))
    return -(q - 1) * prefactor * ratio


def alpha_k_factor(q):
    r"""$\alpha_K/\alpha_G = -q k_c'(2)$ (Eq. 3.125)."""
    return np.pi * q / np.sin(2 * np.pi / q) + (q**3 * (6 - q) - 6 * q**2) / (2 * (q - 1) * (q - 2))


def k_r_slope(q):
    r"""$k_R'(-1)$ from $k_R(h) \propto \Gamma(2/q - h)/\Gamma(2 - 2/q - h)$ (Eq. 3.156), with $k_R(-1) = 1$."""
    return digamma(3 - 2 / q) - digamma(1 + 2 / q)


def alpha_s_factor(q):
    r"""$\alpha_S/\alpha_G = q |k_c'(2)|/(6 q^2 \alpha_0)$ (Eq. 4.173)."""
    return alpha_k_factor(q) / (6 * q**2 * alpha_0(q))


def f_0(theta):
    """Eq. 3.121, for theta between 0 and 2 pi."""
    return 2 + (np.pi - theta) / np.tan(theta / 2)


def chaos_formula(beta_curly_j, q, alpha_g):
    r"""$\lambda_L \beta/2\pi$ to first order at strong coupling (Eq. 3.166)."""
    return 1 - alpha_k_factor(q) / k_r_slope(q) * alpha_g / np.asarray(beta_curly_j)


def conformal_retarded(t, beta, q=4):
    """Eq. 3.153, for t > 0."""
    return 2 * limits.conformal_b(q) * np.cos(np.pi / q) * (np.pi / (beta * np.sinh(np.pi * t / beta))) ** (2 / q)


def conformal_wightman(t, beta, q=4):
    """Eq. 3.153."""
    return limits.conformal_b(q) * (np.pi / (beta * np.cosh(np.pi * t / beta))) ** (2 / q)


def corrections(t, beta, alpha_g, q=4):
    """The relative corrections of G_R and G_lr at first order (Eq. 3.161)."""
    x, small = np.pi * t / beta, alpha_g / (beta * curly_j(q))
    return (
        -small * (2 - (np.pi * np.tan(np.pi / q) + 2 * x) / np.tanh(x)),
        -small * (2 - 2 * x * np.tanh(x)),
    )
