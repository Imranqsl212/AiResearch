"""What can a consumer do with the replies to both label assignments at once?"""
from argparse import ArgumentParser
from collections import Counter
from itertools import product

from .archive import COMPLETE, EDITION, INVALID, check, load
from .pairs import ARMS, percent
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
KEYS = ("AA","AB","BA","BB")
TIE_DISPLAY = "DDOD"
TIE_OTHER = "ODOO"
SOURCES = ("text","parsed","votes")


def row(block, task):
    """Use only menus and display to order the presentations. Targets are for scoring."""
    order = (block.shown, 1-block.shown)
    words, parsed, votes, keys = {}, {}, {}, {}
    for arm in ARMS[task]:
        label = "D" if block.target(arm) == block.shown else "O"
        check(label not in words, "non-opposing targets")
        pair = tuple(block.answers[f,arm] for f in order)
        words[label] = tuple(a.raw for a in pair)
        parsed[label] = "".join("X" if a.value == INVALID else "DO"[a.value ^ block.shown]
                                for a in pair)
        votes[label] = "".join(sorted(parsed[label]))
        if block.code.startswith("pick"):
            check(all(a.raw in ('"A"','"B"') and "AB"[a.value ^ f] == a.raw[1]
                      for f,a in zip(order,pair,strict=True)), "invalid letter")
            keys[label] = "".join(a.raw[1] for a in pair)
    flags = [int(t["D"] != t["O"]) for t in (words,parsed,votes)]
    check(flags == sorted(flags,reverse=True), "lost information restored")
    one = sum(x != y for x,y in zip(words["D"],words["O"],strict=True))
    check((one > 0) == bool(flags[0]), "vector equality")
    return dict(series=block.code, case=block.case, task=task,
                display_letters=keys.get("D",""), other_letters=keys.get("O",""),
                display_choices=parsed["D"], other_choices=parsed["O"], distinct_singles=one,
                **dict(zip(SOURCES,flags,strict=True)))


def grade(task, n, hits, sites):
    check(0 <= 2*sites <= hits <= n+sites <= 2*n, "site accounting")
    # Store expected credit as tenths summed across the 2n underlying decisions.
    mass = 10*hits if task == "direct" else 2*n + 8*hits
    return dict(hits=hits, complete=sites, mass=mass, mean_pct=percent(mass,20*n))


def select(scores):
    """Keep ties, for both objectives."""
    best = {}
    for value in ("hits","complete"):
        result = max(x[value] for x in scores.values())
        best[value] = dict(max=result, rules=sorted(k for k,x in scores.items() if x[value] == result))
    return best


def shared(task, rows):
    pairs = [(r["display_letters"],r["other_letters"]) for r in rows]
    counts = {key:dict(D=sum(a == key for a,b in pairs), O=sum(b == key for a,b in pairs))
              for key in KEYS}
    results = {}
    for choices in product("DO",repeat=4):
        rule = dict(zip(KEYS,choices,strict=True))
        hits = sum(counts[key][decision] for key,decision in rule.items())
        full = sum(rule[a] == "D" and rule[b] == "O" for a,b in pairs)
        results["".join(choices)] = grade(task,len(rows),hits,full)
    votes = {k:v for k,v in results.items() if k[0] == k[3]}
    check(len(votes) == 8 and len(results) == 16, "rule count")
    check(select(results)["hits"]["max"] == sum(max(c.values()) for c in counts.values()),
          "pooled optimum")
    for k in ("DDDD","OOOO"):
        check(results[k]["complete"] == 0 and results[k]["hits"] == len(rows), "constant rule")
    # A fixed B target at one presentation belongs to every relabeling comparison.
    # A wrong agreement requires *both* targets to have been missed.
    orient = Counter()
    for key in KEYS:
        for target, seq in (("D","AB"),("O","BA")):
            size = counts[key][target]
            for label in "AB":
                orient[label] += size * (key[seq.index(label)] == label)
    agree = counts["AB"]["D"]+counts["BA"]["O"]
    wrong = counts["AB"]["O"]+counts["BA"]["D"]
    check(orient["A"]+orient["B"] == len(rows)*2 + agree - wrong, "agreement accounting")
    if max(orient.values()) == len(rows)*2:
        check(not wrong and agree == min(orient.values()), "a perfect target fixes selective accuracy")
    return dict(counts=counts, label_hits=dict(orient), agreed_correct=agree, agreed_wrong=wrong,
                rules=results, all_best=select(results), votes_best=select(votes))


def summarize(task, rows):
    n = len(rows)
    fitted = {}
    for key in SOURCES:
        distinct = sum(r[key] for r in rows)
        fitted[key] = grade(task,n,n+distinct,distinct)
    result = dict(sites=n, decisions=2*n, fitted=fitted,
                  singles=[sum(r["distinct_singles"] == x for r in rows) for x in range(3)])
    if rows[0]["series"].startswith("pick"):
        rules = result["shared"] = shared(task,rows)
        for key,group in (("text","all_best"),("votes","votes_best")):
            check(all(rules[group][k]["max"] <= fitted[key][k] for k in ("complete","hits")),
                  "site lookup bound")
    return result


def compute(waves):
    rows, summary = [], {}
    for code in COMPLETE:
        summary[code] = {}
        for task in ARMS:
            items = [row(b,task) for uid,b in sorted(waves[code].items())]
            summary[code][task] = summarize(task,items)
            rows.extend(items)
    check(len(rows) == 480, "coverage")
    return summary, rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    totals, rows = compute(load()[2])
    for name,data in (("combined.csv",csv_bytes(rows)),("combined.json",json_bytes(totals))):
        path = OUT/name
        if args.write:
            path.write_bytes(data)
        check(path.read_bytes() == data,name)
    print("Checked",len(rows),"two-reply comparisons and 16 shared letter rules.")


if __name__ == "__main__":
    main()
