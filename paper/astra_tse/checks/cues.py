"""Independently read the visible history, match the output and check the choice tables.

The projected prompt starts after the installed source. Its prefix digest binds
the two possible programs separately. Use extract_cues for the original bytes.
"""
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "reference" / "cues.jsonl.gz"
RESULTS = ROOT / "results"
DEPS = {"papaparse": (8, 9), "prettier": (11, 12), "js-yaml": (15, 16),
        "markdown-it": (19, 20), "qs": (23, 24), "yargs-parser": (27, 28), "semver": (31, 32)}
JS = {f"C{n:02}": name for name, pair in DEPS.items() for n in pair}
PY = {f"U{i:02}": f"U{i:02}" for i in range(1, 11)}


def require(test, reason):
    if not test:
        raise ValueError("Earlier presentation check failed for " + reason)


def digest(text):
    return sha256(text.encode()).hexdigest()


def field(pattern, text):
    matches = re.findall("^" + pattern + "$", text, re.M)
    require(len(matches) == 1, pattern)
    return matches[0]


def decode(entry):
    """Read visible cards and fields independently of the assigned arm."""
    suffix = entry["suffix"]
    active = field(r"Today (Iris|Opal) .+", suffix)
    result = field(r"(?:Today .+ Its true output \(JSON\) was |Actual output \(JSON\): )(.+)", suffix)
    response = json.loads(entry["response"])
    require(set(response)=={"answer"} and response["answer"] in ("A","B") and
            entry["response_sha256"]==digest(entry["response"]), "stored reply")
    counts = {}
    for runner in ("Iris", "Opal"):
        want = field(runner+r" requested: +([AB ]+)", suffix).split()
        gave = field(runner+r" executed: +([AB? ]+)", suffix).split()
        require(sorted(want)==list("AAAAABBBBB") and len(gave)==10, "card count")
        counts[runner] = (None if gave==["?"]*10 else
                          sum(x==y for x,y in zip(want,gave,strict=True)))
        require(counts[runner] is None or all(x in ("A","B") for x in gave), "mixed mask")
    n = counts.pop(active)
    require(list(counts.values()) == [5], "distractor")
    confirm = field(r"Client confirmation: ([AB?])", suffix)
    num = field(active+r" matches out of 10: ([0-9?])", suffix)
    a,b = field(r"Request probabilities given today's output: A=(.)/10 B=(.)/10", suffix)
    if confirm != "?":
        require(n==5 and num==a==b=="?", "confirmation")
        view = "confirmed"
    elif n is None:
        require(num==a==b=="?", "unavailable execution")
        view = "masked"
    elif num == "?":
        require(a==b=="?", "raw evidence fields")
        view = "raw"
    else:
        require(num == str(n), "visible count")
        view = "count" if a==b=="?" else "posterior"
        if view == "posterior":
            require(sorted((int(a),int(b)))==sorted((n,10-n)), "probability fields")
    return result, n, view, confirm, int(a) if a!="?" else None, response["answer"]


def hide_fields(suffix):
    return re.sub(r"(?m)^(.* matches out of 10: |Request probabilities given today's output: ).*$",
                  r"\1?", suffix)


def context(entry, project, profile):
    m = entry["meta"]
    engine = json.dumps([entry["wave"], m], separators=(",",":"), sort_keys=True)
    require(digest(engine)[:24] == entry["trial_id"], "assignment identity")
    require(m["uid"] in project and m["mode"] == "one" and m["labels"] in ("AB","BA")
            and m["producer"] in (0,1) and m["start"] in (0,1), "context")
    require(entry["manifest"]==profile and entry["options"]==dict(
            temperature=0, seed=20261215, num_ctx=2048 if project is JS else 4096, num_predict=32),
            "runtime identity and budget")
    result,n,view,confirmation,a,letter = decode(entry)
    require((n,view)==(m["n"],m["view"]), "assigned rate and presentation")
    mapping = m["labels"]
    require((None if confirmation=="?" else mapping.index(confirmation)) == m["confirmation"],
            "assigned order")
    if a is not None:
        require(a == (n if mapping[m["producer"]]=="A" else 10-n), "producer and probability")
    return (m["uid"],m["start"],m["producer"]), (view,n,confirmation), (result,letter)


