"""Post hoc numerical check on precision-five recovery. No library imports.

Optional --measure fetches only one pinned source archive and reuses the
isolated literal screen. The offline check reads only the audit digests and
arithmetic summaries. It can verify original inputs from S8 byte-for-byte.
"""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from consumer_run import EVIDENCE, UPSTREAM, tag
from design import clients, type_tree
from records import HERE, ROOT, SRC, Source, decode, file_hash, instant, pretty, render, require, sha, tabulate
from reexecute import utc
from upstream_extract import encode

PID = "P11"
SCALE = 100_000
METHODS = ("rational","scaled_binary")
PLAN = HERE/"COORDINATE_PLAN.md"
EVID = HERE/"evidence/coordinates.json"


def nearest(x):
    """Nearest integer, exactly half-way goes away from zero."""
    mag = abs(x)
    q,r = divmod(mag.numerator,mag.denominator)
    return (-1 if x<0 else 1)*(q+int(2*r>=mag.denominator))


def project(points,method):
    require(method in METHODS and points,"numerical scope")
    output = []
    residuals = []
    ties = grid = 0
    for pair in points:
        require(len(pair)==2 and all(type(x) in (int,float) for x in pair),"numeric pair")
        proposed = []
        for x in pair:
            raw = F(x)
            exact = raw*SCALE
            grid += exact.denominator==1
            q = exact if method=="rational" else F(x*SCALE)
            ties += q.denominator==2
            y = nearest(q)/SCALE
            proposed.append(y)
            residuals.append(abs(raw-F(y)))
        output.append(tuple(proposed))
    info = dict(scalars=len(residuals),exact_lattice=grid,ties=ties,
                unequal=sum(x!=0 for x in residuals),maximum=str(max(residuals)))
    return output,info


def profile(source,h,x):
    require(sha(encode(x))==h,"input selector")
    tests = {}
    for method in METHODS:
        fitted,fields = project(x,method)
        tests[method] = dict(**fields,projected=tag(PID,fitted,type_tree))
    return dict(source=source,digest=h,original=tag(PID,x,type_tree),tests=tests)


def setup(data):
    import upstream
    consumer = next(r for r in map(decode,EVIDENCE.read_bytes().splitlines()) if r["pid"]==PID)
    old = next(r for r in map(decode,UPSTREAM.read_bytes().splitlines()) if r["pid"]==PID)
    pinrow = upstream.pins(data)[PID]
    require(pinrow["sha256"]==consumer["sdist"]==old["sdist"] and
            old["choices"]==[r["digest"] for r in consumer["runs"][0]["rows"][8:]],"input provenance")
    inputs = clients(data)[PID].spec["inputs"][2:]
    locked = dict(consumer=file_hash(EVIDENCE),upstream=file_hash(UPSTREAM),plan=file_hash(PLAN),
                  code=file_hash(HERE/"coordinate_audit.py"),sdist=pinrow["sha256"],
                  extractor=file_hash(HERE/"upstream_extract.py"),driver=data.digests[SRC+"isolated.py"])
    require(locked["extractor"]==old["extractor"],"screen has changed")
    return locked,inputs,pinrow,old,consumer


def collect(data,path,archive):
    import upstream
    from application_replay import get,include
    require(sys.platform=="darwin" and sys.version_info[:2]==(3,11) and sys.flags.isolated and
            sys.flags.no_site and not path.exists(),"macOS, python3.11 -ISB and new file required")
    include(data,("isolated.py","resources.py","../github_sample/maccontrol.py"))
    sys.path.insert(0,str(ROOT))
    from paper.caller_study.revision.intent import resources
    locked,inputs,pinrow,old,consumer = setup(data)
    started = utc()
    with TemporaryDirectory(prefix="xq6eu-lattice-") as td:
        root = Path(td)
        resources.ready(root,"precision-five")
        dest = root/"source.tar.gz"
        if archive:
            require(archive.stat().st_size==pinrow["size"],"size")
            dest.write_bytes(archive.read_bytes())
        else:
            get(pinrow["source"],dest,pinrow["size"],pinrow["sha256"])
        require(dest.stat().st_size==pinrow["size"] and file_hash(dest)==locked["sdist"],"source")
        with resources.slot(root):
            resources.ready(root,"precision-scan",heavy=True)
            screen = upstream.launch(root,dict(op="scan",pid=PID,sdist=locked["sdist"],
                                    exclude=old["excluded"]),locked["driver"])
        require(all(screen[k]==old["screen"][k] for k in ("counts","files","sites")) and
                [h for h,_ in screen["selected"]]==old["choices"],"rescan mismatch")
        cases = [profile("withheld",sha(encode(x)),x) for x in inputs]
        cases += [profile("release",h,x) for h,x in screen["selected"]]
        receipt = dict(locked=locked,started=started,ended=utc(),cases=cases,
                       scan={k:screen[k] for k in ("python","isolation","peak_kib")})
    with path.open("xb") as f:
        f.write(pretty(receipt))


