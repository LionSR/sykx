"""Check the records in benchmarks/ against the mission protocol and the layout in benchmarks/README.md.

    python scripts/check_records.py [ROOT] [--mission FILE]

ROOT is a copy of this repository, by default the one that this file is in. For each benchmarks/<task-id>/ it checks the
fields and outcomes of reproduction.yaml, that the task exists in mission.yaml with the same paper, that the evidence
exists, the verdicts in the ledger of README.md, and the files. It also checks benchmarks/queue.yml. Problems are errors and
end with exit code 1. Notes, such as a missing audit of a record in progress, do not. `--mission` takes the tasks from
another file, for a branch that does not have mission.yaml yet.

The fields are those of https://github.com/LionSR/physics-missions/blob/main/schema/reproduction.schema.json.
"""

import argparse
import re
import sys
from pathlib import Path

import yaml

OUTCOMES = {"reproduced", "partial", "discrepancy", "failed"}
KINDS = {"formal", "numerical", "experimental"}
REQUIRED = {"paper", "version", "kind", "outcome", "coverage", "library", "ai", "claims"}
VERDICTS = ("matched", "partial", "discrepancy", "not tested", "definition")
OPTIONAL = {"task", "compute", "runtime"}
CLAIM = {"target", "outcome", "evidence"}
NEEDS = {"compute", "library", "source", "author", "person"}
QUEUE_FIELDS = {"task", "refs", "needs", "target", "baseline", "compare", "blocked", "evidence"}
TEMPLATE = Path(__file__).parent.parent / "benchmarks" / "_template"
DATA = {".csv", ".nc"}
MAX_BYTES = 10_000_000


def overall(outcomes: set[str]) -> str:
    """The outcome of a paper from those of its claims."""
    if "discrepancy" in outcomes:
        return "discrepancy"
    return next(iter(outcomes)) if outcomes in ({"reproduced"}, {"failed"}) else "partial"


def placeholders(name: str) -> set[str]:
    """The texts in <angle brackets> of a template file. Other brackets can be averages, such as <Z>."""
    return set(re.findall(r"<[^<>\n]*>", (TEMPLATE / name).read_text(encoding="utf-8")))


