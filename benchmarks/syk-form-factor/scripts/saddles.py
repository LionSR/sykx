"""Subleading saddle points of the large-N action (Appendix D, Fig. 11).

For q = 2 the equations decouple in frequency, and each frequency has the solutions G+ and G- (Eq. 110). The usual saddle
has G+ everywhere. G- at the frequencies n and -n-1 gives a subleading one. As in the paper, the solution is followed to
q = 4 by raising q slowly. The paper iterates the Schwinger-Dyson equations at each q. We use Newton steps.

    python saddles.py
"""

import numpy as np
from random_matrices import DATA
from scipy.sparse.linalg import LinearOperator, gmres

POINTS = 2**15
STEPS = 40  # from q = 2 to q = 4
# The paper plots beta times script J = 20 pi. Script J is J at q = 2 and J / sqrt(2) at q = 4.
BETAS = (20 * np.pi, 20 * np.pi * np.sqrt(2), 200.0, 400.0, 800.0, 1600.0, 3200.0)


class Grid:
    def __init__(self, beta, points=POINTS):
        self.beta, self.points = beta, points
        self.n = np.fft.fftfreq(self.points, 1 / self.points).astype(int)
        self.omega = (2 * self.n + 1) * np.pi / beta
        self.tau = (np.arange(self.points) + 0.5) * beta / self.points
        self.turn, self.half = np.exp(1j * np.pi * self.tau / beta), np.exp(1j * np.pi * self.n / self.points)

    def to_time(self, g):
        """G(tau) from G(omega). The jump at tau = 0 is transformed exactly."""
        return 0.5 + (np.fft.fft((g - 1j / self.omega) * self.half.conj()) * self.turn.conj()).real / self.beta

    def to_frequency(self, values, jump):
        """The transform of a function of tau that is `jump` at tau = 0 and tau = beta."""
        return np.fft.ifft((values - jump) * self.turn) * self.half * self.beta + 2j * jump / self.omega


def flipped_start(grid, flipped):
    """The solution for q = 2 and J = 1 with G- at the given n and at -n-1 (Eq. 110)."""
    sign = np.where(np.isin(grid.n, flipped) | np.isin(-grid.n - 1, flipped), -1, 1)
    return 1j * (-grid.omega + sign * np.sign(grid.omega) * np.sqrt(grid.omega**2 + 4)) / 2


def self_energy(grid, g, q):
    time = grid.to_time(g)
    return grid.to_frequency(np.sign(time) * np.abs(time) ** (q - 1), 0.5 ** (q - 1)), time


def newton(grid, g, q, tolerance, steps=30):
    """Solve G = 1/(-i omega - Sigma[G]). The simple iteration of the paper diverges from most subleading saddles."""
    half = grid.n >= 0  # G is imaginary and odd in omega, so half of the frequencies are enough

    def full(x):
        out = np.zeros(grid.points, complex)
        out[half] = 1j * x
        out[-grid.n[half] - 1] = -1j * x
        return out

    x = g[half].imag
    for _ in range(steps):
        sigma, time = self_energy(grid, full(x), q)
        new = 1 / (-1j * grid.omega - sigma)
        residual = new[half].imag - x
        if np.abs(residual).max() < tolerance:
            break
        slope = (q - 1) * np.abs(time) ** (q - 2)

        def linear(dx, new=new, slope=slope):
            dg = full(dx)
            change = (np.fft.fft(dg * grid.half.conj()) * grid.turn.conj()).real / grid.beta
            d_sigma = np.fft.ifft(slope * change * grid.turn) * grid.half * grid.beta
            return dx - (new**2 * d_sigma)[half].imag

        size = grid.points // 2
        step, _ = gmres(LinearOperator((size, size), linear, dtype=float), residual, rtol=1e-6, restart=60, maxiter=5)
        x = x + step
    return full(x), np.abs(residual).max()


def action(grid, g, q):
    """The real part of -I/N from Eq. 17, up to the constant log(2)/2. Each G- adds i pi/2, which is left out."""
    sigma, time = self_energy(grid, g, q)
    logs = np.log(np.abs(1 - 1j * sigma / grid.omega)).sum() / 2
    return logs - grid.beta**2 * (1 - 1 / q) * np.mean(np.abs(time) ** q) / 2


