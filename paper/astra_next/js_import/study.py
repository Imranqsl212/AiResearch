"""Keep the installed import above a returned bare transform, or keep the entire file instead."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import gzip
import json
import re

from .. import js_grading
from ..js_compat import reference
from ..js_compat.score import primary
from ..js_grading.verify import same
from ..js_transfer import grade, plan, score
from ..record import ROOT, check, create, digest

HERE = Path(__file__).resolve().parent
RECEIPT = HERE/"receipt.json.gz"
REPORT = HERE/"results.json"


def prefix(installed,body):
    """Construct only for the syntax of these authored adapters. No target access."""
    if body is None or not body.startswith("export async function transform(x) {\n"):
        return None
    head = installed.partition("\n")[0]
    check(re.fullmatch(r'import [A-Za-z0-9_]+ from "[a-z-]+";',head),"different installed import")
    return head+"\n\n"+body


def offers(assignments):
    cases = plan.corpus()
    for g,source in assignments:
        installed = cases[g["uid"]]["files"][g["start"]]
        yield g,prefix(installed,source)


def suite(uid,extra):
    cases = plan.corpus()[uid]["examples"]
    check(len(cases)==8,"incorrect primary suite")
    return [(e["input"],e["outputs"]) for e in cases]+[(extra[uid]["input"],extra[uid]["reference"])]


def execute(candidates,extra,binary,directory):
    entries = {}
    for g,source in candidates:
        if source is None:
            continue
        uid = g["uid"]
        for x,_ in suite(uid,extra):
            key = grade.key_for(js_grading.runner_digest(),binary,uid,source,x)
            if key in entries:
                continue
            result = js_grading.execute(source,uid,x,build_dir=directory)
            grade.validate(result)
            entries[key] = result
    return entries


def evaluate(uid,source,extra,bank):
    answers = []
    for x,targets in suite(uid,extra):
        obs = bank(uid,source,x)
        answers.append((obs["status"],[obs["status"]=="ok" and same(obs["output"],y)
                                       for y in targets]))
    def compare(rows):
        accepted = [i for i in (0,1) if all(d[i] for _,d in rows)]
        check(len(accepted)<=1,"nonseparating examples")
        return accepted[0] if accepted else None
    mode = compare(answers[:8])
    extended = compare(answers)
    files = plan.corpus()[uid]["files"]
    literal = files.index(source) if source in files else None
    check(literal is None or literal==mode==extended,"wrong exact reference")
    return dict(source=digest(source),literal=literal,mode=mode,extended=extended,
                status=[s for s,_ in answers],matches=[sum(d[i] for _,d in answers) for i in (0,1)])


def mass(rows):
    m = score.aggregate(rows)
    return [m["kept_mass"],m["repaired_mass"]]


def summarize(candidates,extra,bank):
    details,rows = {},[]
    for g,source in candidates:
        if source is None:
            rows.append(dict(g,wrapped=False,restored=g["joint"],fallback=g["joint"]))
            continue
        d = evaluate(g["uid"],source,extra,bank)
        details[g["trial_id"]] = d
        rows.append(dict(g,wrapped=True,restored=d["mode"],fallback=g["start"]))
    check(bank.used==set(bank.entries),"unused imported trials")
    def report(group):
        def outcome(r,key):
            a = r[key]
            return "neither" if a is None else "keep" if a==r["start"] else "change"
        touched = [r for r in group if r["wrapped"]]
        counts = Counter(outcome(r,"joint")+"_"+outcome(r,"restored") for r in touched)
        records = [details[r["trial_id"]] for r in touched]
        result = dict(n=len(group),wrapped=len(touched),transitions=dict(counts),
                      equals_reference=sum(r["literal"] is not None for r in records),
                      ninth_lost=sum(r["mode"]!=r["extended"] for r in records),
                      exceptions_before=sum(g.get("status")==["exception"]*8 for g in touched),
                      exceptions_after=sum(d["status"]==["exception"]*9 for d in records))
        for method in ("joint","restored","fallback"):
            result[method] = mass([dict(g,joint=g[method]) for g in group])
        return result
    output = {}
    for k in plan.PROFILES_USED:
        group = score.select(rows,profile=k)
        check(len(group)==280,"incomplete study")
        output[k] = dict(all=report(group),
                         views={v:report(score.select(group,view=v)) for v in score.CONDITIONS},
                         tasks={uid:report(score.select(group,uid=uid)) for uid in sorted(plan.corpus())})
        original = json.loads((ROOT/"js_transfer"/f"results_{k}.json").read_bytes())
        for label,d in output[k]["views"].items():
            obs = original["interfaces"]["edit"]["guarded"][label]
            check(d["joint"]==[obs["kept_mass"],obs["repaired_mass"]],"primary comparison changed")
    return dict(executions=len(bank.entries),profiles=output),details


def run(directory=None):
    binding,assignments = primary(ROOT)
    binary = binding["t"]["binary"]
    extra = reference.verified()
    candidates = list(offers(assignments))
    if directory is not None:
        check(not RECEIPT.exists() and not REPORT.exists(),"refusing to replace evaluation")
        check(reference.build_binary(directory)==binary,"evaluation binary changed")
        entries = execute(candidates,extra,binary,directory)
    else:
        raw = grade.unseal(gzip.decompress(RECEIPT.read_bytes()))
        entries = raw["entries"]
    report,rows = summarize(candidates,extra,grade.Bank(binary,entries=entries))
    data = grade.seal(dict(binding=binding,entries=entries,trials=rows,report=report))
    text = json.dumps(report,sort_keys=True,indent=2)+"\n"
    if directory is not None:
        create(RECEIPT,gzip.compress(data,mtime=0))
        create(REPORT,text)
    check(data==gzip.decompress(RECEIPT.read_bytes()) and REPORT.read_text()==text,
          "changed import analysis")
    return report


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--execute-in",type=Path,help="Run candidates in an approved local evaluator")
    d = run(parser.parse_args().execute_in)
    print(d["executions"],"unique checks")
    for k,r in d["profiles"].items():
        print(k,r["all"])
