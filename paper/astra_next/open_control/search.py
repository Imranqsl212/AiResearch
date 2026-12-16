"""Count query terms in archived packages, then replay two fixed retrieval rules."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import json
import math
from pathlib import Path
import re

from ..module_scope.plan import TARGETS, sources, locate
from ..record import ROOT, check, create, digest, dump, obj_hash
from ..trees.suite import tree
from .case_test import bindings
from .probes import HERE

FREQUENCIES = HERE / "frequencies.json.gz"
RESULT = HERE / "ranks.json"


def words(text):
    raw = re.sub(r"([a-z])(?=[A-Z])", r"\1 ", text)
    return [x.lower() for x in re.findall("[A-Za-z0-9]+", raw)]


def frequencies(tokens, vocabulary):
    counts = Counter(tokens)
    return dict(length=len(tokens), tf={k:counts[k] for k in vocabulary if counts[k]})


def queries(uid, i):
    q = TARGETS[uid]
    check(locate(uid, i, "asc")["prompt"].splitlines()[1] == q, "query mismatch")
    return sorted(set(words(q)))


def inventory(root):
    revisions = {}
    for uid, case in sorted(sources().items()):
        for i, rev in enumerate(case["revisions"]):
            files, target, _, _ = tree(root, uid, i)
            check(target == rev["target"], "different file")
            vocabulary = queries(uid, i)
            docs = {}
            for p in rev["paths"]:
                x = files[p]
                docs[p] = dict(sha256=digest(x), size=len(x),
                               source=frequencies(words(p + "\n" + x.decode("utf-8", "replace")), vocabulary))
            revisions[f"{uid}-{i}"] = docs
    return revisions


def packet(records):
    data = dict(design=bindings()["FOLLOWUP.md"],
                tree=digest((ROOT / "trees/tree_index.json").read_bytes()),
                implementation=digest(Path(__file__).read_bytes()), records=records)
    return (dump(dict(data=data, sha256=obj_hash(data))) + "\n").encode()


def bm25(docs, terms):
    n = len(docs)
    mean = sum(d["length"] for d in docs.values()) / n
    check(mean > 0 and len(set(terms)) == len(terms), "query or length")
    weights = {}
    for term in terms:
        hits = sum(term in d["tf"] for d in docs.values())
        weights[term] = math.log1p((n - hits + 0.5) / (hits + 0.5))
    def score(doc):
        factor = 1.2 * (0.25 + 0.75 * doc["length"] / mean)
        return round(math.fsum(weights[k] * 2.2 * t / (t + factor)
                               for k, t in doc["tf"].items()), 12)
    return {p:score(d) for p, d in docs.items()}


def rank(scores, target):
    n = len(scores)
    v = scores[target]
    higher = sum(x > v for x in scores.values())
    tied = sorted(p for p, x in scores.items() if x == v)
    left = tied.index(target)
    return dict(total=n, best=higher + 1, worst=higher + len(tied),
                asc=higher + left + 1, desc=higher + len(tied) - left)


def analyze(documents):
    ranks, scores, usage = ({name:{} for name in ("paths","source")} for _ in range(3))
    for uid, case in sorted(sources().items()):
        for i, rev in enumerate(case["revisions"]):
            key = f"{uid}-{i}"
            files = documents[key]
            terms = queries(uid, i)
            check(sorted(files) == rev["paths"], "wrong list of files")
            for method in ranks:
                d = {}
                for p, detail in files.items():
                    check(re.fullmatch("[0-9a-f]{64}", detail["sha256"]) and
                          type(detail["size"]) == int and detail["size"] >= 0, "file record")
                    x = detail["source"] if method == "source" else frequencies(words(p), terms)
                    check(set(x["tf"]) <= set(terms) and type(x["length"]) == int and
                          all(type(n) == int and n > 0 for n in x["tf"].values()) and
                          x["length"] >= sum(x["tf"].values()), "term counts")
                    d[p] = x
                values = bm25(d, terms)
                ranks[method][key] = rank(values, rev["target"])
                ranked = sorted(values, key=lambda p:(-values[p],p))
                scores[method][key] = dict(best=ranked[0], score=values[ranked[0]],
                                           target=values[rev["target"]], positives=sum(v>0 for v in values.values()))
                usage[method][key] = dict(docs=len(d), terms=sum(x["length"] for x in d.values()),
                                           source_bytes=0 if method == "paths" else sum(f["size"] for f in files.values()))
    check(len(documents) == len(ranks["source"]) == 12, "missing or extra revisions")
    totals = {}
    for method, table in ranks.items():
        multi = [t for t in table.values() if t["total"] > 1]
        check(len(multi) == 10, "revision denominator")
        result = {}
        for k in (1, 3):
            hit = lambda key:sum(x[key] <= k for x in multi)
            expected = sum(Fraction(min(k, x["total"]), x["total"]) for x in multi)
            result[str(k)] = dict(asc=hit("asc"), desc=hit("desc"), both=sum(
                max(x["asc"], x["desc"]) <= k for x in multi), possible=hit("best"),
                certain=hit("worst"), expected_per_order=str(expected))
        totals[method] = result
    return dict(ranks=ranks, calls=usage, ranking=scores, totals=totals)


def run(root=None, write=False):
    if root is not None:
        data = packet(inventory(root))
        if write:
            create(FREQUENCIES, gzip.compress(data, mtime=0))
        check(gzip.decompress(FREQUENCIES.read_bytes()) == data, "fresh term count disagreement")
    raw = gzip.decompress(FREQUENCIES.read_bytes())
    docs = json.loads(raw)["data"]["records"]
    check(packet(docs) == raw, "changed term count bank")
    result = analyze(docs)
    s = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if write:
        create(RESULT, s)
    check(RESULT.read_text() == s, "rank disagreement")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--cache", type=Path, help="root containing archives/ for source comparison")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    check(not a.write or a.cache, "building the receipt requires the archives")
    d = run(a.cache, a.write)
    for key in d["ranks"]:
        print(key, d["totals"][key])
