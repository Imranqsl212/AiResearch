"""Build blank two-reader JavaScript packets offline. Never read returned forms."""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPOSITORY = ROOT.parent.parent if ROOT.parent.name == "paper" else ROOT
SEED = "astra-js-review-v1"
READERS = ("r1", "r2")
PINS = {
    "cases/js/cases.json": "5a581118a265844aa48efce670a8fa80eef9f4721aaaf68388fcf449684a7911",
    "cases/js/README.md": "74b832b0de9e3d249096cb9993fb96fe525a02757da0b1c8f7e7c96a32a72685",
    "cases/js/package.json": "d94e7ba28cecb25fa0aada9b173da38e374dfffb8d4fb2e3558f921b4f4b070c",
    "js_evidence/probes.json": "c51f4ca4fdbfb6b0d8480b92eefc468ced68646a31f2445dba03b4de4ecce808",
    "js_evidence/extensions.json": "197d85a8b373a096eae50c09fd9ba98ebc17de04b3dbe33f0f68a93e4ec0de4b",
}
# The first entry identifies the changed option. Only the second enters round 1.
CSV = "Read comma-delimited text and return the rows as arrays of fields."
JS = "Format a string of JavaScript source and return the formatted text."
MD = "Render Markdown text as an HTML string."
QUERY = "Serialize an ordered object as a query string. Arrays are dense."
CLI = "Parse an array of command-line tokens and return an object."
VERSION = "Extract a semantic version from text and return a string or null."
TASKS = {
    "C08": ("dynamicTyping", CSV), "C09": ("comments", CSV),
    "C11": ("semi", JS), "C12": ("bracketSpacing", JS),
    "C15": ("sortKeys", "Serialize an ordered array of key-value pairs as YAML text."),
    "C16": ("lineWidth", "Serialize a string as a YAML scalar and return the YAML text."),
    "C19": ("breaks", MD), "C20": ("linkify", MD),
    "C23": ("arrayFormat", QUERY), "C24": ("allowDots", QUERY),
    "C27": ("camel-case-expansion", CLI), "C28": ("dot-notation", CLI),
    "C31": ("rtl", VERSION), "C32": ("includePrerelease", VERSION),
}
PROBES = ("V01", *(f"H{i:02}" for i in range(1, 8)), "N09")
BLIND = ("item exposed recognize plausibility_x explicit_x rationale_x plausibility_y "
         "explicit_y rationale_y distinct call_or_reason prediction_x prediction_y")
AUDIT = ("item exposed documented_x implements_x basis_x documented_y implements_y basis_y "
         "diagnostic heldout coverage notes unstated_x unstated_y ninth_basis")
CALLS = "item probe input expected_x expected_y admissible correct_x correct_y note"
LEDGER = ("task form probe criterion side r1_item r1_field r2_item r2_field pass_rule "
          "r1_value r2_value agree blocking method decision evidence")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    # Preserve input member order and JSON types. In particular, false differs from 0.
    return json.dumps(value, allow_nan=False, ensure_ascii=False, separators=(",", ":"))


