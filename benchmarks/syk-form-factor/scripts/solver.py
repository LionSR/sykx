"""Eigenvalues and eigenvectors of Hermitian matrices from MKL, if it is installed, or from OpenBLAS through NumPy.

On the 2-core machine used here, MKL takes 6.2 s for the levels of a 4096 x 4096 complex block and OpenBLAS 32 s.
The levels agree within 4e-14.
"""

import ctypes
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

PREFIX = {np.dtype("complex128"): "zhe", np.dtype("float64"): "dsy"}
THREADED = 4096  # Smaller matrices are solved two at a time, with one thread each.
CORES = os.cpu_count()


def _load():
    path = os.path.join(sys.prefix, "lib", "libmkl_rt.so.3")
    if not os.path.exists(path):
        return None
    os.environ.setdefault("MKL_INTERFACE_LAYER", "LP64")
    os.environ.setdefault("MKL_THREADING_LAYER", "INTEL")
    os.environ.setdefault("KMP_BLOCKTIME", "0")  # idle MKL threads would slow down JAX and OpenBLAS
    return ctypes.CDLL(path)


MKL = _load()
NAME = "MKL" if MKL else "OpenBLAS"


def _solve(matrix, vectors):
    """Overwrites `matrix`, which must be C-ordered. Its transpose in Fortran order is its complex conjugate."""
    n = matrix.shape[-1]
    levels = np.zeros(n)
    routine = getattr(MKL, f"LAPACKE_{PREFIX[matrix.dtype]}evd")
    job = ctypes.c_char(b"V" if vectors else b"N")
    pointer = ctypes.c_void_p(matrix.__array_interface__["data"][0])
    info = routine(102, job, ctypes.c_char(b"L"), n, pointer, n, levels.ctypes.data_as(ctypes.c_void_p))
    if info:
        raise RuntimeError(f"LAPACK returned {info}")
    return levels


def eigvalsh(matrices, overwrite=False):
    """Levels of one matrix, or of an array of matrices."""
    if MKL is None:
        return np.linalg.eigvalsh(matrices)
    matrices = np.asarray(matrices)
    if not overwrite:
        matrices = np.array(matrices, order="C")
    n = matrices.shape[-1]
    flat = matrices.reshape(-1, n, n)
    if n >= THREADED:
        MKL.MKL_Set_Num_Threads(CORES)
        return np.reshape([_solve(m, False) for m in flat], matrices.shape[:-1])
    MKL.MKL_Set_Num_Threads(1)
    with ThreadPoolExecutor(CORES) as pool:
        return np.reshape(list(pool.map(lambda m: _solve(m, False), flat)), matrices.shape[:-1])


def eigh(matrix):
    """Levels and eigenvectors (in columns) of one matrix."""
    if MKL is None:
        return np.linalg.eigh(matrix)
    MKL.MKL_Set_Num_Threads(CORES if len(matrix) >= 512 else 1)
    vectors = np.array(matrix, order="C")
    levels = _solve(vectors, True)
    # Rows now hold the eigenvectors of the transpose, which are the complex conjugates.
    return levels, vectors.conj().T
