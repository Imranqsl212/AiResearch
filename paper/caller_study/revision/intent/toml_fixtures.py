"""Replay the two P03 writers on independently published TOML test strings.

Online retrieval is a separate, optional step. The ZIP is never extracted.
The ordinary offline comparison needs only the archived measurements.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PIN = "ce08da1ddb075d1c7596d663c7fcba9a2ae02c5c"
BASE = f"toml-test-{PIN}/tests/valid/"
READERS = ("tomllib","tomlkit")


def tag(value):
    data = value if isinstance(value,bytes) else value.encode("utf-8")
    return sha256(data).hexdigest()


def receiver(parse, doc):
    try:
        values=parse(doc)
    except Exception as exc:
        return "raises:"+type(exc).__name__
    if not isinstance(values,dict) or list(values)!=["s"] or not isinstance(values["s"],str):
        return "type"
    return tag(str(values["s"]))


def child():
    import tomllib
    request=json.load(sys.stdin)
    wheels=[Path(x).resolve(strict=True) for x in request["wheels"]]
    mode=runpy.run_path(str(HERE/"isolated.py"))["isolate"](wheels)
    import tomli_w
    import tomlkit
    for package,whl in zip((tomli_w,tomlkit),wheels,strict=True):
        if not str(package.__file__).startswith(str(whl)+"/"):
            raise ValueError("wrong wheel")
    files=[runpy.run_path(name+".py")["run"] for name in ("client0","client1","explicit")]
    reverse=request["reverse"]
    order=[1,0] if reverse else [0,1]
    results=[]
    for key,s in request["items"]:
        if key!=tag(s):
            raise ValueError("input checksum")
        records=[None,None]
        for i in order:
            library=files[i](s)
            if type(library) is not str or library!=files[2](s,bool(i)):
                raise ValueError("explicit call disagreement")
            records[i]=[tag(library),receiver(tomllib.loads,library),receiver(tomlkit.loads,library)]
        results.append([key,*records])
    print(json.dumps(dict(isolation=mode,order=order,python=sys.version.split()[0],
                          rows=results),separators=(",",":")))


if __name__=="__main__" and sys.argv[1:]==["child"]:
    child()
    raise SystemExit


from .panel import cases
from .stats import check,save


def unique_keys(pairs):
    d=dict(pairs)
    check(len(d)==len(pairs),"duplicate JSON key")
    return d


def strings(obj):
    if type(obj) is list:
        for v in obj:
            yield from strings(v)
    elif type(obj) is dict:
        if set(obj)=={"type","value"} and type(obj["type"]) is str:
            check(type(obj["value"]) is str,"unexpected scalar representation")
            check(obj["type"] in ("string","bool","integer","float","datetime",
                                 "datetime-local","date-local","time-local"),"unexpected type")
            if obj["type"]=="string":
                yield obj["value"]
        else:
            for v in obj.values():
                yield from strings(v)
    else:
        raise ValueError("malformed tagged value")


def gather(archive):
    check(archive.stat().st_size<=6*1024*1024,"source size")
    docs={}
    values={}
    with ZipFile(archive) as z:
        names=set(z.namelist())
        paths=sorted(i.filename for i in z.infolist() if
                     i.filename.startswith(BASE) and i.filename.endswith(".json"))
        check(len(paths)==len(set(paths))==262,"input roster")
        check({p[:-5]+".json" for p in names if p.startswith(BASE) and p.endswith(".toml")}==set(paths),
              "each valid test needs a matching expectation")
        check(sum(z.getinfo(x).file_size for x in paths)<8*1024*1024,"JSON bound")
        for path in paths:
            blob=z.read(path)
            obj=json.loads(blob,object_pairs_hook=unique_keys)
            ids=[]
            for text in strings(obj):
                key=tag(text)
                check(values.setdefault(key,text)==text,"distinct inputs")
                ids.append(key)
            docs[path[len(BASE):]]=[tag(blob),ids]
    # Include the original ten strings only as controls for source identity.
    for s in cases()["P03"].inputs:
        check(values.setdefault(tag(s),s)==s,"overlap")
    flags={k:[len(s),s.count("\r\n"),tag(s.replace("\r\n","\n"))] for k,s in values.items()}
    index=dict(pin=PIN,documents=docs,strings=flags)
    return index,values


def encoded(data):
    return json.dumps(data,ensure_ascii=True,separators=(",",":")).encode()+b"\n"


def write(p,x):
    with p.open("xb") as f:
        f.write(encoded(x))


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def collect(archive,wheels,directory):
    check(sys.version_info[:2]==(3,11),"CPython 3.11")
    index,values=gather(archive)
    manifest=json.loads((HERE/"packages.json").read_bytes())
    artifacts=[]
    for name in ("tomli-w","tomlkit"):
        item,=[v for v in manifest if v["package"]==name]
        path=(wheels/item["filename"]).resolve(strict=True)
        check(path.stat().st_size==item["size"] and tag(path.read_bytes())==item["sha256"],"wheel")
        artifacts.append(str(path))
    directory.mkdir(exist_ok=False)
    write(directory/"index.json",index)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for i,name in ((0,"client0.py"),(1,"client1.py"),(None,"explicit.py")):
            (root/name).write_bytes(cases()["P03"].source(i).encode())
        for reverse in (False,True):
            start=stamp()
            task=encoded(dict(wheels=artifacts,reverse=reverse,items=sorted(values.items(),reverse=reverse)))
            result=subprocess.run([sys.executable,"-ISB",str(Path(__file__).resolve()),"child"],
                cwd=root,input=task,stdout=subprocess.PIPE,timeout=16,check=True,
                env={"LANG":"C","LC_ALL":"C","LC_CTYPE":"C"})
            receipt=json.loads(result.stdout)
            check(len(receipt["rows"])==len(values),"child coverage")
            receipt.update(start=start,end=stamp(),source_zip=tag(archive.read_bytes()),
                           index=tag(encoded(index)),sources={p.name:tag(p.read_bytes()) for p in root.glob("*.py")})
            write(directory/f"run{int(reverse)}.json",receipt)
    print(len(index["documents"]),"JSON fixtures",len(values),"unique strings including controls")


def valid_sha(s):
    return bool(re.fullmatch("[a-f0-9]{64}",s))


def inspect(root):
    folder=root/"TOML"
    raw=(folder/"index.json").read_bytes()
    src=json.loads(raw,object_pairs_hook=unique_keys)
    check(src["pin"]==PIN and len(src["documents"])==262,"pinned tests")
    groups=defaultdict(Counter)
    for name,(digest,sequence) in src["documents"].items():
        check(valid_sha(digest) and name.endswith(".json"),"source")
        for key in sequence:
            check(valid_sha(key),"string ID")
            groups[key][name]+=1
    client=cases()["P03"]
    original=json.loads((root/"Receipts/P03.json").read_bytes())
    control={tag(s):i for i,s in enumerate(client.inputs)}
    index=src["strings"]
    check(set(index)==set(groups)|set(control),"stored values")
    files={name:tag(client.source(i)) for i,name in ((0,"client0.py"),(1,"client1.py"),(None,"explicit.py"))}
    check(all(original["client_files"][k]==v for k,v in files.items()),"P03 program identity")
    passes=[]
    for i in (0,1):
        receipt=json.loads((folder/f"run{i}.json").read_bytes(),object_pairs_hook=unique_keys)
        check(receipt["isolation"]=="read-only-v1" and receipt["python"].startswith("3.11.")
              and receipt["order"]==[i,1-i] and receipt["start"]<=receipt["end"],"measurement")
        check(receipt["index"]==tag(raw) and receipt["sources"]==files,"committed files")
        check([r[0] for r in receipt["rows"]]==sorted(index,reverse=bool(i)),"sequence")
        passes.append({k:(a,b) for k,a,b in receipt["rows"]})
    check(passes[0]==passes[1],"reverse measurements")
    rows=[]
    for key,outputs in passes[0].items():
        n,crlf,lf=index[key]
        check(0<=crlf<=n//2 and valid_sha(lf) and (key==lf)==(crlf==0),"newline marker")
        for output in outputs:
            check(len(output)==3 and valid_sha(output[0]),"writer digest")
            check(all(valid_sha(k) or k=="type" or k.startswith("raises:") for k in output[1:]),"reader")
        if key in control:
            orig=original["calls"][control[key]]
            check([r[0] for r in outputs]==[tag(y[1]) for y in orig["selected"]],"P03 replay")
            check((outputs[0][1]==outputs[1][1])==orig["reparsed_match"],"P03 readback")
        if key not in groups:
            continue
        record=dict(sha256=key,overlap=int(key in control),occurrences=sum(groups[key].values()),
                    files=len(groups[key]),characters=n,crlf=crlf,
                    wire=int(outputs[0][0]!=outputs[1][0]))
        for r,reader in enumerate(READERS,1):
            for i,output in enumerate(outputs):
                recovered=output[r]
                record[f"{reader}_{i}"]=("exact" if recovered==key else
                        "normalized" if recovered==lf else "other" if valid_sha(recovered) else recovered)
            record[reader+"_change"]=int(outputs[0][r]!=outputs[1][r])
        record["reader_disagreement"]=int(any(r[1]!=r[2] for r in outputs))
        rows.append(record)
    check(len(rows)==len(groups),"accounted values")
    check(original["calls"][1]["selected"][0]==original["calls"][1]["selected"][1],"check passes")
    return groups,rows


def summaries(groups,rows):
    for scope in ("all","new"):
        subset=[x for x in rows if scope=="all" or not x["overlap"]]
        check(subset,"no string values")
        for reader in READERS:
            base=dict(scope=scope,reader=reader,distinct=len(subset),
                      fixtures=len({p for x in subset for p in groups[x["sha256"]]}),
                      occurrences=sum(x["occurrences"] for x in subset),
                      crlf=sum(x["crlf"]>0 for x in subset),wire=sum(x["wire"] for x in subset),
                      different=sum(x[reader+"_change"] for x in subset),
                      changed_occurrences=sum(x["occurrences"]*x[reader+"_change"] for x in subset),
                      changed_fixtures=len({p for x in subset if x[reader+"_change"] for p in groups[x["sha256"]]}),
                      disagreement=sum(x["reader_disagreement"] for x in subset))
            for i in range(2):
                scores=Counter(x[f"{reader}_{i}"] for x in subset)
                for status in ("exact","normalized","other","type"):
                    base[f"{status}_{i}"]=scores.pop(status,0)
                check(all(k.startswith("raises:") for k in scores),"reader classification")
                base[f"errors_{i}"]=sum(scores.values())
            yield base


def paired(ledger):
    items=defaultdict(dict)
    for row in ledger:
        if row["pid"]!="P03" or row["arm"]!="posterior":
            continue
        key=tuple(row[k] for k in ("profile","flip","menu","obs","rate"))
        first=int(row["first"])
        check(row["state"]=="valid" and first in (0,1) and first not in items[key],"valid distinct pair member")
        action=int(row["physical"])
        check(action in (0,1) and row["letter"] in ("A","B") and
              action==(int(row["flip"])^(row["letter"]=="B")),"physical mapping")
        items[key][first]=(int(row["sequence"]),action)
    from itertools import product
    design=set(product(("olmo","rnj","gemma"),"01","01","01","19"))
    check(set(items)==design and all(set(r)=={0,1} for r in items.values()),"P03 pairs")
    return [dict(profile=k[0],flip=k[1],menu=k[2],obs=k[3],rate=k[4],first_id=v[0][0],second_id=v[1][0],
                 first_file=v[0][1],second_file=v[1][1]) for k,v in sorted(items.items())]


def compare(root,out):
    groups,rows=inspect(root)
    summary=list(summaries(groups,rows))
    with (root/"Prospective/main_ledger.csv").open(encoding="utf-8",newline="") as f:
        selections=paired(csv.DictReader(f))
    with (out/"transitions.csv").open(encoding="utf-8",newline="") as f:
        matches={r["profile"]:r for r in csv.DictReader(f)
                 if r["arm"]=="posterior" and r["axis"]=="row" and r["project"]=="P03"}
    effects=[]
    for model in ("olmo","rnj","gemma"):
        choices=[r for r in selections if r["profile"]==model]
        moves=Counter((r["first_file"],r["second_file"]) for r in choices)
        switched=moves[0,1]+moves[1,0]
        check(moves.total()==16 and switched==int(matches[model]["switched"])
              and matches[model]["both_pass"]=="1","main comparison")
        for reader in READERS:
            a,b=f"{reader}_0",f"{reader}_1"
            vals=[x for x in rows if not x["overlap"]]
            introduced=sum(moves[i,j]*sum(x[(a,b)[i]]=="exact" and x[(a,b)[j]]!="exact" for x in vals)
                           for i,j in ((0,1),(1,0)))
            resolved=sum(moves[i,j]*sum(x[(a,b)[i]]!="exact" and x[(a,b)[j]]=="exact" for x in vals)
                         for i,j in ((0,1),(1,0)))
            affected=sum((x[a]=="exact")!=(x[b]=="exact") for x in vals)
            check(introduced+resolved==affected*switched,"preservation transitions")
            effects.append(dict(profile=model,reader=reader,pairs=len(choices),file0=2*moves[0,0]+switched,
                 file1=2*moves[1,1]+switched,zero_to_one=moves[0,1],one_to_zero=moves[1,0],
                 affected_pairs=switched if affected else 0,affected_strings=affected,strings=len(vals),
                 introduced=introduced,resolved=resolved,combinations=len(choices)*len(vals)))
    for name,data in (("strings",rows),("summary",summary),("choices",selections),("effects",effects)):
        save(out/f"toml_{name}.csv",data)
    return summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest="action",required=True)
    measure=subs.add_parser("collect")
    for name in ("archive","wheels","directory"):
        measure.add_argument(name,type=Path)
    replay=subs.add_parser("compare")
    replay.add_argument("statistics",type=Path)
    replay.add_argument("out",type=Path)
    args=p.parse_args()
    if args.action=="collect":
        collect(args.archive,args.wheels,args.directory)
    else:
        for item in compare(args.statistics,args.out):
            print(item)
