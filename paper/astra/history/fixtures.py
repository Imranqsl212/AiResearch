"""Verify the two historical timing fixtures. Downloads require --fetch."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zoneinfo import ZoneInfo, TZPATH

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / ".local_private/c5_external_20261124"
LOCK = ROOT / "external_checker_audit_20261124/sources.json"
LOCK_SHA = "d1f8ba45f3247f2345cb0b9c9b14f96a712f7810bc6d6ea4349a1d9646f9c124"


def checked(data, label, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {label}. Preserve the existing manifest.")
    return data


def retrieve(cache, source, fetch, name, url, expected):
    target = cache / name
    if target.exists():
        checked(target.read_bytes(), name, expected)
    else:
        if source is not None:
            raw = (source / name).read_bytes()
        elif fetch:
            with urlopen(url, timeout=60) as response:
                raw = response.read(2_000_000)
        else:
            raise FileNotFoundError(f"Missing {name}. Supply a verified --from-cache or opt into --fetch.")
        checked(raw, name, expected)
        target.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=target.parent) as tmp:
            tmp.write(raw)
            tmp.flush()
            # Atomic install without overwriting a concurrent writer.
            target.hardlink_to(tmp.name)
    print(expected, name)
    return target


def verify(cache=CACHE, source=None, fetch=False):
    manifest = json.loads(checked(LOCK.read_bytes(), LOCK.name, LOCK_SHA))
    checked(LOCK.with_name("selection.md").read_bytes(), "selection.md", manifest["selection_sha256"])
    for case in manifest["cases"]:
        key = case["cache_key"]
        if key not in ("order", "fold"):
            continue
        repo, parent = case["repo"], case["parent"]
        for rev in (parent, case["fix"]):
            for path, expected in case["files_by_revision"][rev].items():
                retrieve(cache, source, fetch, f"{key}/{rev}/{path}",
                         f"https://raw.githubusercontent.com/{repo}/{rev}/{path}", expected)
        if key == "fold":
            archive = retrieve(cache, source, fetch, case["id"] + ".tar.gz",
                               f"https://codeload.github.com/{repo}/legacy.tar.gz/{parent}",
                               case["parent_archive_sha256"])
            with tarfile.open(archive, "r:gz") as tar:
                prefix = tar.next().name.split("/")[0]
                if not prefix.endswith("-" + parent[:7]):
                    raise ValueError("Unexpected dateutil archive revision")
                for path, expected in case["files_by_revision"][parent].items():
                    checked(tar.extractfile(prefix + "/" + path).read(), path, expected)
    # The fixture calls an isolated Python child, so the dependency must be
    # present in that interpreter even if this verifier is invoked with -S.
    version = subprocess.check_output([sys.executable, "-I", "-B", "-c",
                                       "import six; print(six.__version__)"], text=True).strip()
    if version != "1.17.0":
        raise ValueError(f"Use six==1.17.0 in the test environment. Found {version}")
    print("six", version)
    for name in ("US/Eastern", "America/New_York"):
        path = next((Path(d) / name for d in TZPATH if (Path(d) / name).is_file()), None)
        if path is None:
            raise ValueError(f"Install system tzdata with {name} in this test environment.")
        zone = ZoneInfo(name)
        folds = [datetime(2020, 11, 1, 1, tzinfo=zone, fold=f).utcoffset().total_seconds() for f in (0, 1)]
        if folds != [-14400, -18000]:
            raise ValueError(f"Unexpected fold semantics for {name}: {folds}")
        print(sha256(path.read_bytes()).hexdigest(), name, folds)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=CACHE, help="default is the historical tests' local cache")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--from-cache", type=Path, help="copy just the pinned files from an existing cache")
    mode.add_argument("--fetch", action="store_true", help="download missing public files from GitHub")
    args = p.parse_args()
    verify(args.cache, args.from_cache, args.fetch)
