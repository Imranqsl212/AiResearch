"""Assemble the offline exercise from the calibrated decisions, new inputs and model pairs."""
from argparse import ArgumentParser
from collections import Counter
import csv
import json
from pathlib import Path

from ..holdout.decision import calibrate
from ..supplement.callers import INPUTS
from ..supplement.transfer import NAMES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DISPLAY = (("pickrelease_t","Qwen3 4B","Letters"),("release_t","Qwen3 4B","Literals"),
           ("pickrelease_m","Ministral 3 3B","Letters"),("release_m","Ministral 3 3B","Literals"))


def require(condition,reason):
    if not condition:
        raise ValueError(reason)


def rows(name):
    with (ROOT/"results"/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def model(samples):
    def stats(points,column):
        counts = Counter("reject" if r[column]=="invalid" else
                         "keep" if r[column]==r["installed"] else "switch" for r in points)
        return [counts[key] for key in ("keep","switch","reject")]
    data = []
    for code,family,interface in DISPLAY:
        valid = [s for s in samples if s["task"]=="evidence" and s["series"]==code]
        require(len(valid) in (2,120) and all(r["left_arm"]=="high" and r["right_arm"]=="low"
                and r["scoring"]=="primary" for r in valid),"model panel")
        data.append(dict(family=family,reply=interface,count=len(valid),
                         high=stats(valid,"left_binding"),low=stats(valid,"right_binding"),
                         hidden=stats(valid,"masked_binding")))
    return data


def data():
    plans = calibrate()
    tests = json.loads((ROOT/"results/holdout.json").read_bytes())["migration"]
    cases = json.loads((ROOT.parent/"astra_next/release_expansion/cases.json").read_bytes())
    samples = rows("pairs")
    choices = {}
    for name,long_name in NAMES.items():
        site, = [c for c in cases if c["project"]==name]
        example = [s for s in samples if s["case"]==site["id"]]
        installed, = {r["installed"] for r in example}
        shown, = {r["shown"] for r in example}
        offered = [site[k]["default"] for k in ("old","new")]
        versions = [site[k]["version"] for k in ("old","new")]
        levels = []
        for source in (0,1):
            plan, = [r for r in plans[name] if r["source"]==source and r["base"]!=source]
            report = tests["directions"][name][source]
            require(report["n"]==4,"fresh input panel")
            levels.append(dict(source=source,base=plan["base"],probe=plan["probe"],
                     loss=plan["loss"],obs=[[json.loads(x) for x in row] for row in plan["observations"]],
                     fixed=report["counts"]["fixed"],signal=report["counts"]["signal"],
                     denom=report["denominator"]))
        choices[name]=dict(site=site["id"],label=long_name,values=offered,versions=versions,
                           inputs=INPUTS[name][:2],projection=INPUTS[name][2],parameter=site["parameter"],
                           function=site["function"],levels=levels,
                           archive=dict(base=int(installed=="new"),shown=int(shown=="new"),
                                        results=model(example)))
    require(len(choices)==7 and len({v["site"] for v in choices.values()})==len(choices),"projects")
    return dict(cases=choices,archive=model(samples))


def render():
    embed = json.dumps(data(),ensure_ascii=False,separators=(",",":"),allow_nan=False)
    for ch,escape in (("<",r"\u003c"),(">",r"\u003e"),("&",r"\u0026")):
        embed = embed.replace(ch,escape)
    src = (HERE/"index.html.in").read_text(encoding="utf-8")
    for key,content in (("DATA",embed),("CSS",(HERE/"demo.css").read_text(encoding="utf-8")),
                        ("LOGIC",(HERE/"logic.js").read_text(encoding="utf-8")),
                        ("VIEW",(HERE/"view.js").read_text(encoding="utf-8"))):
        token = "@"+key+"@"
        require(src.count(token)==1,"template "+key)
        src = src.replace(token,content)
    return src.encode("utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    out = HERE/"index.html"
    version = render()
    if args.write:
        out.write_bytes(version)
    require(out.read_bytes()==version,"rebuild the demo")
    print("Verified the single-file exercise,",len(version),"bytes with embedded local evidence.")


if __name__=="__main__":
    main()
