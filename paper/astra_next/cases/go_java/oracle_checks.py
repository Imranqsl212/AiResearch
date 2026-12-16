"""Cross-check all fixture pairs without compiling or importing the APIs under test."""

import base64
import csv
import datetime as dt
import io
import json
from pathlib import Path


def read_csv(value):
    return list(csv.reader(io.StringIO(value, newline=""), strict=True))


def valid(ident, x, a, b):
    """Check round trips, relations and special cases on the fixture domain."""
    if ident == "C35":
        # A single empty field is written as an otherwise empty record.
        return (b.endswith("\n") and a == b.replace("\n", "\r\n")
                and read_csv(b) == ([[]] if x == [""] else [x]))
    if ident == "C36":
        return (a.endswith("\n") and b.endswith("\n") and json.loads(a) == json.loads(b) == x
                and not set(a) & set("<>&") and all(b.count(c) == x.count(c) for c in "<>&"))
    if ident in ("C37", "C38"):
        if ident == "C37":
            relation = a == b.rstrip("=")
            padded = a + "=" * (-len(a) % 4)
        else:
            relation = a == b.replace("/", "_").replace("+", "-")
            padded = a
        return (relation and base64.b64decode(padded, altchars=b"-_", validate=True)
                == base64.b64decode(b, validate=True) == bytes(x))
    if ident == "C39":
        rows = read_csv(x)
        return a == [r for r in rows if r] and b == [r or [""] for r in rows]
    if ident == "C40":
        header, *rows = read_csv(x)

        def column(names):
            if "name" not in names:
                return [None] * len(rows)
            return [r[names.index("name")] for r in rows]

        return a == column([s.lower() for s in header]) and b == column(header)
    if ident == "C41":
        # This particular corpus has no quoted commas or newlines in C41.
        trimmed = "\n".join(",".join(cell.strip() for cell in row.split(",")) for row in x.splitlines())
        return a == read_csv(trimmed) and b == read_csv(x)
    if ident == "C42":
        return b == read_csv(x) and a == [[None if s == "NA" else s for s in r] for r in b]
    if ident == "C43":
        return json.loads(a) == {"Entry": json.loads(b)} and json.loads(b) == {"value": x}
    if ident == "C44":
        return json.loads(b) == x and json.loads(a) == (x[0] if len(x) == 1 else x)
    if ident == "C45":
        date = dt.datetime.fromisoformat(json.loads(b))
        epoch = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
        return (json.loads(a) == x and json.loads(b).endswith("+00:00")
                and date - epoch == dt.timedelta(milliseconds=x))
    if ident == "C46":
        order = "RED BLUE GREEN CYAN PINK GOLD BLACK WHITE GRAY LIME".split()
        return json.loads(b) == x and json.loads(a) == order.index(x)
    if ident in ("C47", "C48", "C49"):
        if ",".join(b) != x or len(b) != 1 + x.count(","):
            return False
        if ident == "C47":
            return a == list(filter(bool, b))
        if ident == "C48":
            return a == [s.strip(" \t\n\u00a0") for s in b]
        return a == (b[:1] + [",".join(b[1:])] if len(b) > 1 else b)
    if ident == "C50":
        for chunks, size in ((a, 2), (b, 3)):
            if not chunks or "".join(chunks) != x or any(len(s) != size for s in chunks[:-1]):
                return False
            if not (int(bool(x)) <= len(chunks[-1]) <= size):
                return False
        return True
    raise KeyError(ident)


def check_oracles(cases):
    counts = {"oracle_pairs_checked": 0, "reversed_separating_pairs_rejected": 0}
    for case in cases:
        ident = case["id"]
        for i, example in enumerate(case["examples"]):
            x, (a, b) = example["input"], example["outputs"]
            if not valid(ident, x, a, b):
                raise AssertionError(f"{ident} oracle check failed for example {i}")
            counts["oracle_pairs_checked"] += 1
            if a != b:
                try:
                    swapped = valid(ident, x, b, a)
                except (ValueError, TypeError):
                    # Reversing e.g. numeric vs date text may make the inverse undefined.
                    swapped = False
                if swapped:
                    raise AssertionError(f"{ident} oracle accepted reversed example {i}")
                counts["reversed_separating_pairs_rejected"] += 1
    return counts


if __name__ == "__main__":
    print(check_oracles(json.loads(Path(__file__).with_name("cases.json").read_bytes())))