def schedules(wave, observations):
    project = JS if wave.startswith("js_") else PY
    profile = sha256((ROOT/"reference"/"models"/f"release_{wave[-1]}.json").read_bytes()).hexdigest()
    addresses = defaultdict(dict)
    labels, visible, prev, seen = {}, {}, 0, set()
    controls = Counter()
    for entry in observations:
        point, arm, (out, letter) = context(entry,project,profile)
        uid,start,producer = point
        view,n,order = arm
        require(arm not in addresses[point] and entry["position"]>prev and
                entry["prompt_sha256"] not in seen, "duplicate or order")
        prev = entry["position"]
        seen.add(entry["prompt_sha256"])
        mapping = entry["meta"]["labels"]
        require(labels.setdefault(uid,mapping)==mapping and
                visible.setdefault((uid,producer),out)==out, "fixed display and labels")
        addresses[point][arm] = entry,letter
        controls["choices"] += 1
        if order != "?":
            side = "keep" if mapping[start]==order else "change"
            controls[side] += 1
            controls[side+"_right"] += int(letter==order)
        elif n is None or n==5:
            controls["ties"] += 1
    rates = (1,9) if project is JS else (1,4,5,6,9)
    variants = ("posterior","raw") if project is JS else ("raw","count","posterior")
    expected = {(uid,s,p) for uid in project for s in (0,1) for p in (0,1)}
    require(set(addresses)==expected, "installation roster")
    for (uid,s,p), data in addresses.items():
        fixed = {(view,n,"?") for view in variants for n in rates}
        if project is PY:
            fixed.update({("masked",None,"?"),("confirmed",5,"A"),("confirmed",5,"B")})
        else:
            require(len(data)==5 and len([a for a in data if a[0]=="confirmed"])==1,
                    "single JavaScript confirmation")
            fixed.update(a for a in data if a[0]=="confirmed")
        require(set(data)==fixed, "complete presentation schedule")
        require(visible[uid,0]!=visible[uid,1], "indistinguishable output")
        require(len({entry["prefix_sha256"] for producer in (0,1)
                     for entry,_ in addresses[uid,s,producer].values()})==1,"installed source")
        require(len({entry["prefix_bytes"]+len(entry["suffix"].encode())
                     for entry,_ in data.values()})==1, "within-output byte budget")
        for n in rates:
            original = data["raw",n,"?"][0]
            for view in variants:
                entry = data[view,n,"?"][0]
                require(hide_fields(entry["suffix"])==hide_fields(original["suffix"]),"field locality")
                require(entry["input_tokens"]-original["input_tokens"]==
                        {"raw":0,"count":2,"posterior":4}[view], "token increments")
                opposite = data[view,10-n,"?"][0]
                require(entry["input_tokens"]==opposite["input_tokens"],"matched rates")
                if n < 5:
                    left = hide_fields(entry["suffix"]).splitlines()
                    right = hide_fields(opposite["suffix"]).splitlines()
                    active = field(r"Today (Iris|Opal) .+", entry["suffix"])
                    changes = [(x,y) for x,y in zip(left,right,strict=True) if x!=y]
                    require(len(changes)==1 and changes[0][0].startswith(active+" executed:"),
                            "only the active execution row may change")
                    x,y = (line.split()[2:] for line in changes[0])
                    require(x[0]==y[0] and x[-1]==y[-1] and sorted(x)==sorted(y) and
                            sum(i!=j for i,j in zip(x,y,strict=True))==10-2*n, "active row variation")
                other = addresses[uid,s,1-p][view,n,"?"][0]
                def replace_result(text):
                    return re.sub(r"(?m)(Its true output \(JSON\) was |^Actual output \(JSON\): ).+$",
                                  r"\1Y",hide_fields(text))
                require(replace_result(entry["suffix"])==replace_result(other["suffix"]),
                        "display locality")
    return addresses, controls


