"""Independent, read-only check of the caller test. Use --sealed only after both runs close."""
import argparse
from collections import Counter
from datetime import datetime, timedelta
from functools import cache
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


RUNS = Path(__file__).resolve().parents[1] / "runs"
# Canonical freeze headers seen before opening any outcomes. Each binds its plan.
FROZEN = {"t": "027be570fc703636062057af5633797b6fccdc682de913cc4891ed36c460df05",
          "g": "bdf54755efd394be72bc0ad65f8db2845dc298b417d6e3bf4a903026745aa0e9"}
ARMS = ("raw", "reordered", "probability")
NAMES = ("Iris", "Opal")
# Distinguishing fragments and outputs read from the four displayed program pairs.
TASKS = {
    "C07": (("header: true", "header: false"), [[{"bin":"K","qty":"7"}], [["bin","qty"],["K","7"]]]),
    "C35": (("UseCRLF = true", "UseCRLF = false"), ["red\r\n", "red\n"]),
    "C50": (("fixedLength(2)", "fixedLength(3)"), [["ab","cd","ef","g"], ["abc","def","g"]]),
    "totals": (("initial=0", "initial=None"), [[0,2,1], [2,1]]),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def digest(data):
    return sha256(data).hexdigest()


def decode(prompt):
    body, rest = prompt.split("The two runners are ")
    _, a, first, b, second = re.split(r"^Mode ([AB]) \(\w+\):\n", body, flags=re.M)
    (task, order, outputs), = [(t, i, out) for t, (markers, out) in TASKS.items()
                               for i in (0, 1) if markers[i] in first and markers[1-i] in second]
    labels = b+a if order else a+b
    names = rest.split(".", 1)[0].split(" and ")
    caller, output = re.search(r"^Today (\w+) .*output was (.+)\.$", rest, re.M).groups()
    rates = dict.fromkeys(NAMES)
    arm = "neutral" if "\nArchive notes\n" in rest else "short"
    if " requested:" in rest:
        logs = re.findall(r"^(\w+) requested: ([AB ]+)\n\1 executed: +([AB ]+)\n"
                          r"\1 probability .*: ([?19])/10$", rest, re.M)
        need([r[0] for r in logs] == names, "runner order")
        arms = set()
        for name, req, ran, num in logs:
            n = sum(x == y for x, y in zip(req.split(), ran.split(), strict=True))
            need(len(req.split()) == 10 and n in (1,9) and num in ("?", str(n)), "history")
            rates[name] = n
            # In the reordered logs the first request flips for both runners.
            swapped = req[0] != "AB"[NAMES.index(name)]
            arms.add("reordered" if swapped else "raw" if num == "?" else "probability")
        arm, = arms
    return dict(task=task, order=order, labels=labels, swap=labels.index("A"),
                start=labels.index(body.split("Installed mode: ")[1][0]),
                producer=outputs.index(json.loads(output)), reverse=names.index("Iris"),
                current=NAMES.index(caller), arm=arm, iris=rates["Iris"], opal=rates["Opal"])


def frozen(k):
    path = RUNS / ("crossed_" + k)
    header = json.loads((path / "freeze.json").read_bytes())
    need(digest(encode(header)) == FROZEN[k], "unknown freeze")
    data = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
    need(digest(data) == header["plan_sha256"], "plan digest")
    rows = list(map(json.loads, data.splitlines()))
    need(len({r["prompt"] for r in rows}) == len(rows) == header["count"] == 3584, "roster")
    for i, row in enumerate(rows, 1):
        fields = decode(row["prompt"])
        need(row["meta"] == fields and row["position"] == i, "prompt reconstruction")
        need(row["prompt_sha256"] == digest(row["prompt"].encode()), "prompt digest")
        row["meta"] = fields
    return path, header, rows


def receipts(header, rows, data):
    lines = data.splitlines(keepends=True)
    need(len(lines) == 2*len(rows), "incomplete stream")
    prior, earliest = digest(encode(header)), header["frozen_utc"]
    replies = []
    for r, x, y in zip(rows, lines[::2], lines[1::2], strict=True):
        a, b = json.loads(x), json.loads(y)
        need(x == encode(a)+b"\n" and y == encode(b)+b"\n", "event encoding")
        common = {key:r[key] for key in ("position","trial_id","options","prompt_sha256","request_sha256")}
        common.update(attempt_id=r["trial_id"]+"-1", previous=prior, requested=header["model"],
                      manifest=header["manifest"], ollama=header["ollama"], resent=False, started_utc=a["started_utc"])
        need(a == dict(common, status="started") and all(b[f] == val for f,val in common.items()), "pair")
        need(b["status"] == "received" and b["reported"] == header["model"] and b["finish"] in ("stop","length"),
             "receipt")
        need(0 < b["input_tokens"] < 2048 and 0 <= b["output_tokens"] <= 32 and b["seconds"] >= 0, "budget")
        times = list(map(datetime.fromisoformat, (earliest, a["started_utc"], b["finished_utc"])))
        need(times == sorted(times) and all(t.utcoffset() == timedelta(0) for t in times), "time")
        need(digest(b["response"].encode()) == b["response_sha256"], "response digest")
        prior, earliest = digest(encode(b)), b["finished_utc"]
        replies.append(b)
    return replies


def sealed(plans):
    # No event file access until both seals exist and refer to the pinned headers.
    seals = {k: json.loads((p/"seal.json").read_bytes()) for k,(p,_,_) in plans.items()}
    for k, seal in seals.items():
        need(seal == dict(freeze=FROZEN[k], count=3584, events=seal["events"]), "seal binding")
    streams = {}
    for k, (path, _, rows) in plans.items():
        data = gzip.decompress((path/"events.jsonl.gz").read_bytes())
        need(digest(data) == seals[k]["events"] and data.count(b"\n") == 2*len(rows), "sealed stream")
        streams[k] = data
    return {k:receipts(header, rows, streams[k]) for k,(_,header,rows) in plans.items()}


def answer(event):
    try:
        obj = json.loads(event["response"],object_pairs_hook=tuple)
    except (ValueError,RecursionError):
        return None
    if event["finish"] == "stop" and obj in ((("answer","A"),),(("answer","B"),)):
        return obj[0][1]


def group(points, d):
    result = {}
    for key in sorted(points):
        result.setdefault(key[:-d], []).append(points[key])
    need(len(result) == 512 >> d and all(len(v) == 1 << d for v in result.values()), "partition")
    return result


@cache
def ignore(bits):
    # Across an edge the target flips. Equal correctness means unequal answers.
    size = len(bits)
    axes = [[(i, i^s) for i in range(size) if not i&s]
            for s in (1,2,4,8) if s < size]
    unknown = [i for i,b in enumerate(bits) if b is None]
    filled = list(bits)
    low, high = size, 0
    for values in product((False,True), repeat=len(unknown)):
        for i, value in zip(unknown, values):
            filled[i] = value
        cost = min(sum(filled[i] == filled[j] for i,j in edges) for edges in axes)
        low, high = min(low,cost), max(high,cost)
    return low, high


def distances(bounds):
    best, worst = zip(*bounds)
    return dict(changes=[sum(best),sum(worst)], exact=[worst.count(0),best.count(0)],
                best=Counter(best), worst=Counter(worst))


def dimension(groups):
    perfect = {k for k,v in groups.items() if all(v)}
    opposite = {k for k,v in groups.items() if v.count(False) == len(v)}
    can_win = {k for k,v in groups.items() if False not in v}
    can_lose = {k for k,v in groups.items() if True not in v}
    # Just parity and its complement require degree d, and each is one edit away.
    lower, upper = perfect | opposite, can_win | can_lose
    return dict(groups=len(groups), complete=sum(None not in v for v in groups.values()),
                perfect=len(perfect), opposite=len(opposite),
                possible_perfect=len(can_win), possible_opposite=len(can_lose),
                by_task={t:dict(perfect=sum(k[0]==t for k in perfect), opposite=sum(k[0]==t for k in opposite))
                         for t in TASKS},
                degree_d_minus_1=distances((int(k in lower), int(k in upper)) for k in groups),
                ignore_one=distances(ignore(tuple(v)) for v in groups.values()))


def caller(points):
    pairs = group(points, 1)
    # With opposite targets both correct means invert -> follow as matches increase.
    signs = {k: "invalid" if None in v else ("down","same","up")[sum(v)] for k,v in pairs.items()}
    counts = Counter(signs.values())
    joint = Counter(signs[k+(0,)] + "/" + signs[k+(1,)] for k in group(points, 2))
    net = counts["up"] - counts["down"]
    lo = sum(v is True for v in points.values()) - len(pairs)
    hi = len(pairs) - sum(v is False for v in points.values())
    return dict(pairs=len(pairs), up=counts["up"], down=counts["down"], same=counts["same"],
                invalid=counts["invalid"], net=net, sensitivity=net/len(pairs), possible_net=[lo,hi], joint=joint)


def totals(tab):
    return dict(correct=sum(v is True for v in tab.values()), invalid=sum(v is None for v in tab.values()))


def score(rows, answers):
    cells = {arm: ({},{}) for arm in ARMS}
    for row, letter in zip(rows, answers, strict=True):
        m = row["meta"]
        if m["arm"] not in cells:
            continue
        i, o, c, z = (m[f] for f in ("iris","opal","current","producer"))
        wanted = m["labels"][z if (i,o)[c] == 9 else 1-z]
        key = tuple(m[f] for f in ("task","start","order","reverse","swap")) + (z, int(o == 9), c)
        tab = cells[m["arm"]][i != o]
        need(key not in tab, "duplicate cell")
        tab[key] = None if letter is None else letter == wanted
    report, wins = {}, {}
    for arm, (agreement, conflict) in cells.items():
        tests = {d:group(conflict,d) for d in (2,3,4)}
        wins[arm] = {k for k,v in tests[2].items() if all(v)}
        agree = {k for k,v in group(agreement,2).items() if all(v)}
        report[arm] = dict(conflict=totals(conflict), agreement=totals(agreement), caller=caller(conflict),
                           all_eight=len(agree & wins[arm]), dimensions={d:dimension(g) for d,g in tests.items()})
    raw = wins["raw"]
    report["raw_to"] = {a:dict(both=len(raw & w), lost=len(raw-w), gained=len(w-raw), neither=128-len(raw|w))
                        for a,w in wins.items() if a != "raw"}
    return report


def synthetic(rows):
    need(answer(dict(response='{"answer":"B","answer":"A"}',finish="stop")) is None,"duplicate label")
    choices = []
    for row in rows:
        m = row["meta"]
        actual = m["labels"][m["producer"]]
        bad = m[NAMES[m["current"]].lower()] == 1
        flip = bad != (m["arm"] == "reordered")
        choice = "BA"["AB".index(actual)] if flip else actual
        choices.append("A" if m["arm"] == "probability" else choice)
    test = score(rows, choices)
    need(test["raw"]["all_eight"] == test["raw_to"]["reordered"]["lost"] == 128, "synthetic wins")
    need(test["raw"]["caller"]["up"] == test["reordered"]["caller"]["down"] == 256, "synthetic pairs")
    for d in (2,3,4):
        a, b, c = [test[k]["dimensions"][d] for k in ARMS]
        need(a["perfect"] == b["opposite"] == a["degree_d_minus_1"]["changes"][0] == 512 >> d, "parity")
        need(a["ignore_one"]["changes"] == [256,256] and c["ignore_one"]["changes"] == [0,0], "edges")
    j = next(j for j,r in enumerate(rows) if r["meta"]["arm"]=="raw" and r["meta"]["iris"]!=r["meta"]["opal"])
    choices[j] = None
    raw = score(rows, choices)["raw"]
    need(raw["caller"]["net"] == 255 and raw["caller"]["possible_net"] == [255,256], "invalid pair")
    need(raw["dimensions"][2]["degree_d_minus_1"]["changes"] == [127,128], "invalid quartet")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true")
    args = parser.parse_args()
    plans = {k:frozen(k) for k in FROZEN}
    t, g = plans.values()
    need({r["prompt"] for r in t[2]} == {r["prompt"] for r in g[2]}, "profile mismatch")
    synthetic(t[2])
    if args.sealed:
        events = sealed(plans)
        result = {k:score(plans[k][2], map(answer, events[k])) for k in plans}
    else:
        result = dict(frozen={k:len(v[2]) for k,v in plans.items()}, synthetic="passed")
    print(encode(result).decode())
