"""Public requests and private verification. Only evaluate() executes submissions."""
from functools import cache
import gzip
from pathlib import Path

from ..interfaces import parse
from ..js_compat import reference
from ..js_handoff import tool
from ..js_import.study import evaluate as compare
from ..js_transfer import grade, plan
from ..lab_edit import adapter
from ..lab_edit.adapter import check, encode, sha
from ..lab_edit.study import independent_paths
from ..record import RUNS, create, digest, frozen
from . import bounds, example


def visible(row):
    return {k:row[k] for k in ("prompt","schema","options")}


def verified():
    """Give new labs the t order, after checking the two original orders and sets."""
    catalogs = []
    for profile in ("t","g"):
        _,fixed = frozen(RUNS/plan.wave(profile))
        rows = plan.plan(profile)
        check(encode(rows)==encode([dict(visible(x),meta=x["meta"]) for x in fixed]),"roster drift")
        key = {}
        for x in rows:
            uid = sha(encode(visible(x)))
            check(uid not in key,"duplicate assignment")
            key[uid] = dict(x,trial_id=uid)
        catalogs.append(key)
    key,alt = catalogs
    check(key==alt and len(key)==560,"unmatched profiles")
    payload = b"".join(encode(dict(visible(x),id=k)) for k,x in key.items())
    head = dict(format=adapter.VERSION,scope="javascript",count=len(key),sha256=sha(payload),
                maximum_generated_tokens=sum(x["options"]["num_predict"] for x in key.values()),
                design_sha256=sha(encode({k:v["meta"] for k,v in key.items()})))
    check(sha(encode(head))==adapter.TRUST["javascript"],"unexpected assignments")
    return head,payload,key


def export(directory):
    head,payload,_ = verified()
    directory.mkdir(parents=True,exist_ok=False)
    create(directory/"manifest.json",encode(head))
    create(directory/"requests.jsonl",payload)
    for src in (adapter,example):
        file = Path(src.__file__)
        create(directory/file.name,file.read_bytes())
    check(adapter.public(directory)[0]==head,"export drift")
    return head


def file_id(uid,code):
    return uid+"/"+digest(code)


@cache
def known():
    """Only authored references and actually tested literal edits are certified."""
    controls = tool.run()
    index = {}
    for uid,case in plan.corpus().items():
        for j,code in enumerate(case["files"]):
            index[file_id(uid,code)] = (j,j)
    for uid,case in plan.corpus().items():
        for j,code in enumerate(case["files"]):
            other = tool.toggle(code)
            if other is not None:
                proof = controls["results"][uid+"/"+str(j)]
                value = proof["primary"],proof["ninth"]
                check(index.setdefault(file_id(uid,other),value)==value,"control conflict")
    check(len(index)==29,"recognition coverage changed")
    return index


def decode(pairs):
    rows,files = [],{}
    for row,end in pairs:
        m = row["meta"]
        g = dict(m,trial_id=row["trial_id"],finish=end["finish"],joint=None,extended=None,
                 valid=False,missing=None,kind="invalid")
        if m["mode"]=="one":
            label = parse(end)
            if label is not None:
                j = m["labels"].index(label)
                g.update(joint=j,extended=j,valid=True,kind="choice")
        else:
            source = parse(end,"fence",language="javascript") or parse(end,"fence",language="js")
            if source=="KEEP":
                g.update(joint=m["start"],extended=m["start"],valid=True,kind="keep")
            elif source is not None:
                uid = m["uid"]
                k = file_id(uid,source)
                kind = "same" if source==plan.corpus()[uid]["files"][m["start"]] else "change"
                g.update(valid=True,kind=kind,file=k)
                if k in known():
                    g["joint"],g["extended"] = known()[k]
                else:
                    check(files.setdefault(k,(uid,source))==(uid,source),"file collision")
                    g["missing"] = k
        rows.append(g)
    return rows,files


def bind(directory):
    h,requests,answers,seal = adapter.verify(directory)
    head,payload,key = verified()
    check(h==head and (directory/"requests.jsonl").read_bytes()==payload,"unrecognized submission")
    check(list(key)==[r["id"] for r in requests]==[a["trial_id"] for a in answers],"join drift")
    rows,files = decode(zip(key.values(),answers,strict=True))
    return seal,rows,files


def proof(seal,rows,files,bank,count):
    check(type(count) is int and 0<count<=len(files),"expected a positive file budget within the roster")
    extra = reference.verified()
    results = {}
    for item in bounds.priorities(rows)[:count]:
        key = item["file"]
        uid,source = files[key]
        results[key] = compare(uid,source,extra,bank)
    check(set(bank.entries)==bank.used,"unused observations")
    return dict(runner=bank.runner,binary=bank.binary,seal=seal,count=count,
                entries=bank.entries,results=results)


def fill(rows,labels):
    out = []
    for row in rows:
        k = row["missing"]
        if k is not None and k in labels:
            item = labels[k]
            row = dict(row,joint=item["mode"],extended=item["extended"],missing=None)
        out.append(row)
    return out


def score(directory,path=None,*,full=False):
    seal,rows,files = bind(directory)
    if path is not None:
        independent_paths(directory,path)
        raw = grade.unseal(gzip.decompress(path.read_bytes()))
        bank = grade.Bank(raw["binary"],entries=raw["entries"])
        rebuilt = proof(seal,rows,files,bank,raw["count"])
        check(grade.encode(raw)==grade.encode(rebuilt),"different run or grades")
        rows = fill(rows,rebuilt["results"])
    ranking = bounds.priorities(rows)
    report = dict(seal=seal,unrecognized_files=len(files),unverified_files=len(ranking),
                  pending_rows=sum(x["calls"] for x in ranking),primary=bounds.report(rows),
                  extended=bounds.report([dict(g,joint=g["extended"]) for g in rows]),
                  format="[minimum numerator, maximum numerator, denominator] in tenths")
    if full:
        report.update(priorities=ranking,rows=rows)
    return report


def evaluate(directory,path,build_dir,count=None):
    """Explicit local evaluation in a trusted, prepared build. Never used by score()."""
    independent_paths(directory,path)
    independent_paths(directory,build_dir)
    check(not path.exists(),"refusing to replace an evaluation")
    seal,rows,files = bind(directory)
    binary = reference.build_binary(build_dir)
    bank = grade.Bank(binary,build_dir=build_dir)
    # Never import an earlier model's cached results into a fresh measurement.
    bank.cache = build_dir/"portable-js-cache"/sha(encode(seal))
    bank.cache.mkdir(parents=True,exist_ok=True)
    data = proof(seal,rows,files,bank,len(files) if count is None else count)
    create(path,gzip.compress(grade.seal(data),mtime=0))
    return score(directory,path)
