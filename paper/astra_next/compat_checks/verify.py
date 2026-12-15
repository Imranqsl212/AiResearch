"""Offline holdout audit and optional read-only source overlap screen."""
from argparse import ArgumentParser
import ast
from collections import Counter
from doctest import DocTestParser
from hashlib import sha256
import json
from pathlib import Path
import sys
import tarfile
import warnings

if __package__:
    from .rules import RULES, FAMILIES
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from rules import RULES, FAMILIES

HERE = Path(__file__).resolve().parent
SEPARATE = {"M01": 14, "M02": 16, "M03": 18, "M04": 12}
EXCLUDED = {
    "M01": {"__Blue--Moon--__"},
    "M02": {"isilon onefs"},
    "M03": {"foo[bar]"},
    "M04": {"7,125.50","123.45","123","spam","123e45678","inf","1,234.56","1,234,578.0"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def labels(data):
    """Reject implicit coercion and repeated strings even under distinct flags."""
    require(set(data)==set(RULES), "project census")
    seen = set()
    totals = {}
    for uid, rows in data.items():
        require(len(rows)==24, "row census "+uid)
        require({x["origin"] for x in rows}==FAMILIES[uid], "coverage "+uid)
        flags = Counter()
        for index, x in enumerate(rows):
            label = f"{uid} call {index+1}"
            require(set(x)=={"args","kwargs","outputs","origin"}, "fields "+label)
            args, kw, outputs = x["args"], x["kwargs"], x["outputs"]
            require(type(args) is list and len(args)==1 and type(args[0]) is str,
                    "input domain "+label)
            s = args[0]
            require(s not in EXCLUDED[uid] and s not in seen, "reused call "+label)
            seen.add(s)
            require(type(kw) is dict and
                    (not kw or (uid=="M01" and set(kw)=={"allow_unicode"} and
                                type(kw["allow_unicode"]) is bool)), "options "+label)
            flags[kw.get("allow_unicode")] += 1
            kind = bool if uid=="M04" else str
            require(type(outputs) is list and len(outputs)==2 and
                    all(type(v) is kind for v in outputs), "output domain "+label)
            require(outputs==RULES[uid](s,**kw), "output disagreement "+label)
        if uid=="M01":
            require(flags=={None:12,True:6,False:6}, "Django options")
        n = sum(x["outputs"][0]!=x["outputs"][1] for x in rows)
        require(n==SEPARATE[uid], "separating calls "+uid)
        totals[uid] = (len(rows),n,len(rows)-n)
    return totals


def literals(tree):
    return {n.value for n in ast.walk(tree)
            if isinstance(n,ast.Constant) and type(n.value) is str}


def scan(folder, project, revision, rows):
    """Screen string literals, including direct examples in the target docstring."""
    inputs = {r["args"][0] for r in rows}
    files = {}
    target, test = project["path"], project["test"]
    span = None
    n_examples = 0
    with tarfile.open(folder/(revision+".tar.gz"), "r:gz") as archive:
        for entry in archive:
            if not entry.isfile() or not entry.name.endswith(".py"):
                continue
            prefix, path = entry.name.split("/",1)
            require(prefix.endswith("-"+revision), "wrong revision root")
            if not (path==target or path.startswith(("test/","tests/"))):
                continue
            require(path not in files and entry.size<16*1024*1024, "archive member")
            raw = archive.extractfile(entry).read()
            files[path] = digest(raw)
            with warnings.catch_warnings():
                # Older releases use some deprecated backslash spellings.
                warnings.simplefilter("ignore", SyntaxWarning)
                warnings.simplefilter("ignore", DeprecationWarning)
                tree = ast.parse(raw)
            observed = literals(tree)
            if path==target:
                node, = [x for x in tree.body if isinstance(x,ast.FunctionDef)
                         and x.name==project["entry"]]
                span = [node.lineno,node.end_lineno]
                examples = DocTestParser().get_examples(ast.get_docstring(node) or "")
                n_examples = len(examples)
                for eg in examples:
                    observed.update(literals(ast.parse(eg.source)))
            require(inputs.isdisjoint(observed),"literal overlaps with "+path)
    require(span and test in files, "missing source member")
    hashed = "".join(f"{files[f]}  {f}\n" for f in sorted(files)).encode()
    return dict(lines=span,module_sha256=files[target],test_sha256=files[test],
                paths=len(files),files_sha256=digest(hashed),
                doctest_expressions=n_examples,overlaps=0)


def verify(folder=None):
    raw = (HERE/"holdout.json").read_bytes()
    data = json.loads(raw)
    counts = labels(data)
    source = (HERE/"sources.json").read_bytes()
    require(digest(source)=="fd55a4c91f4af39931b50da6a5ef0fcac7ed6b6abd824734cf6a80daafe0068d",
            "source audit changed")
    record = json.loads(source)
    require(record["holdout_sha256"]==digest(raw), "fixture changed")
    projects = record["projects"]
    require(set(projects)==set(data),"incomplete source audit")
    paths = doctests = 0
    for uid,project in projects.items():
        entries = project["versions"]
        require(len(entries)==len({x["revision"] for x in entries})==2,"revisions")
        for x in entries:
            saved = x["audit"]
            paths += saved["paths"]
            doctests += saved["doctest_expressions"]
            require(saved["overlaps"]==0,"saved overlap "+uid)
            if folder is not None:
                require(scan(folder,project,x["revision"],data[uid])==saved,"changed "+x["tag"])
    require((paths,doctests)==(3747,12),"wrong source census")
    return counts


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--archives",type=Path,help="Directory containing eight REVISION.tar.gz files")
    opt = p.parse_args()
    for name,(total,diff,equal) in verify(opt.archives).items():
        print(name,total,"calls,",diff,"different,",equal,"shared outputs")
    print("Source screen", "recomputed" if opt.archives is not None else "saved counts only")
