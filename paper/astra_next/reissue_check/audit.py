"""Independent reader for selected literal prompts and private, randomized reissues.

This program imports no project code. All checks run without network or model access.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
REISSUE = ROOT/"reissue"
PANEL_PINS = {
    "g": "11f3099722aaa748c6ce4de5f7b07855199ff431d20091fde045e6d3e65417ed",
    "t": "01a08b795ccc718d35267bd44f94f03dc007c3ae2a4ea9c996e29bdb0d265756",
}
CERT_PIN = "b86010da4f92ba8b5c453dc00137d30f6290dd389465089701f10b8473deb404"
DRAW_PIN = "966b1eaaded4e02875cba4742eccffc122abd6164e53e2862d704f818828acaf"
FREEZE_PINS = {
    "g":"9e61372cf12600967cd3924db1c22da52320eedc8c3514c73258b25866bed1a5",
    "t":"bcb84675f59734bb5a53cd808a37ea91013d011da4e16ed84ff9b38380f19e73",
}
CONTEXT = {"g": "C35/00", "t": "C35/01"}
SIZE = {"g": 21, "t": 30}
BLOCK = {"g": (19,19,19,19), "t": (14,13,13,14)}
START = "2026-12-16T04:20:00+00:00"
STOP = "2026-12-16T04:30:00+00:00"
ALPHA = Fraction(1,40)
OPTIONS = {"temperature": 0, "num_ctx": 2048, "num_predict": 32, "seed": 20261215}
SCHEMA = {"type": "object", "properties": {"answer": {"type": "string", "enum": ["A","B"]}},
          "required": ["answer"], "additionalProperties": False}


class Reference(NamedTuple):
    bits: int
    choice: str
    text: str
    trial: str
    wire: bytes


def require(ok, message):
    if not ok:
        raise ValueError(message)


def distinct(pairs):
    d = dict(pairs)
    require(len(d)==len(pairs), "duplicate JSON key")
    return d


def read(raw):
    return json.loads(raw, object_pairs_hook=distinct)


def packed(item):
    return json.dumps(item, ensure_ascii=False, separators=(",",":"), allow_nan=False,
                      sort_keys=True).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def instant(text):
    result = datetime.fromisoformat(text)
    require(result.utcoffset()==timedelta(0), "time must be UTC")
    return result


def request(row, model):
    """Reconstruct all bytes passed on the wire, including the output format."""
    obj = {"messages": [{"content": row["prompt"], "role": "user"}], "model": model,
           "stream": False, "format": row["schema"], "options": row["options"], "keep_alive": "3m"}
    return packed(obj)


def verify_trial(item, header, position):
    require(set(item)=={"position","prompt","schema","options","meta","trial_id",
                        "prompt_sha256","request_sha256"}, "trial fields")
    require(type(item["position"]) is int and item["position"]==position, "wrong position")
    require(sha(packed([header["wave"], item["meta"]]))[:24]==item["trial_id"], "trial id")
    require(sha(item["prompt"].encode())==item["prompt_sha256"], "prompt digest")
    require(sha(request(item,header["model"]))==item["request_sha256"], "wire digest")
    require(packed(item["options"])==packed(OPTIONS) and item["schema"]==SCHEMA,
            "unexpected decoder")


def roster(path, count):
    h = read((path/"freeze.json").read_bytes())
    require(h["wave"]==path.name and h["count"]==count and h["maximum_output_tokens"]==32*count
            and h["seed"]==20261215 and h["ollama"]=="0.35.0", "frozen study parameters")
    instant(h["frozen_utc"])
    for key, expected in h["sources"].items():
        src = (ROOT/key).resolve()
        require(src.is_relative_to(ROOT) and sha(src.read_bytes())==expected, "source drift "+key)
    data = gzip.decompress((path/"plan.jsonl.gz").read_bytes())
    require(sha(data)==h["plan_sha256"] and data.endswith(b"\n"), "plan digest")
    rows = [read(x) for x in data.splitlines()]
    require(len(rows)==count==len({r["trial_id"] for r in rows}), "duplicate or missing trial")
    for i, row in enumerate(rows,1):
        verify_trial(row,h,i)
    return h, rows


def start_for(h, row, link, when):
    return {"trial_id":row["trial_id"], "attempt_id":row["trial_id"]+"-1", "status":"started",
            "previous":link, "started_utc":when, "position":row["position"], "resent":False,
            "prompt_sha256":row["prompt_sha256"], "request_sha256":row["request_sha256"],
            "requested":h["model"], "manifest":h["manifest"], "ollama":h["ollama"],
            "options":row["options"]}


def receipts(path, h, rows, pinned=None):
    raw = (path/"seal.json").read_bytes()
    require(pinned is None or sha(raw)==pinned, "historical seal changed")
    data = gzip.decompress((path/"events.jsonl.gz").read_bytes())
    link, last = sha(packed(h)), instant(h["frozen_utc"])
    require(read(raw)==dict(freeze=link, events=sha(data), count=len(rows)), "bad event seal")
    lines = data.splitlines()
    require(data.endswith(b"\n") and len(lines)==2*len(rows), "missing receipt")
    result = []
    for i,row in enumerate(rows):
        before, after = lines[2*i:2*i+2]
        start, end = read(before), read(after)
        require(packed(start_for(h,row,link,start["started_utc"]))==before,
                "trial order or start link")
        expected = dict(start,status="received")
        require(packed({k:end[k] for k in expected})==packed(expected) and packed(end)==after,
                "receipt link")
        require(end["reported"]==h["model"] and end["finish"] in ("stop","length")
                and sha(end["response"].encode())==end["response_sha256"], "model or response")
        require(0 < end["input_tokens"] < 2048 and 0<=end["output_tokens"]<=32
                and end["seconds"]>=0, "resource range")
        require(last<=instant(start["started_utc"])<=instant(end["finished_utc"]), "nonmonotone time")
        link, last = sha(after), instant(end["finished_utc"])
        result.append(end)
    return result


def choice(event):
    if event["finish"]!="stop":
        return None
    try:
        d = read(event["response"].strip())
    except (ValueError, RecursionError):
        return None
    if type(d) is dict and set(d)=={"answer"} and d["answer"] in ("A","B"):
        return d["answer"]
    return None


def visible(prompt, profile):
    """Read only the text. Return agreement bits in display order, leftmost at bit zero."""
    runner = "Iris" if profile=="g" else "Opal"
    installed = "B" if profile=="g" else "A"
    require("The installed mode "+installed+" is independent" in prompt, "installed mode")
    modes = re.findall(r"Mode ([AB]) \(Go\):.*?w\.UseCRLF = (true|false)\n", prompt, re.S)
    require(dict(modes)=={installed:"true", ("A" if profile=="g" else "B"):"false"}
            and len(modes)==2, "Go implementations")
    day = re.findall(r"^Today (\w+) executed one mode\. Its true output was (.+?)\. The request itself is hidden\.$",
                     prompt, re.M)
    require(day==[(runner, json.dumps("red\r\n" if profile=="g" else "red\n"))]
            and 'Input: ["red"]\n' in prompt, "producer or runner")
    columns = re.compile(r"^(\w+) requested: ([AB](?: [AB]){9})\n\1 executed:  ([AB](?: [AB]){9})$", re.M)
    pairs = list(columns.finditer(prompt))
    require([m[1] for m in pairs]==["Iris","Opal"], "history shape")
    mask = None
    for pair in pairs:
        bits = sum((a==b)<<i for i,(a,b) in enumerate(zip(pair[2].split(),pair[3].split())))
        if pair[1]==runner:
            require(bits.bit_count() in (4,6), "active count")
            mask, scope = bits, (prompt[:pair.start(3)], prompt[pair.end(3):])
        else:
            require(bits.bit_count()==5, "unrelated count")
    return mask, scope


def panel(k):
    path = ROOT/"runs"/("panel_"+k)
    h, rows = roster(path,3680)
    answers = receipts(path,h,rows,pinned=PANEL_PINS[k])
    base, fixed = {}, set()
    for row, event in zip(rows,answers,strict=True):
        m = row["meta"]
        if (m["task"], m["start"], m["producer"], m["arm"], m["kind"]) != (
            "C35", 0, int(k=="t"), "raw", "both"):
            continue
        bits, scope = visible(row["prompt"], k)
        fixed.add(scope)
        label = choice(event)
        require(label is not None and bits.bit_count()==m["matches"], "panel answer or labels")
        require(re.fullmatch(r"quad60-[0-9]{3}",m["row"]), "row name")
        index = int(m["row"][-3:])
        require(index not in base, "duplicate panel row")
        base[index] = Reference(bits,label,event["response"],row["trial_id"],request(row,h["model"]))
    require(set(base)==set(range(1,61)) and len({v.bits for v in base.values()})==60,
            "sixty distinct histories")
    require(len(fixed)==1, "nonconstant context")
    return h, base, answers[-1]["finished_utc"]


def leaf_proof(k, base, support):
    """A direct contradiction on rare-label paths. No minimization over trees."""
    rare = sorted(i for i in support if base[i].choice==("B" if k=="g" else "A"))
    require(len(rare)==2, "rare label frequency")
    separation = base[rare[0]].bits ^ base[rare[1]].bits
    pure = {i:[] for i in rare}
    mixed = Counter()
    for indices in combinations(range(10),4):
        mask = sum(1<<j for j in indices)
        for i in rare:
            same = {j for j in support if not ((base[j].bits ^ base[i].bits) & mask)}
            rivals = same.difference(rare)
            mixed[len(same)-len(rivals),len(rivals)] += 1
            if not rivals:
                pure[i].append(mask)
    # A shallower tree can be padded to four distinct column reads on every path.
    counts = [len(pure[i]) for i in rare]
    jumps = [sorted({j+1 for p in pure[i] for j in range(10) if (p & separation) >> j & 1})
             for i in rare]
    if k=="g":
        # Perfect agreement would require a pure answer leaf for each rare history.
        # They cannot share such a leaf. The first query separating them would have
        # to belong to both paths, but those paths have disjoint separator sets.
        require(counts==[7,7] and mixed[2,0]==0 and all(jumps)
                and set(jumps[0]).isdisjoint(jumps[1]), "Granite path contradiction")
        # Predict the rare label on one pure projection only, the other label elsewhere.
        minimum = 1
    else:
        require(sum(mixed[1,j] for j in range(1,len(support)))==420, "Qwen3 leaf contradiction")
        # Each rare history reaches a different mixed leaf. The constant rule is tight.
        minimum = 2
    return {"rare_rows":rare, "pure_projections":counts, "separators":jumps,
            "minimum_mismatches":minimum, "tested_projections_per_rare_row":210}


def dual(base, cert, minimum):
    """Independently verify the matching upper bound on all 60 histories."""
    labels = sum(1<<(i-1) for i,row in base.items() if row.choice=="A")
    tests = [sum(1<<(i-1) for i,row in base.items() if row.bits>>c & 1) for c in range(10)]

    @lru_cache(None)
    def realizable(positive, negative, left):
        if not positive or not negative:
            return True
        if not left:
            return False
        for query in tests:
            y, n = positive & query, negative & query
            if not (y|n) or (y,n)==(positive,negative):
                continue
            if realizable(y,n,left-1) and realizable(positive-y,negative-n,left-1):
                return True
        return False

    errors = Counter()
    total = 0
    for w, exceptions in cert["trees"]:
        require(type(w) is int and w>0 and exceptions==sorted(set(exceptions)) and
                all(type(i) is int and i in base for i in exceptions), "invalid mixture")
        total += w
        observed = labels ^ sum(1<<(i-1) for i in exceptions)
        require(realizable(observed,(1<<60)-1-observed,4), "unrealizable response map")
        errors.update({i:w for i in exceptions})
    require(total==cert["total"] and max(errors.values())==minimum, "upper bound")
    return len(cert["trees"])


def eligibility(k, base, cert):
    weights = cert["rows"]
    require(len(weights)==60 and all(type(w) is int and w in {0,1} for w in weights),
            "audit support must be uniform")
    support = [i for i,v in enumerate(weights,1) if v]
    require(len(support)==SIZE[k]==cert["total"], "support size")
    result = leaf_proof(k,base,support)
    m = result["minimum_mismatches"]
    require(cert["bound"]==m, "incorrect loss")
    result["verified_maps"] = dual(base,cert,m)
    rate = Fraction(m,len(support))
    calls = sum(BLOCK[k])
    require((1-rate)**calls<=ALPHA<(1-rate)**(calls-1), "audit size")
    result.update(support=support, minimum_rate=str(rate), planned=calls,
                  all_match_bound=str((1-rate)**calls), bound_decimal=float((1-rate)**calls))
    return result


def derive():
    raw = (ROOT/"noise_floor/certificates.json").read_bytes()
    require(sha(raw)==CERT_PIN, "changed supports")
    certs = read(raw)
    old, proofs = {}, {}
    for k, context in CONTEXT.items():
        old[k] = panel(k)
        proofs[k] = eligibility(k, old[k][1], certs[k][context])
    return old, proofs


def check_draw(draw, proof):
    """Decode one draw receipt without a PRNG. Each profile samples with replacement."""
    require(set(draw)=={"bytes_hex","order","rows"}, "draw fields")
    encoded = draw["bytes_hex"]
    require(type(encoded) is str and re.fullmatch(r"(?:[a-f0-9]{2})+",encoded), "draw encoding")
    stream = iter(bytes.fromhex(encoded))

    def pick(values):
        n = len(values)
        for byte in stream:
            if byte < 256-256%n:
                return values[byte%n]
        raise ValueError("exhausted draw")

    first = pick(sorted("".join("g" if j in pair else "t" for j in range(4))
                        for pair in combinations(range(4),2)))
    require(draw["order"]==first, "incorrect profile order")
    decoded = {k:[pick(proof[k]["support"]) for _ in range(sum(BLOCK[k]))] for k in "gt"}
    require(next(stream,None) is None, "unused draw bytes")
    require(packed(draw["rows"])==packed(decoded), "draw indices or multiplicities")


def schedule(order):
    """List of profile, one-based draw counter and one-based block."""
    used = Counter()
    for block,first in enumerate(order,1):
        for k in (first, "t" if first=="g" else "g"):
            for _ in range(BLOCK[k][block-1]):
                used[k] += 1
                yield k,used[k],block


def compare(item, old, h, i, index, block):
    expected = {"source":old.trial, "draw":i, "row":index, "block":block}
    require(packed(item["meta"])==packed(expected), "misassigned draw")
    require(request(item,h["model"])==old.wire, "nonidentical wire request")


def plans(old, proof, root=REISSUE):
    raw = (root/"draw.json").read_bytes()
    require(sha(raw)==DRAW_PIN, "changed random tape")
    draw = read(raw)
    check_draw(draw,proof)
    plans = {}
    for k in "gt":
        previous = old[k][0]
        path = root/"rosters"/("reissue_"+k)
        require(sha((path/"freeze.json").read_bytes())==FREEZE_PINS[k], "changed roster freeze")
        h,items = roster(path,sum(BLOCK[k]))
        require(all(h[x]==previous[x] for x in ("model","manifest","ollama","seed")), "profile mismatch")
        require(all(instant(h["frozen_utc"])>instant(x[2]) for x in old.values()), "precedes source")
        require({"reissue/PROTOCOL.md","reissue/draw.json"}<=set(h["sources"]), "unbound protocol or draw")
        plans[k] = path,h,items
    for k,i,b in schedule(draw["order"]):
        index = draw["rows"][k][i-1]
        _,h,items = plans[k]
        compare(items[i-1],old[k][1][index],h,i,index,b)
    return plans, draw


def chronology(draw, headers, data):
    previous = max(instant(h["frozen_utc"]) for h in headers.values())
    for j,(k,i,_) in enumerate(schedule(draw["order"])):
        event = data[k][i-1]
        begin, end = instant(event["started_utc"]), instant(event["finished_utc"])
        require(previous<=begin<=end, "overlap or block order")
        require(begin<instant(START if j==0 else STOP), "audit deadline")
        previous = end


def summary(old, indices, data):
    matched, same_text, valid, changes = 0, 0, 0, []
    for position,(index,event) in enumerate(zip(indices,data,strict=True),1):
        item = old[index]
        y = choice(event)
        same_text += event["response"]==item.text
        valid += y is not None
        matched += y==item.choice
        if y!=item.choice:
            changes.append({"draw":position,"row":index,"old":item.choice,"new":y})
    return {"received":len(data), "valid":valid, "distinct_histories":len(set(indices)),
            "matches":matched, "exact_text":same_text, "disagreements":changes,
            "first_utc":data[0]["started_utc"], "last_utc":data[-1]["finished_utc"],
            "input_tokens":sum(e["input_tokens"] for e in data),
            "output_tokens":sum(e["output_tokens"] for e in data),
            "service_seconds":round(sum(e["seconds"] for e in data),6)}


def sealed(old, plan, draw):
    require(all((p/"seal.json").is_file() for p,_,_ in plan.values()), "both seals required")
    data = {k:receipts(*plan[k]) for k in "gt"}
    chronology(draw,{k:plan[k][1] for k in "gt"},data)
    return {k:summary(old[k][1],draw["rows"][k],data[k]) for k in "gt"}


def run(mode):
    old, proof = derive()
    report = {"mode":mode, "eligibility":proof}
    if mode=="eligibility":
        return report
    plan, draw = plans(old,proof)
    report["wire_matches"] = sum(len(x[2]) for x in plan.values())
    if mode=="design":
        return report
    require(mode=="sealed", "unknown mode")
    report["results"] = sealed(old,plan,draw)
    return report


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    flags = p.add_mutually_exclusive_group()
    for kind in ("eligibility","design","sealed"):
        flags.add_argument("--"+kind, action="store_const", dest="mode", const=kind)
    print(json.dumps(run(p.parse_args().mode or "eligibility"),sort_keys=True))
