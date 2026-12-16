"""Demonstrate exclusions on previously studied pairs. This program never draws."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path

from .draw import FIELDS,csv_bytes,digest,require,screen

HERE = Path(__file__).resolve().parent


def review():
    source = (HERE.parent/"lineage"/"report.json").read_bytes()
    index = json.loads(source)
    rows = []
    links = defaultdict(set)
    for i,definitions in enumerate(index["duplicates"]["files"]):
        for id_ in definitions:
            links[id_.split(".")[0]].add("program-"+str(i))
    root_id = lambda name: "root-"+digest(name.encode("ascii"))[:24]
    accounts = set()
    for t,v in sorted(index["tasks"].items()):
        path = v["repository"]
        account = path.split("/")[1] if path.startswith("github.com/") else "sqlite-project"
        accounts.add(account)
        origin = digest(json.dumps([t,v],sort_keys=True,separators=(",",":")).encode())
        rows.append((t.lower(),account,root_id(path)," ".join(sorted(links[t])),"",
                     "prior","used-in-development",origin))
    raw = csv_bytes(FIELDS,rows)
    a = screen(raw)
    require(not a["pools"] and len(rows)==64,"prior study is ineligible")
    require(len(accounts)==len(a["components"])==28 and len(index["projects"])==29,
            "source map changed")
    return {"basis_sha256":digest(source),"encoding_sha256":digest(raw),
            "task_pairs":len(rows),"project_roots":len(index["projects"]),
            "source_groups_before_manual_linkage":len(a["components"]),
            "eligible_pair_count":len(a["inverse_probabilities"]),
            "prior_by_prefix":dict(Counter(r[0][0] for r in rows)),
            "source_groups":a["components"]}


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    s = json.dumps(review(),indent=2,sort_keys=True)+"\n"
    path = HERE/"prior.json"
    if p.parse_args().write:
        path.write_text(s)
    require(path.read_text()==s,"prior census")
    print("Rehearsal excludes all 64 development pairs.")
