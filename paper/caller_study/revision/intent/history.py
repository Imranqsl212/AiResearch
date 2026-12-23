"""Check project reuse with normalized names, namespace owners and dependency components."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from .run_clients import DEPS,verify
from .panel import ROOT,cases,canonical
from .score import LINKED
from .stats import check,save

def normalize(name):
    return re.sub(r"[-_.]+","-",name.casefold())

def tables(roster,dest):
    """Record identifiers, no source text or private checkout paths."""
    work=ROOT.parents[2]/"astra_next"
    def stamps(what,fn,names):
        return dict(source=what,sha256=sha256(fn.read_bytes()).hexdigest(),public_names=names)
    pool=[]
    for title,name in (("release_defaults","frame.tsv"),("release_expansion","additional.tsv")):
        path=work/title/name
        pool.append(stamps(title,path,[v for line in path.read_text().splitlines() for v in line.split()[1:]]))
    path=ROOT.parent/"extension/PROTOCOL.md"
    pool.append(stamps("first_14",path,re.findall(r"^\| ([\w.-]+/[\w.-]+) \|",path.read_text(),re.M)))
    with roster.open() as f:
        pool.append(stamps("fixed_700",roster,[row["repo"] for row in csv.DictReader(f)]))
    path=work/"upstream/cases.json"
    pool.append(stamps("upstream",path,[x["source"].split("github.com/")[1].split("/blob/")[0]
                                        for x in json.loads(path.read_bytes())]))
    path=work/"migrations/spec.json"
    pool.append(stamps("migrations",path,[x["repo"] for x in json.loads(path.read_bytes())]))
    (dest/"public_frames.json").write_text(canonical(pool)+"\n")
    validate(dest,dest)

def verify_list(roots,packages):
    names={normalize(x) for g in roots[:2] for x in g["public_names"]}
    repos={q.casefold() for g in roots[2:] for q in g["public_names"]}
    check(len(names)==240 and len(roots[2]["public_names"])==14 and len(roots[3]["public_names"])==700,
          "frame counts")
    check(all(re.fullmatch(r"[\w.-]+/[\w.-]+",r) for r in repos),"project names")
    all_cases=cases()
    owner={}
    dependencies={}
    intersect=set()
    report=[]
    for pid,c in all_cases.items():
        meta=packages[c.package]
        repo="xolox/python-humanfriendly" if c.package=="humanfriendly" else meta["repositories"][0].casefold()
        check(normalize(c.package) not in names and repo not in repos,"reused project")
        owner[pid]=repo.split("/")[0]
        uses=set(DEPS.get(pid,[]))
        check(uses<=set(packages),"unknown package")
        dependencies[pid]=uses|{c.package}
        overlap={x for x in uses if normalize(x) in names}
        intersect|=overlap
        report.append(dict(project=pid,target=c.package,owner=owner[pid],repo=repo,
                      support=" ".join(sorted(uses)),earlier_support=" ".join(sorted(overlap)),
                      earlier_repo_with_owner=int(any(y.startswith(owner[pid]+"/") for y in repos))))
    check(len(set(owner.values()))==30 and len(intersect)==2,"support overlap or owners")
    edges={pid:{p for p in all_cases if owner[pid]==owner[p] or dependencies[p]&dependencies[pid]}
           for pid in all_cases}
    blocks=[]
    for pid in all_cases:
        component={pid}
        while True:
            following=set().union(*(edges[r] for r in component))
            if component==following:
                break
            component=following
        if min(component)==pid:
            blocks.append(tuple(sorted(component)))
    check(tuple(blocks)==LINKED,"dependency components")
    for row in report:
        row["linked_to"]=" ".join(p for b in blocks if row["project"] in b for p in b if p!=row["project"])
    return report

def validate(panel,out):
    earlier=json.loads((panel/"public_frames.json").read_bytes())
    report=verify_list(earlier,verify())
    with (panel/"eligibility.csv").open() as f:
        for a,b in zip(report,csv.DictReader(f),strict=True):
            check((a["project"],a["target"],a["repo"])==(b["project"],b["package"],b["repo"].casefold()),
                  "roster mismatch")
    save(out/"reuse.csv",report)
    print("Prior targets 0, owners",len({r["owner"] for r in report}),"components",len(LINKED),
          "same namespace as an earlier repository",sum(r["earlier_repo_with_owner"] for r in report))

if __name__=="__main__":
    import sys
    tables(*map(Path,sys.argv[1:]))
