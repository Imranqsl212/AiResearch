"""Independent calculation on a verified normalized ledger. No scoring imports.

The design file is part of the verified packet. This arithmetic cross-check
cannot establish provenance, receipt custody, source selection or runtime identity.
"""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


def _need(ok):
    if not ok:
        raise ValueError("independent replay mismatch")


def _digest(s):
    return type(s) is str and re.fullmatch("[0-9a-f]{64}",s)


def _check(pin, rows):
    """Resolve one primary or unchanged item from four scheduled records."""
    names = "path name file_sha256 test_sha256 call_line assert_line implementation module symbol row row_sha256"
    origin = {"pass":"completed","assertion":"assert_false","exception":"target_exception"}
    fields = {k:pin[k] for k in names.split()}
    _need(_digest(pin["previous_sha256"]) and _digest(pin["merged_sha256"])
          and pin["previous_sha256"] != pin["merged_sha256"])

    def observation(row, file):
        _need(set(row)=={"uid","file","kind","proof","status"} and
              row["file"]==file and row["kind"]=="check")
        status,proof = row["status"],row["proof"]
        if status in ("resource","harness","setup","skip","missing","uncertain"):
            _need(proof is None)
            return None
        _need(type(status) is str and status in origin)
        if proof is None:
            return None
        test = dict(fields,phase="call",hits=1,verified=True,origin=origin[status],
                    implementation_sha256=pin[file+"_sha256"])
        _need(type(proof) is dict and set(proof)==set(test)|{"observation_sha256"})
        if any(type(proof[k])!=type(v) or proof[k]!=v for k,v in test.items()):
            return None
        h = proof["observation_sha256"]
        return (status,h) if _digest(h) else None

    verdicts = []
    for file,i,j in (("previous",0,3),("merged",1,2)):
        a,b = observation(rows[i],file),observation(rows[j],file)
        verdicts.append(int(a[0]!="pass") if a and a==b else None)
    return tuple(verdicts)


def reconstruct(locks, cases, rows, *, bind):
    """Check both schedules, decode every UID and bound gain via action counts.

    Use the verified ordered request digest map. Only the legacy compare helper
    permits omitting this map, in which case request association is upstream.
    """
    def key(k):
        return sha256(("issue-contrast-v2|"+k).encode()).digest(),k

    spec = json.loads(Path(__file__).with_name("design.json").read_bytes())
    roster = [item["repo_id"] for item in spec["roster"]]
    by_repo = {r:code for code,(r,_) in locks.items()}
    _need(len(by_repo)==len(locks) and set(locks)==set(cases) and by_repo.keys()<=set(roster))
    _need(all(re.fullmatch("[0-9a-f]{32}",k) for k in locks))
    executions = []
    for r in roster:
        if r not in by_repo:
            continue
        code = by_repo[r]
        primary,old = cases[code]["primary"],cases[code]["secondary"]
        if old is not None:
            _need(all(primary[k]==old[k] for k in
                      ("implementation","module","symbol","previous_sha256","merged_sha256")))
            _need(any(primary[k]!=old[k] for k in ("path","name","row")))
        for name in (("primary",) if old is None else ("primary","unchanged")):
            executions.extend(f"{code}.{name}.{slot}" for slot in range(4))

    layouts = ["00","01","10","11"]
    arms = ["withheld","shown"]
    order = sorted(locks,key=key)
    blocks = sorted((k+"."+b for k in order for b in layouts),key=key)
    count = 2*len(blocks)
    _need(len(rows)==count+len(executions) and all(type(x) is dict for x in rows))
    _need([x.get("uid") for x in rows[count:]]==executions)
    _need(type(bind) is dict and list(bind)==[x.get("uid") for x in rows[:count]])
    actions = {k:[[],[]] for k in order}
    choices = {}
    stop = False
    for index,block in enumerate(blocks):
        code,layout = block.split(".")
        first = (order.index(code)+layout.count("1"))%2
        for j,arm in enumerate([first,1-first]):
            uid = code+"."+arms[arm]+"."+layout
            row = rows[2*index+j]
            _need(set(row)=={"uid","kind","request","state","content"} and
                  row["uid"]==uid and row["kind"]=="answer" and
                  _digest(row["request"]) and row["request"]==bind[uid])
            state = row["state"]
            if state=="completed":
                _need(not stop)
                try:
                    symbol = json.loads(row["content"]) if type(row["content"]) is str else None
                except (ValueError,RecursionError):
                    symbol = None
                if symbol not in ("A","B"):
                    choice = 2
                else:
                    choice = int((symbol=="B")!=(layout[0]=="1"))
            else:
                _need(state in ("unsent","interrupted","unknown") and
                      (not stop or state=="unsent") and row["content"] is None)
                stop = True
                choice = 3
            actions[code][arm].append(choice)
            choices[uid] = ("previous","merged","invalid",None)[choice]

    outcomes,secondary = {},dict.fromkeys(locks)
    for i in range(count,len(rows),4):
        code,name,_ = rows[i]["uid"].split(".")
        target = outcomes if name=="primary" else secondary
        pin = cases[code]["primary" if name=="primary" else "secondary"]
        target[code] = _check(pin,rows[i:i+4])

    result = {}
    for code,(w,s) in actions.items():
        options = [(0,1) if verdict is None else (verdict,) for verdict in outcomes[code]]
        # Unknown actions can always incur 1. They can attain min(P,M) at best.
        points = []
        for p,m in product(*options):
            diff = sum((w.count(i)-s.count(i))*cost for i,cost in enumerate((p,m,1)))
            points.append(diff+w.count(3)*min(p,m)-s.count(3))
            points.append(diff+w.count(3)-s.count(3)*min(p,m))
        result[code] = (Fraction(min(points),4),Fraction(max(points),4))
    panel = (tuple(sum(v[i] for v in result.values())/len(result) for i in [0,1])
             if result else None)
    return dict(choices=choices,outcomes=outcomes,secondary=secondary,tasks=result,panel=panel)


def compare(locks, cases, rows, *, bind=None):
    """Legacy task and panel bounds. Pass bind to check request association."""
    if bind is None:
        bind = {x["uid"]:x["request"] for x in rows if x.get("kind")=="answer"}
    result = reconstruct(locks,cases,rows,bind=bind)
    return result["tasks"],result["panel"]
