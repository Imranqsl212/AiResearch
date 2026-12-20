"""Check public manifest metadata or emit a plan. No pull, daemon or response access."""
import argparse
import csv
import json
from pathlib import Path
import sys

from .design import HERE, OLD, cases, schedule, settings
from .guard import check
from .transport import FAMILIES, MANIFESTS, WEIGHTS, PRIVATE, sha, encode, payload

SPECS = HERE/"artifacts.json"


def specs():
    records = []
    for f,model in FAMILIES.items():
        name,tag = model.split(":")
        path = PRIVATE/"models/manifests/registry.ollama.ai/library"/name/tag
        raw = path.read_bytes()
        check(sha(raw)==MANIFESTS[f],"manifest changed")
        record = json.loads(raw)
        items = [record["config"],*record["layers"]]
        layers = {item["mediaType"].rsplit(".",1)[-1]:dict(bytes=item["size"],digest=item["digest"])
                  for item in items}
        check(len(layers)==len(items),"ambiguous layer")
        check(layers["model"]["digest"]=="sha256:"+WEIGHTS[f],"unexpected model")
        records.append(dict(family=f,tag=model,registry="https://registry.ollama.ai/v2/library/"+name,
                  manifest_path="manifests/"+tag,manifest=MANIFESTS[f],layers=layers))
    return json.dumps(records,sort_keys=True,indent=2)+"\n"


def verify_assets():
    models = json.loads(SPECS.read_bytes())
    check(len(models)==3,"profiles")
    for m in models:
        f = m["family"]
        check(m["tag"]==FAMILIES[f] and m["manifest"]==MANIFESTS[f] and
              m["layers"]["model"]["digest"]=="sha256:"+WEIGHTS[f],"model catalogue drift")
    from paper.astra_tse.replay.plan import CASES
    inputs = {r["id"]:r for r in json.loads(CASES.read_bytes())}
    names = {key.split("-")[0] for key in cases()}
    with (OLD/"distribution/archives.csv").open(encoding="utf-8",newline="") as f:
        archives = [r for r in csv.DictReader(f) if r["case"] in names]
    check(len(archives)==14,"release provenance")
    for row in archives:
        original = inputs[row["case"]][row["base"]]
        check(row["sha256"]==original["sha256"] and row["version"]==original["version"]
              and row["url"].startswith("https://files.pythonhosted.org/"),"source registry drift")
    return models,archives


def export_ledger_inputs(family=None,stage=None):
    for i,j in enumerate(schedule(),1):
        if (family is None or j.family==family) and (stage is None or j.stage==stage):
            request = payload(FAMILIES[j.family],j.item.message,j.item.labels,*settings(j.stage))
            sys.stdout.buffer.write(encode(dict(sequence=i,key=j.key,manifest=MANIFESTS[j.family],
                                                request=request))+b"\n")


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("save","check","export","sources"))
    cli.add_argument("--stage")
    cli.add_argument("--family",choices=list(FAMILIES))
    opts = cli.parse_args()
    if opts.action=="save":
        with SPECS.open("x",encoding="utf-8") as f:
            f.write(specs())
    if opts.action=="export":
        from .design import STAGES
        from .lock import verify
        verify()
        check(not opts.stage or opts.stage in STAGES,"unknown stage")
        export_ledger_inputs(opts.family,opts.stage)
    else:
        models,archives = verify_assets()
        if opts.action=="sources":
            for r in archives:
                print(r["sha256"],r["url"])
        else:
            print(len(models),"model specifications,",len(archives),"release hashes")
