"""data/two_point.nc and data/two_point_plateau.csv from the groups of samples in runs/correlators (Figs. 8 and 9).

python collect_correlators.py
"""

import numpy as np
import xarray as xr
from correlators import BETAS, TIMES
from levels import RUNS
from random_matrices import DATA
from reduce import jackknife, write_csv

if __name__ == "__main__":
    sizes, curves, rows = [], [], []
    for folder in sorted((RUNS / "correlators").glob("N*")):
        n = int(folder.name[1:])
        files = [np.load(f) for f in sorted(folder.glob("*.npz"))]
        samples = sum(int(f["samples"]) for f in files)
        norm, plateau, values = (np.stack([f[name] for f in files]) for name in ("norm", "plateau", "values"))
        g, error = jackknife([values.real, norm], lambda v, z: v / z[:, None])
        flat, flat_error = jackknife([plateau, norm], lambda p, z: p / z)
        # The average of the last decade of times, against the pairs of states with equal energy (Eq. 50).
        late = TIMES >= 1e5
        mean, mean_error = jackknife([values.real[:, :, late].mean(-1), norm], lambda v, z: v / z)
        # Between the slope and the plateau, 150 < tJ < 600: a ramp at N = 18 to 22, and nothing without a ramp.
        between = (TIMES > 150) & (TIMES < 600)
        middle, middle_error = jackknife([values.real[:, :, between].mean(-1), norm], lambda v, z: v / z)
        sizes.append(n)
        curves.append((g, error, samples, int(files[0]["fermions"])))
        for i, beta in enumerate(BETAS):
            rows.append((n, samples, beta, flat[i], flat_error[i], mean[i], mean_error[i], middle[i], middle_error[i]))
    data = xr.Dataset(
        {
            "g": (("N", "beta", "time"), np.stack([c[0] for c in curves]).astype("f4")),
            "g_error": (("N", "beta", "time"), np.stack([c[1] for c in curves]).astype("f4")),
            "samples": ("N", [c[2] for c in curves]),
            "fermions": ("N", [c[3] for c in curves]),
        },
        {"N": sizes, "beta": BETAS, "time": TIMES},
        {"definition": "real part of Eq. 49, averaged over the first `fermions` fermions", "units": "times in 1/J"},
    )
    data.to_netcdf(DATA / "two_point.nc")
    header = [
        "N",
        "samples",
        "beta",
        "plateau",
        "plateau_error",
        "late_average",
        "late_average_error",
        "average_150_600",
        "average_150_600_error",
    ]
    write_csv("two_point_plateau.csv", header, rows)
