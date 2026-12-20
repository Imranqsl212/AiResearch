"""Generate the numeric manuscript tables from the verified summary, once sealed."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"s":"SmolLM2", "g":"Granite 4.0", "q":"Qwen2.5-Coder"}
NAMES = {"click":"Click","falcon":"Falcon","marshmallow":"marshmallow","msgpack":"msgpack",
         "peewee":"peewee","pymysql":"PyMySQL","simplejson":"simplejson"}
OLD = {"pickrelease_t":"Qwen3 (earlier)","pickrelease_m":"Ministral (earlier)"}


def table(headers,rows,align):
    def line(values):
        return "| "+" | ".join(map(str,values))+" |"
    return "\n".join([line(headers),line(["---:" if marker=="r" else "---" for marker in align]),
                      *[line(v) for v in rows]])


def pct(value):
    return "NA" if value is None else f"{100*value:.1f}"


def compatible(a,b):
    if a>b:
        raise ValueError("incompatible limits")
    return str(a) if a==b else f"{a}–{b}"


def release(s):
    rows = []
    for group,labels in (("profiles",MODELS),("anchors",OLD)):
        for f,name in labels.items():
            a = s[group][f]["release"]
            t = a["scores"]
            m = a["bounds"]["maxima"]
            values = [compatible(t["keep"],m["keep"]),compatible(t["change"],m["change"]),
                      compatible(t["inference"],m["high"]+m["low"]),
                      compatible(t["inference_same"],a["bounds"]["max_same"])]
            if not a["received"]:
                values = ["NA"]*4
            rows.append([name,a["received"],*values])
    return table(["Profile","Replies","Retain","Change","Inferred","Repeated"],rows,"lrrrrr")


def stability(s):
    rows = []
    for f,name in MODELS.items():
        label = s["profiles"][f]["stability"]
        for arm,regime in (("greedy","Greedy"),("sampled","Sampled")):
            block = label[arm]
            if not sum(block["received"]):
                fields = ["NA"]*4
            else:
                ag = block["agreement"]
                fields = [compatible(ag["unanimous"],ag["max_unanimous"]),
                          compatible(ag["pair_same"],ag["max_pair_same"])]
                for key in ("orders","inference"):
                    values = [item[key] for item,n in zip(block["by_pass"],block["received"],strict=True)
                              if n==120]
                    fields.append(compatible(min(values),max(values)) if len(values)==3 else "NA")
            rows.append([name,regime,*fields])
    return table(["Profile","Decoding","All three","Pairs","Orders","Inferred"],rows,"llrrrr")


def transfer(s,part="full"):
    rows = []
    for f,name in MODELS.items():
        a = s["profiles"][f]["transfer_"+part]
        x,y,z = (a["arms"][p] for p in ("order","raw","provided"))
        if a["complete"]:
            vals = [x["hits"],y["hits"],z["hits"],pct(y["loss"]),pct(z["loss"])]
        else:
            vals = ["NA"]*5
        rows.append([name,*vals])
    return table(["Profile","Orders","Raw","Assisted","Raw loss (%)","Assisted loss (%)"],rows,"lrrrrr")


def policy(s):
    a,b = (s["callers"][k]["policies"] for k in ("archive","fresh"))
    rows = []
    for k,name in [*NAMES.items(),(None,"All seven")]:
        x,y = (v["by_package"][k] if k else v for v in (a,b))
        rows.append([name,pct(x["fixed"]),pct(x["informed"]),pct(y["fixed"]),pct(y["informed"]),
                     pct(y["reversed"])])
    return table(["Package","Earlier fixed","Earlier informed","New fixed","New informed","New reversed"],
                 rows,"lrrrrr")


def bridge(s):
    rows = []
    for group,labels in (("profiles",MODELS),("anchors",OLD)):
        for f,name in labels.items():
            r = s[group][f]
            earlier = r["bridge"]["archive"]
            new = r["bridge"]["fresh"]
            before,after = earlier["penalized"],new["penalized"]
            vals = [new["usable"],pct(before["model"]),pct(after["model"]),pct(new["success_only"]["model"])]
            if new["missing"]:
                vals = ["NA"]*4
            rows.append([name,*vals])
    for key,label in (("keep","Keep"),("switch","Switch"),("follow_mode","Most likely mode"),
                      ("blind","Fixed by calibration"),("calibrated","Informed by binding")):
        rows.append([label,"",pct(before[key]),pct(after[key]),pct(new["success_only"][key])])
    return table(["Profile or rule","Usable","Earlier (%)","New (%)","New returns only (%)"],rows,"lrrrr")


def routing(s):
    rows = []
    for f,name in MODELS.items():
        a = s["profiles"][f]["routing"]["fresh"]
        if not a["primary_complete"]:
            vals = ["NA"]*5
        else:
            vals = [min(a["controls"].values())]
            for key in ("both","only_code","only_table","neither"):
                vals.append(sum(x[key] for x in a["packages"].values()))
        rows.append([name,*vals])
    return table(["Profile","Min. control","Both","Code only","Table only","Neither"],rows,"lrrrrr")


def build(s):
    return {name:fn(s) for name,fn in (("release",release),("stability",stability),
        ("transfer",transfer),("policy",policy),("bridge",bridge),("routing",routing))}


def compile_text(folder=ROOT/"manuscript"):
    s = json.loads((ROOT/"results/summary.json").read_bytes())
    parts = [(folder/(name+".md")).read_text(encoding="utf-8").strip()
             for name in ("opening","study","findings","references","supporting")]
    doc = "\n\n".join(parts)+"\n"
    for part in ("execution","binding","interpretation"):
        doc = doc.replace("{{"+part+"}}",(folder/(part+".md")).read_text(encoding="utf-8").strip())
    tables = build(s)
    tables["early_transfer"] = transfer(s,"first")
    for key,content in tables.items():
        doc = doc.replace("{{"+key+"}}",content)
    if "{{" in doc or "}}" in doc:
        raise ValueError("missing exhibit")
    return doc


if __name__=="__main__":
    text = compile_text()
    (ROOT/"manuscript/article.md").write_text(text,encoding="utf-8")
