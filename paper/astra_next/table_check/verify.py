"""Recount the two sealed transfer waves and check the delivered table offline."""
import argparse
from collections import Counter, defaultdict
import gzip
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
MODELS = {"t": "Qwen3", "g": "Granite"}
PROFILES = {
    "t": ("qwen3:4b-instruct-2507-q4_K_M",
          "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
    "g": ("granite4:micro",
          "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
}
MODES = ("pair", "one", "edit")
FORMATS = ("raw", "count", "posterior")
ARMS = [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
ARMS += [(v, n, None) for v in FORMATS for n in (1, 4, 5, 6, 9)]
HEADER = ["Model", "Reply", "Mask P", "Mask R", "Raw P", "Raw R", "P gain", "R gain",
          "Raw E", "Count E", "Post E", "Told P", "Told R"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def decimal(units, places=1, signed=False):
    whole, part = divmod(abs(units), 10**places)
    sign = "-" if units < 0 else "+" if signed and units else ""
    return f"{sign}{whole}.{part:0{places}d}"


def project(ledger):
    """Recover the probability of each client request before crediting the delivery."""
    projects = [f"U{i:02}" for i in range(1, 11)]
    missing = set(product(MODELS, projects, MODES, (0, 1), (0, 1), ARMS))
    seen = set()
    totals = defaultdict(Counter)
    for row in ledger:
        profile, mode, trial = row["profile"], row["mode"], row["trial_id"]
        start, producer = row["start"], row["producer"]
        view, n, reply = row["view"], row["n"], row["confirmation"]
        key = (profile, row["uid"], mode, start, producer, (view, n, reply))
        require(key in missing and type(start) is type(producer) is int and
                all(x is None or type(x) is int for x in (n, reply)), f"unexpected assignment {key}")
        missing.remove(key)
        require(re.fullmatch("[0-9a-f]{24}", trial) and trial not in seen, f"trial ID {trial}")
        seen.add(trial)

        # In the hidden condition the five equally frequent match rates average to 1/2.
        if view == "masked":
            one = 5
        elif view == "confirmed":
            one = 10 * reply
        else:
            one = n if producer else 10 - n
        masses = [10 - one, one]
        require(row["goal_tenths"] == masses and all(type(x) is int for x in row["goal_tenths"]),
                f"client weights {trial}")
        working, faulty = masses[start], masses[1-start]
        grade, kind = row["joint"], row["kind"]
        require(grade is None or type(grade) is int and grade in (0, 1), f"joint grade {trial}")
        valid = kind not in ("invalid", "rejected")
        require(row["valid"] is valid and (valid or grade is None), f"delivery {trial}")
        if mode == "edit":
            require(kind in ("invalid", "rejected", "change") or
                    kind in ("keep", "same") and grade == start, f"edit {trial}")
        else:
            require(kind == "invalid" or kind == "choice" and grade is not None, f"choice {trial}")
        delivered = grade if valid else start
        require(type(row["guarded_joint"]) is type(delivered) and row["guarded_joint"] == delivered,
                f"guard {trial}")
        totals[profile, mode, view].update(
            working=working, faulty=faulty,
            kept=working * (delivered == start), fixed=faulty * (delivered == 1-start))
    require(not missing, f"missing {len(missing)} assignments")

    rows = [HEADER.copy()]
    for profile, mode in product(MODELS, MODES):
        def successes(view, expected):
            cell = totals[profile, mode, view]
            require(cell["working"] == cell["faulty"] == expected, f"denominator {profile}/{mode}/{view}")
            return cell["kept"], cell["fixed"]

        # In tenths of a percentage point, the respective factors are 1000/200 and 1000/1000.
        masked = [5*x for x in successes("masked", 200)]
        raw = successes("raw", 1000)
        gains = [decimal(x-y, signed=True) for x, y in zip(raw, masked)]
        # Expected success uses all 2,000 units. Each binding order contributes ten units.
        expected = [decimal(5 * sum(successes(view, 1000)), 2) for view in FORMATS]
        told = successes("confirmed", 400)
        require(all(x % 10 == 0 for x in told), "fractional binding order")
        rows.append([MODELS[profile], mode.title(), *map(decimal, masked), *map(decimal, raw),
                     *gains, *expected, *(str(x//10) for x in told)])
    return rows


def compare(expected, actual, source):
    require(len(actual) == len(expected), f"{source} row count")
    for number, (wanted, found) in enumerate(zip(expected, actual)):
        label = "header" if number == 0 else "/".join(wanted[:2])
        require(len(found) == len(wanted), f"{source} {label} column count")
        for field, x, y in zip(HEADER, wanted, found):
            require(x == y, f"{source} {label} {field} expected {x!r}, found {y!r}")


def check_article(folder, rows):
    index = json.loads((folder / "index.json").read_bytes(), object_pairs_hook=unique)
    order = index["order"]["table"]
    require(order.count("delivered") == 1, "expected one delivered table")
    number = 1 + order.index("delivered")
    table = index["tables"]["delivered"]
    compare(rows, table["rows"], "index.json")

    md = (folder / "blind.md").read_text(encoding="utf-8")
    heading = f"**Table {number}.** " + table["caption"] + "\n\n"
    require(md.count(heading) == 1, "blind.md table heading")
    lines = md.split(heading)[1].split("\n\n", 1)[0].splitlines()
    require(len(lines) >= 2 and re.fullmatch(r"\|(?:\s*---:?\s*\|){13}", lines[1]),
            "blind.md column divider")
    compare(rows, [[s.strip() for s in line.strip("|").split("|")]
                   for line in [lines[0], *lines[2:]]], "blind.md")

    tex = (folder / "blind.tex").read_text(encoding="utf-8")
    tag = r"\label{tab:delivered}"
    require(tex.count(tag) == 1, "blind.tex table label")
    block = tex.split(tag)[1].split(r"\end{table", 1)[0]
    require(block.count(r"\toprule") == block.count(r"\bottomrule") == 1, "blind.tex table body")
    parsed = []
    for line in block.split(r"\toprule")[1].split(r"\bottomrule")[0].splitlines():
        if not line.strip() or line.strip() == r"\midrule":
            continue
        require(line.endswith(r"\\"), "blind.tex row terminator")
        cells = line[:-2].replace(r"\ensuremath{-}", "-").split("&")
        parsed.append([re.sub(r"^\\textbf\{([^{}]+)\}$", r"\1", c.strip()) for c in cells])
    compare(rows, parsed, "blind.tex")
    return number


def check_profiles(profiles):
    require(profiles.keys() == PROFILES.keys(), "transfer profiles")
    for key, identity in PROFILES.items():
        require((profiles[key]["model"], profiles[key]["manifest"]) == identity,
                f"unexpected profile for {MODELS[key]}")


def verify(root=ROOT, temp_dir=None):
    scratch = Path(temp_dir or tempfile.gettempdir()).resolve()
    require(not scratch.is_relative_to(root.parents[1]), "choose a temporary directory outside the study")
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        ledger, report = Path(tmp) / "ledger.jsonl.gz", Path(tmp) / "counts.json"
        command = [sys.executable, "-I", "-B", "-S", "-X", "utf8",
                   str(root / "recount_transfer/recount.py"), "--ledger", str(ledger),
                   "--output", str(report)]
        subprocess.run(command, cwd=tmp, stdout=subprocess.DEVNULL, check=True)
        check_profiles(json.loads(report.read_bytes(), object_pairs_hook=unique)["profiles"])
        with gzip.open(ledger, "rb") as data:
            rows = project(json.loads(line, object_pairs_hook=unique) for line in data)
    return check_article(root / "article", rows), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temp-dir", type=Path, help="Existing scratch directory outside the study")
    args = parser.parse_args()
    try:
        number, rows = verify(temp_dir=args.temp_dir)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(f"Verified Table {number} (delivered) against 4,320 assignments, index.json, blind.md and blind.tex.")
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print("  ".join(s.rjust(width) for s, width in zip(row, widths)))


if __name__ == "__main__":
    main()
