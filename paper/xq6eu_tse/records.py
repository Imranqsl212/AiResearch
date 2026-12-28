"""Data-only readers shared by the audit. Never imports the archived programs."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INTENT = ROOT / "paper/caller_study"
SRC = "paper/caller_study/revision/intent/"
OUT = INTENT / "output/Intent"
PANEL = "Statistics/Panel/panel.json"
HEAD = "48eb3ccb3b54fa21c7ca86402fc55c5bf54f8b90"
PIDS = tuple(f"P{i:02}" for i in range(1, 31))
S8 = OUT / "S8_File.zip"
S9 = OUT / "S9_File.zip"
S8_SHA = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
S9_SHA = "5091b426880e445850c788549dbffc9266faeab1027eb229bb37ba8c2087a6ed"
LOCK = {
    "panel.json": "900b856ddeebee3e1be29d4e9a8316935ee2e1b7de9c094b6508c060923e18fe",
    "panel.py": "94079ab16911f46d904680926818d3f5c8383d79e1eabc3021120600f0675b53",
    "schedule.py": "bfe57f908dd9121c8100b74a1400c8d5e2d65d4fe71aff6e4220411e319ee319",
    "packages.json": "868b0db2daf6798fe240b822e502a864777d18a892965f4ce884bb2ee69d98af",
    "models.json": "a43ce58b24df43d6dcb020986817a4b7b707f22a8bad461fffb757bd32128337",
}
REGISTERED = "2026-12-22T14:24:45.901938Z"
DEADLINE = "2026-12-22T21:30:00Z"
DOI = "10.17605/OSF.IO/XQ6EU"


def require(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def file_hash(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def instant(s):
    t = datetime.fromisoformat(s)
    require(t.tzinfo and t.utcoffset().total_seconds() == 0, "UTC timestamp required")
    return t.astimezone(timezone.utc)


def unique(fields):
    out = {}
    for k, v in fields:
        require(k not in out, f"duplicate JSON field {k}")
        out[k] = v
    return out


def decode(content):
    def reject(number):
        raise ValueError(f"Non-finite {number}")
    return json.loads(content, object_pairs_hook=unique, parse_constant=reject)


def wire(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False, sort_keys=True,
                      allow_nan=False).encode("utf-8")


def pretty(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False, sort_keys=True) + "\n").encode()


def tabulate(rows):
    buf = io.StringIO(newline="")
    it = iter(rows)
    row = next(it)
    keys = list(row)
    w = csv.DictWriter(buf, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    w.writerow(row)
    for row in it:
        require(list(row) == keys, "inconsistent table columns")
        w.writerow(row)
    return buf.getvalue().encode()


def pin(raw, expected, name):
    require(sha(raw) == expected, "SHA-256 mismatch " + str(name))


def members(z, manifest):
    entries = z.namelist()
    require(len(entries) == len(set(entries)), "duplicate ZIP member")
    expected = {}
    for line in z.read(manifest).decode().splitlines():
        h, name = line.split("  ", 1)
        path = PurePosixPath(name)
        require(name not in expected and not path.is_absolute() and ".." not in path.parts
                and str(path) == name and "\\" not in name, f"ambiguous ZIP path {name}")
        expected[name] = h
    require(set(expected) == set(entries) - {manifest}, "archive inventory")
    for name, h in expected.items():
        pin(z.read(name), h, name)
    return expected


class Source:
    """Reads the checksum-pinned public S8 in the checkout or review packet."""

    def __init__(self, path=S8):
        self.path = Path(path)
        require(file_hash(self.path) == S8_SHA, "S8 digest")
        self.z = ZipFile(self.path)
        try:
            self.digests = members(self.z, "SHA256SUMS.txt")
        except Exception:
            self.z.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.z.close()

    def raw(self, member):
        return self.z.read(member)

    def obj(self, member):
        return decode(self.raw(member))

    def csv(self, member):
        with self.z.open(member) as f, io.TextIOWrapper(f, encoding="utf8", newline="") as rows:
            yield from csv.DictReader(rows)


def render(path, data, write=False):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    else:
        require(path.is_file() and path.read_bytes() == data, f"stale output {path.name}")
