"""Compare a private 7B return ZIP to project records. Emit aggregate counts only."""
import argparse
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from . import packet
from ....guard import check


def compare_zip(path, expected):
    """Read just the CSV as data. Never extract archive paths or load submitted code."""
    check(path.is_file() and path.stat().st_size <= 2**20, "invalid ZIP size")
    with ZipFile(path) as archive:
        entries = [e for e in archive.infolist() if e.filename.split("/")[-1] == "return.csv"]
        check(len(entries) == 1, "expected exactly one return.csv")
        entry = entries[0]
        check(0 < entry.file_size <= 65536, "invalid CSV size")
        with archive.open(entry) as stream:
            data = stream.read(65537)
        check(len(data) == entry.file_size, "incomplete CSV")
    with TemporaryDirectory() as folder:
        csv_path = Path(folder) / "return.csv"
        csv_path.write_bytes(data)
        errors = len(packet.compare(csv_path, expected))
    cells = len(expected) * len(packet.LIMITS)
    return dict(profiles=len({p for p, _ in expected}), sites=len({s for _, s in expected}),
                rows=len(expected), fields_per_row=len(packet.LIMITS), cells=cells,
                matches=cells - errors, disagreements=errors,
                status="counts_differ" if errors else "counts_match",
                independence_verified=False)


def self_test():
    key = ("Psample", "Ssample")
    expected = {key: dict.fromkeys(packet.LIMITS, 0)}
    with TemporaryDirectory() as folder:
        path = Path(folder) / "test.zip"
        for value in ("=1", "1", "0"):
            buf = io.StringIO()
            row = [*key, *([0] * (len(packet.LIMITS) - 1)), value]
            csv.writer(buf).writerows([packet.HEADER, row])
            with ZipFile(path, "w") as z:
                z.writestr("nested/return.csv", buf.getvalue())
                z.writestr("unused.py", "raise RuntimeError")
            if value == "=1":
                try:
                    compare_zip(path, expected)
                except ValueError:
                    continue
                raise AssertionError("formula accepted")
            result = compare_zip(path, expected)
            check(result["disagreements"] == int(value) and
                  result["matches"] == len(packet.LIMITS) - int(value) and
                  not result["independence_verified"] and "sample" not in json.dumps(result),
                  "aggregate comparison failed")
        with ZipFile(path, "a") as z:
            z.writestr("return.csv", buf.getvalue())
        try:
            compare_zip(path, expected)
        except ValueError:
            return
        raise AssertionError("ambiguous ZIP accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?")
    parser.add_argument("--data", type=Path, default=packet.DATA)
    parser.add_argument("--summary", type=Path, default=packet.SUMMARY)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("Synthetic checks passed.")
        return 0
    if not args.archive:
        parser.error("provide a private return ZIP or --self-test")
    prompts, replies, expected = packet.prepare(args.data, args.summary)
    result = compare_zip(args.archive, expected)
    result.update(prompts=len(prompts), responses=len(replies))
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(bool(result["disagreements"]))


if __name__ == "__main__":
    raise SystemExit(main())
