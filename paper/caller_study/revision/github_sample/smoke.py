"""Rehearse the entire offline analysis on synthetic snapshots, with saved choices."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
from unittest.mock import patch
from . import acquire, analyze, extract, select_projects as sp, test_extract


def synthetic(work,real):
    (work/"pages").mkdir()
    (work/"choices").mkdir()
    for filename in (real/"choices").glob("*.csv"):
        shutil.copyfile(filename,work/"choices"/filename.name)
    shutil.copyfile(real/"prior_a.csv",work/"prior_a.csv")
    for key,term,query,limit in sp.queries():
        items=[]
        if key.endswith("01"):
            for j in range(6):
                val=100*ord(key[0])+j
                row=dict(id=val,repo=f"organization{j//2}/project{val}")
                if key[0]!="R":
                    row.update(test=True,weak=False,strong=False,literal=True,excerpt=True,
                               blob=f"{val:040x}")
                items.append(row)
        doc=dict(key=key,query=query,page=1,utc="2026-12-22T00:00:00Z",failed=False,attempts=1,
                 issues="",last=True,total=len(items),partial=False,count=len(items),rows=items)
        (work/"pages"/(key+"-1.json")).write_bytes(extract.serialize(doc))
    sp.export(work/"pages",work)
    (work/"screen.json").write_bytes(extract.serialize(dict(sha256={k:extract.file_hash(acquire.HERE/k)
            for k in ("PROTOCOL.md","discover.py","select_projects.py")})))

    def scan(folder,row,**kwargs):
        status="ok"
        j=int(row["repo_id"])
        test1=b"""import json
r=client.post('/', json={"a":1})
assert r.data==b'{"a": 1}'
json.dumps(["abc"], ensure_ascii=False)
"""
        test2=b"""import json
assert client.get('/').text=='[2, 3]'
json.dumps(["\\u00fc"],ensure_ascii=True)
"""
        other=b"""import json
json.dumps(foo)
json.dumps({"a":2})
a=sorted([1,6])
"""
        if j%6==1:
            test2=test2.replace(b"[2, 3]",b"[2,3]")
        if j%6==2:
            test1=test2=b"pass"
        if j%6==3:
            test1=test2=other=b"invalid?"
        if j%6==4:
            status="compressed_limit"
        event=dict(row=row,started="synthetic",finished="synthetic",status=status,ref="HEAD",
                   attempts=[dict(utc="synthetic",code=0,http=200,bytes=400)])
        if status=="ok":
            tar=work/"archive.tar.gz"
            test_extract.archive(tar,[("test_a.py",test1),("tests/b.py",test2),("other.py",other)])
            facts=extract.extract(tar)
            facts["commit"]=f"{j:040x}"
            event.update(commit=facts["commit"],facts=facts,
                         facts_sha256=extract.sha256(extract.serialize(facts)).hexdigest())
        return event

    with patch.object(acquire,"scan",side_effect=scan),patch.object(acquire,"ready"):
        acquire.collect(work)
    stats=work/"stats"
    result=analyze.run(work,stats)
    if result["roster"]!=18 or result["status"]!={"ok":15,"compressed_limit":3}:
        raise ValueError("smoke coverage")
    for f,frame in result["frames"].items():
        if frame["A"]["links"]["same"]==0 or frame["C"]["all"]["operations"]!=2:
            raise ValueError("smoke synthetic features")
    return stats


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("real",type=Path)
    p.add_argument("--validate",action="store_true")
    args=p.parse_args()
    with tempfile.TemporaryDirectory(dir=args.real) as dirname:
        folder=Path(dirname)
        out=synthetic(folder,args.real)
        if args.validate:
            from . import validate
            validate.run(folder,out)
            from . import paper_tables
            tables=paper_tables.create(out)
            if [len(t.splitlines()) for t in tables]!=[5,5,8]:
                raise ValueError("manuscript table shapes")
        print("Synthetic pipeline verified",len(list(out.glob("*.csv"))),"tables")
