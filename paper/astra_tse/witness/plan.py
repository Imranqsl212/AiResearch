"""Lock the buffer comparison and tie it to both source releases and the test ledger."""
from argparse import ArgumentParser
import ast
from itertools import product
import json
from pathlib import Path

from paper.astra_next.record import check, create, digest, dump, obj_hash
from ..checks.source_audit import stream
from ..replay import plan as earlier
from ..replay.collect import request

HERE = Path(__file__).resolve().parent
DESIGN = HERE/"design.json"
FILES = ("protocol.md","plan.py","one_call.py","collect.py","score.py",
         "../test_usage/locations.jsonl","../replay/audit.py","../checks/source_audit.py")
ROUTES = ("buffer","packb")
CHOICES = (None,0,1)
PROBES = ("integer","text","bytes")
SYNTAX = "4dfa5dd0a67d1c1311e269150eb20a5457066322956ee582c54881bd06a0f1a1"


def site():
    case = json.loads(earlier.CASES.read_bytes())[26]
    check((case["id"],case["project"],case["function"],case["parameter"]) ==
          ("R027","msgpack","Packer.__init__","use_bin_type"),"buffer case")
    check([case[s]["default"] for s in earlier.SIDES] == ["False","True"], "release literals")
    return case


def provenance():
    ledger = HERE.parent/"test_usage"/"locations.jsonl"
    rows = [v for line in ledger.read_bytes().splitlines() if (v:=json.loads(line))["case"]=="R027"]
    case = site()
    tests = {}
    for side,line in zip(earlier.SIDES,(159,173),strict=True):
        row, = (r for r in rows if r["side"]==side)
        member, = row["records"]
        observed, = member["calls"]
        check(row["archive"]==case[side]["sha256"] and observed["choice"]=="new" and
              observed["keyword"][0]==line+1,"test screen anchor")
        tests[side] = dict(member=member["member"],sha256=member["sha256"],
                           span=[line,line+8],syntax_sha256=SYNTAX)
    return tests


def check_tests(caches):
    """Optional CPython 3.11 syntax check. Never execute either test module."""
    case = site()
    for side,ref in provenance().items():
        content, = (t.extractfile(m).read() for m,t in stream(case[side],caches)
                    if m.name==ref["member"])
        check(digest(content)==ref["sha256"],"test file changed")
        top = ast.parse(content).body
        imports = {v.name for n in top if isinstance(n,ast.ImportFrom) and n.module=="msgpack"
                   for v in n.names if not v.asname}
        check({"Packer","packb"}<=imports,"comparison uses package functions")
        test, = (n for n in top if isinstance(n,ast.FunctionDef) and n.name=="test_get_buffer")
        check([test.lineno,test.end_lineno]==ref["span"] and
              digest(ast.dump(test).encode())==ref["syntax_sha256"],"test syntax or position")
        print(ref["member"],ref["span"],"AST",SYNTAX)


def task(row):
    return dict(request(site(),row),route=row["route"])


def prepare():
    prior, panel = earlier.expected()
    cases = [r for r in panel if r["project"]=="msgpack" and r["slot"]==0]
    check(len(cases)==4 and len({r["tree"] for r in cases})==4,"source inventory")
    rows = []
    for probe,r,route,choice in product(range(3),cases,ROUTES,CHOICES):
        info = {k:r[k] for k in ("case","project","side","edit","variant","tree","target")}
        rows.append(dict(info,position=len(rows)+1,probe=probe,route=route,choice=choice))
    check(len(rows)==72 and len({obj_hash(r) for r in rows})==72,"address count")
    design = dict(previous=obj_hash(prior),tests=provenance(),python=prior["python"],
                  probes=PROBES,calls=len(rows),schedule_sha256=obj_hash(rows),
                  inputs={k:digest((HERE/k).read_bytes()) for k in FILES})
    return design,rows


def expected():
    design,rows = prepare()
    check(DESIGN.read_bytes()==(dump(design)+"\n").encode(),"buffer check inputs changed")
    return design,rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true")
    parser.add_argument("--cache",nargs="+",type=Path)
    args = parser.parse_args()
    if args.freeze:
        design,_ = prepare()
        check(not DESIGN.exists(),"a plan already exists")
        create(DESIGN,dump(design)+"\n")
    design,rows = expected()
    print(len(rows),"MessagePack operands",obj_hash(design))
    if args.cache:
        check_tests(args.cache)


if __name__=="__main__":
    main()
