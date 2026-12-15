"""Which program printed xml_parser? No model data or edits to the benchmark."""
import argparse
import ast
from collections import Counter
from fractions import Fraction as F
from hashlib import sha1,sha256
from itertools import product
import json
from pathlib import Path
import re
from types import MappingProxyType

from ..record import check
from ..upstream.verify import checked_data,references
from ..version_space.design import samples,source_calls

HERE = Path(__file__).resolve().parent
PINS = "6aec4bd53a4807e90dc7ebfbc80d9839cb235ca29c13aaba1884fa9a39f93174"
GROUPS = (("2.4.2","2.5.3"),("2.6.0","2.6.4","2.7.4"),("2.8.0",),("2.8.1","2.8.2"))
FLAGS = ((0,1,0),(1,0,0),(1,1,1),(1,0,1))   # acronym, uppercase-to-digit, hyphen
CASES = ("XMLParser","HTTPResponse","SomethingV2","ZONE1_F","AAaA1","HTTPServerV2","V2-","V2-a")
REPORT = HERE/"releases.json"


def pins():
    b = (HERE/"pins.json").read_bytes()
    check(sha256(b).hexdigest()==PINS,"source list")
    known = json.loads(b)
    check(list(known)==[v for tags in GROUPS for v in tags],"tag list")
    check(len({item["sha256"] for item in known.values()})==4,"expected four distinct modules")
    for tags in GROUPS:
        for key in ("function","sha256","git_blob"):
            check(len({known[v][key] for v in tags})==1,"release group")
    return known


def original(b,info):
    """Only byte-identical, inspected functions in four fixed source modules."""
    check(sha256(b).hexdigest()==info["sha256"],"wrong release source")
    check(sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==info["git_blob"],"Git blob")
    node, = [n for n in ast.parse(b).body if isinstance(n,ast.FunctionDef) and n.name=="to_snake"]
    src = b"".join(b.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    check(sha256(src).hexdigest()==info["function"] and not node.decorator_list,"function")
    scope = {"__builtins__":MappingProxyType({"str":str}),"re":re}
    exec(compile(src,"to_snake","exec",dont_inherit=True),scope)
    return scope["to_snake"]


def interpret(s,group):
    acr,digit,dash = FLAGS[group]
    check(s.isascii() and all(c.isalnum() or c in "_-" for c in s),"domain")
    out = []
    for i,x in enumerate(s):
        prev = s[i-1] if i else ""
        nxt = s[i+1:i+2]
        if x.isupper() and (prev.islower() or prev.isdigit() or acr and prev.isupper() and nxt.islower()):
            out.append("_")
        if x.isdigit() and (prev.islower() or digit and prev.isupper()):
            out.append("_")
        out.append("_" if x=="-" and dash else x.lower())
    return "".join(out)


def posterior(k,matches,observation):
    """Uniform target, otherwise a uniform different producer. Enumerate tickets."""
    check(k>=2 and 0<=matches<=10 and observation and set(observation)<=set(range(k)),"worlds")
    c = Counter()
    for goal in range(k):
        wrong = [z for z in range(k) if z!=goal]
        for i,z in product(range(10),wrong):
            if (goal if i<matches else z) in observation:
                c[goal] += 1
    return [F(c[g],c.total()) for g in range(k)]


def words(alphabet,n):
    for r in range(n+1):
        for w in product(alphabet,repeat=r):
            yield "".join(w)


def optimum(alphabet,k,n):
    hits = Counter()
    for x in words(alphabet,n):
        if len({interpret(x,g) for g in range(k)})==k:
            hits[len(x)] += 1
    check(set(hits)=={n},"minimum length")
    return {"shortest":n,"patterns_at_minimum":hits[n]}


def pools():
    all_inputs = set(CASES)
    agreement = []
    for k in range(2):
        base,extra = samples("U01",k)
        calls = dict(shown=[base[0][0]],client=[x for x,_ in base],project=source_calls(k),
                     additional=[x for x,_ in extra])
        check(calls["shown"]==["XMLParser"],"wrong context")
        counts = {}
        for name,X in calls.items():
            all_inputs.update(X)
            counts[name] = {"calls":len(X),"same_as_target":[
                sum(interpret(x,g)==interpret(x,k) for x in X) for g in range(4)]}
        agreement.append(counts)
    return all_inputs,agreement


def audit(folder=None):
    known = pins()
    u01,u02 = checked_data("cases.json")[:2]
    meta = checked_data("provenance.json")
    roots = list(references(u01,meta["U01"]))
    help_fns = list(references(u02,meta["U02"]))
    # Authored analogues of Click issue 1082. The reporter also proposed a single newline.
    helps = {x:[f(x) for f in help_fns] for x in (
        "Print a report\n\nAdd a heading.","Print a report\nAdd a heading.",
        "\b Print a report.","Overview of a project. Read this too.")}
    extra,agreement = pools()
    domain = sorted(set(words("aA0_-",6))|extra)
    fingerprints = []
    for g,tags in enumerate(GROUPS):
        ys = [interpret(x,g) for x in domain]
        check(g>=2 or all(roots[g](x)==y for x,y in zip(domain,ys)),"pilot rule")
        for v in tags:
            if folder:
                f = original((folder/(v+".py")).read_bytes(),known[v])
                check([f(x) for x in domain]==ys,"release mismatch "+v)
        fingerprints.append(sha256(json.dumps(ys,separators=(",",":")).encode()).hexdigest())
    scores = {}
    for k in range(2,5):
        subset = [g for g in range(k) if interpret("XMLParser",g)=="xml_parser"]
        masses = posterior(k,4,subset)
        check(masses==[F(6,10*(k-1))]+[(1-F(6,10*(k-1)))/(k-1)]*(k-1),"conditioning")
        scores[k] = [str(x) for x in masses]
    result = dict(domain=len(domain),tags=GROUPS,flags=FLAGS,patterns=agreement,
                  answers={x:[interpret(x,g) for g in range(4)] for x in CASES},
                  readings=helps,posterior=scores,fingerprints=fingerprints,
                  ascii_subset=optimum("Aa0_",3,5),with_hyphen=optimum("Aa0_-",4,3))
    return json.dumps(result,sort_keys=True,indent=2)+"\n"


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    data = audit(args.sources)
    if args.write:
        check(args.sources is not None,"first establish agreement on all eight sources")
        with REPORT.open("x") as f:
            f.write(data)
    check(REPORT.read_text()==data,"release evidence")
    print("Eight tagged modules checked." if args.sources else "Replayed four rules and two pilot references.")
