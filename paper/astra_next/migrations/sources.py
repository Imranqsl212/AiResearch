"""Pin both real upstream function bodies, adjacent Python files and license notices."""
import argparse
import ast
from functools import lru_cache
import json
from pathlib import Path, PurePosixPath
import warnings

from ..record import check,create,digest,dump
from ..trees.acquire import read
from ..upstream.splice import signature, span

HERE = Path(__file__).resolve().parent
UIDS = ("M01","M02","M03","M04")
SOURCES = HERE/"snapshots.json"


@lru_cache(maxsize=1)
def records():
    rows = json.loads((HERE/"spec.json").read_bytes())
    check(tuple(r["id"] for r in rows)==UIDS and len({r["repo"].lower().split("/")[0] for r in rows})==4,
          "distinct projects")
    return {r["id"]:r for r in rows}


def parse(text):
    # Rich v5 used a backslash before a bracket. Preserve the exact historical source.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=SyntaxWarning, message=".*escape sequence.*")
        return ast.parse(text)


def function(raw, entry):
    matches = [n for n in parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==entry]
    check(len(matches)==1, "expected a single definition of "+entry)
    return matches[0]


def get_context(uid, raw):
    if uid=="M01":
        check(b"import unicodedata\n" in raw and b"import re\n" in raw, "Django imports")
        return "import re\nimport unicodedata\n\n\n"
    if uid=="M04":
        check(b"import math\n" in raw and b"    _text_type = str\n" in raw and
              b"    _binary_type = bytes\n" in raw, "tabulate Python 3 bindings")
        aux = span(raw,function(raw,"_isconvertible"))[1].decode()
        return "import math\n\n_text_type = str\n_binary_type = bytes\n\n\n"+aux+"\n\n"
    return ""


def derive(bucket, download=False):
    info = {}
    for uid,r in records().items():
        path = r["path"]
        root = PurePosixPath(path).parent
        for side,source in enumerate(r["versions"]):
            pin = dict(source,path=path,license_path=r["license"])
            hashes,files = read(bucket, r["repo"], pin, download)
            license_bytes = files[r["license"]]
            check((HERE/"notices"/(uid+".txt")).read_bytes()==license_bytes.rstrip(b"\r\n")+b"\n",
                  "license text changed")
            raw = files[path]
            node = function(raw,r["entry"])
            decorators = [ast.unparse(d) for d in node.decorator_list]
            check(decorators==(["keep_lazy_text"] if uid=="M01" else []),"unexpected decorator")
            body = span(raw,node)[1]
            check(2<=len(body.splitlines())<=32,"unexpected source length")
            selected = [k for k in sorted(files) if k.endswith(".py") and k!=path and
                        PurePosixPath(k).parent==root and not PurePosixPath(k).name.startswith("test")]
            info[uid+"-"+str(side)] = dict(
                body=body.decode(), lines=[node.lineno,node.end_lineno], decorators=decorators,
                context=get_context(uid,raw), body_sha256=digest(body),
                all_files=len(hashes), tree=sorted([path,*selected[:4]]),
                tree_sha256=digest("".join(f"{hashes[f]}  {f}\n" for f in sorted(hashes))))
    return info


@lru_cache(maxsize=1)
def snapshots():
    data = json.loads(SOURCES.read_bytes())
    check(set(data)=={u+"-"+j for u in UIDS for j in "01"},"eight checkouts")
    for uid,r in records().items():
        pair = [data[uid+"-"+j] for j in "01"]
        check(pair[0]["body"]!=pair[1]["body"] and pair[0]["context"]==pair[1]["context"],
              "unmatched dependencies")
        check(pair[0]["tree_sha256"]!=pair[1]["tree_sha256"],"identical revisions")
        for j,item in enumerate(pair):
            node = function(item["body"],r["entry"])
            check(node.lineno==1 and node.end_lineno==len(item["body"].splitlines()) and
                  node.end_lineno==item["lines"][1]-item["lines"][0]+1 and not node.decorator_list and
                  digest(item["body"])==item["body_sha256"],"body span "+uid)
            text = (HERE/"notices"/(uid+".txt")).read_bytes()
            check(digest(text+(b"\n" if uid=="M03" else b""))==r["versions"][j]["license_sha256"],
                  "notice hash "+uid)
            check(signature(node)==signature(function(pair[0]["body"],r["entry"])),"parameter shape")
            check(r["path"] in item["tree"], "missing file from excerpt")
    return data


def file(uid,start):
    d = snapshots()[uid+"-"+str(start)]
    return d["context"]+d["body"]


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache",type=Path)
    cli.add_argument("--download",action="store_true")
    cli.add_argument("--create",action="store_true")
    opt = cli.parse_args()
    check(opt.cache or not (opt.download or opt.create),"provide a separate cache")
    if opt.cache:
        opt.cache.mkdir(parents=True,exist_ok=True)
        data = derive(opt.cache,opt.download)
        if opt.create:
            create(SOURCES,json.dumps(data,indent=2,sort_keys=True)+"\n")
        check(dump(snapshots())==dump(data),"upstream source drift")
    for key,detail in sorted(snapshots().items()):
        print(key,detail["lines"],detail["all_files"],detail["tree_sha256"][:12])
