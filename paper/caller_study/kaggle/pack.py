"""Build only a private Kaggle notebook and metadata. No network, scoring or upload."""
from __future__ import annotations

import argparse
import base64
from collections import Counter
import json
from pathlib import Path
import re
import zlib

from .. import design as D
from ..guard import check
from ..inventory import verify_assets
from ..lock import verify
from ..preflight import texts
from ..transport import encode, sha

HERE = Path(__file__).resolve().parent
TITLE = "Python Caller Replication 15384 F6A3"
SLUG = "python-caller-replication-15384-f6a3"
ENGINE = dict(version="0.35.0",size=1427765407,
              sha256="1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525")
SCHEDULE = "6c47797c8ccc834befc901635ecad81ed1b364b57cf4085ca617722b354b8358"


def roster(test_only=False):
    seal = verify(complete=True)
    models,_ = verify_assets()
    shell = dict(engine=ENGINE,assets=models,preflight=list(texts()),schedule=SCHEDULE,
                 lock=seal,settings={s:D.settings(s) for s in D.STAGES},
                 messages={},jobs=[])
    if test_only:
        return shell
    cells,plan = shell["messages"],shell["jobs"]
    addresses = []
    for j in D.schedule():
        x = j.item
        check(not re.search(r"(?i)/users/|/home/|/var/folders/|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|"
                            r"api[_-]?key|private key|authorization:|password=(?!'')|file://",x.message),
              "local or identifying content")
        entry = (x.message,x.labels)
        check(cells.setdefault(x.uid,entry)==entry,"id collision")
        plan.append((j.stage,j.part,j.family,x.uid))
        addresses.append(j.address())
    check(len(cells)==4528 and Counter(x[2] for x in plan)==dict.fromkeys(D.ABC,5128) and
          sha(encode(addresses))==SCHEDULE,"assignment drift")
    return shell


def notebook(data,runtime):
    raw = encode(data)
    blob = base64.b64encode(zlib.compress(raw,9)).decode("ascii")
    heading = ("# Choices about Python defaults\n\nIndependent Linux replication with three fixed model files. "
               "The compressed JSON contains only public model specifications, calibration messages and "
               "unscored assignments. Neither held-out outcomes nor scoring keys are needed to run the study. "
               "The local loopback service receives one message at a time per model. "
               "Each run writes its own ledger and status files. A completed test ID must never be reissued.")
    setup = ("import base64, zlib, hashlib, json\n"
             "raw = zlib.decompress(base64.b64decode(\n"+
             "".join("    '"+blob[k:k+100]+"'\n" for k in range(0,len(blob),100))+
             "))\nif hashlib.sha256(raw).hexdigest() != '"+sha(raw)+"':\n"
             "    raise ValueError('damaged assignment manifest')\n"
             "study = json.loads(raw)\ndel raw\n")
    def cell(kind,label,body):
        c = dict(cell_type=kind,id=label,metadata={},source=body.splitlines(True))
        if kind=="code":
            c.update(execution_count=None,outputs=[])
        return c
    return dict(nbformat=4,nbformat_minor=5,
        metadata=dict(kernelspec=dict(name="python3",display_name="Python 3",language="python"),
                      language_info=dict(name="python")),
        cells=[cell("markdown","protocol",heading),cell("code","data",setup),
               cell("code","runtime",runtime),cell("code","batch","run(study)\n")])


def write(folder,user,test_only=False,accelerator="NvidiaTeslaT4"):
    check(re.fullmatch("[a-zA-Z0-9_-]{2,48}",user),"username")
    data = roster(test_only)
    source = (HERE/"worker.py").read_text(encoding="utf-8")
    package = notebook(data,source)
    metadata = dict(id=user+"/"+SLUG,title=TITLE,code_file="run.ipynb",language="python",
                    kernel_type="notebook",is_private=True,enable_gpu=bool(accelerator),
                    enable_internet=True,dataset_sources=[],kernel_sources=[],
                    competition_sources=[],model_sources=[])
    if accelerator:
        metadata["machine_shape"]=accelerator
    folder.mkdir(parents=True,exist_ok=False)
    for name,content in [("run.ipynb",package),("kernel-metadata.json",metadata)]:
        blob = encode(content)+b"\n"
        check(b"/users/" not in blob.lower() and b"/private/tmp" not in blob,"private location")
        (folder/name).write_bytes(blob)
        print(name,len(blob),sha(blob))
    print("Assignment plan",len(data["jobs"]),sha(encode(data)))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--user",required=True)
    p.add_argument("--test-only",action="store_true")
    p.add_argument("--accelerator",choices=["NvidiaTeslaT4","NvidiaL4",""],default="NvidiaTeslaT4")
    a = p.parse_args()
    write(a.folder,a.user,a.test_only,a.accelerator)
