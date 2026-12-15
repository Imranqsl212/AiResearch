"""Cross four public Pydantic functions with four versions' to_snake cases."""
import argparse
import ast
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path

from ..record import check
from ..trees.suite import dispatch,candidate
from .releases import HERE,pins,interpret,original

TESTS = {
    "2.5.3":"eb4e10584a60ba11587f420c331d5ceacb1344562fd8012706f63c2dd6c7dc76",
    "2.6.4":"87c24de29582ba141a43de57a748e5cb4ba446fc99311fffd68a01f57519a707",
    "2.8.0":"92ad0c7308b0e3c713cc9fa7079925e524624039dc26ead21191958aa3d0427e",
    "2.8.1":"ffbe5a3a25785f86bd16807c62c1786649d9732d1cc7e1caefe75f80b7a3f160",
}
TAGS = list(TESTS)
RECEIPTS = HERE/"matrix.json"


def digest(b):
    return sha256(b).hexdigest()


def read_cases(v,raw):
    check(digest(raw)==TESTS[v],"reviewed source tests")
    fn, = [n for n in ast.parse(raw).body if getattr(n,"name",None) in ("test_camel2snake","test_to_snake")]
    dec, = fn.decorator_list
    stmt, = fn.body
    check(ast.unparse(stmt)=="assert to_snake(value) == result" and
          ast.unparse(dec.func)=="pytest.mark.parametrize","assertion or parametrization")
    items = ast.literal_eval(dec.args[1])
    check(len({x for x,y in items})==len(items),"repeated case")
    return items


def generate(folder,root):
    known = pins()
    report = dict(suites={},links={},trees={})
    bodies,methods,prior = [],[],set()
    for v in TAGS:
        raw = (folder/(v+".py")).read_bytes()
        methods.append(original(raw,known[v]))
        node, = [f for f in ast.parse(raw).body if getattr(f,"name",None)=="to_snake"]
        bodies.append(ast.get_source_segment(raw.decode(),node))
    for v in TAGS:
        cases = read_cases(v,(folder/("tests-"+v+".py")).read_bytes())
        check(prior<set(cases),"tests no longer nested")
        prior = set(cases)
        report["links"][v] = f"https://github.com/pydantic/pydantic/blob/v{v}/tests/test_utils.py"
        report["suites"][v] = {}
        for x,y in cases:
            outputs = [f(x) for f in methods]
            check(outputs==[interpret(x,k) for k in range(4)],"rule disagrees with code")
            # Preserve classes and output equality without copying the test strings.
            pattern = "".join("a" if c.islower() else "A" if c.isupper() else "0" if c.isdigit() else c for c in x)
            report["suites"][v][digest(x.encode())] = [pattern,digest(y.encode()),*[digest(z.encode()) for z in outputs]]

    # Apply the new releases in the exact pilot environments. Do not touch any grade store.
    for i,v in enumerate(TAGS[:2]):
        report["trees"][v] = []
        for k,fn in enumerate(bodies):
            module = candidate(root,"U01",i,fn)
            run = dispatch(root,"U01",i,module)
            check(run["status"]=="ok","failed isolated process")
            report["trees"][v].append(dict(module=digest(module),**run))
    return report


def matrix(report):
    tree = json.loads((HERE.parent/"trees/references.json").read_bytes())
    counts = {}
    prior = {}
    for i,v in enumerate(TAGS):
        group = report["suites"][v]
        check(len(group)==[17,18,23,24][i] and prior.items()<=group.items(),"coverage")
        prior = group
        check(report["links"][v]==f"https://github.com/pydantic/pydantic/blob/v{v}/tests/test_utils.py","locator")
        for pattern,y,*out in group.values():
            check(y==out[i] and len(out)==4,"own release failed its direct test")
            vals = [interpret(pattern,k) for k in range(4)]
            check(all((out[j]==out[k])==(vals[j]==vals[k]) for j,k in combinations(range(4),2)),"pattern")
        counts[v] = [sum(y==out[k] for _,y,*out in group.values()) for k in range(4)]
        if i<2:
            records = report["trees"][v]
            check(len(records)==4 and records[:2]==tree["U01-"+str(i)],"pilot integration")
            passing = {name for name,r in records[i]["tests"].items() if r["result"]=="passed"}
            check(len(passing)==35+i,"pilot target")
            for k,r in enumerate(records):
                check(r["status"]=="ok" and set(r["tests"])==passing,"test identity")
                reached = [a for a in r["tests"].values() if a["called"]]
                failed = [n for n,y in r["tests"].items() if y["result"]!="passed"]
                check(len(reached)==len(group) and len(failed)==len(group)-counts[v][k] and
                      all(r["tests"][n]=={"result":"failed","called":True} for n in failed),"failure accounting")

    def identifies(subset):
        return len(set(zip(*(group[case][2:] for case in subset))))==4
    check(all(not identifies([c]) for c in group),"single discriminator")
    pairs = sum(identifies(pair) for pair in combinations(group,2))
    check(pairs>0,"two calls")
    return dict(counts=counts,two_call_sets=pairs)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path)
    p.add_argument("--execute-in",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    check(bool(args.sources)==bool(args.execute_in),"specify both paths")
    if args.sources:
        report = generate(args.sources,args.execute_in)
        result = matrix(report)
        if args.write:
            with RECEIPTS.open("x") as f:
                json.dump(dict(raw=report,summary=result),f,indent=2,sort_keys=True)
                f.write("\n")
    else:
        check(not args.write,"execution required")
    record = json.loads(RECEIPTS.read_bytes())
    check(not args.sources or report==record["raw"],"different test receipts")
    check(matrix(record["raw"])==record["summary"],"release matrix")
    print(record["summary"])
