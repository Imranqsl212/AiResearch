"""Extract bounded literal arguments from tests in the pinned source distributions."""
from __future__ import annotations
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import tarfile

from ..execute import CACHE, build_cases
from ..guard import check
from ..transport import encode,file_hash,sha

HERE = Path(__file__).resolve().parent
INPUTS = HERE/"arguments.json"
NAMES = {"R027":("msgpack","packb"),"R049":("simplejson","dumps")}


def imported(module,package,function):
    names = set()
    for node in module.body:
        if isinstance(node,ast.Import):
            for alias in node.names:
                if alias.name==package:
                    names.add((alias.asname or package)+"."+function)
        if isinstance(node,ast.ImportFrom) and node.module==package and node.level==0:
            for alias in node.names:
                if alias.name==function:
                    names.add(alias.asname or function)
    return names


def literal(arg):
    parts = tuple(ast.walk(arg))
    if len(parts)>80 or any(not isinstance(n,(ast.List,ast.Tuple,ast.Constant,ast.Load,ast.Dict,
                                             ast.UnaryOp,ast.USub,ast.UAdd)) for n in parts):
        return None
    if any(isinstance(n,ast.Constant) and type(n.value) not in
           (type(None),bool,int,float,str,bytes) for n in parts):
        return None
    try:
        v = ast.literal_eval(arg)
        text = repr(v)
        if len(text.encode("utf-8"))>128 or repr(ast.literal_eval(text))!=text:
            return None
    except (ValueError,TypeError,RecursionError,UnicodeError):
        return None
    return text


def extract(caches=CACHE):
    registry = build_cases()
    result = []
    for case,(package,method) in NAMES.items():
        data = registry[case]
        check(data["project"]==package,"project id")
        examples = defaultdict(list)
        for side in ("old","new"):
            tag = data[side]["sha256"]
            archive = next(root/(tag+".tar.gz") for root in caches if (root/(tag+".tar.gz")).is_file())
            check(file_hash(archive)==tag,"distribution hash")
            with tarfile.open(archive,"r:gz") as src:
                for file in src:
                    if not file.isfile() or not 0<file.size<=200000:
                        continue
                    name = Path(file.name)
                    if (not (name.name.startswith("test_") and name.suffix==".py") or
                        not set(name.parts[1:-1]).intersection({"test","tests"})):
                        continue
                    raw = src.extractfile(file).read()
                    tree = ast.parse(raw)
                    aliases = imported(tree,package,method)
                    if not aliases:
                        continue
                    for n in ast.walk(tree):
                        if not isinstance(n,ast.Call) or len(n.args)!=1 or n.keywords:
                            continue
                        if not isinstance(n.func,(ast.Name,ast.Attribute)) or ast.unparse(n.func) not in aliases:
                            continue
                        value = literal(n.args[0])
                        if value is not None:
                            examples[value].append(dict(side=side,archive=tag,file=file.name,
                                file_sha256=sha(raw),line=n.lineno,column=n.col_offset,callee=ast.unparse(n.func)))
        for probe,value in enumerate(sorted(examples,key=lambda v:sha(encode([package,v])))):
            result.append(dict(case=case,project=package,probe=probe,value=value,
                               sources=sorted(examples[value],key=encode)))
    return result


def stored():
    return json.loads(INPUTS.read_bytes())


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--cache",type=Path,nargs="+",default=CACHE)
    args = p.parse_args()
    selected = extract(args.cache)
    if args.write:
        with INPUTS.open("xb") as f:
            f.write(encode(selected)+b"\n")
    check(stored()==selected,"test sample changed")
    for project,_ in NAMES.values():
        rs = [r for r in selected if r["project"]==project]
        print(project,len(rs),"values from",sum(len(r["sources"]) for r in rs),"occurrences")
