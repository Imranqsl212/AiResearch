"""Run the original study software in fresh, separate temporary extractions.

All input archives are checked against known SHA-256 values before extraction.
This is an offline reproduction, not a package installer or an inference client.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from history import ARCHIVES, OUT, checked_archive
from records import ROOT, SRC, file_hash, require

INTENT = "paper.caller_study.revision.intent."
SAMPLE = "paper.caller_study.revision.github_sample."


def extract(archive, root, max_size=100_000_000):
    """Copy regular files only. Reject ambiguous paths even on a case-insensitive disk."""
    entries = archive.infolist()
    require(0 < len(entries) <= 5000 and sum(e.file_size for e in entries) <= max_size, "archive size")
    seen = set()
    for item in entries:
        rel = PurePosixPath(item.filename)
        require(rel.parts and not rel.is_absolute() and str(rel) == item.filename and "\\" not in item.filename
                and ".." not in rel.parts and item.filename.casefold() not in seen
                and not stat.S_ISLNK(item.external_attr >> 16) and not item.is_dir(), "archive member")
        seen.add(item.filename.casefold())
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        require(dst.resolve().is_relative_to(root.resolve()), "extraction path")
        with archive.open(item) as source, dst.open("xb") as target:
            shutil.copyfileobj(source, target, 131072)


def launch(cwd, *args, node=False):
    command = [shutil.which("node")] if node else [sys.executable, "-BS"]
    require(command[0] is not None, "Node.js required for optional JavaScript replay")
    env = {k: os.environ[k] for k in ("PATH", "TMPDIR", "SYSTEMROOT") if k in os.environ}
    env.update(PYTHONNOUSERSITE="1", LC_ALL="C", LANG="C", LC_CTYPE="C", PYTHONUTF8="1")
    print("Running", *args, flush=True)
    subprocess.run([*command, *args], cwd=cwd, env=env, check=True, timeout=1800, stdin=subprocess.DEVNULL)


def public_checksums():
    path = OUT / "Intent"
    records = (path / "Public.sha256").read_text().splitlines()
    seen = set()
    for row in records:
        digest, name = row.split("  ", 1)
        p = (path / name).resolve()
        require(p.is_relative_to(ROOT) and p not in seen and file_hash(p) == digest, "public list " + name)
        seen.add(p)
    require(len(seen) == 38, "Public.sha256 length")
    print(len(seen), "public file hashes match.", flush=True)


def repeat(directory, number, deep=False, browser=False):
    def run(*args):
        launch(directory, *args)
    with checked_archive(number) as data:
        extract(data, directory)
    if number == 8:
        run("-m", INTENT+"offline", "all")
        run("-m", "unittest", "discover", "-s", "paper/caller_study/revision/intent", "-t", ".", "-q")
        run("walkthrough.py")
        if browser:
            launch(directory, SRC+"test_viewer.cjs", "Explorer.html", node=True)
        if deep:
            run("-m", INTENT+"offline", "deep", "--archive-dir", str(OUT/"Combined"))
            run("cross_files.py", str(OUT/"Intent"), "--local")
    if number == 9:
        run("check_files.py")
        for operation in ("calculate", "validate"):
            run("-m", INTENT+"continuation", operation, "inputs", "rebuilt")
        run("check_files.py", "rebuilt")
        run("-m", "unittest", "discover", "-s", "paper/caller_study/revision/github_sample", "-t", ".", "-q")
        run("-m", "unittest", INTENT+"test_cpu_stage", "-q")
    if number == 6:
        run("check_files.py")
        run("-m", "unittest", "discover", "-s", "paper/caller_study/revision/github_sample", "-t", ".", "-q")
        for operation in ("analyze", "validate"):
            run("-m", SAMPLE+operation, "inputs", "reproduced")
        run("-m", SAMPLE+"audit_snapshots", "inputs", "reproduced", "scratch", "--plan-only")
        run("check_files.py", "reproduced")
        run("-m", SAMPLE+"paper_tables", "reproduced")
        if deep:
            run("-m", SAMPLE+"previous_tables", str(ARCHIVES[4][0]), str(ARCHIVES[5][0]))
            run("-m", SAMPLE+"raw_verify", "inputs/choices", str(ARCHIVES[1][0]), str(ARCHIVES[2][0]))
    if number == 5:
        root = directory/"S5"
        launch(root, "-m", "unittest", "extension.test_baselines", "extension.test_external", "-q")
        launch(root, "extension/baselines.py", "inputs/initial.json", "inputs/followup.json", "work/earlier")
        reference = root/"Statistics/earlier"
        for p in reference.glob("*.csv"):
            require(file_hash(p) == file_hash(root/"work/earlier"/p.name), "S5 baseline " + p.name)
    print(f"Verified S{number} in a clean extraction.", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", type=int, choices=(5, 6, 8, 9), nargs="+", default=[8, 9, 5, 6])
    ap.add_argument("--deep", action="store_true", help="full checkout with the larger S1 through S4 inputs")
    ap.add_argument("--viewer", action="store_true", help="also run offline Node.js viewer checks")
    a = ap.parse_args()
    require(sys.version_info[:2] == (3, 11) and sys.implementation.name == "cpython", "use CPython 3.11")
    if a.deep:
        public_checksums()
        for i, (f, checksum) in ARCHIVES.items():
            require(file_hash(f) == checksum, f"S{i} hash")
    for n in a.only:
        with tempfile.TemporaryDirectory(prefix=f"tse-s{n}-") as directory:
            root = Path(directory)
            require(shutil.disk_usage(root).free >= 2**30, "less than 1 GiB of working space")
            repeat(root, n, a.deep, a.viewer)
    print("Original archive replay finished. Temporary extractions removed.")


if __name__ == "__main__":
    main()
