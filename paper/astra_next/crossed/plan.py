"""Fully crossed runner identity and log intervention on the four panel programs."""
import argparse
from itertools import product
import re
from .. import panel
from ..record import check,dump,freeze,SEED,obj_hash
from ..interfaces import choose
from ..profiles import PROFILES

NAMES = ("Iris","Opal")
ARMS = ("raw","reordered","probability")
BLANKS = ("short","neutral")
CELLS = [*product(ARMS,(1,9),(1,9)), *((a,None,None) for a in BLANKS)]
DESIGN = "crossed/PROTOCOL.md"
FILES = [*panel.SOURCES_PANEL,DESIGN,"crossed/__init__.py","crossed/plan.py",
         "crossed/score.py","crossed/test_crossed.py"]
CUT = "2026-12-16T08:40:00+00:00"
LAYOUTS = tuple(product(range(2),repeat=4))
BLOCK = len(CELLS)*len(LAYOUTS)
N = 16*BLOCK
KEYS = ("t","g")


def order(items,*key):
    return sorted(items,key=lambda o:obj_hash([SEED,"crossed",*key,o]))


def contexts():
    return order(product(panel.TASKS,range(2),range(2)),"contexts")


def schedule():
    return [(i,"crossed_"+k) for i,j in enumerate(order(range(16),"rotation"))
            for k in ("gt","tg")[j%2]]


def log(name,n,arm):
    # Every log is fixed across tasks, producers, starts and all four layout factors.
    lead = NAMES.index(name)
    requested = "AB" if not lead else "BA"
    labels = requested * 5
    active = list(range(10))
    ranks = [0,*order(range(1,9),"ranks",name),9]
    if arm=="reordered":
        active = [5,9,2,8,1,4,7,0,3,6]
    req = " ".join(labels[ranks[i]] for i in active)
    done = " ".join(labels[j if j<n else j^1] for i in active for j in [ranks[i]])
    prob = n if arm=="probability" else "?"
    return (f"{name} requested: {req}\n{name} executed:  {done}\n"
            f"{name} probability of running the requested mode: {prob}/10\n")


def neutral(size):
    # A same-length replacement, independent of the assignment, with no match information.
    body = ("Archive notes\n"
            "Each report uses a plain text file with a short header.\n"
            "The daily records fit in one folder. The folder name gives the local month.\n"
            "Copies of the records share the same date and time format.\n"
            "The letters use the same font.\nEnd of notes.\n")
    check(len(body)==size,"neutral size")
    return body


def render(task,s,p,swap,rev,current,reverse,arm,ni,no):
    check((arm,ni,no) in CELLS,"invalid treatment")
    labels = ("AB","BA")[swap]
    pr = panel.CASES[task]["examples"][0]
    names = NAMES[::(-1 if reverse else 1)]
    prefix = (
        "The request is equally likely to be A or B and independent of the installed mode. "
        "Both mistakes have equal cost.\n"
        f"Installed mode: {labels[s]}\nInput: {dump(pr['input'])}\n"
        + panel.program(dict(task=task,order=(rev,1-rev),labels=labels),"both")
        + f"The two runners are {names[0]} and {names[1]}. Independently each runner has "
        "either one or nine matching cards out of ten, equally likely. A match runs the requested "
        "mode, a mismatch runs the opposite. A log, if present, lists every card once. "
        "A question mark denotes an unreported value.\n"
        f"Today {NAMES[current]} drew a card uniformly from its full deck. Its actual output was "
        f"{dump(pr['outputs'][p])}.\n")
    logs = "".join(log(name,(ni,no)[NAMES.index(name)] or 1,arm) for name in names)
    attachment = "" if arm=="short" else neutral(len(logs)) if arm=="neutral" else logs
    suffix = "Choose the mode more likely to have been requested. If tied, choose either."
    m = dict(task=task,start=s,producer=p,swap=swap,order=rev,current=current,reverse=reverse,
             labels=labels,arm=arm,iris=ni,opal=no)
    return choose(prefix+attachment+suffix,m)


def bundle(ctx):
    table = {}
    for layout in LAYOUTS:
        for cell in CELLS:
            table[layout+cell] = render(*ctx,*layout,*cell)
    return table


def verify(table):
    check(len(table)==BLOCK==224,"block size")
    def t(*key):
        return table[key]["prompt"]
    # Changing today's caller leaves code, history, order and output untouched.
    for (l,o,b,r,v,i,j),trial in table.items():
        a = trial["prompt"]
        check(a.count("Today "+NAMES[b])==1 and
              a.replace("Today "+NAMES[b],"Today "+NAMES[1-b])==t(l,o,1-b,r,v,i,j),"caller swap")
        if v=="short":
            continue
        check(len(a.encode())==len(t(l,o,b,r,"neutral",None,None).encode()),"unmatched bytes")
        if v=="neutral":
            continue
        if v=="probability":
            check(a.replace(" 1/10\n"," ?/10\n").replace(" 9/10\n"," ?/10\n")
                  ==t(l,o,b,r,"raw",i,j),"probabilities")
        for k,name in enumerate(NAMES):
            z = t(l,o,b,r,v,i if k else 10-i,10-j if k else j)
            remove = rf"^{name} (?:executed|probability)[^\n]+\n"
            check(re.sub(remove,"",a,flags=re.M)==re.sub(remove,"",z,flags=re.M),"runner change")
            def rows(text):
                out = re.findall(rf"^{name} (?:requested|executed): +([AB ]+)$",text,re.M)
                check(len(out)==2,"log not located")
                return list(zip(out[0].split(),out[1].split(),strict=True))
            data = rows(a)
            check(len(data)==10 and sum(x==y for x,y in data)==(i,j)[k],"wrong matches")
            check(sorted(data)==sorted(rows(t(l,o,b,r,"raw",i,j))),"row permutation")
            x,y = [[b for a,b in u] for u in (data,rows(z))]
            check(sorted(x)==sorted(y) and sum(a!=b for a,b in zip(x,y))==8,"unequal letters")
            if v!="reordered":
                check(x[::9]==y[::9],"different ends")


def plan(k,*,audit=False):
    check(k in KEYS,"profile")
    trials = []
    for ctx in contexts():
        rows = bundle(ctx)
        if audit:
            verify(rows)
        trials += [rows[i] for i in order(rows,k,*ctx)]
    check(len({r['prompt'] for r in trials})==len(trials)==N==3584,"roster collision")
    return trials


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true")
    args = parser.parse_args()
    for k in KEYS:
        rows = plan(k,audit=True)
        print(k,len(rows),max(len(t['prompt'].encode()) for t in rows))
        if args.freeze:
            print(freeze("crossed_"+k,*PROFILES[k],rows,FILES,DESIGN)["plan_sha256"])
