"""Independent calculation on a normalized, verified ledger. No imports from scoring modules."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json


def compare(locks, cases, rows):
    """Reconstruct the primary interval using action counts and shared binary vertices.

    Input records have already been authenticated upstream. Recreate UID order,
    maps and first-order verdict evidence without calling the reference projector.
    """
    def need(p):
        if not p:
            raise ValueError("independent replay mismatch")

    def key(k):
        return sha256(("issue-contrast-v2|"+k).encode()).digest(),k

    layouts = ["00","01","10","11"]
    arms = ["withheld","shown"]
    order = sorted(locks,key=key)
    blocks = sorted((k+"."+b for k in order for b in layouts), key=key)
    actions = {k:[[],[]] for k in order}
    by_id = {}
    stop = False
    for row in rows:
        need(row["uid"] not in by_id)
        by_id[row["uid"]]=row
    for index,block in enumerate(blocks):
        code,layout = block.split(".")
        first = (order.index(code)+layout.count("1"))%2
        for j,arm in enumerate([first,1-first]):
            uid = code+"."+arms[arm]+"."+layout
            row=rows[2*index+j]
            need(row["uid"]==uid and row["kind"]=="answer")
            state = row["state"]
            if state=="completed":
                need(not stop)
                try:
                    symbol=json.loads(row["content"]) if type(row["content"]) is str else None
                except (ValueError,RecursionError):
                    symbol=None
                if symbol not in ("A","B"):
                    choice=2
                else:
                    choice=int((symbol=="B")!=(layout[0]=="1"))
            else:
                need(state in ("unsent","interrupted","unknown") and
                     (not stop or state=="unsent") and row["content"] is None)
                stop=True
                choice=3
            actions[code][arm].append(choice)
    pins="path name file_sha256 test_sha256 call_line assert_line implementation module symbol row row_sha256"
    origins={"pass":"completed","assertion":"assert_false","exception":"target_exception"}

    def outcome(code,file,i):
        x=by_id[code+".primary."+str(i)]
        need(x["file"]==file and x["kind"]=="check")
        pin=cases[code]["primary"]
        proof=x["proof"]
        if x["status"] not in origins or type(proof) is not dict:
            return None
        test={field:pin[field] for field in pins.split()}
        test.update(phase="call",hits=1,verified=True,origin=origins[x["status"]],
                    implementation_sha256=pin[file+"_sha256"])
        if any(k not in proof or type(proof[k])!=type(v) or proof[k]!=v for k,v in test.items()):
            return None
        h=proof["observation_sha256"]
        if type(h)!=str or len(h)!=64 or not set(h)<=set("0123456789abcdef"):
            return None
        return x["status"],h

    result={}
    for code,(w,s) in actions.items():
        options=[]
        for file,i,j in (("previous",0,3),("merged",1,2)):
            a,b=outcome(code,file,i),outcome(code,file,j)
            options.append([int(a[0]!="pass")] if a and a==b else [0,1])
        # Unknown actions can always incur 1. They can attain min(P,M) at best.
        points=[]
        for p,m in product(*options):
            diff = sum((w.count(i)-s.count(i))*cost for i,cost in enumerate((p,m,1)))
            points.append(diff+w.count(3)*min(p,m)-s.count(3))
            points.append(diff+w.count(3)-s.count(3)*min(p,m))
        result[code]=(Fraction(min(points),4),Fraction(max(points),4))
    return result, (tuple(sum(v[i] for v in result.values())/len(result) for i in [0,1])
                    if result else None)