def check(data,path):
    locked,inputs,_,_,consumer = setup(data)
    raw = decode(path.read_bytes())
    scan = raw["scan"]
    require(locked==raw["locked"] and scan["isolation"]=="read-only-v1" and scan["python"].startswith("3.11.")
            and 0<scan["peak_kib"]<120*1024,"precision provenance")
    require(instant(consumer["ended"])<=instant(raw["started"])<=instant(raw["ended"]),"precision clock")
    fixed = [profile("withheld",sha(encode(x)),x) for x in inputs]
    require(len(raw["cases"])==18 and raw["cases"][:8]==fixed,"construction replay")
    forward,reverse = consumer["runs"]
    require(forward["rows"]==reverse["rows"][::-1],"unstable consumer")
    detail = []
    for i,(item,orig) in enumerate(zip(raw["cases"],forward["rows"],strict=True),1):
        require(all(item[k]==orig[k] for k in ("source","digest","original")),"identity")
        a,b = [orig["pairs"][k][0]["read"][k] for k in (0,1)]
        require(a==b,"inconsistent outputs between conventions")
        require(set(item["tests"])==set(METHODS),"missing precision projection")
        for method in METHODS:
            result = item["tests"][method]
            match = result["projected"]==a
            fail = orig["original"]["normalized"]!=a["normalized"]
            changed = orig["original"]["normalized"]!=result["projected"]["normalized"]
            require(0<result["scalars"]<=32 and result["scalars"]%2==0 and F(result["maximum"])>=0 and
                    all(0<=result[k]<=result["scalars"] for k in ("unequal","ties","exact_lattice")) and
                    changed==(result["unequal"]>0)==(F(result["maximum"])>0),"arithmetic bounds")
            detail.append(dict(source=orig["source"],index=i if i<=8 else i-8,input_sha256=orig["digest"],
                    method=method,points=result["scalars"]//2,scalars=result["scalars"],
                    exact_lattice=result["exact_lattice"],ties=result["ties"],changed=result["unequal"],
                    max_abs=result["maximum"],max_float=float(F(result["maximum"])),
                    exact_readback=int(not fail),projection_matches_readback=int(match)))
    totals = []
    for source in ("withheld","release"):
        for m in METHODS:
            part = [r for r in detail if r["source"]==source and r["method"]==m]
            high = max(F(r["max_abs"]) for r in part)
            totals.append(dict(source=source,method=m,paths=len(part),max_abs=str(high),max_float=float(high),
                  **{k:sum(r[k] for r in part) for k in ("points","scalars","exact_lattice","ties",
                                                        "changed","exact_readback","projection_matches_readback")}))
    return detail,totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--measure",type=Path)
    opts.add_argument("--receipt",type=Path)
    opts.add_argument("--write",action="store_true")
    parser.add_argument("--archive",type=Path)
    args = parser.parse_args()
    require(args.measure or not args.archive,"archive only used on --measure")
    with Source() as data:
        if args.measure:
            collect(data,args.measure,args.archive)
        detail,totals = check(data,args.measure or args.receipt or EVID)
    if not args.measure:
        for k,rows in (("coordinate_inputs",detail),("coordinate_totals",totals)):
            render(HERE/"results"/(k+".csv"),tabulate(rows),args.write)
    for r in totals:
        print(r)


if __name__=="__main__":
    main()
