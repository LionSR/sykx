import csv

import jax
import numpy as np
import pytest

LEDGER = pytest.StashKey[list]()


def pytest_addoption(parser):
    parser.addoption("--ledger", help="write every comparison made with the fixture `compare` to this CSV file")


def pytest_configure(config):
    config.stash[LEDGER] = []


@pytest.fixture(autouse=True)
def double_precision():
    with jax.enable_x64():
        yield


@pytest.fixture
def compare(request):
    """`compare(ours, printed)` asserts `np.allclose(ours, printed)` and keeps the two values for `--ledger`.

    `printed` is the value of the formula under test, and `ours` the independent reference. For arrays the ledger has the
    entry with the largest difference. The difference is ours minus printed, and for complex numbers its modulus.
    """

    def check(ours, printed, rtol=1e-5, atol=1e-8):
        a, b = np.broadcast_arrays(np.asarray(ours), np.asarray(printed))
        difference = a - b
        if a.size:
            worst = np.unravel_index(np.argmax(np.abs(difference)), a.shape)
            d = difference[worst]
            row = [a[worst], b[worst], abs(d) if np.iscomplexobj(difference) else d]
            passed = bool(np.allclose(a, b, rtol=rtol, atol=atol))
            request.config.stash[LEDGER].append([request.node.name, a.size, *row, rtol, atol, passed])
        assert np.allclose(a, b, rtol=rtol, atol=atol)

    return check


def pytest_sessionfinish(session):
    path = session.config.getoption("--ledger")
    if path:
        with open(path, "w", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["test", "values", "ours", "printed", "ours_minus_printed", "rtol", "atol", "within"])
            for name, size, ours, printed, difference, rtol, atol, passed in session.config.stash[LEDGER]:
                writer.writerow(
                    [name, size, f"{ours:.10g}", f"{printed:.10g}", f"{difference:.3g}", rtol, atol, passed]
                )
