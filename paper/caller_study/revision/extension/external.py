"""Static JSON fixture census. Use CPython 3.11. Never imports or extracts study projects."""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
from random import Random
import re
import sys
import tarfile
import warnings

HERE = Path(__file__).resolve().parent
ROSTER = re.findall(r"^\| ([\w.-]+/[\w.-]+) \| ([\w.-]+) \|$", (HERE/"PROTOCOL.md").read_text(), re.M)
SEED = 20261222
MIB = 1 << 20
METHODS = set("get put patch post delete head options request".split())
ATTRS = set("content body data text".split())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pct(n, d=1):
    return round(100*float(n/d), 8) if d else None


def write(out, name, rows):
    with (out/(name+".csv")).open("w", newline="", encoding="utf-8") as f:
        fields = list(dict.fromkeys(k for r in rows for k in r))
        if not fields and name == "exclusions":
            fields = ["repo", "path", "reason", "sha256"]
        writer = csv.DictWriter(f, fieldnames=fields,
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def legacy(obj):
    return json.dumps(obj).encode()


def group(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def unique(pairs):
    d = {}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate")
        d[k] = v
    return d


def valid(value):
    if isinstance(value, list):
        for x in value:
            valid(x)
    elif isinstance(value, dict):
        for k,v in value.items():
            if not isinstance(k,str):
                raise ValueError("key")
            valid(v)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("nonfinite")
    elif value is not None and type(value) not in (int,str,bool):
        raise ValueError("domain")


def decode(raw):
    v = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if not isinstance(v, (dict,list)):
        raise ValueError("root")
    valid(v)
    compact(v)  # also rejects lone surrogates
    return v


def expected(expr):
    if not isinstance(expr,ast.Constant) or not isinstance(expr.value,(bytes,str)):
        raise ValueError("nonliteral")
    value = expr.value
    raw = value.encode() if isinstance(value,str) else value
    if len(raw)>4096:
        raise ValueError("size")
    decode(raw)
    return raw


def request(expr):
    for d in ast.walk(expr):
        if isinstance(d,ast.Dict):
            if None in d.keys:
                raise ValueError("unpacking")
            unique((ast.literal_eval(key),None) for key in d.keys)
    value = ast.literal_eval(expr)
    if not isinstance(value,(dict,list)):
        raise ValueError("root")
    valid(value)
    raw = compact(value)
    if len(raw)>4096:
        raise ValueError("size")
    return raw


def attribute(e):
    if isinstance(e,ast.Attribute) and e.attr in ATTRS:
        return e.attr
    if (isinstance(e,ast.Call) and isinstance(e.func,ast.Attribute) and
            e.func.attr=="get_data" and not (e.args or e.keywords)):
        return "get_data"


def candidates(tree):
    for a in ast.walk(tree):
        pair = None
        if isinstance(a,ast.Assert) and isinstance(a.test,ast.Compare):
            eq = a.test
            if len(eq.ops)==1 and isinstance(eq.ops[0],ast.Eq):
                pair = eq.left, eq.comparators[0]
        if isinstance(a,ast.Call):
            method = a.func.attr if isinstance(a.func,ast.Attribute) else getattr(a.func,"id",None)
            if method in ("assertEqual","assertEquals") and len(a.args)>=2:
                pair = a.args[:2]
            if isinstance(a.func,ast.Attribute) and method in METHODS:
                for kw in a.keywords:
                    if kw.arg=="json":
                        yield "B",method,kw.value
        if pair:
            x,y = pair
            if attribute(x):
                yield "A",attribute(x),y
            elif attribute(y):
                yield "A",attribute(y),x


def file_ok(path):
    p = Path(path)
    return p.suffix==".py" and (bool({"test","tests"} & set(p.parts[:-1])) or
            p.name.startswith("test_") or p.name.endswith("_test.py"))


def extract(path, repo, tag):
    if path.stat().st_size>32*MIB:
        raise ValueError("archive limit")
    with path.open("rb") as inp:
        archive=hashlib.file_digest(inp, "sha256").hexdigest()
    counts=Counter()
    data={"A":defaultdict(list),"B":defaultdict(list)}
    failures=[]
    sources=[]
    with tarfile.open(path,mode="r|gz") as archive_in:
        commit=archive_in.pax_headers.get("comment","")
        if not re.fullmatch("[a-f0-9]{40}",commit):
            raise ValueError("missing GitHub git archive commit")
        for member in archive_in:
            name=member.name.partition("/")[2]
            if not member.isfile() or not file_ok(name):
                continue
            if member.size>512*1024:
                counts["files_oversize"]+=1
                continue
            counts["files"]+=1
            counts["source_bytes"]+=member.size
            if counts["source_bytes"]>64*MIB:
                raise ValueError("project limit")
            with archive_in.extractfile(member) as inp:
                source=inp.read()
            checksum=sha(source)
            sources.append((name,checksum))
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tree=ast.parse(source,filename=name)
            except (SyntaxError,ValueError,RecursionError,UnicodeError,LookupError,OverflowError) as exc:
                counts["files_parse_failed"]+=1
                failures.append(dict(repo=repo,path=name,reason=type(exc).__name__,sha256=checksum))
                continue
            for panel,kind,expr in candidates(tree):
                counts[panel+"_candidates"]+=1
                try:
                    raw=(expected if panel=="A" else request)(expr)
                except (ValueError,TypeError,OverflowError,RecursionError,SyntaxError):
                    counts[panel+"_excluded"]+=1
                    continue
                data[panel][raw].append((name,expr.lineno,expr.col_offset,kind,checksum))
                counts[panel+"_occurrences"]+=1
            del tree
    fields=("files","source_bytes","files_oversize","files_parse_failed",
            "A_candidates","A_excluded","A_occurrences","B_candidates","B_excluded","B_occurrences")
    roster=dict(repo=repo,tag=tag,commit=commit,archive_sha256=archive,
                sources_sha256=sha(json.dumps(sorted(sources),separators=(",",":")).encode()),
                **{k:counts[k] for k in fields},A_unique=len(data["A"]),B_unique=len(data["B"]))
    for k in data:
        if counts[k+"_occurrences"]+counts[k+"_excluded"]!=counts[k+"_candidates"]:
            raise ValueError("unreconciled")
    return roster,data,failures


def score_a(records):
    rows=[]
    by_group=defaultdict(Counter)
    total=Counter()
    for raw in sorted(records,key=sha):
        obj=decode(raw)
        h=group(obj)
        candidate={"L":int(legacy(obj)!=raw),"C":int(compact(obj)!=raw)}
        by_group[h].update(candidate)
        total.update(candidate)
        rows.append(dict(fixture=sha(raw),payload=h,occurrences=len(records[raw]),**candidate))
    for r in rows:
        held=by_group[r["payload"]]
        l,c=total["L"]-held["L"],total["C"]-held["C"]
        choice="L" if l<c else "C"
        r.update(train_L_errors=l,train_C_errors=c,tie=int(l==c),choice=choice,
                 adaptive=r[choice],tie_L=r["L" if l<=c else "C"],oracle=min(r["C"],r["L"]))
    n=len(rows)
    out=dict(n=n,groups=len(by_group),eligible=len(by_group)>=2)
    for method in ("L","C","adaptive","tie_L","oracle"):
        out[method+"_errors"]=sum(r[method] for r in rows)
        out[method+"_pct"]=pct(out[method+"_errors"],n)
    out.update(gained=sum(r["C"]>r["adaptive"] for r in rows),
               lost=sum(r["C"]<r["adaptive"] for r in rows),
               both_right=sum(r["C"]==r["adaptive"]==0 for r in rows),
               neither_right=sum(r["C"]==r["adaptive"]==1 for r in rows),
               both_candidates_fail=sum(r["L"] and r["C"] for r in rows),
               train_ties=sum(r["tie"] for r in rows),
               compact_selected=sum(r["choice"]=="C" for r in rows))
    out["reduction_pp"]=pct(out["gained"]-out["lost"],n) if out["eligible"] else None
    if out["gained"]-out["lost"] != out["C_errors"]-out["adaptive_errors"]:
        raise ValueError("discordant A pairs")
    return rows,out


def aggregate_a(rows):
    a=sorted((r for r in rows if r["eligible"]), key=lambda r: r["repo"])
    vals=[Fraction(r["C_errors"]-r["adaptive_errors"],r["n"]) for r in a]
    n=len(vals)
    total=sum(vals)
    out=dict(projects=n, unique=sum(r["n"] for r in a),
             decision="inconclusive" if n<2 else ("met" if total>0 else "not met"),
             mean_reduction_pp=pct(total,n),pooled_reduction_pp=pct(sum(r["gained"]-r["lost"] for r in a),sum(r["n"] for r in a)))
    for arm in ("L","C","adaptive","tie_L","oracle"):
        out[arm+"_pct"]=pct(sum(Fraction(r[arm+"_errors"],r["n"]) for r in a),n)
    if n:
        out["tie_L_reduction_pp"]=pct(sum(Fraction(r["C_errors"]-r["tie_L_errors"],r["n"]) for r in a),n)
    if n>=2:
        rng=Random(SEED)
        # Use an integer common denominator to retain ties.
        denom=math.lcm(*(x.denominator for x in vals))
        scaled=[int(x*denom) for x in vals]
        draws=sorted(sum(rng.choices(scaled,k=n)) for _ in range(10000))
        out.update(q025_pp=pct(draws[249],denom*n),q975_pp=pct(draws[9749],denom*n),
                   deletion={r["repo"]:pct(total-x,n-1) for r,x in zip(a,vals,strict=True)})
    return out


def select_b(records, limit=200):
    ordered={repo:sorted(group,key=sha) for repo,group in sorted(records.items())}
    queue=[]
    for i in range(max(map(len,ordered.values()),default=0)):
        for repo,items in ordered.items():
            if i<len(items):
                queue.append((repo,items[i]))
            if len(queue)==limit:
                return queue
    return queue


def score_b(repo,raw,occurrences):
    obj=decode(raw)
    l,c=legacy(obj),compact(obj)
    white=json.dumps(obj,separators=(",",":")).encode()
    esc=json.dumps(obj,ensure_ascii=False).encode()
    if c!=raw:
        raise ValueError("round trip")
    return dict(repo=repo,fixture=sha(raw),payload=group(obj),occurrences=occurrences,
                legacy_bytes=len(l),compact_bytes=len(c),byte_diff=int(l!=c),
                decoded_diff=int(decode(l)!=decode(c)),space_diff=int(l!=white),
                escape_diff=int(l!=esc),space_bytes=len(white),escape_bytes=len(esc))


def aggregate_b(rows):
    n=len(rows)
    out=dict(n=n,distinct_sorted=len({r["payload"] for r in rows}))
    for key in ("byte_diff","decoded_diff","space_diff","escape_diff"):
        out[key]=sum(r[key] for r in rows)
        out[key+"_pct"]=pct(out[key],n)
    for key in ("legacy_bytes","compact_bytes","space_bytes","escape_bytes"):
        out[key]=sum(r[key] for r in rows)
        out["mean_"+key]=round(out[key]/n,5) if n else None
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archives",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--verify",type=Path,help="previous source inventory, required when replaying a release")
    args=ap.parse_args()
    if sys.version_info[:2]!=(3,11) or len(ROSTER)!=14:
        raise ValueError("Expected the full plan and Python 3.11")
    args.out.mkdir(parents=True,exist_ok=True)
    old={}
    if args.verify:
        with args.verify.open() as f:
            old={r["repo"]:r for r in csv.DictReader(f)}
        if sorted(old)!=sorted(dict(ROSTER)):
            raise ValueError("inventory roster")
    all_b, hash_index = {},{}
    inventory,a_scores,a_rows,files,failures=[],[],[],[],[]
    for repo,tag in sorted(ROSTER):
        archive=args.archives/(repo.replace("/","--")+".tar.gz")
        rec,data,issues=extract(archive,repo,tag)
        if old:
            if any(str(v)!=old[repo][k] for k,v in rec.items() if k!="archive_sha256"):
                raise ValueError("Changed source content: "+repo)
            # GitHub can vary compression across requests, retain the initial transport digest.
            rec["archive_sha256"]=old[repo]["archive_sha256"]
        inventory.append(rec)
        failures.extend(issues)
        hash_index[repo]={k:sorted(map(sha,v)) for k,v in data.items()}
        for k,items in data.items():
            for raw,sites in items.items():
                for path,line,col,kind,digest in sites:
                    files.append(dict(repo=repo,panel=k,fixture=sha(raw),path=path,
                                      line=line,col=col,kind=kind,file_sha256=digest))
        details,totals=score_a(data["A"])
        a_scores.append(dict(repo=repo,**totals))
        a_rows.extend(dict(repo=repo,**r) for r in details)
        all_b[repo]=data["B"]
        print(repo,rec["files"],rec["A_unique"],rec["B_unique"],flush=True)
    chosen=select_b(all_b)
    b_rows=[score_b(r,v,len(all_b[r][v])) for r,v in chosen]
    b_scores=[dict(repo=repo,**aggregate_b([x for x in b_rows if x["repo"]==repo])) for repo in all_b]
    for name,rows in [("inventory",inventory),("exclusions",failures),
                      ("sites",sorted(files,key=lambda r:(r["repo"],r["panel"],r["path"],r["line"],r["col"]))),
                      ("A_scores",a_rows),("A_projects",a_scores),("B_scores",b_rows),("B_projects",b_scores)]:
        write(args.out,name,rows)
    summary=dict(A=aggregate_a(a_scores),B=aggregate_b(b_rows),project_count=len(inventory),
                 files=sum(x["files"] for x in inventory),failed_parse=len(failures),
                 A_before_filter=len(a_rows),B_before_selection=sum(map(len,all_b.values())))
    for name,doc in (("summary",summary),("index",hash_index)):
        (args.out/(name+".json")).write_text(json.dumps(doc,sort_keys=True,indent=2)+"\n")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