def follow(grid, flipped, steps=STEPS):
    """The saddles at q = 2 and q = 4, and the residual at q = 4."""
    first = g = flipped_start(grid, flipped)
    for q in np.linspace(2, 4, steps + 1)[1:]:
        g, residual = newton(grid, g, q, 1e-9)
        if residual > 1e-9:
            raise RuntimeError(f"the saddle {flipped} is lost at q = {q}")
    return first, g, residual


def checks():
    """data/saddle_checks.csv: the gap for n = 0 and 3 with other grids, more steps in q, and larger beta."""
    rows = []
    for points, steps, beta in (
        *((2**14, STEPS, b) for b in (400.0, 1600.0)),
        (2**14, 3 * STEPS, 1600.0),
        *((2**17, STEPS, b) for b in (1600.0, 3200.0, 6400.0)),
    ):
        grid = Grid(beta, points)
        standard = action(grid, follow(grid, [], steps)[1], 4)
        rows += [(points, steps, beta, n, standard - action(grid, follow(grid, [n], steps)[1], 4)) for n in (0, 3)]
        print(rows[-2:], flush=True)
    with open(DATA / "saddle_checks.csv", "w") as f:
        f.write("points,steps,beta_J,flipped,gap_q4\n")
        f.writelines(f"{p},{s},{b:g},{n},{x:.8f}\n" for p, s, b, n, x in rows)


def main():
    rows, curves = [], {}
    for beta in BETAS:
        grid = Grid(beta)
        standard = follow(grid, [])
        cases = [[n] for n in range(8)] + ([[2, 6]] if beta < 100 else [])
        curves[beta] = {"standard": standard}
        for flipped in cases:
            saddle = follow(grid, flipped)
            curves[beta]["+".join(map(str, flipped))] = saddle
            gaps = [action(grid, a, q) - action(grid, b, q) for a, b, q in zip(standard, saddle, (2, 4), strict=False)]
            w = np.pi * (2 * np.array(flipped) + 1) / beta
            root = np.sqrt(1 + 4 / w**2)
            eq111 = np.sum(np.log((root + 1) / (root - 1)) + w * np.sqrt(4 + w**2) / 2)
            eq113 = np.sum((np.array(flipped) + 1) / 2)
            # The number of frequencies where the q = 4 solution still has the sign of G-.
            count = int(np.sum(saddle[1].imag * grid.omega < 0)) // 2
            rows.append((beta, "+".join(map(str, flipped)), gaps[0], eq111, gaps[1], eq113, saddle[2], count))
            print(rows[-1], flush=True)
    # Eq. 113 holds up to O(1 / (beta J)): a parabola in 1 / (beta J) through the three largest beta.
    for n in range(8):
        found = [(1 / row[0], row[4], row[2]) for row in rows if row[1] == str(n)][-3:]
        x, q4, q2 = np.array(found).T
        rows.append((np.inf, str(n), np.polyfit(x, q2, 2)[2], 0.0, np.polyfit(x, q4, 2)[2], (n + 1) / 2, np.nan, 1))
        print(rows[-1])
    with open(DATA / "saddles.csv", "w") as f:
        f.write("beta_J,flipped,gap_q2,gap_q2_eq111,gap_q4,gap_q4_eq113,residual_q4,negative_pairs_q4\n")
        f.writelines(",".join(x if isinstance(x, str) else f"{x:.8g}" for x in row) + "\n" for row in rows)
    with open(DATA / "saddle_curves.csv", "w") as f:
        f.write("q,saddle,tau_over_beta,g\n")
        for q, beta, k in ((2, 20 * np.pi, 0), (4, 20 * np.pi * np.sqrt(2), 1)):
            grid = Grid(beta)
            for name in ("standard", "1", "2+6"):
                values = grid.to_time(curves[beta][name][k])[:: POINTS // 512]
                f.writelines(
                    f"{q},{name},{t / beta:.6f},{v:.7f}\n"
                    for t, v in zip(grid.tau[:: POINTS // 512], values, strict=True)
                )


if __name__ == "__main__":
    main()
    checks()
