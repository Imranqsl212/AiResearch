"""Construct short input questions for the two ambiguous option families."""
import argparse
from collections import Counter
import json

from ..record import check, create, digest
from ..sandbox import ReceiptBank
from ..transfer.checks import checks, corpus, wrapped
from .control import CONTROL, HERE
from .rule import propose, same

RECEIPTS = HERE/"probes.json.gz"
RESULTS = HERE/"questions.json"


def truncations(text,k):
    """Separate prediction using lists, with ordinary space as sole separator."""
    clean = text.strip(" ")
    if len(clean)<k:
        return [clean]*3
    prefix = clean[:k].strip(" ")
    values = []
    for stop in (False,True):
        kept = []
        for word in clean.split(" "):
            if not word:
                continue
            if len(" ".join([*kept,word]))<=k:
                kept.append(word)
            elif stop:
                break
        values.append(" ".join(kept) if kept else prefix)
    return [values[0],prefix,values[1]]


def triple(k):
    check(type(k) is int and k>=3,"budget of three or more")
    return ["a "+"x"*(k-1)+" b",k]


def shortest(k):
    """Reusing letters can collapse answers but cannot separate equal answers."""
    for n in range(k,k+4):
        successes = 0
        # Outer spaces cannot shorten a witness. They are stripped first.
        for i in range(1<<(n-2)):
            word = "a"+"".join(chr(98+j) if i&(1<<j) else " " for j in range(n-2))+"z"
            successes += len(set(truncations(word,k)))==3
        if successes:
            return n,successes
    raise ValueError("no distinguishing call")


def version_rows(bank,uid,start,args):
    source = corpus()[uid][0]["files"][start]
    versions = {"installed":source}
    versions.update({p.parameter:p.source for p in propose(source,len(args),True)})
    check(len(versions)==3,"unexpected family")
    check(not any(same(x,[args,{}]) for kind,x,y in checks(uid)),"reused earlier test")
    answers = {}
    for name,v in versions.items():
        r = bank(wrapped(uid,v),[args,{}])
        check(r["status"]=="ok","failed control")
        answers[name] = r["output"]
    return dict(arguments=args,answers=answers)


def ask(items,answers):
    """Inconsistent, unknown and unresolved answers go to review."""
    if not items or len(items)!=len(answers):
        return None
    names = set(items[0]["answers"])
    for row,y in zip(items,answers,strict=True):
        names &= {name for name,value in row["answers"].items() if same(value,y)}
    return next(iter(names)) if len(names)==1 else None


def identify(items):
    for label in items[0]["answers"]:
        answers = [r["answers"][label] for r in items]
        check(ask(items,answers)==label,"ambiguous proposal")


def collect(live=False):
    data = json.loads(CONTROL.read_bytes())
    amb = Counter()
    lengths = Counter()
    for r in data["rows"]:
        for p in r["probes"]:
            if len(p["eligible"])<2:
                continue
            uid = r["uid"]
            amb[uid,r["start"],p["producer"]] += 1
            if uid=="U09":
                lengths[checks(uid)[p["index"]][1][0][1]] += 1
    check(amb=={("U04",0,0):12,("U04",0,1):12,("U09",1,0):3,("U09",1,1):13},"scope")
    bank = ReceiptBank(RECEIPTS,live=live)
    order = [version_rows(bank,"U04",0,[xs]) for xs in ([137,137],[137,211])]
    check([r["answers"] for r in order]==[
        dict(installed=True,strict=False,reverse=True),
        dict(installed=True,strict=True,reverse=False)],"order truth table")
    identify(order)
    words = []
    for k,number in sorted(lengths.items()):
        args = triple(k)
        row = version_rows(bank,"U09",1,args)
        check([row["answers"][name] for name in ("installed","word_boundary","save_order")]
              ==truncations(*args),"output disagreement")
        identify([row])
        size,patterns = shortest(k)
        check(size==len(args[0])==k+3,"shorter query")
        words.append(dict(row,budget=k,contexts=number,minimum=size,patterns=patterns))
    info = bank.close()
    return dict(ambiguous=sum(amb.values()),ordering=order,truncation=words,
                executions=info,source=digest(CONTROL.read_bytes()))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-isolated",action="store_true")
    opt = parser.parse_args()
    info = collect(opt.execute_isolated)
    payload = json.dumps(info,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if opt.execute_isolated:
        create(RESULTS,payload)
    check(RESULTS.read_text()==payload,"question set changed")
    print(info["ambiguous"],info["executions"])
    print("minimum lengths",[(v["budget"],v["minimum"],v["patterns"]) for v in info["truncation"]])
