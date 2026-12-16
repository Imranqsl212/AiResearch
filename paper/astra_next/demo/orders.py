"""Build the local order-pair viewer from literal Edit and One messages."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path

from ..record import ROOT, RUNS, check, dump, finished

HERE = Path(__file__).resolve().parent
PAGE = HERE/"orders.html"


def data():
    projects = {x["id"]:x for x in json.loads((ROOT/"upstream/cases.json").read_bytes())}
    refs = json.loads((ROOT/"upstream/provenance.json").read_bytes())
    grades = json.loads(gzip.decompress((ROOT/"transfer/grades.json.gz").read_bytes()))["profiles"]
    prices = json.loads((ROOT/"mailbox_control/prices.json").read_bytes())
    out = {}
    for p in "tg":
        answers = {g["trial_id"]:g for g in grades[p]}
        messages = {}
        pairs = finished(RUNS/("transfer_"+p))[1]
        for r,e in pairs:
            m = r["meta"]
            if m["view"]!="confirmed" or m["mode"]=="pair":
                continue
            u,s,k = m["uid"],m["start"],m["producer"]
            labels = m["labels"]
            cell = messages.setdefault((u,s,k),dict(labels=labels))
            req = m["confirmation"]
            check(cell["labels"]==labels and ("\nClient confirmation: "+labels[req]+"\n") in r["prompt"],
                  "label or order")
            check(all("Mode "+labels[i]+": "+msg+"\n" in r["prompt"]
                      for i,msg in enumerate(projects[u]["contracts"])), "contract")
            gr = answers[r["trial_id"]]
            val = None if gr["joint"] is None else labels[gr["joint"]]
            if m["mode"]=="one":
                check(val==json.loads(e["response"])["answer"],"mode")
            q = m["mode"],int(s!=req)
            check(q not in cell and e["finish"]=="stop","bad order pair")
            cell[q] = dict(id=r["trial_id"],value=val,hash=e["response_sha256"],valid=gr["valid"])
        items = []
        for row in prices[p]["rows"]:
            u,s,k = row["context"]
            entry = messages[u,s,k]
            labels = entry["labels"]
            a = labels[s]
            b = labels[1-s]
            edit = [entry["edit",i] for i in (0,1)]
            one = [entry["one",i] for i in (0,1)]
            for i in (0,1):
                one[i]["deploy"] = one[i]["value"] if row["offered"] else a
            check([edit[0]["hash"]==edit[1]["hash"],one[0]["deploy"]!=a,one[1]["deploy"]!=b]==row["outcomes"],
                  "cost table")
            project = projects[u]
            info = dict(uid=u,key=f"{u}-{s}-{k}",name=project["project"],entry=project["entry"],
                        owner=refs[u]["repository"].split("/")[0].lower(),
                        rules=dict(zip(labels,project["contracts"],strict=True)),
                        start=a,other=b,producer=labels[k],edit=edit,one=one,offer=row["offered"])
            items.append(info)
        check(len(items)==len(messages)==40 and len({r["owner"] for r in items})==9, "missing project")
        out[p] = items
    return out


def render():
    body = (HERE/"orders.html.in").read_text()
    payload = dump(data()).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    check(body.count("@DATA@")==body.count("@CODE@")==1,"template")
    return body.replace("@CODE@",(HERE/"orders.js").read_text()).replace("@DATA@",payload)


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    page = render()
    if args.write:
        PAGE.write_text(page)
    check(PAGE.read_text()==page,"changed order viewer")
    print("80 matched contexts from 320 archived replies")
