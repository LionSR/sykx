"""scripts/check_records.py on a small copy of the repository, once correct and then with one mistake at a time."""

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("check_records", ROOT / "scripts" / "check_records.py")
check_records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_records)

README = """# A record

## Ledger

| Target | Difference | Verdict |
| --- | --- | --- |
| Eq. 1 | +0.1 | matched |
| Eq. 2 | -3 | {verdict} |

## Cost

| Run | Time |
| --- | --- |
| all | 1 s |
"""


@pytest.fixture
def repository(tmp_path):
    """A correct record. It returns the root, the content of reproduction.yaml, and a function that saves and checks."""
    folder = tmp_path / "benchmarks" / "syk-a"
    (folder / "data").mkdir(parents=True)
    (tmp_path / "mission.yaml").write_text("tasks:\n  - {id: syk-a, paper: arxiv/1234.56789}\n")
    (folder / "data" / "a.csv").write_text("x\n1\n")
    (folder / "README.md").write_text(README.format(verdict="partial"))
    (folder / "audit.md").write_text("Audited commit: 0123abc\n")
    claims = [
        {"target": "Eq. 1", "outcome": "reproduced", "evidence": "benchmarks/syk-a/data/a.csv"},
        {"target": "Eq. 2", "outcome": "partial", "evidence": "https://example.org", "limits": "Smaller N."},
    ]
    entry = {
        "paper": "arxiv/1234.56789",
        "version": "v2",
        "task": "LionSR/sykx#syk-a",
        "kind": "numerical",
        "outcome": "partial",
        "coverage": "Eqs. 1 and 2",
        "library": "none",
        "ai": [{"model": "Model 1.0", "agent": "Agent", "did": "All of it."}],
        "claims": claims,
    }

    def check():
        (folder / "reproduction.yaml").write_text(yaml.safe_dump({"protocol": "mission/0.2", "reproductions": [entry]}))
        checker = check_records.Checker(tmp_path)
        checker.run()
        return checker.errors, checker.notes

    return folder, entry, check


def test_correct_record(repository):
    _, _, check = repository
    assert check() == ([], [])


def change(entry, path, value):
    *parents, last = path
    for step in parents:
        entry = entry[step]
    if value is None:
        del entry[last]
    else:
        entry[last] = value


@pytest.mark.parametrize(
    "path, value, message",
    [
        (["coverage"], None, "missing coverage"),
        (["outcom"], "partial", "unknown field outcom"),
        (["outcome"], "matched", "outcome is 'matched'"),
        (["outcome"], "reproduced", "the claims add up to partial"),
        (["version"], "2", "not a version"),
        (["task"], "LionSR/sykx#syk-b", "task syk-b is not in mission.yaml"),
        (["paper"], "arxiv/1111.11111", "the paper of task syk-a"),
        (["ai", 0, "model"], "Model", "give the version"),
        (["claims", 1, "limits"], None, "missing limits"),
        (["claims", 1, "outcome"], "discrepancy", "the claims add up to discrepancy"),
        (["claims", 0, "evidence"], "data/a.csv", "evidence data/a.csv does not exist"),
        (["runtime"], "<wall time>", "replace <wall time> from the template"),
    ],
)
def test_one_mistake(repository, path, value, message):
    _, entry, check = repository
    change(entry, path, value)
    errors, _ = check()
    assert any(message in error for error in errors), errors


def test_own_fields_and_averages(repository):
    """Fields that start with x- are allowed, and brackets that are not from the template, such as an average."""
    _, entry, check = repository
    entry["x-seed"] = 3
    entry["coverage"] = "The variance <Z^2> - <Z>^2 of Z(4 beta)"
    assert check() == ([], [])


def test_files(repository):
    folder, _, check = repository
    (folder / "README.md").write_text(README.format(verdict="**discrepancy**"))
    assert ["discrepancy" in error for error in check()[0]] == [True]
    (folder / "README.md").write_text(README.format(verdict="fine"))
    assert "unknown verdict 'fine'" in check()[1][0]
    (folder / "README.md").write_text("# No ledger\n")
    assert "missing the section Ledger" in check()[0][0]
    (folder / "README.md").write_text(README.format(verdict="partial"))
    (folder / "audit.md").unlink()
    (folder / "data" / "b.npz").write_bytes(b"0" * (check_records.MAX_BYTES + 1))
    errors, notes = check()
    assert "larger than 10 MB" in errors[0]
    assert len(notes) == 2


def test_wrong_shape(repository):
    """A mapping where a list belongs, and an empty file, are errors and do not skip the other checks silently."""
    folder, entry, check = repository
    entry["claims"] = {"one": entry["claims"][0]}
    assert any("claims is not a list" in error for error in check()[0])
    (folder / "reproduction.yaml").write_text("# nothing yet\n")
    checker = check_records.Checker(folder.parent.parent)
    checker.run()
    assert checker.errors == ["reproduction.yaml: empty"]


def test_queue(repository):
    folder, _, check = repository
    run = {"task": "syk-c", "refs": ["Fig. 1"], "needs": "luck", "target": "N = 10", "compare": "Compare."}
    (folder.parent / "queue.yml").write_text(yaml.safe_dump({"runs": {"one": run}}))
    errors, _ = check()
    assert any("needs is 'luck'" in error for error in errors)
    assert any("task syk-c is not in mission.yaml" in error for error in errors)


def test_this_repository():
    """The records of this repository follow the format."""
    checker = check_records.Checker(ROOT)
    checker.run()
    assert not checker.errors


def test_template_has_every_field():
    template = yaml.safe_load((ROOT / "benchmarks" / "_template" / "reproduction.yaml").read_text())
    (entry,) = template["reproductions"]
    assert set(entry) == check_records.REQUIRED | check_records.OPTIONAL
    assert set(entry["claims"][0]) == check_records.CLAIM | {"limits"}
