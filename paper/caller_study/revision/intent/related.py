"""Post hoc dependence checks for shared tests in the full assertion sample.

Use exact source digests of tests contributing A sites. Names, stars, benchmark
annotations and measured performance do not affect the graph. The public plan's
main estimate and its project bootstrap are left intact.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import lcm
from random import Random

from ..extension.external import pct, SEED
from ..github_sample import analyze, choices, layout


def need(ok, message):
    if not ok:
        raise ValueError(message)


def connected(files):
    """Transitive components among the supplied projects, with singletons."""
    by_digest = defaultdict(set)
    for repo, keys in files.items():
        for key in keys:
            by_digest[key].add(repo)
    remaining = set(files)
    groups = []
    while remaining:
        queue = [min(remaining)]
        remaining.remove(queue[0])
        component = set()
        while queue:
            a = queue.pop()
            component.add(a)
            for digest in files[a]:
                for b in by_digest[digest] & remaining:
                    remaining.remove(b)
                    queue.append(b)
        groups.append(tuple(sorted(component)))
    return groups


def interval(data, parts):
    """Draw intact components. Weight member projects equally within a draw."""
    need(sorted(x for row in parts for x in row) == sorted(data), "component coverage")
    means = [sum(data[p] for p in row) / len(row) for row in parts]
    n = len(data)
    summary = dict(projects=n, groups=len(parts), largest=max(map(len,parts)),
                   delta_pp=pct(sum(data.values()),n), equal_group_pp=pct(sum(means),len(means)))
    if len(parts) == 1:
        return summary
    units = lcm(*(x.denominator for x in data.values()))
    totals = [(int(sum(data[k] for k in keys)*units), len(keys)) for keys in parts]
    rng = Random(SEED)
    values = []
    for _ in range(10000):
        draw = rng.choices(totals, k=len(totals))
        a = sum(x for x,_ in draw)
        b = sum(y for _,y in draw)
        values.append(F(a,b*units))
    values.sort()
    deletions = [(sum(data.values())-sum(data[p] for p in g))/(n-len(g)) for g in parts]
    return dict(summary, low_pp=pct(values[249]), high_pp=pct(values[9749]),
                delete_min=pct(min(deletions)), delete_max=pct(max(deletions)))


def records(out):
    """Restore the exact contribution of each test path from the frozen tables."""
    features = defaultdict(dict)
    paths = defaultdict(lambda:defaultdict(set))
    files = defaultdict(dict)
    for r in choices.rows(out/"A_fixtures.csv"):
        if r["frame"]=="E" and r["split"]=="payload":
            features[r["repo"]][r["fixture"]] = dict(payload=r["payload"],C=int(r["C"]),L=int(r["L"]))
    for r in choices.rows(out/"sites.csv"):
        if r["frame"]!="E" or r["panel"]!="A":
            continue
        repo, path = r["repo"], r["path"]
        need(r["subset"]=="tests" and files[repo].setdefault(path,r["file_sha256"])==r["file_sha256"],
             "one test digest per path")
        paths[repo][path].add(r["key"])
    need(features.keys()==paths.keys()==files.keys(), "project join")
    for repo in features:
        need(set(features[repo])==set.union(*paths[repo].values()),"fixture join")
    return features, paths, files


def score_subset(feature, paths, include):
    """Remove shared files before recomputing eligibility and both training sets."""
    subset = {path:keys for path,keys in paths.items() if path in include}
    counts = Counter(key for keys in subset.values() for key in keys)
    payload, summary = layout.grouped(feature,counts)
    training = {r["fixture"]:r for r in payload}
    file_rows, by_file = layout.files_held_out(feature,subset)
    matched = Counter(n=0, compact=0, payload=0, file=0, moves=0, reduced=0, increased=0)
    for r in file_rows:
        x = training[r["fixture"]]
        a,b = x["adaptive"], r["adaptive"]
        matched.update(dict(n=1,compact=x["C"],payload=a,file=b,
                            moves=int(x["choice"]!=r["choice"]),reduced=int(a>b),increased=int(a<b)))
    need(matched["n"]==by_file["n"] and matched["file"]==by_file["adaptive_errors"],
         "held-out path counts")
    return summary, matched


def run(out, reference):
    f, paths, files = records(out)
    shared = {r["sha256"] for r in choices.rows(out/"shared_test_blobs.csv")}
    expected = {v["repo"]:{k:int(v[k]) for k in v if k!="repo"}
                for v in choices.rows(out/"matched_file_projects.csv")}
    groups, results, details = [], [], []
    for scope in ("full", "unshared"):
        evidence = {}
        values = defaultdict(dict)
        for repo in sorted(f):
            kept = {p:d for p,d in files[repo].items() if scope=="full" or d not in shared}
            a, pair = score_subset(f[repo], paths[repo], kept)
            if scope=="full":
                need((pair["n"]>0)==(repo in expected),"common file projects")
                if repo in expected:
                    need(dict(pair)==expected[repo],"different matched row")
            if not a["eligible"]:
                need(not pair["n"],"insufficient independent payloads")
                continue
            evidence[repo]=set(kept.values())
            values["all_payload"][repo] = layout.delta(a)
            if pair["n"]:
                for first,second in (("compact","payload"), ("compact","file"), ("payload","file")):
                    values[first+"_vs_"+second][repo] = F(pair[first]-pair[second],pair["n"])
            details.append(dict(scope=scope,repo=repo,unique=a["n"],C=a["C_errors"],
                                adaptive=a["adaptive_errors"],**pair))
        for label, data in values.items():
            parts = connected({k:evidence[k] for k in data})
            linked = interval(data,parts)
            if label=="all_payload":
                attr=reference if scope=="full" else reference["sensitivity"]["noncopied"]
                need(linked["projects"]==attr["projects"] and
                     linked["delta_pp"]==attr.get("mean_reduction_pp",attr.get("reduction_pp")),
                     "replicate aggregate E")
            if label=="compact_vs_file" and scope=="full":
                need(linked["delta_pp"]==reference["sensitivity"]["file"]["reduction_pp"],"file score")
            if label in ("all_payload","compact_vs_file"):
                for i, group in enumerate(parts,1):
                    groups.extend(dict(scope=scope,unit=label,group=i,size=len(group),repo=p,
                                  change_pp=pct(data[p])) for p in group)
            selected=[d for d in details if d["scope"]==scope and d["repo"] in data]
            denom="unique" if label=="all_payload" else "n"
            results.append(dict(scope=scope,comparison=label,cases=sum(r[denom] for r in selected),
                                improved=sum(x>0 for x in data.values()), worse=sum(x<0 for x in data.values()),
                                tied=sum(x==0 for x in data.values()), **linked))
    analyze.table(out,"shared_groups",groups)
    analyze.table(out,"shared_projects",details)
    analyze.table(out,"shared_sensitivity",results)
    return results
