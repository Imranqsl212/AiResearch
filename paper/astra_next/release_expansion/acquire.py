"""Publish only pins. Read immutable PyPI archives into a user-selected cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import gzip
import json
from pathlib import Path
import re
import time

from ..record import check, create, digest, dump
from ..release_defaults import archive

HERE = Path(__file__).resolve().parent
PINS = HERE / "extra.json.gz"


def additional():
    rows = [row.split()[1:] for row in (HERE / "additional.tsv").read_text().splitlines()]
    names = [archive.normalize(k) for row in rows for k in row]
    check(len(set(names)) == len(names) and not set(names) & set(archive.frame()), "duplicate")
    check(all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", k) for k in names), "package name")
    return names


def index(project, cache, online):
    path = cache / (project + ".json")
    if online and not path.exists():
        raw = archive.fetch(f"https://pypi.org/simple/{project}/", archive.FIELD, 24*1024**2)
        archive.choices(project, json.loads(raw))
        create(path, raw)
    return archive.choices(project, json.loads(path.read_bytes()))


def endpoints(series):
    valid = [x for x in series if archive.status(x) == "available"]
    if valid and valid[0]["sha256"] != valid[-1]["sha256"]:
        check(valid[0]["utc"] < valid[-1]["utc"], "reversed release dates")
        return valid[0], valid[-1]
    return ()


def load():
    out = json.loads(gzip.decompress(PINS.read_bytes()))
    check(set(out) == set(additional()), "extra coverage")
    for k, series in out.items():
        check(len(series) == len(archive.CUTOFFS), "cutoffs")
        for x, y in zip(series, archive.CUTOFFS):
            if x is None:
                continue
            check(archive.version(k, x["name"]) and int(x["utc"][:4]) < y and
                  x["size"] > 0 and re.fullmatch(r"[0-9a-f]{64}", x["sha256"]), "pin")
            archive.verify_url(x["url"], x["name"])
    return {**archive.load(), **out}


def batch(names, task):
    results = {}
    errors = {}
    for attempt in range(3):
        missing = sorted(set(names) - set(results))
        if not missing:
            return {k: results[k] for k in names}
        if attempt:
            time.sleep(3 * attempt)
        with ThreadPoolExecutor(max_workers=4) as executor:
            jobs = {executor.submit(task, key): key for key in missing}
            for future in as_completed(jobs):
                key = jobs[future]
                try:
                    results[key] = future.result()
                except Exception as exc:
                    errors[key] = str(exc)
                    print("problem", key, exc, flush=True)
                if len(results) % 20 == 0:
                    print(len(results), "of", len(names), flush=True)
    check(set(names) == set(results), f"unresolved {set(names)-set(results)} {errors}")
    return {k: results[k] for k in names}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--pin", action="store_true", help="initial index snapshot only")
    p.add_argument("--existing", type=Path, help="optional read-only archive cache")
    args = p.parse_args()
    if args.download:
        args.cache.mkdir(exist_ok=True, parents=True)
    if args.pin:
        data = batch(additional(), lambda k: index(k, args.cache, args.download))
        if not PINS.exists():
            create(PINS, gzip.compress((dump(data) + "\n").encode(), mtime=0))
        check(data == json.loads(gzip.decompress(PINS.read_bytes())), "pins differ")
    pins = [x for series in load().values() for x in endpoints(series)]
    sources = {x["sha256"]: x for x in pins}

    def check_archive(sha):
        dest = args.cache
        if args.existing and (args.existing / (sha + ".tar.gz")).exists():
            dest = args.existing
        raw = archive.pinned_bytes(sources[sha], dest, args.download and dest == args.cache)
        return digest(raw)

    batch(sources, check_archive)
    print(len(pins)//2, "pairs,", sum(x["size"] for x in pins), "bytes")


if __name__ == "__main__":
    main()
