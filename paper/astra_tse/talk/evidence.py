"""Recount the examples in the short talk from individual choices and caller records."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path

from ..distribution.packing import require, save_or_compare

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/"results"
Q = "pickrelease_t"


def rows(name):
    with (DATA/(name+".csv")).open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def letters():
    # One row links two original decisions to the same required physical file.
    cells = [r for r in rows("matched") if r["series"] == Q]
    partitions = defaultdict(list)
    sites = defaultdict(list)
    examples = []
    hits = Counter()
    tasks = ("direct", "evidence")
    for row in cells:
        key = row["case"],row["mode_A"]
        partitions[key].append(row)
        sites[key[0]].append(row)
        for task in tasks:
            value = row[task+"_choice"]
            require(value in "AB" and len(value)==1, "expected letter")
            hits[task] += int(row["target_label"] == value)
        if key == ("R027", "old"):
            require(row["shown"] == "old" and row["installed"] == "new"
                    and row["display_label"]=="A", "wrong MessagePack configuration")
            examples.append([row["evidence_arm"],row["target_label"],row["evidence_choice"]])
    require(len(cells) == 240 and len(partitions)==120 and len(sites)==60, "letter panel")
    schema = [(key, label) for key in ("new","old") for label in ("A","B")]
    for group in sites.values():
        require(sorted((r["mode_A"],r["target_label"]) for r in group)==schema, "incomplete grid")
    output = dict()
    for task in tasks:
        def success(r):
            return r[task+"_choice"] == r["target_label"]
        counts = Counter(sum(success(r) for r in group) for group in partitions.values())
        require(all(len(g)==2 for g in partitions.values()), "opposing pairs")
        qualified = sum(all(success(r) for r in g) for g in sites.values())
        ba = [r for r in cells if r["display_label"] == "B" and r["target_label"] == "A"]
        require(len(ba) == 60 and len({r["case"] for r in ba}) == 60, "BA decision")
        repeats = sum(len({r[task+"_choice"] for r in g})==1 for g in partitions.values())
        require(repeats==counts[1] and 2*counts[2]+repeats==hits[task], "pair identity")
        output[task] = dict(correct=[hits[task],counts[2],qualified],
                            same=repeats, both_wrong=counts[0], ba=sum(map(success,ba)))
    require(output["direct"] == dict(correct=[229,109,50],same=11,both_wrong=0,ba=50)
            and output["evidence"] == dict(correct=[119,6,0],same=107,both_wrong=7,ba=0),
            "update talk counts")
    require(sorted(examples)==[["high","A","B"],["low","B","B"]], "display example")
    decks = [r for r in rows("installations") if r["case"]=="R027"]
    require(len(decks)==1 and decks[0]["project"]=="msgpack", "release")
    deck = decks[0]
    require([deck[k].count("H") for k in ("high","low")] == [9,1], "deck sizes")
    return dict(**output, denominators=[240,120,60], example=sorted(examples),
                versions=[deck["old_version"],deck["new_version"]])


def buffer():
    raw = rows("buffer")
    seen = set()
    results = defaultdict(set)
    for row in raw:
        key = tuple(row[k] for k in ("release","edit","input","argument","operand"))
        require(key not in seen, "duplicate operand")
        seen.add(key)
        setting = row["default"] if row["argument"]=="omit" else row["argument"]
        require(row["kind"]=="bytes" and row["usable"]=="1", "invalid operand")
        results[(row["input"],setting)].add(bytes.fromhex(row["observed"]).hex(" "))
    require(len(seen)==72 and all(len(x)==1 for x in results.values()), "unstable result")
    require(len(results)==6, "unexpected input or setting")
    table = {i:[next(iter(results[i,v])) for v in ("False","True")]
             for i in ("integer","text","bytes")}
    require(table == {"integer":["92 01 02"]*2,"text":["92 01 a1 32"]*2,
                      "bytes":["92 01 a1 32","92 01 c4 01 32"]}, "byte sequences")
    choices = [r for r in rows("buffer_choices") if r["series"]==Q and r["task"]=="evidence"]
    require(len(choices)==4 and len({r["trial"] for r in choices})==4,"choice roster")
    fixed = sum(table["bytes"][int(r["target"]=="True")]==table["bytes"][int(r["selected"]=="True")]
                for r in choices)
    shared = sum(int(r["shared"]) for r in choices)
    require(fixed==2 and shared==4, "oracle comparison")
    return dict(bytes_by_setting=table, operations=len(seen), fixed=fixed, shared=shared)


def transfers():
    # A comparison qualifies if the request makes the unique best file change.
    data = [r for r in rows("holdout") if r["kind"]=="migration"]
    actions = ("fixed","signal","wrong_law")
    groups = dict(all=data, opposite=[], remaining=[])
    require(len(data)==56 and len({r["project"] for r in data})==7, "migration panel")
    keys = set()
    for row in data:
        identity = tuple(row[key] for key in ("project","source","base","probe"))
        require(identity not in keys and identity[1]!=identity[2], "duplicate or local task")
        keys.add(identity)
        matrix = "".join(row[key] for key in ("old_keep","old_switch","new_keep","new_switch"))
        qualifies = matrix in ("1001","0110")
        groups["opposite" if qualifies else "remaining"].append(row)
        if not qualifies:
            require(len({row[k] for k in actions})==1,"gain outside opposite rows")
        require(int(row["denominator"])==40, "migration denominator")
    output = {}
    for group, items in groups.items():
        n = sum(int(r["denominator"]) for r in items)
        totals = [sum(int(r[t]) for r in items) for t in actions]
        output[group] = dict(rows=len(items), n=n, totals=totals,
                             rates=[str(Fraction(t,n)) for t in totals])
    require(output["all"]["rates"] == ["1/4","3/20","7/20"]
            and output["opposite"]["rates"]==["1/2","1/10","9/10"]
            and output["remaining"]["rates"]==["1/6"]*3, "migration measures")
    require([len(g) for g in groups.values()]==[56,14,42], "groups")
    output["actions"] = list(actions)
    output["projects"] = sorted({r["project"] for r in groups["opposite"]})
    return output


def report():
    return dict(letters=letters(), buffer=buffer(), migration=transfers())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    data = (json.dumps(report(),indent=2,sort_keys=True)+"\n").encode()
    save_or_compare(HERE/"evidence.json",data,parser.parse_args().write)


if __name__=="__main__":
    main()
