"""Build private review files S2 and S3 or check the three extracted supplements."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tempfile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from ..followup import batches, pack
from ..kaggle import audit


ROOT = Path(__file__).resolve().parents[3]
BASE = "paper/caller_study"
OUT = ROOT / BASE / "output"
SOURCE = ROOT / ".research-state" / "kaggle-followup"
DATA = "followup-data"
FIRST = ("seven", "large")
MAIN = ("seven", "large", "small", "repeat", "other", "cross")
EXTRA = ("prior-seven", "prior-large", "length-seven", "length-large-first",
         "length-large-second", "prior-matched", "length-matched", "prior-tiny",
         "length-tiny", "prior-diverse", "length-diverse", "prior-twelve",
         "length-twelve", "prior-compact", "length-compact")
ALL = MAIN + EXTRA
PARTIAL = {"mn": 1614, "p4": 491}
FOLLOWUP = (
    "__init__.py", "PROTOCOL.md", "SUPPLEMENT.md", "models.json",
    "batches.py", "bridge.py", "gpu.py", "pack.py", "panel_results.py",
    "panels.py", "placebo.py", "recount.py", "recovery.py",
    "test_bridge.py", "test_panels.py", "test_placebo.py", "test_recovery.py",
)
REVISION = ("__init__.py", "analysis.py", "diagnostics.py", "metrics.py", "package.py")
OPTIONAL = ("test_revision.py", "test_diagnostics.py")
LISTS = ("SHA256SUMS", "S2_SHA256SUMS", "S3_SHA256SUMS")
PRIVATE = re.compile(
    rb"/(?:users|home)/[\w.-]+/|/private/var/folders/[a-z0-9]+/|-----begin [a-z ]*private key-----"
    rb"|(?:github_pat_|gh[pousr]_|hf_|kgat_)[a-z0-9_-]{16,}|kaggle_(?:api_token|key)\s*="
    rb"|authorization:\s*bearer\s+\S+"
)
EMAIL = re.compile(rb"[a-z0-9_.+-]@[a-z0-9_.-]+\.[a-z]{2,}")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def member(name):
    p = PurePosixPath(name)
    require(p.parts and not p.is_absolute() and p.as_posix() == name and
            all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9._-]*", part) for part in p.parts),
            "Invalid member path")
    return name


def load(root, name):
    path = root / member(name)
    require(path.resolve() == path and path.is_file(), "Missing file or symlink: " + name)
    return path.read_bytes()


def listing(raw):
    hashes = {}
    for line in raw.decode("utf-8").splitlines():
        h, name = line.split("  ", 1)
        require(re.fullmatch("[0-9a-f]{64}", h) and member(name) not in hashes,
                "Invalid or duplicate checksum entry")
        hashes[name] = h
    require(hashes, "Empty checksums")
    return hashes


def inspect_zip(path, manifest):
    with ZipFile(path) as archive:
        names = archive.namelist()
        hashes = listing(archive.read(manifest))
        require(len(names) == len(hashes) + 1 and set(names) == set(hashes) | {manifest},
                "Unexpected member in " + path.name)
        for name, expected in hashes.items():
            require(digest(archive.read(name)) == expected, "Checksum mismatch: " + name)
    return set(names)


def plan():
    require(set(MAIN) == set(pack.GROUPS) and set(ALL) == set(FIRST + ("small", "repeat") +
            tuple(batches.JOBS)) and len(ALL) == len(set(ALL)) == 21, "Study roster changed")
    for key in ALL:
        if key in MAIN:
            families = pack.GROUPS[key]
            n = 16320 if key == "repeat" else 20848
        else:
            families, _, start, end, _ = batches.JOBS[key]
            n = end - start
        counts = PARTIAL if key == "length-twelve" else dict.fromkeys(families, n)
        require(set(counts) == set(families), "Unexpected profile roster")
        yield key, counts


def records(families):
    yield "machine.json"
    yield "outcome.json"
    for family in families:
        yield family + ".json"
        yield family + ".jsonl.gz"


def code_members():
    for name in FOLLOWUP:
        yield f"{BASE}/followup/{name}"
    for name in REVISION + OPTIONAL:
        path = f"{BASE}/revision/{name}"
        if name in REVISION or (ROOT / path).is_file():
            yield path


def expected_parts():
    second = {"REPLAY.md", DATA + "/budget/queue.json", *code_members()}
    third = set()
    for key, families in plan():
        target = second if key in MAIN else third
        target.update(f"{DATA}/{key}/{file}" for file in records(families))
    return second, third


def read_queue():
    # Never copy the local queue, which also identifies a private account.
    raw = json.loads(load(SOURCE, "budget/queue.json"))
    require(set(raw["jobs"]) == set(ALL) - set(FIRST), "Incomplete launch log")
    jobs = {}
    for key, row in raw["jobs"].items():
        require(type(row["seconds"]) is int and type(row["limit"]) is int and
                0 < row["seconds"] < row["limit"] <= 31500 and
                re.fullmatch("[a-f0-9]{64}", row["digest"]), "Launch log: " + key)
        jobs[key] = {k: row[k] for k in ("seconds", "limit", "digest")}
    owner = raw["user"].lower().encode()
    require(owner and re.fullmatch(rb"[a-z0-9_-]+", owner), "Account filter unavailable")
    return owner, jobs


def receipts(source, key, counts, jobs):
    prefix = key if key in FIRST else "budget/outputs/" + key + "/choice"
    status = json.loads(load(source, prefix + "/outcome.json"))
    require(set(status) == {"study", "finished", "complete", "errors", "lanes"} and
            not status["errors"] and status["complete"] is (key != "length-twelve") and
            set(status["lanes"]) == set(counts), "Unexpected completion status: " + key)
    if key in jobs:
        require(status["study"] == jobs[key]["digest"], "Wrong study: " + key)
    catalog = pack.catalog()
    for name in records(counts):
        raw = load(source, prefix + "/" + name)
        if name.endswith(".gz"):
            family = name.split(".")[0]
            lane = status["lanes"][family]
            require(lane == dict(starts=counts[family], ends=counts[family],
                                 responses=counts[family], offset=0, digest=digest(raw)),
                    "Incorrect coverage or receipt hash: " + key + "/" + family)
        else:
            info = json.loads(raw)
            require(info["study"] == status["study"], "Inconsistent study header")
            if name == "machine.json":
                require(set(info) == {"architecture", "devices", "python", "started", "study", "system"}
                        and all(set(d) == {"driver", "mem", "name"} for d in info["devices"].values()),
                        "Unexpected host metadata")
            elif name != "outcome.json":
                require(set(info) == {"study", "profile", "preflight"} and len(info["preflight"]) == 4,
                        "Unexpected model metadata")
                audit.check_profile(catalog[name.split(".")[0]], info["profile"])
                for warmup in info["preflight"]:
                    require(set(warmup) == {"request", "result"} and
                            re.fullmatch("[a-f0-9]{64}", warmup["request"]), "Warmup fields")
                    audit.check_result(warmup["result"], info["profile"], 16)
        yield f"{DATA}/{key}/{name}", raw


def content(part, jobs):
    if part == 2:
        yield "REPLAY.md", load(ROOT, BASE + "/revision/REPLAY.md")
        yield DATA + "/budget/queue.json", (json.dumps({"jobs": jobs}, sort_keys=True,
                                                       separators=(",", ":")) + "\n").encode()
        for path in code_members():
            yield path, load(ROOT, path)
    for key, counts in plan():
        if (key in MAIN) == (part == 2):
            yield from receipts(SOURCE, key, counts, jobs)


def check_for_private(name, data, owner):
    # Examine decompressed data without printing any matched text.
    raw = (gzip.decompress(data) if name.endswith(".gz") else data).lower()
    prefixes = (b"/users/", b"/home/", b"/private/var/", b"-----", b"github_", b"gh",
                b"hf_", b"kgat_", b"kaggle_", b"authorization")
    # An app.route decorator after a JSON line break would otherwise
    # be mistaken for an address starting with the letter n.
    decorator = b"@app.route("
    addresses = raw.replace(b"\\n"+decorator, b"\n"+decorator) if name.endswith(".gz") and b"@" in raw else raw
    require(owner not in raw and not (b"@" in addresses and EMAIL.search(addresses)) and
            not (any(p in raw for p in prefixes) and PRIVATE.search(raw)),
            "Inspect before sharing: " + name)


def write_part(path, part, owner, jobs, expected):
    hashes = {}
    manifest = LISTS[part - 1]
    with ZipFile(path, "w", allowZip64=False) as archive:
        for name, data in content(part, jobs):
            require(name in expected and name not in hashes, "Unexpected or repeated member")
            check_for_private(name, data, owner)
            hashes[name] = digest(data)
            # outcome.json identifies the compressed bytes, including the original gzip header.
            method = ZIP_STORED if name.endswith(".gz") else ZIP_DEFLATED
            archive.writestr(ZipInfo(member(name)), data, compress_type=method,
                             compresslevel=None if method == ZIP_STORED else 9)
        require(hashes.keys() == expected, "Missing archive member")
        text = "".join(f"{hashes[k]}  {k}\n" for k in sorted(hashes))
        archive.writestr(ZipInfo(manifest), text, compress_type=ZIP_DEFLATED, compresslevel=9)
    require(path.stat().st_size < 50_000_000, "Archive is over the file limit")
    return inspect_zip(path, manifest)


def build():
    existing = inspect_zip(OUT / "S1_File.zip", LISTS[0])
    require({BASE + "/verify.py", BASE + "/kaggle/audit.py", BASE + "/records/kaggle/outcome.json"}
            <= existing, "Missing initial study in S1")
    owner, jobs = read_queue()
    target = OUT / "Combined"
    target.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as stage:
        parts = []
        for part, expected in enumerate(expected_parts(), 2):
            path = Path(stage) / f"S{part}_File.zip"
            names = write_part(path, part, owner, jobs, expected)
            require(not names.intersection(existing), "Archives would overwrite one another")
            existing.update(names)
            parts.append(path)
        require(sum(p.stat().st_size for p in parts) < 85_000_000, "Check supplement sizes")
        for path in parts:
            size, checksum = path.stat().st_size, digest(path.read_bytes())
            path.replace(target / path.name)
            print(path.name, size, "bytes", checksum)


def verify():
    """Use the extracted archives only. No project checkout or local account is needed."""
    seen = set(LISTS)
    for manifest, expected in zip(LISTS, (None, *expected_parts()), strict=True):
        hashes = listing(load(ROOT, manifest))
        require(not seen.intersection(hashes), "Overlapping supplement contents")
        require(expected is None or hashes.keys() == expected, "Missing follow-up component")
        for name, checksum in hashes.items():
            require(digest(load(ROOT, name)) == checksum, "Checksum mismatch: " + name)
        seen.update(hashes)
        print(manifest, len(hashes), "verified files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="Assemble S2 and S3 in the source checkout")
    mode.add_argument("--verify", action="store_true", help="Check the combined extracted files")
    if parser.parse_args().write:
        build()
    else:
        verify()
