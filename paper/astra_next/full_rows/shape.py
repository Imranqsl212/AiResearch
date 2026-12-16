"""Distance to count, threshold and monotone agreement decisions on a complete cube."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque

from ..record import check, create, dump, finished
from ..interfaces import parse
from . import design as d

OUT = d.HERE/"shape.json"


def certificate(y):
    """Disjoint inversions and an increasing relabeling which attains their lower bound."""
    left = [i for i,a in enumerate(y) if a == "B"]
    right = [i for i,a in enumerate(y) if a == "A"]
    edges = {i:[j for j in right if i & j == i] for i in left}
    match, mate = {}, {}
    for i in left:
        queue = deque([i])
        previous = {}
        while queue:
            node = queue.popleft()
            for j in edges[node]:
                if j in previous:
                    continue
                previous[j] = node
                if j in mate:
                    queue.append(mate[j])
                    continue
                while j is not None:
                    k = previous[j]
                    mate[j] = k
                    j, match[k] = match.get(k), j
                queue.clear()
                break
    # Upward closure of reachable left vertices reconstructs a feasible decision.
    live = set(left) - set(match)
    queue = deque(sorted(live))
    while queue:
        for j in edges[queue.popleft()]:
            check(j in mate, "augmentation left")
            if mate[j] not in live:
                live.add(mate[j])
                queue.append(mate[j])
    fit = "".join("B" if any(i & j == i for i in live) else "A" for j in range(len(y)))
    return dict(pairs=[[i, match[i]] for i in sorted(match)], increasing=fit)


def distance(y, word_b_counts):
    n = len(y)
    check(n >= 2 and not n & (n-1) and set(y) <= {"A","B","?"}, "incomplete cube")
    dim = n.bit_length()-1
    check(len(word_b_counts) == n and all(type(i) is int and 0 <= i <= dim for i in word_b_counts),
          "letter tally")
    invalid = y.count("?")

    def grouped(keys):
        hist = defaultdict(Counter)
        for k,x in zip(keys,y,strict=True):
            hist[k][x] += 1
        return n-sum(max(r["A"],r["B"]) for r in hist.values())
    q = list(map(int.bit_count,range(n)))
    steps = [sum(a != ("B" if i>=k else "A") for i,a in zip(q,y,strict=True))
             for k in range(dim+2)]
    best = min(steps)
    c = certificate(y)
    result = dict(constant=min(steps[0],steps[-1]), matches=grouped(q),
                  displayed_B=grouped(word_b_counts), matches_and_B=grouped(zip(q,word_b_counts)),
                  threshold=best, increasing=invalid+len(c["pairs"]))
    # Lower-risk actions depend on the varying row only for the active runner.
    rational = invalid+sum((a=="A" and 2*i>dim) or (a=="B" and 2*i<dim)
                           for i,a in zip(q,y,strict=True))
    check(result["increasing"] <= min(best,rational) and result["matches"] <= best
          and result["matches_and_B"] <= min(result["matches"],result["displayed_B"])
          and best <= result["constant"], "class containment")
    return dict(n=n, invalid=invalid, changes=result, thresholds=steps, proof=c, responses=y,
                active_optimum=rational)


def read_profile(p):
    data = {a:{} for a in d.ARMS}
    for row, end in finished(d.ROSTERS/("rows_"+p))[1]:
        m = row["meta"]
        for arm in d.ARMS:
            if m["arm"] == arm or m["shared"]:
                at = int(m[arm+"_mask"], 2)
                check(at not in data[arm], "duplicate mask")
                data[arm][at] = parse(end) or "?"
    result = {}
    for arm, runner in zip(d.ARMS,d.runners(d.context(p)),strict=True):
        req = {"Iris":"BABAABBABA", "Opal":"AAABBBBABA"}[runner]
        tallies = [sum((bit=="1") == (letter=="B") for bit,letter in zip(mask,req,strict=True))
                   for mask in d.MASKS]
        answers = "".join(data[arm][i] for i in range(1024))
        item = distance(answers, tallies)
        item["requested"] = req
        if arm == "unrelated":
            del item["active_optimum"]
        result[arm] = item
    return result


def report(write=False):
    from .usage import settle
    ledger = settle()[0]
    check(ledger["full_rows"]["status"] == "complete", "both seals required")
    obj = {p:read_profile(p) for p in "gt"}
    raw = (dump(obj)+"\n").encode()
    if write:
        create(OUT, raw)
    check(OUT.read_bytes()==raw, "distance report drift")
    return obj


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    groups = report(parser.parse_args().write)
    for p, profile in groups.items():
        for arm, obs in profile.items():
            print(p,arm,obs["n"],obs["invalid"],dump(obs["changes"]),obs.get("active_optimum"))
