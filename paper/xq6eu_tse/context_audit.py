"""Eligibility, public frame digests and the distinction between wire and reader behavior."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import tomllib

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import BITS, PROFILES, clients, literal, text_hash, type_tree
from estimands import partition
from history import checked_archive, rows
from records import HERE, PIDS, ROOT, SRC, Source, decode, pin, pretty, render, require, tabulate, wire
from streams import read_all

EARLIER = {
    "release_defaults": "paper/astra_next/release_defaults/frame.tsv",
    "release_expansion": "paper/astra_next/release_expansion/additional.tsv",
    "first_14": "paper/caller_study/revision/extension/PROTOCOL.md",
    "fixed_700": "inputs/roster.csv",
    "upstream": "paper/astra_next/upstream/cases.json",
    "migrations": "paper/astra_next/migrations/spec.json",
}
READERS = {"P03": "tomllib", "P04": "tomllib", "P05": "json5", "P07": "html5lib", "P20": "hjson"}


def normalized(name):
    return re.sub(r"[-_.]+", "-", name.casefold())


def frames(src, panel):
    entries = src.obj("Statistics/Panel/public_frames.json")
    require([r["source"] for r in entries] == list(EARLIER), "prior frame membership")
    for r in entries:
        name = r["source"]
        if name == "fixed_700":
            with checked_archive(9) as arc:
                raw = arc.read(EARLIER[name])
                names = [x["repo"] for x in rows(arc, EARLIER[name])]
        else:
            raw = (ROOT/EARLIER[name]).read_bytes()
            if name.startswith("release_"):
                names = [v for line in raw.decode().splitlines() for v in line.split()[1:]]
            elif name == "first_14":
                names = re.findall(r"^\| ([\w.-]+/[\w.-]+) \|", raw.decode(), re.M)
            elif name == "upstream":
                names = [x["source"].partition("github.com/")[2].partition("/blob/")[0] for x in decode(raw)]
            else:
                names = [x["repo"] for x in decode(raw)]
        pin(raw, r["sha256"], name)
        require(names == r["public_names"], "prior identities " + name)
    names = {normalized(v) for r in entries[:2] for v in r["public_names"]}
    repos = {v.casefold() for r in entries[2:] for v in r["public_names"]}
    owners = {r.split("/")[0] for r in repos}
    groups, dependencies = partition(src, panel)
    releases = src.obj(SRC+"packages.json")
    overlap = set()
    for p, item, saved, eligible in zip(PIDS, releases[:30], src.csv("Statistics/Panel/reuse.csv"),
                                        src.csv("Statistics/Panel/eligibility.csv"), strict=True):
        c = panel[p]
        upstream = (item["repositories"] or ["xolox/python-humanfriendly"])[0]
        require(c.name == item["package"] and normalized(c.name) not in names
                and upstream.casefold() not in repos and saved["repo"] == upstream.casefold(), "target reuse " + p)
        require(saved["earlier_repo_with_owner"] == str(int(c.owner in owners)), "owner overlap")
        common = {k for k in dependencies[p]-{c.name} if normalized(k) in names}
        require(common == set(saved["earlier_support"].split()), "support overlap")
        overlap.update(common)
        require(eligible["project"] == p and eligible["release"] == c.version and eligible["package"] == c.name
                and eligible["repo"].casefold() == upstream.casefold() and eligible["option"] == c.spec["setting"]
                and eligible["previous_target"] == "False" and eligible["withheld"] == "8", "eligibility")
    return dict(frames={r["source"]: len(r["public_names"]) for r in entries},
                earlier_packages=len(names), earlier_repo_names=len(repos), target_overlap=0,
                owner_overlap=sorted({c.owner for c in panel.values()} & owners),
                support_overlap=sorted(overlap), dependency_blocks=len(groups))


def reader_rows(src, panel):
    for pid, parser in READERS.items():
        trace = src.obj("Statistics/Readback/"+pid+".json")
        raw = src.obj(f"Inputs/Executions/{pid}-0.json")["calls"]
        require(trace["isolation"] == "read-only-v1" and trace["pid"] == pid, "readback")
        for i, (pair, original) in enumerate(zip(trace["pairs"], raw, strict=True)):
            docs = [p[1] for p in original["selected"]]
            a, b = pair["output"]
            if parser == "tomllib":
                require(literal([tomllib.loads(v) for v in docs]) == literal([a, b]), "TOML parse")
            require(original["reparsed_match"] == pair["native_equal"], "second reader check")
            same_typed = wire(a) == wire(b)
            require(pair["keys_ignored_equal"] == same_typed, "parsed structural equality")
            reordered = same_typed and type_tree(a) != type_tree(b)
            # The P20 conversion makes only the outer mapping an ordinary dict.
            # Its nested OrderedDict equality cannot be reproduced from the
            # JSON type alone. Preserve the receipt and report that limitation.
            if pair["native_equal"] != (a == b):
                require(pid == "P20" and reordered, "unaccounted mapping comparison")
            yield dict(project=pid, package=panel[pid].name, parser=parser, input_index=i,
                       role=("calibration" if i == 0 else "check" if i == 1 else "withheld"),
                       wire_diff=int(docs[0] != docs[1]), native_diff=int(not pair["native_equal"]),
                       ignore_key_order_diff=int(not pair["keys_ignored_equal"]), key_order_only=int(reordered),
                       output0=text_hash(docs[0]), output1=text_hash(docs[1]))


def reader_impact(bank, readback):
    for key in ("panel", *PROFILES):
        for pid in ("all", *READERS):
            use = [r for r in readback if (pid == "all" or pid == r["project"]) and r["role"] == "withheld"]
            mask = {p: [r for r in use if r["project"] == p] for p in {r["project"] for r in use}}
            count = Counter()
            for k in (PROFILES if key == "panel" else (key,)):
                block = bank["main", k]
                for t, a in block.items():
                    if t.pid not in mask or t.first != 0:
                        continue
                    b = block[t._replace(first=1)]
                    count["pairs"] += 1
                    if a.choice is None or b.choice is None:
                        continue
                    count["valid"] += 1
                    count["calls"] += len(mask[t.pid])
                    different = int(a.choice != b.choice)
                    count["file_switch"] += different
                    for field in ("wire_diff", "native_diff", "ignore_key_order_diff"):
                        count[field] += different*sum(r[field] for r in mask[t.pid])
            yield dict(profile=key, project=pid, **count)


def toml(src, panel, bank):
    index = src.obj("Statistics/TOML/index.json")
    doc = index["documents"]
    occurrences = Counter(k for _, keys in doc.values() for k in keys)
    control = {text_hash(x): i for i, x in enumerate(panel["P03"].spec["inputs"])}
    require(set(index["strings"]) == set(occurrences) | set(control), "TOML coverage")
    fresh = set(occurrences) - set(control)
    calls = src.obj("Inputs/Executions/P03-0.json")["calls"]
    original = {}
    for i in BITS:
        receipt = src.obj(f"Statistics/TOML/run{i}.json")
        require(receipt["order"] == [i, 1-i] and receipt["isolation"] == "read-only-v1"
                and receipt["index"] == src.digests["Statistics/TOML/index.json"]
                and receipt["sources"] == {k: v for k, v in panel["P03"].source_hashes.items()
                                           if k.endswith(".py")}, "TOML provenance")
        require([r[0] for r in receipt["rows"]] == sorted(index["strings"], reverse=bool(i)), "TOML ordering")
        for k, a, b in receipt["rows"]:
            require(original.setdefault(k, (a, b)) == (a, b), "TOML order drift")
            require(a[1] == a[2] and b[1] == b[2], "reader disagreement")
            if k in control:
                out = calls[control[k]]["selected"]
                require([text_hash(x[1]) for x in out] == [a[0], b[0]], "TOML control drift")
    changes = {k for k in fresh if original[k][0][1] != original[k][1][1]}
    for k in fresh:
        require(original[k][0][1] == k and original[k][1][1] == index["strings"][k][2]
                and (k in changes) == (index["strings"][k][1] > 0), "CRLF transformation")
    matched = Counter()
    for name in PROFILES:
        ledger = bank["main", name]
        for t, a in ledger.items():
            if t.pid != "P03" or t.first != 0:
                continue
            b = ledger[t._replace(first=1)]
            matched["pairs"] += 1
            matched["zero_to_one"] += (a.choice, b.choice) == (0, 1)
            matched["one_to_zero"] += (a.choice, b.choice) == (1, 0)
            if name == "olmo" and a.index == 1686:
                require(b.index == 1689 and (a.choice, b.choice) == (0, 1), "worked example")
                matched["example"] += 1
    require(matched.pop("example", 0) == 1, "missing worked example")
    return dict(pin=index["pin"], documents=len(doc), occurrences=sum(occurrences.values()),
                distinct=len(occurrences), fresh=len(fresh), overlap=len(occurrences)-len(fresh),
                fresh_occurrences=sum(occurrences[k] for k in fresh),
                fresh_documents=sum(bool(set(keys)&fresh) for _, keys in doc.values()),
                fresh_wire_diff=sum(original[k][0][0] != original[k][1][0] for k in fresh),
                fresh_readback_diff=len(changes), affected_occurrences=sum(occurrences[k] for k in changes),
                reader_disagreement=0, **matched)


def run(src):
    panel = clients(src)
    bank, _, _ = read_all(src, panel)
    data = list(reader_rows(src, panel))
    hidden = [x for x in data if x["role"] == "withheld"]
    summary = dict(prior=frames(src, panel), toml=toml(src, panel, bank),
                   documents=dict(withheld=len(hidden), **{k: sum(r[k] for r in hidden)
                       for k in ("wire_diff", "native_diff", "ignore_key_order_diff", "key_order_only")}))
    return summary, data, list(reader_impact(bank, data))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--results", type=Path, default=HERE/"results")
    args = ap.parse_args()
    with Source() as src:
        summary, examples, effects = run(src)
    render(args.results/"context.json", pretty(summary), args.write)
    render(args.results/"reader_cases.csv", tabulate(examples), args.write)
    render(args.results/"reader_effects.csv", tabulate(effects), args.write)
    print(summary)
    print(effects[0])
