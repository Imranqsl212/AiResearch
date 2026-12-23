"""Assemble the code-free 7B recount, or check a returned CSV without executing it.

Only the generated ZIP is reviewer-facing. Internal consistency checks, including
the build's comparison to S4, cannot substitute for an independent recalculation.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from ....followup import gpu, pack, panels
from ....guard import check
from ....ledger import read_lines
from ....transport import encode, file_hash, sha

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[2]
DATA = STUDY.parents[1] / ".research-state/kaggle-followup"
SUMMARY = STUDY / "output/Combined/Statistics/verified.json"
OUTPUT = DATA / "review/developer/check-7b.zip"
STUDY_ID = "aafb6cee256429e25884124f7748e2a7cbc925311dde9a0a74302672934f46fd"
FIELDS = ("numbers", "posterior", "gained", "lost")
CONTRAST = FIELDS + tuple("block_"+k for k in FIELDS)
DIRECT = ("copy_0", "copy_1", "literal_0", "literal_1")
LIMITS = {"received":48, "valid":48, **dict.fromkeys(DIRECT, 4),
          **dict.fromkeys(FIELDS, 16), **dict.fromkeys(CONTRAST[4:], 4)}
HEADER = ("profile", "site", *LIMITS)
MEMBERS = {"README.ru.md", "questions.jsonl", "responses.jsonl", "return.csv"}


def opaque(tag, key):
    return tag + sha(encode(["audit-v1", STUDY_ID, tag, key]))[:16]


def questions():
    values = {case:vals for case,(_,vals,_) in panels._sites()}
    tasks = {}
    counts = Counter()
    for q in panels.panel("aid"):
        m = q["meta"]
        if m["form"] not in ("copy","literal") and not (
                m["strength"] == 9 and m["form"] in ("numbers","posterior")):
            continue
        check(q["labels"]=="AB" and q["constrained"] and not pack.REJECT.search(q["text"]),
              "unapproved question")
        uid, site = opaque("M", q["uid"]), opaque("S", q["case"])
        check(uid not in tasks, "message ID collision")
        public = dict(uid=uid, site=site, values=values[q["case"]], prompt=q["text"])
        tasks[uid] = (public, q)
        counts[site,m["form"]] += 1
    sizes = {"copy":8, "literal":8, "numbers":16, "posterior":16}
    check(len(tasks)==2880 and len(counts)==240 and
          all(n==sizes[form] for (_,form),n in counts.items()), "question counts")
    return tasks


def collect(folder, lane, tasks):
    """Join responses via the digest of the exact query, verifying every log link."""
    family = lane["model"]
    path = folder / (family+".jsonl.gz")
    meta = json.loads((folder / (family+".json")).read_bytes())
    check(meta["study"]==lane["study"]==STUDY_ID and file_hash(path)==lane["archive"],
          "receipt differs from verified S4")
    model = meta["profile"]["reported"]
    requests = {sha(encode(gpu.body(model,[pub["prompt"],"AB",True,20261220,0,24]))):uid
                for uid,(pub,_) in tasks.items()}
    check(len(requests)==len(tasks), "request collision")
    previous = sha(encode(meta))
    stream = iter(read_lines(path))
    raw, valid_controls = {}, defaultdict(Counter)
    n = 0
    for n,(start,end) in enumerate(zip(stream,stream,strict=True),1):
        check(start["previous"]==previous and start["i"]==n and end["start"]==sha(encode(start))
              and end["error"] is None, "broken receipt")
        previous = sha(encode(end))
        uid = requests.get(start["request"])
        if uid is None:
            continue
        r = end["result"]
        check(uid not in raw and r["model"]==model, "duplicate or mismatched response")
        # All selected outputs in S4 are normally terminated JSON choices.
        # Refuse to pass through any unexpected free text, never fix or drop it.
        check(r["finish"]=="stop" and len(r["reply"])<=24, "inspect unexpected response")
        letter = json.loads(r["reply"])
        check(letter in ("A","B"), "inspect unexpected choice")
        raw[uid] = dict(profile=opaque("P",family), uid=uid, finish=r["finish"], raw=r["reply"])
        pub,q = tasks[uid]
        m = q["meta"]
        if m["form"] in ("copy","literal"):
            valid_controls[pub["site"]][m["form"]+"_"+str(m["target"])] += int(q["gold"]==letter)
    check(n==lane["received"]==lane["assigned"]==20848 and set(raw)==set(tasks),
          "wrong number of receipt matches")
    return raw.values(),valid_controls


def prepare(data, summary):
    report = json.loads(summary.read_bytes())
    lanes = {r["model"]:r for r in report["coverage"] if r["group"]=="seven"}
    check(set(lanes)=={"a7","c7"}, "wrong panel")
    tasks = questions()
    replies, expected = [], {}
    for family,lane in lanes.items():
        profile = opaque("P", family)
        response, controls = collect(data/"seven",lane,tasks)
        replies.extend(response)
        result = report["models"][family]
        margins = result["panels"]["aid"]["controls"]
        for field in DIRECT:
            kind, target = field.split("_")
            check(sum(c[field] for c in controls.values())==
                  margins[kind]["by_target"][target]["correct"], "S4 control disagreement")
        for row in result["block_detail"]["by_case"]:
            site = opaque("S",row["case"])
            key = profile, site
            check(site in controls and key not in expected and set(controls[site])==set(DIRECT),
                  "site mismatch")
            expected[key] = dict(received=48, valid=48, **controls[site],
                                 **{col:row[col] for col in CONTRAST})
        for field in CONTRAST:
            basis = result["panels"]["primary"] if field.startswith("block_") else result["block_detail"]["items"]
            check(sum(r[field] for (p,_),r in expected.items() if p==profile)
                  ==basis[field.removeprefix("block_")], "S4 paired totals")
    check(len(expected)==120 and len(replies)==5760, "review coverage")
    # Shuffle the two files separately. No UID encodes a target, hit or profile name.
    prompts = [tasks[k][0] for k in sorted(tasks)]
    replies.sort(key=lambda r:opaque("R", [r["profile"],r["uid"]]))
    return prompts,replies,expected


def template(keys):
    s = StringIO(newline="")
    w = csv.writer(s,lineterminator="\n")
    w.writerow(HEADER)
    for key in sorted(keys):
        w.writerow((*key, *([""]*len(LIMITS))))
    return s.getvalue().encode()


def package(prompts,replies,keys):
    check(all(set(p)=={"uid","site","values","prompt"} for p in prompts)
          and all(set(r)=={"profile","uid","finish","raw"} for r in replies), "export fields")
    files = {"README.ru.md": (HERE/"reviewer.ru.md").read_bytes(),
             "questions.jsonl": b"".join(encode(q)+b"\n" for q in prompts),
             "responses.jsonl": b"".join(encode(a)+b"\n" for a in replies),
             "return.csv": template(keys)}
    check(set(files)==MEMBERS, "unplanned file")
    files["SHA256SUMS"] = "".join(f"{sha(b)}  {k}\n" for k,b in files.items()).encode()
    buf = BytesIO()
    with ZipFile(buf,"w") as archive:
        for name,raw in files.items():
            archive.writestr(ZipInfo(name),raw,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(buf) as z:
        check(set(z.namelist())==set(files) and all(z.read(k)==b for k,b in files.items()),
              "zip content")
    return buf.getvalue()


def compare(path,expected):
    check(path.is_file() and path.stat().st_size<=65536, "review file size")
    seen, discrepancies = set(), []
    with path.open(encoding="utf-8-sig",newline="") as stream:
        rows = csv.reader(stream,strict=True)
        check(tuple(next(rows,[]))==HEADER, "use the original CSV header")
        for row in rows:
            key = tuple(row[:2])
            check(len(row)==len(HEADER) and key in expected and key not in seen,
                  "unexpected or duplicate row")
            seen.add(key)
            for k,s in zip(LIMITS,row[2:],strict=True):
                check(re.fullmatch("[0-9]{1,2}",s) and int(s)<=LIMITS[k], "invalid count for "+k)
                if int(s)!=expected[key][k]:
                    discrepancies.append(dict(profile=key[0], site=key[1], field=k,
                                              returned=int(s), reference=expected[key][k]))
    check(seen==set(expected), "incomplete return")
    return discrepancies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=DATA)
    parser.add_argument("--summary",type=Path,default=SUMMARY)
    commands = parser.add_subparsers(dest="action",required=True)
    commands.add_parser("build").add_argument("--out",type=Path,default=OUTPUT)
    commands.add_parser("compare").add_argument("returned",type=Path)
    a = parser.parse_args()
    prompts,replies,expected = prepare(a.data,a.summary)
    if a.action=="compare":
        diff = compare(a.returned,expected)
        print(encode(dict(csv_sha256=file_hash(a.returned), cells=len(expected)*len(LIMITS),
                          disagreements=diff, status="counts_differ" if diff else "counts_match",
                          independence_verified=False)).decode())
        return int(bool(diff))
    packet = package(prompts,replies,expected)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    if not a.out.exists():
        with a.out.open("xb") as f:
            f.write(packet)
    check(a.out.read_bytes()==packet, "output differs, use a fresh --out path")
    print(sha(packet),a.out,len(prompts),"prompts",len(replies),"responses")
    print("Internal packaging check only. No reviewer result." )
    return 0


if __name__=="__main__":
    raise SystemExit(main())
