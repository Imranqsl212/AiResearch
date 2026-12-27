"""Build or verify the offline project and decision reader from S8 public evidence.

Each schedule has its original sequence numbers. The HTML contains the literal
prompt and the two original journal lines for every record. It also contains
the typed result pairs, code, recorded reader flags and locations of the source
files. No package code runs, and no HTTP server is needed to open the file.
"""
from __future__ import annotations

import argparse
from base64 import b64encode
import csv
from fractions import Fraction as F
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import ARMS, PROFILES, clients, schedule, sources, text_hash
from estimands import evaluate, mean, weights
from provenance import lock
from records import HERE, PIDS, S8_SHA, Source, decode, pin, render, require, sha, wire
from streams import MODES, VALID, INVALID, body, read_all

PAGE = HERE/"output/review/Decisions.html"
SOURCE = HERE/"reader"


def rows(name):
    with (HERE/"results"/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def readbacks(src,panel,projects):
    """Public constructed calls only. Require the actual isolated observations."""
    from consumers import EVIDENCE, REPEAT, check_repeat, recover, validate
    from records import file_hash
    records,tested = validate(src,panel,EVIDENCE)
    repeated = check_repeat(src,panel,REPEAT)
    sizes = {r["project"]:r for r in rows("consumer_totals") if r["source"]=="withheld"}
    routines = {"P11":"polyline.decode", "P19":"dictdiffer.patch", "P21":"flatten_dict.unflatten"}
    for pid,items in tested.items():
        raw = src.obj(projects[pid]["executions"])["calls"]
        project = projects[pid]
        reads = []
        for i,record in enumerate(items[:8],2):
            require(record["source"]=="withheld","release material excluded from reader")
            table = []
            for a in (0,1):
                row = []
                for k,option in enumerate(panel[pid].spec["options"]):
                    applied = recover(pid,raw[i]["selected"][a][1],option)
                    tag = record["pairs"][a][0]["read"][k]
                    row.append(dict(value=json_text(applied),**tag))
                table.append(row)
            reads.append(dict(original=record["original"]["normalized"],matrix=table))
        counts = sizes[pid]
        project["consumer"] = dict(routine=routines[pid],reads=reads,first=1+next(
            i for i,r in enumerate(project["calls"][2:]) if not r["same"]),
            counts={k:int(counts[k]) for k in ("producer","fixed0","fixed1","coordinated")})
    return dict(initial=file_hash(EVIDENCE),repeat=repeated["receipt"],ended=records[-1]["ended"])


def call_mix(projects):
    """Integer units of 1/120 per differentiating call for each fixed arm."""
    block = {(r["project"],r["arm"]):r for r in rows("mix_blocks")}
    require(len(block)==90, "call mix blocks")
    for pid,p in projects.items():
        p["unit"] = {}
        for arm in ("stated","posterior"):
            r = block[pid,arm]
            units = 120*F(r["coefficient"])
            changed = sum(not row["same"] for row in p["calls"][2:])
            require(units.denominator==1 and changed==int(r["different"]) and
                    F(block[pid,"hidden"]["mean_loss"])-F(r["mean_loss"])==units*changed/960,
                    "signed loss per changed call "+pid)
            p["unit"][arm] = units.numerator
    return dict(grid=rows("mix_bounds"),cuts=rows("mix_zero"))


def payload(src):
    lock(src)
    panel = clients(src)
    bank,profiles,_ = read_all(src,panel)
    cases = {r["project"]:r for r in rows("cases")}
    published = {r["project"]:r for r in rows("projects")}
    require(tuple(cases)==tuple(published)==PIDS, "reader roster")
    projects = {}
    for pid,c in panel.items():
        path = f"Inputs/Executions/{pid}-0.json"
        readback = f"Statistics/Readback/{pid}.json"
        calls = src.obj(path)["calls"]
        comp = src.obj(readback)["pairs"] if readback in src.digests else None
        if comp:
            require(len(comp)==10 and all(r["native_equal"]==t["reparsed_match"]
                    for r,t in zip(comp,calls,strict=True)), "reader mismatch")
        sample = cases[pid]
        projects[pid] = dict(name=c.name,version=c.version,setting=c.spec["setting"],
                             options=list(map(repr,c.spec["options"])),values=c.spec["options"],
                             # Store display text separately to preserve numeric syntax and key order.
                             inputs=[json_text(x) for x in c.spec["inputs"]],calls=[dict(
                                 outputs=[json_text(y) for y in item["explicit"]],
                                 display=[("raises " if y[0]=="raises" else "returns ")+json_text(y[1])
                                          for y in item["explicit"]],
                                 same=bool(item["selected"][0]==item["selected"][1]),
                                 read=json_text(comp[i]) if comp else None)
                                 for i,item in enumerate(calls)],
                             file_hashes=c.source_hashes,code=sources(c.spec),
                             executions=path,execution_sha=src.digests[path],
                             readback=readback if comp else None,
                             pair=[sample["profile"],int(sample["x_seq"]),int(sample["y_seq"])])
        require(tuple(int(not r["same"]) for r in projects[pid]["calls"][2:])==c.mask and
                projects[pid]["calls"][1]["same"]==c.both and
                projects[pid]["calls"][0]["same"]==c.ambiguous, "outcome comparison")

    schedules, lanes = {}, {}
    for mode,names in MODES.items():
        prompts = schedule(panel,mode)
        schedules[mode] = [[t.uid(),text] for t,text in prompts]
        lanes[mode] = {}
        for name in names:
            group = bank[mode,name]
            job, = {d.job for d in group.values()}
            journal = f"Inputs/Runs/{job}/result/panel/{name}.jsonl.gz"
            lines = gzip.decompress(src.raw(journal)).splitlines()
            require(len(lines)==2*len(group)==2*len(prompts), "partial reader lane")
            channel = dict(job=job,journal=journal,digest=src.digests[journal],records=[])
            for i,(task,text) in enumerate(prompts):
                d = group[task]
                require(d.index==i+1 and d.prompt==text_hash(text) and d.state in (VALID,INVALID),
                        "reader requires ordered, completed rows")
                launch,end = lines[2*i:2*i+2]
                start,result = decode(launch),decode(end)
                pin(wire(body(profiles[name],mode,text)),start["request"],"request bytes")
                require(start["i"]==i+1 and result["start"]==sha(launch)
                        and start["request"]==d.request and result["result"]["reply"]==d.raw, "journal mapping")
                c = panel[task.pid]
                if task.arm in ARMS:
                    s = evaluate(c,task,d)
                    score = [str(weights(task)[0]),str(s.loss),str(s.passed),str(s.missed)]
                else:
                    score = None
                channel["records"].append([launch.decode(),end.decode(),d.choice,score])
            lanes[mode][name] = channel
    for pid,c in projects.items():
        prompt_rows = schedules["main"]
        cells = {a:[i for i,(uid,_) in enumerate(prompt_rows) if uid.startswith(pid+"."+a+".")]
                 for a in ARMS}
        deltas = {}
        for p in PROFILES:
            entries = lanes["main"][p]["records"]
            risk = [mean(F(entries[i][3][1]) for i in cells[a]) for a in ARMS]
            deltas[p] = risk[0]-risk[1]
        deltas["panel"] = mean(deltas.values())
        require(all(q==F(published[pid][k+"_delta_exact"]) for k,q in deltas.items()),
                "project estimate mismatch")
        c["effects"] = {k:str(v) for k,v in deltas.items()}
        profile,x,y = c["pair"]
        u,v = [prompt_rows[n-1][0].split(".") for n in (x,y)]
        require(u[0]==pid and u[1]=="posterior" and u[:6]==v[:6] and [u[6],v[6]]==["0","1"]
                and profile in PROFILES, "project pair mismatch")
        for n,side in ((x,"x"),(y,"y")):
            reply = lanes["main"][profile]["records"][n-1]
            require(decode(reply[0])["request"]==cases[pid][side+"_request"]
                    and reply[2]==int(cases[pid][side+"_choice"]), "case record")
    summary = decode((HERE/"results/summary.json").read_bytes())
    total = sum(len(v["records"]) for group in lanes.values() for v in group.values())
    require(total==summary["all_requests"]==14534 and
            mean(F(c["effects"]["panel"]) for c in projects.values())==F(summary["primary"]["exact_delta"]),
            "reader headline disagrees")
    detail = decode((HERE/"results/casebook.json").read_bytes())["example"]
    require(detail["x"]==1686 and detail["y"]==1689, "article example")
    receipts=readbacks(src,panel,projects)
    mix=call_mix(projects)
    # Preserve the line numbers and bytes for a second implementation in Node.
    # The earlier scores above still use the original S8 clients and calls.
    data=(HERE/"evidence/dispatch.jsonl").read_bytes()
    direct=decode((HERE/"results/dispatch.json").read_bytes())
    pin(data,direct["receipt_sha256"],"direct replay")
    require(data.endswith(b"\n") and len(data.splitlines()) == direct["core_attempts"]+direct["batches"],
            "direct receipts")
    replay=dict(text=data.decode(),digest=sha(data),count=direct["decisions"])
    return dict(archive=S8_SHA,replay=replay,projects=projects,summary=summary["primary"],total=total,receipts=receipts,mix=mix,
                profiles=profiles,schedules=schedules,lanes=lanes)


def json_text(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(", ",": "))


def safe_script(obj):
    """Keep arbitrary source text inside the inert JSON element, even in a local browser."""
    return (wire(obj).decode("utf8").replace("&",r"\u0026").replace("<",r"\u003c").replace(">",r"\u003e")
            .replace("\u2028",r"\u2028").replace("\u2029",r"\u2029"))


def integrity(s):
    return "sha256-"+b64encode(sha256(s.encode()).digest()).decode("ascii")


def html(data):
    path = SOURCE/"template.html"
    shell = path.read_text(encoding="utf8")
    style = (SOURCE/"layout.css").read_text(encoding="utf8")
    script = (SOURCE/"decisions.js").read_text(encoding="utf8")
    require("</script" not in script.lower() and "</style" not in style.lower(), "embedded delimiter")
    for key,text in (("JS_HASH",integrity(script)),("CSS_HASH",integrity(style)),("STYLE",style),
                     ("SCRIPT",script),("DATA",safe_script(data))):
        require(shell.count("@@"+key+"@@")==1, "template marker "+key)
        shell = shell.replace("@@"+key+"@@",text)
    return shell.encode("utf8")


def build():
    with Source() as z:
        return html(payload(z))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file",type=Path,default=PAGE)
    parser.add_argument("--write",action="store_true",help="generate the local review copy")
    a = parser.parse_args()
    require(a.file.suffix==".html" and a.file.resolve()!=SOURCE/"template.html","choose an output HTML file")
    document = build()
    render(a.file,document,a.write)
    print("Decision reader",sha(document),len(document),"bytes,",a.file.name)


if __name__=="__main__":
    main()
