"""Generate a private follow-up notebook locally. Never submit or start a job."""
import argparse
import base64
import lzma
from pathlib import Path
import json
import re
from .. import design as D
from ..guard import check
from ..transport import encode,sha
from ..kaggle import pack, worker, audit
from ..preflight import texts
from . import panels, gpu

HERE=Path(__file__).resolve().parent
GROUPS = {"seven":["a7","c7"], "large":["a14","c14"],"small":["a15","a05","c05","gr2"],
          "repeat":["q","g","s"],"other":["m7","gr8"],"cross":["mn","p4"]}
SIZES = {"extended":20848,"new":16320}
REJECT = re.compile(r"(?i)/users/|/home/|/var/folders/|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|"
                    r"api[_-]?key|private key|authorization:|password=(?!'')|file://")


def assignments(kind):
    check(kind in SIZES,"kind")
    if kind=="extended":
        for job in D.schedule():
            if job.family=="q" and job.stage not in D.REPEATS:
                x=job.item
                yield x.uid,[x.message,x.labels,True,*D.settings(job.stage)]
    for name in ("aid","order","format"):
        rows=sorted(panels.panel(name),key=lambda x:D.rank("followup",x["case"],x["uid"]))
        for r in rows:
            yield r["uid"],[r["text"],r["labels"],r["constrained"],20261220,0,24]


def catalog():
    return {m["family"]:m for m in json.loads((HERE/"models.json").read_bytes())}


def manifest(group,seconds=29400,offsets=None,profiles=None):
    group_models=GROUPS[group]
    names=profiles or group_models
    check(0<seconds<=30000 and set(names)<=set(group_models) and len(set(names))==len(names),"budget")
    kind="new" if group=="repeat" else "extended"
    indices,rows=zip(*assignments(kind))
    check(len(set(indices))==len(indices)==SIZES[kind],"count")
    check(len({sha(encode(r)) for r in rows})==len(rows),"duplicate request")
    for r in rows:
        gpu.body("test",r)
        check(not REJECT.search(r[0]),"personal content")
    offsets=offsets or dict.fromkeys(names,0)
    check(set(offsets)==set(names) and all(0<=v<len(rows) for v in offsets.values()),"bounds")
    models=catalog()
    return dict(group=group,kind=kind,assets=[models[k] for k in names],inputs=rows,
                index=sha(encode(indices)),engine=pack.ENGINE,binary=audit.ENGINE,
                seconds=seconds,offsets=offsets,preflight=list(texts()))


def runtime():
    base=Path(worker.__file__).read_text()
    defs=base.split("def check_jobs(")[0].replace("All three model manifests","Model manifests")
    record="def record("+base.split("def record(")[1].split("def measure(")[0]
    code=Path(gpu.__file__).read_text().split("class Node(")[1]
    return defs+record+"class Node("+code


def save(path,user,code,config,slug,accelerator="NvidiaTeslaT4"):
    check(re.fullmatch(r"[a-z0-9-]{3,44}",slug) and re.fullmatch(r"[a-z0-9_-]{2,48}",user),"names")
    book=pack.notebook({},code)
    raw=encode(config)
    compressed=base64.b64encode(lzma.compress(raw,preset=3)).decode("ascii")
    book["cells"][1]["source"]=["import base64, lzma, hashlib, json\n",
        "raw=lzma.decompress(base64.b64decode(\n",
        *["    '"+compressed[i:i+160]+"'\n" for i in range(0,len(compressed),160)],
        "))\nif hashlib.sha256(raw).hexdigest()!='"+sha(raw)+"': raise ValueError('assignments')\n",
        "study=json.loads(raw)\ndel raw\n"]
    book["cells"][0]["source"]=["# Choosing Python defaults\n\n",
        "A separate follow-up using open model files and unscored prompts about Python libraries. ",
        "Only the compressed assignment data and inference code are needed. ",
        "No answers from earlier studies or scoring keys are included. Check existing launches before rerunning."]
    scope={"__name__":"test_notebook","__package__":None}
    for c in book["cells"][1:3]:
        code=compile("".join(c["source"]),"notebook","exec")
        if c["id"]=="data" or accelerator.startswith("Nvidia"):
            exec(code,scope)
    check(encode(scope["study"])==encode(config),"round trip")
    meta=dict(id=user+"/"+slug,title=slug.replace("-"," ").title(),code_file="run.ipynb",
              language="python",kernel_type="notebook",is_private=True,
              enable_gpu=accelerator.startswith("Nvidia"),enable_tpu=accelerator.startswith("Tpu"),
              machine_shape=accelerator,enable_internet=True,dataset_sources=[],
              kernel_sources=[],competition_sources=[],model_sources=[])
    path.mkdir(parents=True,exist_ok=False)
    print(meta["id"],"study",sha(encode(config)))
    for name,data in (("run.ipynb",book),("kernel-metadata.json",meta)):
        raw=encode(data)+b"\n"
        check(b"/users/" not in raw.lower() and b"/private/tmp" not in raw,"path")
        (path/name).write_bytes(raw)
        print(name,len(raw),sha(raw))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("path",type=Path)
    p.add_argument("group",choices=GROUPS)
    p.add_argument("--user",required=True)
    p.add_argument("--seconds",type=int,default=29400)
    p.add_argument("--offsets",type=json.loads)
    p.add_argument("--suffix",default="b31d")
    a=p.parse_args()
    spec=manifest(a.group,a.seconds,a.offsets,list(a.offsets) if a.offsets else None)
    print(len(spec["inputs"]),"per model",spec["offsets"],spec["index"])
    save(a.path,a.user,runtime(),spec,"python-choices-"+a.group+"-"+a.suffix)
