import jax
import pytest


@pytest.fixture(autouse=True)
def double_precision():
    with jax.enable_x64():
        yield
