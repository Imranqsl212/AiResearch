"""Study-side grade for fresh submissions. The normal path never runs a submitted file."""
from collections import Counter
import gzip
import json
from pathlib import Path
import platform
import tempfile

from . import adapter
from .adapter import check, encode, sha
from .. import sandbox
from ..record import ROOT, RUNS, create, frozen
from ..transfer.plan import plan
from ..transfer.checks import corpus
from ..transfer.grade import Bank, HERE as TRANSFER, grade, runner
from ..transfer.score import aggregate, score


def design(scope):
    """Recreate the exact transfer prompts from the public design, including order."""
    check(scope in ("mini","matched"), "unknown export")
    inputs = plan("t")
    key = {}
    chunks = []
    for x in inputs:
        m = x["meta"]
        if scope=="mini" and (m["uid"]!="U06" or m["view"] in ("count","posterior")):
            continue
        public = {k:x[k] for k in ("prompt","schema","options")}
        uid = sha(encode(public))
        check(uid not in key,"assignment collision")
        key[uid] = dict(x,trial_id=uid)
        chunks.append(encode(dict(public,id=uid)))
    check(len(key)==(96 if scope=="mini" else 2160),"schedule size")
    payload = b"".join(chunks)
    head = dict(format=adapter.VERSION,scope=scope,count=len(key),sha256=sha(payload),
                maximum_generated_tokens=sum(x["options"]["num_predict"] for x in key.values()),
                design_sha256=sha(encode({k:v["meta"] for k,v in key.items()})))
    return head,payload,key


def verified(scope):
    head,data,key = design(scope)
    check(sha(encode(head))==adapter.TRUST[scope],"changed study assignment")
    return head,data,key


def export(scope, path):
    head,data,_ = verified(scope)
    path.mkdir(parents=True,exist_ok=False)
    create(path/"manifest.json",encode(head))
    create(path/"requests.jsonl",data)
    create(path/"adapter.py",Path(adapter.__file__).read_bytes())
    adapter.public(path)
    return head


def bind(directory):
    h,requests,answers,seal = adapter.verify(directory)
    expected,raw,key = verified(h["scope"])
    check(h==expected and (directory/"requests.jsonl").read_bytes()==raw,"study mismatch")
    check(list(key)==[r["id"] for r in requests]==[a["trial_id"] for a in answers],"join drift")
    return h,seal,list(zip(key.values(),answers,strict=True))


class ReferenceOnly(Bank):
    """Reuse only the frozen checks on the twenty reference functions."""
    def __init__(self):
        self.root = None
        self.controls = sandbox.ReceiptBank(TRANSFER/"controls.json.gz")
        self.refs = json.loads((ROOT/"trees/references.json").read_bytes())
        self.used = {"tests":{},"trees":{}}
        self.data = {"tests":{},"trees":{}}
        self.unique = {}

    def evaluate(self,uid,start,source):
        check(source in corpus()[uid][0]["files"],
              "novel source needs independently recorded isolated grades")
        return super().evaluate(uid,start,source)

    def entry(self,*args,**kwargs):
        raise ValueError("no reference check for this source")


def tally(rows,scope):
    out = {}
    for mode in ("pair","one","edit"):
        group = [g for g in rows if g["mode"]==mode]
        views = {}
        for view in ("raw","masked","confirmed","count","posterior"):
            here = [r for r in group if r["view"]==view]
            if not here:
                continue
            metrics = {}
            for name,guard in (("guarded",True),("strict",False)):
                a = aggregate(here,guard=guard)
                metrics[name] = dict(preserved=[a["kept_mass"],a["working_mass"]],
                                     repaired=[a["repaired_mass"],a["faulty_mass"]],
                                     success=[a["kept_mass"]+a["repaired_mass"],10*a["rows"]])
            views[view] = dict(n=len(here),valid=sum(g["valid"] for g in here),
                               statuses=dict(Counter(g["kind"] for g in here)),**metrics)
        out[mode] = views
    check(sum(r["n"] for v in out.values() for r in v.values())==len(rows)==
          (2160 if scope=="matched" else 96),"lost assignments")
    return out


def analyze(scope,seal,pairs,bank,full=False):
    rows = [grade(row,end,bank) for row,end in pairs]
    stats = bank.close()
    out = dict(scope=scope,model=seal["profile"],source=sha(encode(seal)),
               n=len(rows),unit="tenths of expected cases",executions=stats,
               views=tally(rows,scope),grading=runner())
    if full:
        out["decisions"] = rows
        if scope=="matched":
            out["study"] = score(rows)
    return out


def independent_paths(directory,grades):
    a,b = directory.resolve(),grades.resolve()
    check(not a.is_relative_to(b) and not b.is_relative_to(a),
          "keep grading data separate from the public collection directory")


def evaluate(directory,grades,environment):
    """The sole execution route. Trusted local macOS environment is prepared separately."""
    independent_paths(directory,grades)
    check(platform.system()=="Darwin","isolated execution requires macOS")
    environment = environment.resolve()
    independent_paths(directory,environment)
    check((environment/"verify-env/bin/python").is_file() and
          all((environment/name).is_dir() for name in ("core-2.14.6","core-2.16.3","archives")),
          "prepare the pinned source evaluation environment")
    h,seal,pairs = bind(directory)
    grades.mkdir(parents=True,exist_ok=False)
    receipt = grades/"execution.json.gz"
    bank = Bank(environment,receipt)
    # Keep these grades independent of earlier evaluations, even with shared tree assets.
    bank.storage = grades/"cache"
    bank.storage.mkdir()
    stats = analyze(h["scope"],seal,pairs,bank)
    create(grades/"audit.json",encode(dict(execution=sha(receipt.read_bytes()),stats=stats)))
    check(replay(directory,grades)==stats,"fresh and saved evaluations differ")
    return stats


