"""Package the distinct AB prompt panel for teacher-forced logits."""
import argparse
from pathlib import Path
import json
from . import pack,probe
from ..guard import check

def prompts():
    ids,texts=set(),set()
    for uid,(text,labels,constrained,*_) in pack.assignments("extended"):
        if not uid.startswith(("R-","C-","order-","aid-")) or labels!="AB" or not constrained:
            continue
        check(not pack.REJECT.search(text) and text not in texts and uid not in ids,"probe input")
        ids.add(uid)
        texts.add(text)
        yield [uid,text]
    check(len(ids)==10200,"probe size")


def config(names=None):
    models=json.loads((pack.HERE/"probe_models.json").read_text())
    configs=[x for x in models if names is None or x["family"] in names]
    study=dict(profiles=configs,messages=list(prompts()),batch_per_device=4,seconds=28800,
               max_len=1024,system=probe.DEFAULT_SYSTEM)
    probe.validate(study)
    return study


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path",type=Path)
    p.add_argument("--user",required=True)
    p.add_argument("--suffix",default="b31d")
    p.add_argument("--names",nargs="+",choices=list(probe.REPOS))
    a=p.parse_args()
    data=config(a.names)
    print(len(data["messages"]),"prompts for",len(data["profiles"]),"checkpoints")
    pack.save(a.path,a.user,(pack.HERE/"probe.py").read_text(),data,
              "python-choices-probe-"+a.suffix,"TpuV5E8")
