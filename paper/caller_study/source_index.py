"""Trace the two values in each release message to both original source archives.

No package is imported. Only the requested module and one documentation example
are read from each checked tarball, without extracting files to the file system.
The optional source replay and the ordinary offline consistency check are separate.
"""
from __future__ import annotations
from argparse import ArgumentParser
import ast
import csv
import json
from pathlib import Path
import tarfile

from .design import HERE, OLD, projects, releases
from .execute import CACHE
from .guard import check
from .paired_check import parse
from .transport import file_hash, sha

INDEX = HERE/"records/source_index.json"
SIDES = ("old","new")


def declarations():
    sites = projects()
    with (OLD/"distribution/archives.csv").open(encoding="utf-8", newline="") as stream:
        archives = {(r["case"], r["base"]):r for r in csv.DictReader(stream)}
    check(len(archives)==120, "two source archives per site")
    expected = {}
    for x in releases():
        site = x.meta["case"]
        info = sites[site]
        active,arm,_,modes,shown = parse(x.message, info["parameter"])
        check(arm==x.arm,"message type")
        for side, base in enumerate(SIDES):
            a = archives[site,base]
            label = "AB"[side ^ x.meta["flip"]]
            literal = modes[label]
            check((label==active)==(base==info["base"]) and (literal==shown)==(base==info["shown"]),
                  "installed or displayed value")
            check(a["package"]==x.name and info[base+"_version"]==a["version"], "release identity")
            row = dict(case=site,package=x.name,base=base,version=a["version"],
                       function=info["function"],parameter=info["parameter"],value=literal,
                       archive=a["sha256"],module=a["member"],module_sha256=a["module_sha256"])
            check(expected.setdefault((site,base),row)==row,"inconsistent default across prompts")
    check(len(expected)==len(archives),"missing release prompts")
    return [expected[site,base] for site in sorted(sites) for base in SIDES]


def locate(module, entry):
    """Resolve the exact direct child path without accepting an unrelated name."""
    scope = ast.parse(module)
    for name in entry["function"].split("."):
        candidates = [n for n in scope.body
                      if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name==name]
        check(len(candidates)==1,"missing or ambiguous declaration "+entry["module"]+" "+name)
        scope, = candidates
    args = scope.args
    parameters = {a.arg:v for a,v in zip(reversed(args.posonlyargs+args.args),reversed(args.defaults))}
    parameters.update({a.arg:v for a,v in zip(args.kwonlyargs,args.kw_defaults,strict=True)})
    value = parameters[entry["parameter"]]
    actual,wanted = ast.literal_eval(value),ast.literal_eval(entry["value"])
    check(type(actual) is type(wanted) and repr(actual)==repr(wanted),
          "source and menu differ "+entry["case"]+" "+entry["base"])
    return dict(declaration_line=scope.lineno,default_line=value.lineno,literal_type=type(actual).__name__)


def member(bundle, name):
    entries = [i for i in bundle if i.name==name]
    check(len(entries)==1 and entries[0].isfile() and entries[0].size<=8*1024**2, "source member")
    with bundle.extractfile(entries[0]) as src:
        data = src.read()
    check(len(data)==entries[0].size, "incomplete member")
    return data


def read_archive(entry, roots):
    wanted = entry["archive"]+".tar.gz"
    path = next((root/wanted for root in roots if (root/wanted).is_file()),None)
    check(path and file_hash(path)==entry["archive"], "supply the pinned archive "+wanted)
    with tarfile.open(path, "r:gz") as tar:
        module = member(tar, entry["module"])
        check(sha(module)==entry["module_sha256"], "module hash")
        result = dict(entry, **locate(module,entry))
        if entry["case"]=="R031" and entry["base"]=="new":
            # One illustrative manual observation. No estimate of documentation accuracy.
            name = "peewee-3.18.3/docs/peewee/api.rst"
            text = member(tar,name)
            matches = [i for i,line in enumerate(text.decode("utf-8").splitlines(),1)
                       if line.strip()==".. py:method:: dependencies([search_nullable=False])"]
            check(len(matches)==1, "unexpected API reference")
            result["manual_example"] = dict(member=name,sha256=sha(text),line=matches[0],
                                            documented_search_nullable=False)
    return result


def validate():
    data = json.loads(INDEX.read_bytes())
    for entry, record in zip(declarations(),data,strict=True):
        check(all(record[k]==v for k,v in entry.items()), "declaration provenance")
        check(0 < record["declaration_line"] <= record["default_line"] and
              record["literal_type"]==type(ast.literal_eval(entry["value"])).__name__, "literal location")
    example, = [r for r in data if "manual_example" in r]
    doc = example["manual_example"]
    check(example["case"]=="R031" and example["version"]=="3.18.3" and
          example["default_line"]==6977 and example["value"]=="True" and
          doc["line"]==4799 and doc["documented_search_nullable"] is False, "Peewee provenance")
    return data


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("record","replay","check"))
    cli.add_argument("--cache",nargs="+",type=Path,default=CACHE)
    args = cli.parse_args()
    if args.action!="check":
        import os
        os.nice(15)
        rows = [read_archive(entry,args.cache) for entry in declarations()]
        if args.action=="record":
            with INDEX.open("x",encoding="utf-8") as stream:
                json.dump(rows,stream,ensure_ascii=False,indent=2,sort_keys=True)
                stream.write("\n")
        check(rows==validate(), "source index changed")
        print("Read",len(rows),"original archive members and one API documentation example.")
    else:
        print("Verified",len(validate()),"recorded declaration identities against 600 messages.")


if __name__=="__main__":
    main()