def replay(directory,grades=None,full=False):
    h,seal,pairs = bind(directory)
    if grades is None:
        return analyze(h["scope"],seal,pairs,ReferenceOnly(),full)
    independent_paths(directory,grades)
    receipt = grades/"execution.json.gz"
    audit = (grades/"audit.json").read_bytes()
    expected, = adapter.lines(audit)
    check(expected["execution"]==sha(receipt.read_bytes()) and
          expected["stats"]["source"]==sha(encode(seal)),"wrong run or changed checks")
    bank = Bank(receipt=receipt)
    stats = analyze(h["scope"],seal,pairs,bank,full)
    reduced = {k:v for k,v in stats.items() if k not in ("study","decisions")}
    check(encode(dict(execution=expected["execution"],stats=reduced))==audit,"scores differ from audit")
    return stats


def walkthrough():
    """Replay a separate deterministic refactor with its own recorded executions."""
    fixture = Path(__file__).with_name("fixture")
    with tempfile.TemporaryDirectory() as folder:
        path, grades = Path(folder)/"public",Path(folder)/"private"
        export("mini",path)
        grades.mkdir()
        for name in ("audit.json","execution.json.gz"):
            create(grades/name,(fixture/name).read_bytes())
        create(path/"events.jsonl",gzip.decompress((fixture/"events.jsonl.gz").read_bytes()))
        create(path/"seal.json",(fixture/"seal.json").read_bytes())
        _,_,pairs = bind(path)
        new_files = set()
        for row,end in pairs:
            txt,reason = adapter.example(row["prompt"],row["schema"],row["options"])
            if row["schema"] is None and txt!="KEEP":
                txt = txt.replace("return int(float(value))","parsed = float(value)\n            return int(parsed)")
                new_files.add(txt)
            check(end["response"]==txt and end["finish"]==reason,"worked refactor drift")
        check(len(new_files)==2,"two authored functions")
        report = replay(path,grades)
        check(report["executions"]==dict(new_file_input_pairs=126,new_tree_runs=2,
              reference_pairs_used=126,distinct_insertions=4),"wrong body checks")
        return report


def exposure(requests):
    """Count earlier appearances of the withheld source in a hypothetical shared session."""
    seen, paired = set(), set()
    edits = prior = prior_pair = 0
    library = corpus()
    for row in requests:
        m = row["meta"]
        uid,s = m["uid"],m["start"]
        text = library[uid][0]["files"]
        shown = {j for j,file in enumerate(text) if file.strip() in row["prompt"]}
        check(shown==({0,1} if m["mode"]=="pair" else {s}),"unexpected listing in prompt")
        if m["mode"]=="edit":
            edits += 1
            prior += (uid,1-s) in seen
            prior_pair += uid in paired
        if len(shown)==2:
            paired.add(uid)
        seen.update((uid,j) for j in shown)
    return dict(edits=edits,earlier_alternative=prior,earlier_pair=prior_pair)


def exercise():
    """Two sample inventories, two baseline reports and a byte comparison with the study."""
    check(set(adapter.TRUST)=={"mini","matched","javascript"},"different public scopes")
    _,original = frozen(RUNS/"transfer_t")
    results = {}
    ids = {}
    for scope in ("mini","matched"):
        head,raw,key = verified(scope)
        sample = [x for x in original if scope=="matched" or (
            x["meta"]["uid"]=="U06" and x["meta"]["view"] in ("raw","masked","confirmed"))]
        check(len(key)==len(sample),"prompt count")
        for item,x in zip(key.values(),sample,strict=True):
            check(all(item[field]==x[field] for field in ("meta","prompt","schema","options")),
                  "public export changed")
        ids[scope] = set(key)
        counts = exposure(key.values())
        expected = (32,24,24) if scope=="mini" else (720,630,630)
        check((counts["edits"],counts["earlier_alternative"],counts["earlier_pair"])==expected,
              "order exposure changed")
        results[scope] = dict(n=head["count"],maximum=head["maximum_generated_tokens"],
                              shared_session_risk=counts)
    from ..lab.study import bundle
    transfer = set(bundle("transfer")[2])
    check(ids["mini"] < ids["matched"] and len(ids["mini"] & transfer)==64 and len(transfer)==1440 and
          transfer=={i for i,x in key.items() if x["meta"]["mode"]!="edit"},"overlapping exports")
    results["matched_overlap"] = dict(mini=len(ids["mini"]),transfer=len(transfer),
                                      common_to_all=len(ids["mini"] & transfer))
    with tempfile.TemporaryDirectory() as tmp:
        for name,rule in (("always_keep",adapter.keep),("worked",adapter.example)):
            p = Path(tmp)/name
            export("mini",p)
            adapter.collect(p,"example/v1-"+name,rule)
            report = replay(p)
            views = report["views"]
            check(all(
                views["edit"][k]["guarded"]==views["one"][k]["guarded"]==views["pair"][k]["guarded"]
                for k in views["edit"]), "matched example")
            z = views["edit"]["raw"]["guarded"]
            check(z["preserved"]==[80 if name=="worked" else 100,100] and
                  z["repaired"]==[60 if name=="worked" else 0,100],"illustrative scores")
            results[name] = z
    saved = walkthrough()
    check(saved["views"]["edit"]["raw"]["guarded"]==results["worked"],"refactor changed outcomes")
    results["authored_refactor"] = saved["executions"]
    return results
