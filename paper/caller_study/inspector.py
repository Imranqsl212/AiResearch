"""Build a standalone, local message inspector from the release decisions and measured calls."""
import argparse
import json
from . import design as D,replication as R,impact
from .endpoints import reply,release_call
from .execute import panels,validated_calls
from .guard import check
from .ledger import ARCHIVE,audit
from .paired_check import parse
from .transport import PRIVATE,sha

ROOT = D.HERE/"manuscript"
OUT = D.HERE/"output"/"inspect.html"
OLD = {"pickrelease_t":"Qwen3 4B","pickrelease_m":"Ministral 3B"}
NEW = {"s":"SmolLM2 360M","g":"Granite 4.0 350M","q":"Qwen2.5-Coder 1.5B"}


def evidence(preview=False):
    prior = {}
    for tag in OLD:
        _,data = R.anchor(tag)
        prior[tag] = {item.uid:choice or "Invalid" for item,choice in data}
    calls = {"Earlier inputs":panels(impact.earlier())}
    models = {}
    if not preview:
        calls = {"New inputs":panels(validated_calls()[1]),**calls}
        for tag in NEW:
            models[tag] = {}
        for job,a,b in audit(ARCHIVE):
            if job.stage=="release":
                k = reply(job.item,b["result"])
                models[job.family][job.item.uid] = k or ("Lost" if b["result"] is None else "Invalid")
    rows = {**models,**prior}
    names = [{ "id":tag,"name":NEW[tag] if tag in NEW else OLD[tag],"era":"Earlier" if tag in OLD else "New"}
             for tag in rows]
    sites = {}
    for item in D.releases():
        m = item.meta
        cid,flip = m["case"],str(m["flip"])
        info = D.projects()[cid]
        p = info["parameter"]
        active,arm,target,settings,seen = parse(item.message,p)
        check(arm==item.arm and target==D.release_target(m),"inconsistent message")
        direction = cid+"-"+info["base"]
        key = info["base"]+"_version"
        site = sites.setdefault(cid,dict(project=item.name,version=info[key],parameter=p,
                    function=info["function"],shown=seen,installed=settings[active],maps={}))
        current = site["maps"].setdefault(flip,dict(labels=settings,arms={}))
        choices = [r.get(item.uid,"Not run") for r in rows.values()]
        cost = {}
        if direction in calls["Earlier inputs"] and arm in {"high","low"}:
            for panel,table in calls.items():
                by_label = {k:release_call(item,k,table)["model"] for k in settings}
                cost[panel] = {k:100*v/40 for k,v in by_label.items()}
        check(arm not in current["arms"],"repeated arm")
        current["arms"][arm] = dict(prompt=item.message,ref=item.uid,letters=choices,loss=cost,
                        cards=info[arm] if arm in {"high","low"} else ("?"*10 if arm=="mask" else info["neutral"]),
                        target=target)
    check(len(sites)==60 and all(len(x["maps"])==2 for x in sites.values()),"inspector coverage")
    for site in sites.values():
        for m in site["maps"].values():
            a = m["arms"]
            check(len(a)==5 and a["high"]["target"]!=a["low"]["target"],"counterfactual pair")
            for trial in a.values():
                check("Cards: "+trial["cards"]+"." in trial["prompt"],"deck identity")
    return dict(models=names,sites=sites)


def build(preview=False):
    raw = json.dumps(evidence(preview),ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")
    template = (ROOT/"inspect.html").read_text()
    check(template.count("{{DATA}}")==1,"inspector template")
    return template.replace("{{DATA}}",raw).encode()


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview",action="store_true",help="local QA with archive only")
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    path = PRIVATE/"preview.html" if args.preview else OUT
    data = build(args.preview)
    if args.write:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    check(path.read_bytes()==data,"inspector changed")
    print(path.name,len(data),sha(data))
