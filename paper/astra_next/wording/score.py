"""Joint repair, preservation, paired changes and factorial diagnostics by profile."""
from argparse import ArgumentParser
from collections import Counter
import gzip
from itertools import combinations, product
import json
from pathlib import Path

from ..record import RUNS, check, create, dump, finished
from ..transfer.grade import Bank, grade
from .design import CELLS, HERE, projects

BITS = ("target", "response", "parameters")
POLICIES = ("guarded", "strict")
KINDS = ("missing", "malformed", "rejected", "prohibited_keep", "keep", "same",
         "changed_installed", "changed_alternative", "changed_neither")


def key(row):
    return row["uid"], row["start"], row["confirmation"]


def evaluate(item):
    """A prohibited KEEP cannot count as valid. A guard still retains the installed file."""
    if item is None:
        return dict(kind="missing", guarded=None, strict=None, valid=False, delivered=None)
    s, y = item["start"], item["confirmation"]
    disallowed = item["kind"] == "keep" and item["arm"][1] == "1"
    valid = item["valid"] and not disallowed
    value = item["joint"] if valid else s
    kind = ("prohibited_keep" if disallowed else "malformed" if item["kind"] == "invalid"
            else item["kind"])
    if kind == "change":
        kind = ("changed_neither" if value is None else
                "changed_installed" if value == s else "changed_alternative")
    check(kind in KINDS, "unexpected grade")
    return dict(kind=kind, guarded=int(value == y), strict=int(valid and value == y),
                valid=valid, delivered=value)


def pair(z):
    """Sharp bounds on a difference from a possibly incomplete set of ordered pairs."""
    table = Counter(z)
    counts = {f"{a}{b}": table[(a, b)] for a, b in product((0, 1), repeat=2)}
    lo = sum(((b if b is not None else 0)-(a if a is not None else 1))*n
             for (a, b), n in table.items())
    hi = sum(((b if b is not None else 1)-(a if a is not None else 0))*n
             for (a, b), n in table.items())
    n = sum(table.values())
    return dict(assigned=n, observed=sum(counts.values()), missing=n-sum(counts.values()),
                gain=counts["01"], loss=counts["10"], both=counts["11"], neither=counts["00"],
                net_bounds=[lo, hi])


def edges():
    return {name: [(c, c[:i]+"1"+c[i+1:]) for c in CELLS if c[i] == "0"]
            for i, name in enumerate(BITS)}


def effects(counts):
    """Each entry is a signed contrast of counts over one common class denominator."""
    out = {}
    for width in (2, 3):
        for free in combinations(range(3), width):
            fixed = [i for i in range(3) if i not in free]
            for levels in product("01", repeat=len(fixed)):
                label = "".join("x" if i in free else levels[fixed.index(i)] for i in range(3))
                out[label] = sum((-1)**sum(c[i] == "0" for i in free)*n
                                 for c, n in counts.items()
                                 if all(c[i] == v for i, v in zip(fixed, levels, strict=True)))
    return out


def cube(rows, policy):
    check(rows and all(set(d) == set(CELLS) for d in rows), "incomplete lattice")
    cells = {}
    for code in CELLS:
        obs = [r[code] for r in rows if r[code] is not None]
        passed = sum(obs)
        cells[code] = dict(n=len(rows), observed=len(obs), passed=passed, missing=len(rows)-len(obs),
                           bounds=[passed, passed+len(rows)-len(obs)])
    contrasts, main = {}, {}
    for name, changes in edges().items():
        for a, b in changes:
            contrasts[a+"_"+b] = pair((r[a], r[b]) for r in rows)
        main[name] = pair((r[a], r[b]) for a, b in changes for r in rows)
    complete = all(not v["missing"] for v in cells.values())
    return dict(rule=policy, cells=cells, focus=pair((r["000"], r["111"]) for r in rows),
                edges=contrasts, main=main,
                interactions=effects({c: d["passed"] for c, d in cells.items()}) if complete else None)


