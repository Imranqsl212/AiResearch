"""Optional check of recorded test locations from source tokens, without an AST walk."""
from argparse import ArgumentParser
import ast
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile
import token
import tokenize
import warnings

HERE = Path(__file__).resolve().parent
SKIP = {token.ENCODING,token.NEWLINE,token.NL,token.INDENT,token.DEDENT,token.COMMENT}


def require(condition,msg):
    if not condition:
        raise ValueError(msg)


def typed(expr):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",category=SyntaxWarning)
            obj = ast.literal_eval(expr)
    except (ValueError,SyntaxError,TypeError):
        return None
    if type(obj) not in (bool,int,float,str,type(None)):
        return None
    return type(obj),obj


def locate(data,rel,site):
    """Match an independent token stream to the recorded UTF-8 byte offsets."""
    codec,_ = tokenize.detect_encoding(BytesIO(data).readline)
    lines = data.decode(codec).split("\n")
    def coord(pt):
        row,col = pt
        return row,len(lines[row-1][:col].encode("utf-8"))
    seq = [t for t in tokenize.tokenize(BytesIO(data).readline) if t.type not in SKIP]
    text = [t.string for t in seq]
    choices = {typed(site[k]["default"]):k for k in ("old","new")}
    result = {}
    stack = []
    for i,t in enumerate(seq):
        sym = text[i]
        if sym in ("(","[","{"):
            stack.append(i)
        elif sym in (")","]","}"):
            stack.pop()
        elif (sym==rel["keyword"] and t.type==token.NAME and stack and text[i+1]=="="
              and text[i-1] in ("(",",") and text[stack[-1]]=="("):
            p = stack[-1]
            if p==0 or text[p-1]!=rel["terminal"] or (p>=2 and text[p-2] in ("def","class")):
                continue
            level = 0
            for j in range(i+2,len(seq)):
                sub = text[j]
                if not level and sub in (",",")"):
                    break
                if sub in ("(","[","{"):
                    level += 1
                if sub in (")","]","}"):
                    level -= 1
            value = typed(" ".join(text[i+2:j]))
            at = coord(t.start)
            require(at not in result,"duplicate keyword address")
            result[at] = (choices.get(value,"other"),coord(seq[p-1].end))
    return result


def run(caches,start=1,end=60):
    raw = [json.loads(b) for b in (HERE/"locations.jsonl").read_bytes().splitlines()]
    with (HERE.parent/"distribution"/"archives.csv").open(encoding="utf-8",newline="") as f:
        links = {(r["case"],r["base"]):r for r in csv.DictReader(f)}
    root = HERE.parents[1]/"astra_next"/"release_expansion"
    sites = {s["id"]:s for s in json.loads((root/"cases.json").read_bytes())}
    counted = Counter()
    for record in raw[2*(start-1):2*end]:
        wanted = {r["member"]:r for r in record["records"]}
        if not wanted:
            continue
        data = links[record["case"],record["side"]]
        code = data["sha256"]
        site = sites[record["case"]]
        require(code==record["archive"] and data["package"]==site["project"]==record["project"],"release")
        name = site["function"].removesuffix(".__init__").split(".")[-1]
        require(name==record["terminal"] and site["parameter"]==record["keyword"],"selected name")
        path = next(p/(code+".tar.gz") for p in caches if (p/(code+".tar.gz")).is_file())
        require(path.stat().st_size==int(data["bytes"])<=4*2**20,"size")
        require(sha256(path.read_bytes()).hexdigest()==code,"catalogue digest")
        with tarfile.open(path,"r:gz") as archive:
            for member,v in wanted.items():
                f = archive.getmember(member)
                require(f.isfile() and f.size<=2*2**20,"test type")
                body = archive.extractfile(f).read()
                require(sha256(body).hexdigest()==v["sha256"],"member digest")
                got = locate(body,record,site)
                expect = {tuple(row["keyword"][:2]):(row["choice"],tuple(row["function"][2:]))
                          for row in v["calls"]}
                require(len(expect)==len(v["calls"]) and got==expect,
                        member+" unpaired tokens "+str(set(got.items())^set(expect.items()))[:300])
                counted["files"] += 1
                counted["calls"] += len(got)
    return counted


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("cache",nargs="+",type=Path)
    cli.add_argument("--first",type=int,default=1)
    cli.add_argument("--last",type=int,default=60)
    arg = cli.parse_args()
    require(sys.version_info[:2]==(3,11) and 1<=arg.first<=arg.last<=60,"run under CPython 3.11")
    print("Recorded names, literal categories and positions agree",dict(run(arg.cache,arg.first,arg.last)))