class Checker:
    def __init__(self, root: Path, mission_file: Path | None = None):
        self.root = root
        self.errors: list[str] = []
        self.notes: list[str] = []
        mission = self.load(mission_file or root / "mission.yaml") or {}
        self.papers = {task["id"]: task.get("paper") for task in mission.get("tasks", [])}

    def load(self, path: Path):
        try:
            content = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.errors.append(f"{path.name}: {error}")
            return None
        if content is None:
            self.errors.append(f"{path.name}: empty")
        return content

    def fields(self, where: str, entry, required: set[str], allowed: set[str]) -> bool:
        """Every required field is there and not empty, and there is no unknown one. Own fields start with x-."""
        if not isinstance(entry, dict):
            self.errors.append(f"{where}: expected fields, found {type(entry).__name__}")
            return False
        self.errors += [
            f"{where}: missing {name}" for name in sorted(required) if entry.get(name) in (None, "", [], {})
        ]
        unknown = [name for name in entry if name not in allowed and not str(name).startswith("x-")]
        self.errors += [f"{where}: unknown field {name}" for name in unknown]
        return True

    def one_of(self, where: str, name: str, value, allowed: set[str]):
        if value is not None and value not in allowed:
            self.errors.append(f"{where}: {name} is {value!r}, not one of {', '.join(sorted(allowed))}")

    def evidence(self, where: str, value):
        path = str(value).split("#")[0]
        if not path.startswith("https://") and not (self.root / path).exists():
            self.errors.append(f"{where}: evidence {path} does not exist")

    def unfilled(self, where: str, path: Path):
        text = path.read_text(encoding="utf-8")
        left = sorted(mark for mark in placeholders(path.name) if mark in text)
        self.errors += [f"{where}: replace {mark} from the template" for mark in left]

    def reproduction(self, where: str, entry, folder: Path):
        if not self.fields(where, entry, REQUIRED, REQUIRED | OPTIONAL):
            return
        self.one_of(where, "outcome", entry.get("outcome"), OUTCOMES)
        self.one_of(where, "kind", entry.get("kind"), KINDS)
        if not re.fullmatch(r"v\d+", str(entry.get("version", "v0"))) and str(entry.get("paper")).startswith("arxiv/"):
            self.errors.append(f"{where}: version is {entry['version']!r}, not a version such as v2")
        library = entry.get("library")
        if library and library != "none" and not str(library).startswith("https://"):
            self.errors.append(f"{where}: library is neither a link nor none")

        task = str(entry.get("task", "")).removeprefix("LionSR/sykx#")
        if not task:
            self.errors.append(f"{where}: missing task")
        elif task not in self.papers:
            self.errors.append(f"{where}: task {task} is not in mission.yaml")
        else:
            if task != folder.name:
                self.errors.append(f"{where}: task {task} is in the folder {folder.name}")
            if self.papers[task] != entry.get("paper"):
                self.errors.append(f"{where}: the paper of task {task} is {self.papers[task]}")

        if entry.get("ai") != "none":
            for k, tool in enumerate(entry.get("ai") or []):
                known = self.fields(f"{where}: ai {k + 1}", tool, {"model", "agent", "did"}, {"model", "agent", "did"})
                if known and not re.search(r"\d", str(tool.get("model"))):
                    self.errors.append(f"{where}: ai {k + 1}: give the version of {tool.get('model')}")

        claims = entry.get("claims")
        if claims and not isinstance(claims, list):
            self.errors.append(f"{where}: claims is not a list")
        claims = claims if isinstance(claims, list) else []
        for k, claim in enumerate(claims):
            name = claim.get("target", k + 1) if isinstance(claim, dict) else k + 1
            place = f"{where}: claim {name}"
            if not self.fields(place, claim, CLAIM, CLAIM | {"limits"}):
                continue
            self.one_of(place, "outcome", claim.get("outcome"), OUTCOMES)
            if claim.get("outcome") != "reproduced" and not claim.get("limits"):
                self.errors.append(f"{place}: missing limits, needed unless the outcome is reproduced")
            if claim.get("evidence"):
                self.evidence(place, claim["evidence"])
        outcomes = {claim.get("outcome") for claim in claims if isinstance(claim, dict)}
        if outcomes and outcomes <= OUTCOMES and entry.get("outcome") != overall(outcomes):
            self.errors.append(f"{where}: the claims add up to {overall(outcomes)}, not {entry.get('outcome')}")

    def ledger(self, where: str, text: str, outcomes: set[str]):
        """The verdicts are in the last column of the tables in this section, under the heading Verdict."""
        section = re.search(r"^## Ledger\b.*?$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        if section is None:
            self.errors.append(f"{where}: missing the section Ledger")
            return
        verdicts = []
        for table in re.findall(r"(?:^\|.*\n?)+", section[1], re.MULTILINE):
            last = [line.strip().strip("|").split("|")[-1].strip().strip("*") for line in table.splitlines()]
            if last[0] == "Verdict":
                verdicts += last[2:]
        self.notes += [f"{where}: unknown verdict {v!r}" for v in sorted(set(verdicts)) if not v.startswith(VERDICTS)]
        if any(v.startswith("discrepancy") for v in verdicts) and outcomes and "discrepancy" not in outcomes:
            self.errors.append(f"{where}: the ledger has a discrepancy and reproduction.yaml does not")

    def record(self, folder: Path):
        name = str(folder.relative_to(self.root))
        path, outcomes = folder / "reproduction.yaml", set()
        if not path.exists():
            self.errors.append(f"{name}: missing reproduction.yaml")
        elif (content := self.load(path)) is not None:
            where = f"{name}/reproduction.yaml"
            self.unfilled(where, path)
            if self.fields(where, content, {"reproductions"}, {"protocol", "reproductions"}):
                for entry in content.get("reproductions") or []:
                    self.reproduction(where, entry, folder)
                    outcomes.add(entry.get("outcome") if isinstance(entry, dict) else None)

        readme = folder / "README.md"
        if not readme.exists():
            self.errors.append(f"{name}: missing README.md")
        else:
            self.unfilled(f"{name}/README.md", readme)
            self.ledger(f"{name}/README.md", readme.read_text(encoding="utf-8"), outcomes)
        audit = folder / "audit.md"
        if not audit.exists():
            self.notes.append(f"{name}: no audit.md yet")
        elif not re.search(r"\b[0-9a-f]{7,40}\b", audit.read_text(encoding="utf-8")):
            self.notes.append(f"{name}/audit.md: does not name the commit that was audited")

        for file in sorted(path for path in folder.rglob("*") if path.is_file()):
            place = str(file.relative_to(self.root))
            if file.stat().st_size > MAX_BYTES:
                self.errors.append(f"{place}: larger than 10 MB")
            if "data" in file.relative_to(folder).parts[:-1] and file.suffix not in DATA:
                self.notes.append(f"{place}: data should be CSV or NetCDF")

    def queue(self, path: Path):
        content = self.load(path)
        if content is None:
            return
        for group in ("runs", "checks"):
            for name, entry in (content.get(group) or {}).items():
                where = f"{path.relative_to(self.root)}: {name}"
                if not self.fields(where, entry, {"task", "refs", "needs", "target", "compare"}, QUEUE_FIELDS):
                    continue
                self.one_of(where, "needs", entry.get("needs"), NEEDS)
                if entry.get("task") and entry["task"] not in self.papers:
                    self.errors.append(f"{where}: task {entry['task']} is not in mission.yaml")
                if entry.get("evidence"):
                    self.evidence(where, entry["evidence"])

    def run(self):
        folder = self.root / "benchmarks"
        records = sorted(p for p in folder.glob("*") if p.is_dir() and not p.name.startswith(("_", ".")))
        for record in records:
            self.record(record)
        if (folder / "queue.yml").exists():
            self.queue(folder / "queue.yml")
        return [record.name for record in records]


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).parent.parent)
    parser.add_argument("--mission", type=Path)
    options = parser.parse_args(arguments)
    check = Checker(options.root.resolve(), options.mission)
    names = check.run()
    for note in check.notes:
        print(f"note: {note}")
    for error in check.errors:
        print(f"error: {error}")
    print(f"{len(names)} records ({', '.join(names) or 'none'}), {len(check.errors)} errors, {len(check.notes)} notes")
    return 1 if check.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
