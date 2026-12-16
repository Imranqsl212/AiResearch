"""Reconstruct joint lookups from prompts using version names and finite enumeration."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from . import recount

RESULT = Path(__file__).resolve().parents[1]/"results"
SERIES = ("pickrelease_m","pickrelease_t","release_m","release_t")


def prompts(code):
    cases = json.loads((recount.BASE/"release_expansion/cases.json").read_bytes())[:60]
    headers = {f"Edit only the Python default for {c['parameter']} in {c['function']}{c[v]['signature']}.":
               (c,v) for c in cases for v in ("new","old")}
    assert len(headers) == 120
    roster, replies, _ = recount.read_wave(code)
    assert len(replies) == len(roster) == 600
    method = "letter" if code.startswith("pick") else "strict"
    for trial in roster:
        prompt = trial["prompt"]
        c, base, menu, display, arm, target = recount.context(prompt,headers)
        raw = replies[trial["trial_id"]]
        action = recount.decode(raw,menu,c["parameter"],c["function"],method)
        yield dict(uid=c["id"], base=base, option=menu["A"], display=display, arm=arm,
                   target=target, raw=raw, action=action, prompt=prompt, name=c["project"])


def data(code):
    index = defaultdict(dict)
    hits = Counter()
    for rec in prompts(code):
        if rec["arm"] == "mask":
            continue
        task = "direct" if rec["arm"] in ("keep","change") else "evidence"
        k = task,rec["uid"]
        target = "D" if rec["target"] == rec["display"] else "O"
        letter = "A" if rec["option"] == rec["display"] else "B"
        assert (target,letter) not in index[k]
        if rec["action"] == rec["target"]:
            hits[task,"A" if rec["option"] == rec["target"] else "B"] += 1
        index[k][target,letter] = rec
    assert len(index) == 120
    return index, hits


def repack(records, want_letters):
    assert len(records) == 4
    texts,choices,labels = [],[],[]
    for target in "DO":
        pair = [records[target,lab] for lab in "AB"]
        texts.append(tuple(r["raw"] for r in pair))
        choices.append("".join("X" if r["action"]=="X" else
                               "D" if r["action"]==r["display"] else "O" for r in pair))
        labels.append("".join(json.loads(t) for t in texts[-1]) if want_letters else "")
    tally = [tuple(item.count(c) for c in "DOX") for item in choices]
    n = sum(len(set(pair)) == 2 for pair in zip(*texts))
    return dict(display_letters=labels[0], other_letters=labels[1],
                display_choices=choices[0], other_choices=choices[1], distinct_singles=str(n),
                text=str(int(texts[0]!=texts[1])), parsed=str(int(choices[0]!=choices[1])),
                votes=str(int(tally[0]!=tally[1]))), (texts,choices,tally)


def maximize(pair):
    """Try every labeling of the actual finite support of the two observations."""
    support = list(dict.fromkeys(pair))
    return max(sum(m[s]==t for s,t in zip(pair,"DO")) for choices in product("OD",repeat=len(support))
               for m in [dict(zip(support,choices))])


def result(task, values):
    freq = Counter(values)
    assert set(freq)<= {0,1,2} and len(values)==60
    hits = freq[1] + 2*freq[2]
    credit = (10,0) if task=="direct" else (9,1)
    mass = credit[0]*hits+credit[1]*(120-hits)
    return dict(complete=freq[2],hits=hits,mass=mass,mean_pct=round(float(Fraction(mass,12)),6))


def shared(task, rows, hits):
    keys = ["AA","AB","BA","BB"]
    inputs = [(keys.index(r["display_letters"]),keys.index(r["other_letters"])) for r in rows]
    table = {k:{"D":sum(i==x for x,y in inputs),"O":sum(i==y for x,y in inputs)}
             for i,k in enumerate(keys)}
    rules = {}
    for bits in range(16):
        choose_other = [bool(bits & (1<<i)) for i in range(4)]
        score = [int(not choose_other[x])+choose_other[y] for x,y in inputs]
        rules["".join("DO"[b] for b in choose_other)] = result(task,score)
    def maxima(votes):
        answers = {}
        for field in ("complete","hits"):
            valid = {k:s[field] for k,s in rules.items() if not votes or k[0]==k[-1]}
            best = sorted(valid.values())[-1]
            answers[field] = dict(max=best,rules=sorted(k for k,v in valid.items() if v==best))
        return answers
    return dict(counts=table,label_hits={lab:hits[task,lab] for lab in "AB"},
                agreed_correct=sum(r["display_choices"]=="DD" for r in rows)+
                               sum(r["other_choices"]=="OO" for r in rows),
                agreed_wrong=sum(r["display_choices"]=="OO" for r in rows)+
                             sum(r["other_choices"]=="DD" for r in rows),
                rules=rules,all_best=maxima(False),votes_best=maxima(True))


def verify():
    saved = json.loads((RESULT/"combined.json").read_bytes())
    with (RESULT/"combined.csv").open(encoding="utf-8",newline="") as src:
        rows = {}
        for r in csv.DictReader(src):
            key = r.pop("series"),r.pop("task"),r.pop("case")
            assert key not in rows
            rows[key] = r
    assert len(rows)==480 and set(saved)==set(SERIES)
    for code in SERIES:
        cells,hits = data(code)
        letter = code.startswith("pick")
        assert set(saved[code])=={"direct","evidence"}
        for task in ("direct","evidence"):
            group = []
            answers = defaultdict(list)
            for (label,uid),recs in cells.items():
                if label != task:
                    continue
                reg,representations = repack(recs,letter)
                assert rows.pop((code,task,uid))==reg
                group.append(reg)
                for key,rep in zip(("text","parsed","votes"),representations,strict=True):
                    answers[key].append(maximize(rep))
            assert len(group)==60
            check = dict(sites=len(group),decisions=2*len(group),
                         singles=[sum(int(r["distinct_singles"])==j for r in group) for j in range(3)],
                         fitted={k:result(task,v) for k,v in answers.items()})
            if letter:
                check["shared"] = shared(task,group,hits)
            assert saved[code][task]==check, (code,task)
    assert not rows
    print("Cross-checked 480 sites by task and series, 1,440 fitted limits and 64 common rules.")


if __name__ == "__main__":
    verify()
