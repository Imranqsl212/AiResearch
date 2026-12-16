"""Verify target orientation, strata and weights from prompts without the primary scorer."""
import ast
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from . import recount

OUT = Path(__file__).resolve().parents[1]/"results"
SERIES = ("release_t", "release_t_read", "pickrelease_t",
          "release_m", "release_m_read", "pickrelease_m")
TASKS = ("direct","evidence")


def case_data():
    raw = recount.BASE/"release_expansion"
    cases = json.loads((raw/"cases.json").read_bytes())[:60]
    metadata = json.loads((raw/"owner_groups.json").read_bytes())
    labels, groups = {}, {}
    for site in cases:
        uid = site["id"]
        kinds = {}
        for endpoint in ("new","old"):
            v = ast.literal_eval(site[endpoint]["default"])
            kinds[endpoint] = "None" if v is None else type(v).__name__
        labels[uid] = kinds
        info = metadata[uid]
        owned, = {path[:path.rindex("/")] for path in info["new"] or info["old"]}
        groups[uid] = owned
    assert len(set(groups.values())) == 54
    return labels, groups


def observations():
    wave = recount.collect()["waves"]
    cases = defaultdict(dict)
    for code in SERIES:
        saved = wave[code.removesuffix("_read")]
        for r in saved["grades"].values():
            if r[4] == "mask":
                continue
            prediction = r[-1] if code.endswith("_read") else r[6]
            target = r[5]
            task = "direct" if r[4] in ("keep","change") else "evidence"
            key = code, r[0], task
            field = target+("_A" if target == r[2] else "_B")
            assert field not in cases[key] and prediction is not None
            cases[key][field] = "H" if target == prediction else "X" if prediction == "X" else "W"
    assert len(cases) == 720 and all(len(v) == 4 for v in cases.values())
    return dict(cases)


def totals(records, labels, ids, check_targets):
    out = {"sites":len(ids)}
    for task in TASKS:
        out[task] = {}
        for code in SERIES:
            samples = [records[code, site, task] for site in ids]
            c = Counter(letter for row in samples for letter in row.values())
            wrong = Counter(sum(v != "H" for v in row.values()) for row in samples)
            row = out[task][code] = dict(hits=c["H"], out=c["X"], wrong=c["W"], passed=wrong[0],
                                         errors_per_site=[wrong[i] for i in range(5)])
            if not check_targets:
                continue
            row["targets"] = {}
            for name in ("null", "partner"):
                a, b = [], []
                for site in ids:
                    field, = (k for k,v in labels[site].items() if (v == "None") == (name == "null"))
                    a.append(records[code,site,task][field+"_A"])
                    b.append(records[code,site,task][field+"_B"])
                row["targets"][name] = dict(correct_A=a.count("H"), correct_B=b.count("H"),
                    correct=(a+b).count("H"), wrong=(a+b).count("W"), out=(a+b).count("X"),
                    histogram=dict(Counter(i+j for i,j in zip(a,b,strict=True))))
    return out


def compare(series, task, ids, data, groups):
    letter = "pick"+series.removesuffix("_read")
    def scores(code):
        return {(i,name) for i in ids for name, v in data[code,i,task].items() if v == "H"}
    def perfect(code):
        return {(i,"site") for i in ids if set(data[code,i,task].values()) == {"H"}}
    l,r = perfect(letter), perfect(series)
    owners = {groups[i] for i in ids}
    out = dict(both=len(l&r), letters=len(l-r), literals=len(r-l), neither=len(ids)-len(l|r),
               namespaces=len(owners))
    for name, select, n in (("site",perfect,1),("decision",scores,4)):
        hits = [select(c) for c in (letter, series)]
        def gap(condition):
            s = {i for i in ids if groups[i] != condition}
            rates = [Fraction(len([item for item in yes if item[0] in s]), len(s)*n) for yes in hits]
            return rates[0]-rates[1]
        changes = list(map(gap,owners))
        out[name] = dict(gap=str(gap(None)),deletion=[str(min(changes)),str(max(changes))])
    return out


def main():
    saved = json.loads((OUT/"menus.json").read_bytes())
    labels, groups = case_data()
    data = observations()
    with (OUT/"menus.csv").open(encoding="utf-8",newline="") as stream:
        evidence = list(csv.DictReader(stream))
    kinds, parts, seen = defaultdict(set), defaultdict(set), set()
    for row in evidence:
        key = row["series"],row["case"],row["task"]
        assert key in data and key not in seen
        seen.add(key)
        uid = row["case"]
        types = labels[uid].values()
        pair = "+".join(sorted(types))
        group = "with_none" if "None" in types else "without_none"
        assert row["types"] == pair and row["group"] == group
        kinds[pair].add(uid)
        parts[group].add(uid)
        score = data[key]
        assert all(row[k] == grade for k,grade in score.items())
        a = Counter(score.values())
        assert [int(row[k]) for k in ("hits","out","wrong","passed")] == [a["H"],a["X"],a["W"],
                                                                         int(a["H"] == 4)]
    assert seen == data.keys() and len(kinds) == 9 and len(parts) == 2
    for label, split in (("strata",parts), ("types",kinds)):
        assert set(saved[label]) == split.keys()
        for name, ids in split.items():
            assert saved[label][name] == totals(data, labels, ids, name == "with_none")
    assert set(saved["contrasts"]) == {s for s in SERIES if not s.startswith("pick")}
    for literal, task in product(saved["contrasts"],TASKS):
        table = saved["contrasts"][literal][task]
        for name, ids in parts.items():
            assert table[name] == compare(literal,task,ids,data,groups)
        for unit, crossing in table["crossing"].items():
            a = Fraction(table["with_none"][unit]["gap"])
            b = Fraction(table["without_none"][unit]["gap"])
            if crossing is None:
                assert min(a,b) >= 0 or max(a,b) <= 0
            else:
                w = Fraction(crossing)
                assert a != b and 0 < w < 1 and a*w+b*(1-w) == 0
    print("Verified", len(seen), "four-choice rows, every type pair, all label counts,",
          "namespace deletions and mixture crossings.")


if __name__ == "__main__":
    main()