def sheet(header, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    fields = header.split()
    writer.writerow(fields)
    for row in rows:
        require(len(row) <= len(fields), "Too many fixed columns")
        writer.writerow(list(row) + [""] * (len(fields) - len(row)))
    return stream.getvalue().encode()


def read_inputs(root=ROOT):
    data = {}
    for name, digest in PINS.items():
        raw = (root / name).read_bytes()
        require(sha(raw) == digest, f"Source changed: {name}")
        data[name] = json.loads(raw) if name.endswith(".json") else raw.decode()
    return data


def load_tasks(data):
    # Use the package release and license links from the public provenance table.
    links = {}
    for line in data["cases/js/README.md"].splitlines():
        if line.startswith("| C"):
            _, _, api, package, license_link, _ = line.split("|")
            name, version = package.split()
            links[name] = (version, api.strip(), license_link.strip())
    dependencies = data["cases/js/package.json"]["dependencies"]
    require({k: v[0] for k, v in links.items()} == dependencies, "Package pins differ")
    probes = {}
    for group, value in data["js_evidence/probes.json"].items():
        for uid in group.split(","):
            require(uid not in probes, f"Repeated probe for {uid}")
            probes[uid] = value
    extra = data["js_evidence/extensions.json"]["probes"]
    require(probes.keys() == extra.keys() == TASKS.keys(), "Ninth probe roster differs")
    selected = [c for c in data["cases/js/cases.json"] if c["id"] in TASKS]
    require(len(selected) == len(TASKS) and {c["id"] for c in selected} == TASKS.keys(),
            "Original roster differs")
    tasks = {}
    for case in selected:
        uid = case["id"]
        option, _ = TASKS[uid]
        left, right = case["files"]
        package = re.search(r'from "([^"]+)";', left)[1]
        version, docs, license_link = links[package]
        require(case["language"] == "JS" and version == case["version"]
                and docs.startswith(f'[{case["project"]}](')
                and license_link.startswith(f'[{case["license"]}]('), f"{uid} provenance")
        pattern = re.compile(rf'"?{re.escape(option)}"?: (true|false|-?\d+|"[^"]+")')
        values = [pattern.findall(source) for source in (left, right)]
        require(all(len(v) == 1 for v in values) and values[0] != values[1]
                and pattern.sub("_", left) == pattern.sub("_", right), f"{uid} adapter mismatch")
        require(len(case["contracts"]) == len(set(case["contracts"])) == 2, f"{uid} contracts")
        ninth = extra[uid]
        require(encode(ninth["input"]) == encode(probes[uid]), f"{uid} ninth input differs")
        rows = [*case["examples"], {"input": ninth["input"], "outputs": ninth["reference"]}]
        require(len(rows) == len({encode(r["input"]) for r in rows}) == 9
                and all(len(r["outputs"]) == 2 for r in rows), f"{uid} examples")
        tasks[uid] = (case, package, docs, license_link, rows)
    require(Counter(t[1] for t in tasks.values()) == Counter({name: 2 for name in dependencies}),
            "Expected two tasks per package")
    return tasks


def assignments(tasks):
    def rank(*keys):
        return sha("/".join((SEED, *keys)).encode())

    # Reverse X and Y across readers, and balance within each package for each reader.
    seen = set()
    for index, reader in enumerate(READERS):
        for uid in sorted(tasks, key=lambda u: rank("order", reader, u)):
            pair = sorted((u for u in tasks if tasks[u][1] == tasks[uid][1]),
                          key=lambda u: rank("side", u))
            x = pair.index(uid) ^ index
            item = "J" + rank("item", reader, uid)[:8].upper()
            require(item not in seen, "Repeated item code")
            seen.add(item)
            yield reader, item, uid, x, 1 - x


def ledger(key):
    """Pair reader fields in source order, leaving judgments and decisions blank."""
    lookup = {(r, uid): (item, x) for r, item, uid, x, _ in key}
    for uid in TASKS:
        for form, probe, paired, joint in [
            ("blind", "", "plausibility explicit", "distinct"),
            ("audit", "", "documented implements unstated", "diagnostic heldout coverage"),
            *(("calls", p, "correct", "admissible") for p in PROBES),
        ]:
            for field in (paired + " " + joint).split():
                rule = {"plausibility": "3 or 4", "unstated": "no"}.get(field, "yes")
                for side in ((0, 1) if field in paired.split() else ("both",)):
                    refs = []
                    for reader in READERS:
                        item, x = lookup[reader, uid]
                        suffix = "" if side == "both" else "_x" if side == x else "_y"
                        refs.extend([item, field + suffix])
                    yield [uid, form, probe, field, side, *refs, rule]


def build():
    tasks = load_tasks(read_inputs())
    key = list(assignments(tasks))
    files = {
        "coordinator/key.csv": sheet("reader item task x y", key),
        "coordinator/receipts.csv": sheet("phase reader file sha256", [
            [phase, reader, reader + suffix] for phase, suffix in
            (("blind", ".csv"), ("audit", ".csv"), ("audit", "-calls.csv")) for reader in READERS]),
        "coordinator/comparison.csv": sheet(LEDGER, ledger(key)),
        "coordinator/disposition.csv": sheet(
            "task original_decision original_basis ninth_decision ninth_basis", [[u] for u in TASKS]),
        "coordinator/incidents.csv": sheet("phase reader item incident action", []),
    }
    for reader in READERS:
        pages = {p: [(HERE / f"{p}.md").read_text(encoding="utf-8").strip()]
                 for p in ("blind", "audit")}
        items, calls = [], []
        for who, item, uid, x, y in key:
            if reader != who:
                continue
            case, package, docs, license_link, rows = tasks[uid]
            items.append([item])
            option, context = TASKS[uid]
            req = case["contracts"]
            pages["blind"].append(f"## {item}\n\n{context}\n\n**X** {req[x]}\n\n**Y** {req[y]}")
            source = f'[Registry documentation]({case["source"]})'
            links = f"{source} · {docs}" if case["source"] not in docs else docs
            pages["audit"].append(
                f'## {item} · `{package}@{case["version"]}`\n\n{context}\n\n'
                f'Option `{option}` · {links} · {license_link} release manifest')
            for label, index in (("X", x), ("Y", y)):
                pages["audit"].append(f'**{label}** {req[index]}\n\n~~~js\n{case["files"][index]}~~~')
            for probe, row in zip(PROBES, rows, strict=True):
                a, b = (encode(row["outputs"][i]) for i in (x, y))
                calls.append([item, probe, "input=" + encode(row["input"]), "x=" + a, "y=" + b])
        require((len(items), len(calls)) == (14, 126), "Incomplete packet")
        for phase, header in (("blind", BLIND), ("audit", AUDIT)):
            files[f"{phase}/{reader}/README.md"] = ("\n\n".join(pages[phase]) + "\n").encode()
            files[f"{phase}/{reader}/{reader}.csv"] = sheet(header, items)
        files[f"audit/{reader}/{reader}-calls.csv"] = sheet(CALLS, calls)
    manifest = {
        "status": "pending", "seed": SEED, "readers": len(READERS), "tasks": len(tasks),
        "calls_per_reader": len(calls), "expected_values_per_reader": 2 * len(calls),
        "inputs_sha256": PINS, "files_sha256": {k: sha(v) for k, v in files.items()},
        "procedure_sha256": {k: sha((HERE / k).read_bytes())
                             for k in ("README.md", "review.py", "blind.md", "audit.md")},
    }
    files["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return files


def write_new(directory, files):
    require(not directory.resolve().is_relative_to(REPOSITORY), "Choose a location outside the repository")
    directory.mkdir(mode=0o700, exist_ok=False)
    for name, raw in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            output.write(raw)
        require(path.read_bytes() == raw, f"Write mismatch: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="Verify blank packet hashes in memory")
    action.add_argument("--build", type=Path, metavar="NEW_EXTERNAL_DIR")
    args = parser.parse_args()
    try:
        files = build()
        digest = sha(files["manifest.json"])
        require(digest == (HERE / "manifest.sha256").read_text().strip(), "Blank packet manifest changed")
        if args.build:
            write_new(args.build, files)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Verified blank JS packets for two readers, 14 tasks and 126 calls each. "
          f"Review pending. Manifest SHA-256 {digest}")


if __name__ == "__main__":
    main()
