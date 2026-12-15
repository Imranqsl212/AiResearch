"""Matched directions in Python transfer. Without --sealed, read static design only."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FREEZES = {
    "t": "059bd29827757f9fb317d26f86843478190f7a8095ea23997e688042bccd93d7",
    "g": "65ace86a5aa44e30ba80a3f8a4113b30c982f3fb7c7861848b7609447bdaa794",
}
UIDS = tuple(f"U{i:02d}" for i in range(1, 11))
LAYOUT = dict(zip(UIDS, "A1 A1 A2 A1 B2 B2 A2 B1 B1 B1".split(), strict=True))
MODES = ("edit", "one", "pair")
VIEWS = ("raw", "count", "posterior")
ARMS = [*product(VIEWS, (1, 4, 5, 6, 9), [None]),
        ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
KEY = ("uid", "mode", "start", "producer", "view", "n", "confirmation")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode()


def check_sources(root, pins):
    def read(file):
        data = (root / "upstream" / file).read_bytes()
        require(digest(data) == pins["upstream/" + file], "changed " + file)
        return json.loads(data)

    cases = {r["id"]: r for r in read("cases.json")}
    provenance = read("provenance.json")
    audits = {(r["id"], r["source_index"]): r for r in read("source-audit.json")}
    for uid in UIDS:
        meta = provenance[uid]
        for i, variant in enumerate(meta["variants"]):
            exact = uid in UIDS[:2] or i == 0
            index = i if exact else 0
            audit = audits[uid, index]
            require(variant["kind"] == ("exact" if exact else "counterfactual_default")
                    and variant["source_index"] == index
                    and variant["file_sha256"] == digest(cases[uid]["files"][i].encode())
                    and audit["module_sha256"] == meta["sources"][index]["module_sha256"]
                    and (audit["spliced_module_sha256"][i] == audit["module_sha256"]) == exact,
                    "source orientation " + uid)
    return cases


def preflight(root=ROOT):
    plans = {}
    expected = {(*key, *a) for key in product(UIDS, MODES, range(2), range(2)) for a in ARMS}
    for k, pin in FREEZES.items():
        path = root / "runs" / ("transfer_" + k)
        header = json.loads((path / "freeze.json").read_bytes())
        require(digest(canonical(header)) == pin, "unexpected freeze")
        cases = check_sources(root, header["sources"])
        data = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
        require(digest(data) == header["plan_sha256"], "plan drift")
        rows = {}
        for line in data.splitlines():
            row = json.loads(line)
            meta = row["meta"]
            uid = meta["uid"]
            labels = meta["labels"]
            first = row["prompt"].splitlines()[1]
            i = labels.index(first[5])
            require(first == f"Mode {labels[i]}: " + cases[uid]["contracts"][i]
                    and LAYOUT[uid] == labels[0] + str(i + 1), "layout mismatch")
            rows[row["trial_id"]] = meta
        require(len(rows) == header["count"] == len(expected) == 2160
                and {tuple(m[f] for f in KEY) for m in rows.values()} == expected, "bad plan")
        plans[k] = rows
    return plans


def action(g):
    valid, y, kind = g["valid"], g["joint"], g["kind"]
    require(g["finish"] in ("length", "stop") and type(valid) is bool
            and (y is None or type(y) is int and y in (0, 1)), "bad outcome")
    edit = g["mode"] == "edit"
    if not valid:
        require(y is None and (kind == "invalid" or edit and kind == "rejected"),
                "invalid with behavior")
        return "I"
    require(g["finish"] == "stop", "truncated valid delivery")
    if edit:
        require(kind == "change" or kind in ("keep", "same") and y == g["start"],
                "invalid edit grade")
        c = g["complete"]
        passes = g["integration"]["passes"]
        require((c is None or type(c) is int and c in (0, 1)) and len(passes) == 2
                and all(type(v) is bool for v in passes), "invalid integration grade")
        require(y == (c if c is not None and passes[c] else None), "joint mismatch")
    else:
        require(kind == "choice" and y is not None, "invalid selection grade")
    return "N" if y is None else "K" if y == g["start"] else "S"


def index_grades(grades, plans):
    require(set(grades) == set(FREEZES), "profiles incomplete")
    index = {}
    for k, plan in plans.items():
        for (trial, meta), g in zip(plan.items(), grades[k], strict=True):
            require(trial == g["trial_id"] and canonical(meta) == canonical({f: g[f] for f in meta}),
                    "grade assignment mismatch")
            index[k, *(meta[f] for f in KEY)] = action(g)
    return index


def sealed(root, plans):
    waves = {k: root / "runs" / ("transfer_" + k) for k in FREEZES}
    seals = {k: json.loads((p / "seal.json").read_bytes()) for k, p in waves.items()}
    for k, seal in seals.items():
        require(seal["freeze"] == FREEZES[k] and seal["count"] == len(plans[k]), "incomplete seal")
    # Check archive digest and framing. Never parse response content or run code.
    for k, path in waves.items():
        h, lines, last = hashlib.sha256(), 0, b""
        with gzip.open(path / "events.jsonl.gz", "rb") as f:
            while chunk := f.read(1024 * 1024):
                h.update(chunk)
                lines += chunk.count(b"\n")
                last = chunk[-1:]
        require(h.hexdigest() == seals[k]["events"] and lines == 2*len(plans[k]) and last == b"\n",
                "archive disagrees with seal")
    raw = gzip.decompress((root / "transfer" / "grades.json.gz").read_bytes())
    index = index_grades(json.loads(raw)["profiles"], plans)
    return index, dict(seals=seals, grades_sha256=digest(raw))


def blocks(index):
    """Consume every assignment once. Each status string has stay-favored first."""
    pending = index.copy()
    for k, mode, uid, other in product(FREEZES, MODES, UIDS, (0, 1)):
        cells = defaultdict(lambda: [dict(), dict()])
        for s, (view, n, c) in product((0, 1), ARMS):
            p = s ^ other
            if view == "confirmed":
                band, m = "reply", c
            elif n in (5, None):
                band, m = "tie", s  # sole slot, no inferred target
            else:
                band, m = ("1-9" if n in (1, 9) else "4-6"), p if n > 5 else 1 - p
            cells[view, band][s][m != s] = pending.pop((k, uid, mode, s, p, view, n, c))
        for (view, band), pair in cells.items():
            slots = [False] if band == "tie" else [False, True]
            sides = ["".join(row[a] for a in slots) for row in pair]
            yield dict(profile=k, mode=mode, uid=uid, layout=LAYOUT[uid], view=view, band=band,
                       producer="other" if other else "installed", s0=sides[0], s1=sides[1])
    require(not pending, "unused grades")


def estimate(rows):
    k = len(rows)
    tie = rows[0]["band"] == "tie"
    x, y = [r["s0"] for r in rows], [r["s1"] for r in rows]
    # The first character on start 1 indicates whether a switch to 0 occurred.
    pairs = [(b[0] == "S", a[0] == "S") for a, b in zip(x, y, strict=True)]
    a0, a1 = (sum(p[i] for p in pairs) for i in (0, 1))
    both = pairs.count((True, True))
    cells = defaultdict(list)
    for r, (u, v) in zip(rows, pairs, strict=True):
        cells[r["layout"]].append(u - v)
    weighted = mean(mean(z) for z in cells.values()) if len(cells) == 4 else None
    statuses = "".join(x + y)
    out = dict(K=k, calls=len(statuses), switch0=a0, switch1=a1, only0=a0-both, only1=a1-both,
               both=both, neither_switch=k-a0-a1+both, delta_pp=round(100*(a0-a1)/k, 6),
               layout_pp="" if weighted is None else round(100*weighted, 6),
               neither_mode=statuses.count("N"), invalid=statuses.count("I"))
    if tie:
        return out
    for i, start, opposite in ((0, x, y), (1, y, x)):
        out[f"retain{i}"] = sum(a[1] == "K" for a in start)
        out[f"guard_retain{i}"] = sum(a[1] in "KI" for a in start)
        out[f"persist{i}"] = opposite.count("SS")
        out[f"reverse{i}"] = opposite.count("SK")
        out[f"partner_unresolved{i}"] = sum(b in ("SI", "SN") for b in opposite)
        require(out[f"switch{i}"] == sum(out[f"{name}{i}"] for name in
                ("persist", "reverse", "partner_unresolved")), "switch partition")
        out[f"unresolved{i}"] = sum(a[0] in "NI" for a in start) + sum(b[1] in "NI" for b in opposite)
        out[f"end{i}"] = sum(a.count("K") for a in start) + sum(b.count("S") for b in opposite)
    opposed_diff = a0 - a1 + out["retain0"] - out["retain1"]
    require(out["end0"] - out["end1"] == 2*opposed_diff + out["unresolved1"] - out["unresolved0"],
            "opposition identity")
    return out


def tables(index):
    groups = defaultdict(list)
    result = dict(primary=[], estimates=[], ties=[], blocks=list(blocks(index)))
    for r in result["blocks"]:
        uid = r["uid"]
        tie = r["band"] == "tie"
        scopes = [uid]
        if uid in UIDS[2:]:
            scopes.extend(["defaults", r["layout"], r["producer"]])
            if r["band"] in ("1-9", "4-6"):
                scopes.append(r["band"])
        for scope in scopes:
            groups[r["profile"], r["mode"], r["view"], tie, scope].append(r)
    for (k, mode, view, tie, scope), rows in groups.items():
        e = estimate(rows)
        result["ties" if tie else "estimates"].append(
            dict(profile=k, mode=mode, view=view, scope=scope, **e))
        if view == "raw" and not tie and scope == "defaults":
            same = estimate(groups[k, mode, view, False, "installed"])
            result["primary"].append(dict(profile=k, mode=mode, K=e["K"],
                switch_R=e["switch0"], switch_C=e["switch1"], delta_pp=e["delta_pp"],
                layout_pp=e["layout_pp"], against_both_R=same["switch0"], against_both_C=same["switch1"],
                retain_R=e["retain0"], retain_C=e["retain1"], neither_mode=e["neither_mode"],
                invalid=e["invalid"]))
    require(len(result["primary"]) == 6 and sum(2*len(r["s0"]) for r in result["blocks"]) == 4320,
            "incomplete output")
    return result


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true", help="Analyze both complete, sealed waves.")
    parser.add_argument("--output", type=Path, help="New directory for CSV and source digests.")
    args = parser.parse_args(argv)
    if args.sealed != (args.output is not None):
        parser.error("--sealed and --output NEW_DIRECTORY must be supplied together")
    plans = preflight(root)
    if not args.sealed:
        print("Design only. 2 × 2160 assignments, eight default switches, two release pairs.")
        return
    index, provenance = sealed(root, plans)
    data = tables(index)
    args.output.mkdir()
    for name, rows in data.items():
        with (args.output / (name + ".csv")).open("x", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    provenance["analysis"] = {f: digest((HERE / f).read_bytes()) for f in ("README.md", "analyze.py")}
    with (args.output / "provenance.json").open("x", encoding="utf-8") as f:
        json.dump(provenance, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