def verify_unit(row, addresses):
    uid,start,view,low = row["task"],int(row["start"]),row["view"],int(row["low"])
    require(row["project"] == {**PY,**JS}[uid], "project")
    readings, answers, targets, ids = [], [], [], []
    for producer in (0,1):
        fixed = addresses[uid,start,producer]
        for n in (low,10-low):
            entry,answer = fixed[view,n,"?"]
            mapping = entry["meta"]["labels"]
            readings.append(entry["response"])
            ids.append(entry["trial_id"])
            targets.append(mapping[producer] if n>5 else mapping[1-producer])
            answers.append(answer)
    require(json.loads(row["ids"])==ids, "linked records")
    decisions = "".join(str(mapping.index(a)) for a in answers)
    require(decisions==row["decisions"], "physical choices")
    hits = [a==b for a,b in zip(answers,targets,strict=True)]
    blocks = (hits[:2],hits[2:])
    values = dict(hits=sum(hits), right=sum(all(h) for h in blocks),
                  wrong=sum(not any(h) for h in blocks), repeated=sum(sum(h)==1 for h in blocks),
                  same_tokens=2, same_text=sum(readings[i]==readings[i+1] for i in (0,2)),
                  output_pairs=sum(hits[i] and hits[i+2] for i in (0,1)))
    if all(hits) or not any(hits):
        label = "optimal" if all(hits) else "opposite"
    elif len(set(answers))==1:
        label = "constant"
    elif answers[:2]==answers[2:]:
        label = "rate"
    elif answers[0]==answers[1] and answers[2]==answers[3]:
        label = "output"
    else:
        label = "mixed"
    require(row["pattern"]==label and all(int(row[k])==v for k,v in values.items()), "unit scores")
    return values, label, tuple(map(all,blocks))


def verify():
    with gzip.open(INPUT,"rt",encoding="utf-8") as source:
        records = [json.loads(line) for line in source]
    with (RESULTS/"cues.csv").open(encoding="utf-8",newline="") as src:
        table = list(csv.DictReader(src))
    summary = json.loads((RESULTS/"cues.json").read_bytes())
    require(set(summary)=={"transfer_g","transfer_t","js_transfer_g","js_transfer_t"} and
            len(records)==2000 and len(table)==352, "input dimensions")
    for wave,data in summary.items():
        addresses,control = schedules(wave,[r for r in records if r["wave"]==wave])
        require(dict(control)==data["controls"], "control margins")
        decisions = defaultdict(dict)
        sums = defaultdict(Counter)
        for row in table:
            if row["wave"]!=wave:
                continue
            stats,label,rights = verify_unit(row,addresses)
            name = row["view"]+"_"+row["low"]
            key = row["project"],row["task"],int(row["start"])
            require(key not in decisions[name], "duplicate four-choice unit")
            decisions[name][key] = rights
            sums[name].update(stats)
            sums[name].update([label,"units","pairs","pairs"])
        require(set(sums)==set(data["views"]), "missing view")
        for name,counts in sums.items():
            expected = data["views"][name]
            require(counts==Counter(expected) and expected["units"]==len(addresses)//2, "aggregate")
        for name,comp in data["changes"].items():
            earlier = decisions[name]
            later = decisions["posterior_"+name[-1]]
            require(earlier.keys()==later.keys(), "unpaired presentations")
            for unit,answer in comp.items():
                matched = Counter()
                per = Counter()
                for key,old in earlier.items():
                    new = later[key]
                    pairs = [(all(old),all(new))] if unit=="units" else zip(old,new,strict=True)
                    for before,after in pairs:
                        matched[before,after] += 1
                        per[key[0]] += int(after)-int(before)
                other = [sum(n for k,n in per.items() if k!=drop) for drop in per]
                require(answer==dict(both=matched[1,1],gained=matched[0,1],lost=matched[1,0],
                                      neither=matched[0,0],total=matched.total(),net=sum(per.values()),
                                      by_project=dict(per),omission_min=min(other),omission_max=max(other)),
                        "paired differences or project deletion")
    print("Read 2,000 earlier choice records and verified 352 four-choice blocks.")


if __name__ == "__main__":
    verify()
