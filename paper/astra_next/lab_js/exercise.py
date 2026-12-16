"""Mask all unauthored outcomes and test the bounds against the two sealed runs."""
from collections import Counter
from fractions import Fraction
import gzip
import json
from math import comb
from pathlib import Path

from ..js_compat import score as ninth
from ..js_transfer import grade, score as primary
from ..record import ROOT, check
from . import bounds, example, study


HERE = Path(__file__).parent
DELTA = "posterior_minus_raw"


def worked():
    head,_,key = study.verified()
    pairs = []
    for row in key.values():
        response,finish = example.predict(**study.visible(row))
        pairs.append((row,dict(response=response,finish=finish)))
    rows,files = study.decode(pairs)
    check(not files and all(r["valid"] for r in rows),"unknown example file")
    control = bounds.report(rows)
    for group,v in zip(("one","edit"),([560,1008,560],[560,928,510]),strict=True):
        cells = control[group]["guarded"]
        check([cells[k]["success"][0] for k in primary.CONDITIONS]==v,"changed worked example")
    return dict(manifest=head,control=control)


def actuals(rows,labels):
    check(len(rows)==len(labels)==560,"assignment loss")
    answers = {}
    for r,used in zip(rows,labels,strict=True):
        check(all(r[k]==used[k] for k in ("trial_id","valid","kind","finish","view","uid","start")),
              "different input or interpretation")
        if r.get("file"):
            check(r["file"]==r["uid"]+"/"+used["source_sha256"],"different parsed file")
        if r["missing"] is not None:
            k = r["missing"]
            check(answers.setdefault(k,used["joint"])==used["joint"],"unstable cached result")
        else:
            check(r["joint"]==used["joint"],"known file disagrees")
    return answers


def comparisons(rows,grades):
    estimates = bounds.report(rows)
    points = primary.score(grades)["interfaces"]
    for mode in ("one","edit"):
        for policy in ("strict","guarded"):
            cells = estimates[mode][policy]
            for name,c in bounds.VIEWS.items():
                x = points[mode][policy]
                p = sum(s*x[k]["kept_mass"] for k,s in c.items())
                q = sum(s*x[k]["repaired_mass"] for k,s in c.items())
                for m,w in zip(bounds.METRICS,(p,q,p+q),strict=True):
                    a,b,_ = cells[name][m]
                    check(a<=w<=b,"missed the known outcome")
                    cells[name][m] = [a,w,b]
    return estimates


def certificate(rows,answers,measured):
    """Audit a ranking fixed by the returned files and prompts alone."""
    ranking = bounds.priorities(rows)
    keys = [r["file"] for r in ranking]
    lo,actual,hi = measured["edit"]["guarded"][DELTA]["success"]
    check(hi-lo==sum(r["width_tenths"] for r in ranking),"width accounting")
    check(set(keys)==answers.keys() and actual<0,"audit expects two observed decreases")
    _,blocks = bounds.components(rows,bounds.VIEWS[DELTA],True)
    trajectory = [[lo,hi]]
    gains = []
    for k in keys:
        values = [p[2] for p in blocks[k]]
        realized = values[bounds.OUTCOMES.index(answers[k])]
        gains.append(max(values)-realized)
        a,b = trajectory[-1]
        trajectory.append([a+realized-min(values), b-gains[-1]])
    check(trajectory[-1]==[actual,actual],"file budget mismatch")
    # In how many size-k subsets would the revealed labels force a decrease?
    counts = Counter({(0,0):1})
    for gain in gains:
        counts.update(Counter({(k+1,d+gain):n for (k,d),n in counts.items()}))
    covered,expected = [],Fraction()
    for k in range(len(keys)+1):
        total = comb(len(keys),k)
        check(total==sum(n for (j,d),n in counts.items() if j==k),"subset count")
        number = sum(n for (j,d),n in counts.items() if j==k and hi-d<0)
        covered.append([number,total])
        if k<len(keys):
            expected += Fraction(total-number,total)
    def first(prefer_large):
        upper = hi
        for j,(_,gain) in enumerate(sorted(zip((r["width_tenths"] for r in ranking),gains),
                                         key=lambda z:(-z[0],-z[1] if prefer_large else z[1])),1):
            upper -= gain
            if upper<0:
                return j
        raise ValueError("no decrease")
    return dict(files=len(keys),rows=sum(x["calls"] for x in ranking),path=trajectory,
                range_over_ties=[first(True),first(False)],
                widths=[r["width_tenths"] for r in ranking],subsets=covered,
                first_negative=next(j for j,(a,b) in enumerate(trajectory) if b<0),
                exact_effect=next(j for j,(a,b) in enumerate(trajectory) if a==b),
                best_hindsight=next(j for j,(a,b) in enumerate(covered) if a>0),
                mean_uniform=[expected.numerator,expected.denominator])


