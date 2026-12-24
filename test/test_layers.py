"""The order of the modules in AGENTS.md, Section 1, and two rules that every module follows."""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SOURCES = sorted((ROOT / "src" / "sykx").glob("*.py"))

# A module imports only from modules before it. The names without a file belong to open pull requests.
ORDER = [
    "conventions",
    "chords",
    "limits",
    "model",
    "spectrum",
    "form_factor",
    "brownian",
    "operator_size",
    "large_n",
    "real_time",
    "chaos",
    "four_point",
]


def imports(path):
    """Modules of sykx and top-level names of other packages that a file imports, also inside functions."""
    own, other = set(), set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and (node.level or (node.module or "").split(".")[0] == "sykx"):
            module = (node.module or "").removeprefix("sykx").strip(".")
            own |= {module.split(".")[0]} if module else {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            other.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            for package, *rest in (alias.name.split(".") for alias in node.names):
                (own if package == "sykx" else other).add(rest[0] if package == "sykx" and rest else package)
    return own, other


@pytest.mark.parametrize("path", SOURCES, ids=lambda path: path.stem)
def test_module(path):
    own, other = imports(path)
    assert "benchmarks" not in other
    assert "enable_x64" not in path.read_text(encoding="utf-8").replace("with jax.enable_x64():", "")
    if path.stem != "__init__":
        assert path.stem in ORDER, "add the module to ORDER and to AGENTS.md"
        assert own <= set(ORDER[: ORDER.index(path.stem)])


def test_every_form_of_import(tmp_path):
    file = tmp_path / "module.py"
    file.write_text(
        "import numpy.linalg\nimport sykx.model\nfrom . import limits\nfrom .chords import x\nfrom sykx import SYK\n"
    )
    assert imports(file) == ({"model", "limits", "chords", "SYK"}, {"numpy"})


def test_agents_table():
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    listed = [line.split("`")[1] for line in text.splitlines() if line.startswith("| `")]
    assert listed == ORDER