def summarize(items):
    grouped = {}
    for u in projects():
        for s in (0, 1):
            for y in (0, 1):
                grouped[u, s, y] = {c: evaluate(items[u, s, y, c]) for c in CELLS}
    scopes = {"all": set(projects()), "release": {"U01", "U02"}, "recursive": {"U03"},
              "ordinary": set(projects())-{"U01", "U02", "U03"}}
    scopes.update({uid: {uid} for uid in projects()})
    scopes.update({"omit_"+uid: set(projects())-{uid} for uid in projects()})
    result = {}
    for label, subset in scopes.items():
        result[label] = {}
        for need, change in (("repair", True), ("preserve", False)):
            selected = [d for (uid, s, y), d in grouped.items() if uid in subset and (s != y) == change]
            check(len(selected) == 2*len(subset), "wrong stratum")
            rates = {}
            for policy in POLICIES:
                lattice = [{c: v[policy] for c, v in row.items()} for row in selected]
                rates[policy] = cube(lattice, policy)
            rates["kind"] = {c: dict(Counter(row[c]["kind"] for row in selected)) for c in CELLS}
            result[label][need] = rates
    return result


def drift(p, data, pairs):
    prior = json.loads(gzip.decompress((HERE.parent/"clarify/results.json.gz").read_bytes()))
    old = {key(x): x for x in prior["models"][p]["tickets"]}
    previous = {key(r["meta"]): (r, e) for r, e in finished(RUNS/("clarify_"+p))[1]
                if r["meta"]["stage"] == "ticket"}
    check(len(previous) == len(old) == 40, "missing ticket")
    tab = Counter()
    for r, e in pairs:
        m = r["meta"]
        if m["arm"] != "000":
            continue
        k = key(m)
        r0, e0 = previous[k]
        check(r["request_sha256"] == r0["request_sha256"], "different wire message")
        check(old[k]["trial_id"] == r0["trial_id"], "parent mismatch")
        tab["expected"] += 1
        if e is not None:
            earlier = evaluate(dict(old[k], arm="000"))
            current = evaluate(data[k+("000",)])
            tab.update(observed=1, same_text=int(e["response"] == e0["response"]),
                       same_behavior=int(earlier["delivered"] == current["delivered"]),
                       same_validity=int(earlier["valid"] == current["valid"]))
    check(tab["expected"] == 40, "drift denominator")
    return {k: tab[k] for k in ("expected", "observed", "same_text", "same_behavior", "same_validity")}


def profile(p, pairs, bank):
    data, grades = {}, []
    for r, end in pairs:
        m = r["meta"]
        k = key(m)+(m["arm"],)
        check(k not in data, "duplicate grade")
        if end is None:
            data[k] = None
            continue
        item = grade(r, end, bank)
        data[k] = item
        grades.append(dict(grade=item, status=evaluate(item),
                           length=end["finish"] == "length", prompt=end["input_tokens"],
                           generated=end["output_tokens"], seconds=end["seconds"]))
    check(len(data) == 320, "denominator")
    observed = [x for x in data.values() if x is not None]
    counts = dict(assigned=len(data), received=len(observed),
                  shortfall=len(data)-len(observed), truncated=sum(g["length"] for g in grades),
                  prompt_tokens=sum(g["prompt"] for g in grades),
                  output_tokens=sum(g["generated"] for g in grades),
                  seconds=round(sum(g["seconds"] for g in grades), 6),
                  reaches_context=sum(g["prompt"]+g["generated"] >= 4096 for g in grades))
    return dict(usage=counts, drift=drift(p, data, pairs), results=summarize(data), rows=grades)


def score(root=None):
    from .usage import settle
    ledger, records, _, _ = settle()
    status = ledger["wording"]["status"]
    check(status != "absent", "no dispatch")
    bank = Bank(root, HERE/"executions.json.gz")
    profiles = {p: profile(p, records[p], bank) for p in "gt"}
    report = dict(status=status, executions=bank.close(), profiles=profiles)
    dest = HERE/"results.json.gz"
    text = (dump(report)+"\n").encode()
    if root is not None:
        create(dest, gzip.compress(text, mtime=0))
    check(gzip.decompress(dest.read_bytes()) == text, "changed wording scores")
    return profiles


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--execute-in", type=Path)
    for k, v in score(parser.parse_args().execute_in).items():
        print(k, v["usage"], v["drift"])
        for need, tab in v["results"]["all"].items():
            row = tab["guarded"]
            print(need, {c: r["bounds"] for c, r in row["cells"].items()}, row["focus"])
