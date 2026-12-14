"""Verify the frozen sources, rebuild in a fresh directory, and check Lean's axiom reports."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen

LTS = "385f48c79da9941970640ee8a9b8c921094c8423"
MATHLIB = "0df444a360eaa60ab8c11dca51a86af692955474"
FORMAL_CONJECTURES = "9097e2f90e66d2f6244209cb1c07f7120d17ec53"
ROOT = Path(__file__).resolve().parent
PROBLEM = "a268755"
STATEMENT_SHA = "109fd6acb939f5c437cbb3fe568470b507dcc9d9153b4216bff35d1c063786e9"
FILES = [
    ("reductions/oeis-a268755.R1.lean", "OMAReductions/R_oeis_a268755_R1.lean",
     "ec33f93a7157ff46b7caebaae337a618c1314dffd26113b1a4170855d587a129"),
    ("proofs/oeis-a268755.R1.H1.lean", "RecurrenceProof.lean",
     "580b781af5527531cbdef49b43f66696ee343f576088da32f04169b87ddb44f4"),
    ("Audit268755.lean", "Audit268755.lean",
     "7dcbd7783645f39aa070719c170847bdb55de9984e6c12ed5fefd369cab75d34"),
]
EXPECTED = {"every_row_has_unbounded_followers", "pair_conjecture_from_descent"}
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def check_bytes(contents, expected, label):
    if sha256(contents).hexdigest() != expected:
        raise SystemExit(f"SHA256 mismatch for {label}. Check revision and LF line endings.")
    print("Verified", label, flush=True)
    return contents


def read_statement(path):
    if path:
        raw = path.read_bytes()
    else:
        url = ("https://api.github.com/repos/lefttosolve2/open-math-agents/"
               f"contents/statements/oeis-{PROBLEM}.lean?ref={LTS}")
        request = Request(url, headers={"Accept": "application/vnd.github.raw+json"})
        with urlopen(request, timeout=30) as response:
            raw = response.read()
    return check_bytes(raw, STATEMENT_SHA, f"upstream statement for {PROBLEM}")


def run(project, *cmd):
    env = os.environ.copy()
    for key in ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT", "ELAN_TOOLCHAIN"):
        env.pop(key, None)
    return subprocess.check_output(cmd, cwd=project, env=env, encoding="utf-8").strip()


def require_revision(checkout, revision):
    if run(checkout, "git", "rev-parse", "HEAD") != revision:
        raise SystemExit(f"Expected {revision} in {checkout}")


def lake_environment(project):
    project = project.resolve()
    mathlib = project
    if (project / ".lake/packages/mathlib").is_dir():
        require_revision(project, FORMAL_CONJECTURES)
        mathlib = project / ".lake/packages/mathlib"
    require_revision(mathlib, MATHLIB)
    version = run(project, "lake", "env", "lean", "--version")
    if "version 4.33.1," not in version:
        raise SystemExit(f"Expected Lean 4.33.1, got {version}")
    print(version, flush=True)
    return run(project, "lake", "env", "printenv", "LEAN_PATH")


def build(project, scratch, sources):
    env = os.environ.copy()
    for key in ("LEAN_SRC_PATH", "LEAN_SYSROOT", "ELAN_TOOLCHAIN"):
        env.pop(key, None)
    env["LEAN_PATH"] = str(scratch) + os.pathsep + lake_environment(project)
    for name, raw in sources:
        source = scratch / name
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(raw)
        command = ["lean", f"--root={scratch}", "-o", str(source.with_suffix(".olean")), str(source)]
        result = subprocess.run(command, cwd=project, env=env, text=True, encoding="utf-8",
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(result.stdout, end="", flush=True)
        result.check_returncode()
    reports = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", result.stdout)
    if {name for name, _ in reports} != EXPECTED:
        raise SystemExit("Some expected axiom reports are missing or unexpected.")
    for name, deps in reports:
        if {item.strip() for item in deps.split(",")} != AXIOMS:
            raise SystemExit(f"Unexpected dependencies for {name}: {deps}")
    print(f"Verified {len(reports)} axiom reports.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sources-only", action="store_true", help="verify hashes without Lean")
    mode.add_argument("--mathlib", type=Path, help="configured Mathlib or formal-conjectures checkout")
    parser.add_argument("--statement", type=Path, help="read the pinned statement from disk")
    args = parser.parse_args()
    sources = [(f"OMAStatements/S_oeis_{PROBLEM}.lean", read_statement(args.statement))]
    for filename, module, digest in FILES:
        raw = (ROOT / "formalization" / filename).read_bytes()
        sources.append((module, check_bytes(raw, digest, filename)))
    if not args.sources_only:
        with TemporaryDirectory() as directory:
            build(args.mathlib, Path(directory).resolve(), sources)


if __name__ == "__main__":
    main()