def archive():
    ninth.run()
    secondary = grade.unseal(gzip.decompress((ROOT/"js_compat/secondary.json.gz").read_bytes()))
    reports = {}
    for k in ("t","g"):
        _,pairs = grade.records(k,ROOT)
        rows,files = study.decode(pairs)
        labels = grade.score_all(k)["grades"]
        answers = actuals(rows,labels)
        check(files.keys()==answers.keys(),"incomplete inventory")
        measured = comparisons(rows,labels)
        receipt = grade.unseal(gzip.decompress((ROOT/"js_transfer"/f"grades_{k}.json.gz").read_bytes()))
        entries = receipt["entries"] | secondary["entries"]
        # Recover both modes by replaying the observations for each withheld file.
        bank = grade.Bank(receipt["binary"],entries=entries)
        extra = study.reference.verified()
        verified = {i:study.compare(uid,source,extra,bank) for i,(uid,source) in files.items()}
        resolved = study.fill(rows,verified)
        for r,g in zip(resolved,labels,strict=True):
            final = secondary["trials"].get(g["trial_id"],{}).get("extended",g["joint"])
            check(r["missing"] is None and r["joint"]==g["joint"] and r["extended"]==final,
                  "incorrect primary or extended label")
        reports[k] = dict(cells=measured,verification=certificate(rows,answers,measured))
    return reports


def run(write=False):
    replay_control()
    output = dict(**worked(),archived=archive())
    path = HERE/"results.json"
    payload = json.dumps(output,sort_keys=True,indent=2,allow_nan=False)+"\n"
    if write:
        path.write_text(payload)
    check(path.read_bytes()==payload.encode(),"changed audit")
    return {k:v["verification"] for k,v in output["archived"].items()}



def restore(directory):
    """Restore the exact collector log for two authored files with added comments."""
    study.export(directory)
    for name in ("events.jsonl","seal.json"):
        path = HERE/"fixture"/name
        if name=="events.jsonl":
            content = gzip.decompress(path.with_suffix(".jsonl.gz").read_bytes())
        else:
            content = path.read_bytes()
        study.create(directory/name,content)
    _,requests,answers,_ = study.adapter.verify(directory)
    count = 0
    for row,end in zip(requests,answers,strict=True):
        text,finish = study.adapter.keep(**study.visible(row))
        prompt = row["prompt"]
        if (not row["schema"] and "Request probabilities given today's output: A=?/10" in prompt
                and "Client confirmation: ?" in prompt):
            source = prompt.split("\nInstalled adapter.mjs (only ",1)[1].split("\n",1)[1].split("\nBefore today's run",1)[0]
            if source+"\n" in study.plan.corpus()["C08"]["files"]:
                text = chr(96)*3+"js\n// Synthetic control.\n"+source+"\n"+chr(96)*3
                count += 1
        check(text==end["response"] and finish==end["finish"],"control reply changed")
    check(count==8,"wrong number of comments")


def replay_control():
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/"example"
        restore(path)
        for k in range(3):
            receipt = HERE/"fixture"/f"grade-{k}.json.gz" if k else None
            if receipt:
                bank = grade.unseal(gzip.decompress(receipt.read_bytes()))
                check(len(bank["entries"])==9*k,"each file tested on nine inputs")
            out = study.score(path,receipt)
            check(out["pending_rows"]==8-4*k and out["primary"]==out["extended"]
                  and out["primary"]["edit"]["strict"]["raw"]["success"]==[520+20*k,560,1120],
                  "wrong partial evaluation")
