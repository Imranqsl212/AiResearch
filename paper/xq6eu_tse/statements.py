"""Trace non-selector numbers and prose to claims and their independent checks.

Editorial classification is frozen in review/claims.tsv. The source fingerprints
are intentionally outside --write. A changed sentence must be reviewed again.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from math import comb,sqrt
from pathlib import Path
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from claims import INDEX
from design import BITS, PROFILES, REPEAT, clients, schedule
from records import (HERE, LOCK, PIDS, REGISTERED, SRC, Source, decode, file_hash,
                     render, require, sha, tabulate, wire)
from streams import MODELS,body

HIDE = re.compile(r"\\(?:xval|cite|label|ref|eqref|pageref|url)\{[^{}]*\}|\\href\{[^{}]*\}|\\(?:addlinespace|includegraphics)\[[^]]*\]|\\(?:begin|end)\{tabular\*?\}.*|\\cmidrule[^\n]+|\\IEEEtriggeratref.*|\\setlength\{\\tabcolsep\}\{.*?\}|\\multicolumn\{\d+\}|\\\[[\d.]+pt\]")
COUNT = re.compile(
    r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
    r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|"
    r"sixty|hundred|half|halves|twice|first|second|third)\b|\d+(?:,\d{3})*(?:\.\d+)*",re.I)

MANUAL = HERE/"review/claims.tsv"
SEALS = HERE/"review/reviewed.json"
DOC = ("manuscript","appendix")


def read(name):
    return decode((HERE/name).read_bytes())


def table(name):
    with (HERE/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def index(definitions,size,doc):
    assignment = {}
    for r in definitions:
        if r[doc]=="-":
            continue
        for block in r[doc].split(","):
            start,end = map(int,block.split("-"))
            require(1<=start<=end<=size,"text span "+block)
            for n in range(start,end+1):
                require(n not in assignment,"overlapping review spans")
                assignment[n] = r
    require(set(assignment)==set(range(1,size+1)),"unreviewed text")
    return assignment


def tokens(line):
    """Mask TeX controls, reference IDs, generated numbers and formatting."""
    if line.lstrip().startswith("%"):
        return []
    def blank(m):
        return " "*(m.end()-m.start())
    txt = HIDE.sub(blank,line)
    out = []
    for x in COUNT.finditer(txt):
        # TeX permits \tfrac18 for one eighth. In that position 18 is two arguments.
        if len(x.group())==2 and x.group().isdigit() and txt[:x.start()].endswith(
                (r"\frac",r"\tfrac",r"\dfrac")):
            out.extend((x.start()+i,v) for i,v in enumerate(x.group(),1))
        else:
            out.append((x.start()+1,x.group()))
    return out


def scan(documents,definitions):
    ids = [r["id"] for r in definitions]
    require(len(ids)==len(set(ids)) and all(re.fullmatch("[a-z_]+",k) for k in ids),"unique claim IDs")
    by_claim = {k:[] for k in ids}
    literals,uses = [],Counter()
    for d,lines in documents.items():
        mapping = index(definitions,len(lines),d)
        for n,line in enumerate(lines,1):
            r = mapping[n]
            cid = r["id"]
            by_claim[cid].append([d,n,line])
            uses[cid] += len(INDEX.findall(line))
            for col,v in tokens(line):
                literals.append(dict(id=cid,kind=r["kind"],document=d+".tex",line=n,column=col,
                                     token=v,evidence=r["evidence"]))
    require(all(by_claim.values()),"detached claim")
    # Include both the language of the claim record and the exact passage.
    return {r["id"]:sha(wire([r,by_claim[r["id"]]])) for r in definitions},literals,uses


def inventory():
    with MANUAL.open(encoding="utf8",newline="") as f:
        defs = list(csv.DictReader(f,delimiter="\t"))
    docs = {d:(HERE/(d+".tex")).read_text(encoding="utf8").splitlines() for d in DOC}
    return defs,docs


def check_sources(rows,definitions,docs):
    """The grouped register must include every individual selector source."""
    mapping={name+".tex":index(definitions,len(lines),name) for name,lines in docs.items()}
    roster,=[r for r in definitions if r["id"]=="roster"]
    for item in rows:
        r=(roster if item["document"]=="results/project_rows.tex" else
           mapping[item["document"]][int(item["line"])])
        require(item["source"] in r["evidence"].split(),
                "unlisted selector source "+item["source"]+" in "+r["id"])


def inspect_text(data):
    defs,docs = inventory()
    fingerprints,literals,uses = scan(docs,defs)
    previous = read(SEALS)
    changed = sorted(k for k in set(previous)|set(fingerprints) if previous.get(k)!=fingerprints.get(k))
    require(not changed,"review revised claims "+str(changed))
    counts = Counter(x["id"] for x in literals)
    form = data.obj(SRC+"osf_answers.json")["registration_responses"]
    direct = []
    for r in defs:
        cid=r["id"]
        sources = {}
        for ref in r["evidence"].split():
            if ref.startswith("S8/"):
                name,_,sub = ref[3:].partition("#")
                name = name if name.startswith("Statistics/") else SRC+name
                sources[name]=data.digests[name]
                if sub:
                    for i in sub.removeprefix("344-").split(","):
                        require(form["344-"+i],"registration locator")
            else:
                target = (HERE/ref).resolve()
                require(target.is_relative_to(HERE.resolve()) and target.is_file(),"missing source "+ref)
                sources[ref]=file_hash(target)
        direct.append(dict(**r,literals=counts[cid],selectors=uses[cid],reviewed_sha256=fingerprints[cid],
                           evidence_sha256=sha(wire(sources))))
    all_text = table("results/claims")
    check_sources(all_text,defs,docs)
    ledger = [x for x in all_text if x["document"] in ("manuscript.tex","appendix.tex")]
    require(sum(uses.values())==len(ledger),"selector reconciliation")
    extras = [x for x in all_text if x["document"]=="results/project_rows.tex"]
    require(len(extras)+len(ledger)==len(all_text) and len(extras)==12*len(PIDS),"roster cells")
    rows = (HERE/"results/project_rows.tex").read_text().splitlines()
    require(len(rows)==len(PIDS),"roster length")
    for n,(line,pid) in enumerate(zip(rows,PIDS,strict=True),1):
        require(line.startswith(pid+" & ") and all("/"+pid+"/" in key for key in INDEX.findall(line))
                and tokens(line)==[(2,pid[1:])],"roster row "+pid)
        literals.append(dict(id="roster",kind="registered design",document="results/project_rows.tex",line=n,
                             column=2,token=pid[1:],evidence="results/roster.csv results/projects.csv"))
    row, = [r for r in direct if r["id"]=="roster"]
    row.update(literals=row["literals"]+len(rows),selectors=row["selectors"]+len(extras))
    return direct,literals


def check_register():
    """Catch a changed note before sealing a manifest or rebuilding every table."""
    with Source() as data:
        claims,literals=inspect_text(data)
    previous=table("results/statements")
    require([r["id"] for r in previous]==[r["id"] for r in claims],
            "statement list changed, inspect before regenerating")
    changed=[r["id"] for r,p in zip(claims,previous,strict=True)
             if r["evidence_sha256"]!=p["evidence_sha256"]]
    require(not changed, "evidence changed for "+", ".join(changed)+
            ". Review the sources before regenerating statements.csv")
    for label,rows in (("statements",claims),("literal_numbers",literals)):
        render(HERE/"results"/(label+".csv"),tabulate(rows))


def parts(scope, expressions):
    for label,success in expressions:
        require(success,"verification failed "+scope+" / "+label)
        yield dict(scope=scope,assertion=label,result="matched")


def design_checks(data):
    f = data.obj(SRC+"osf_answers.json")["registration_responses"]
    def says(number,*txt):
        return all(word in f["344-"+str(number)] for word in txt)
    yield from parts("OSF",[
        ("Hidden minus shown, five points, one in twenty",says(2,"hidden minus shown","5 percentage points","20 calls")),
        ("One check and eight withheld calls",says(47,"one calibration input","a separate single check","eight held-out inputs")),
        ("Balanced rates and observations",says(40,"0.1 and 0.9","16 + 8 + 16 + 32 = 72","16 + 4 + 8 + 16 = 44")),
        ("Control counts and panel sizes",says(51,"30 project units","90 project","480 control","120 per target")),
        ("Five percent minimum lower endpoint and individual control margins",says(77,"at least 0.05","at least 75%","each target setting")),
        ("Bounded missing loss and unit failure loss",says(81,"zero to one","[-1,1]") and says(79,"unit loss")),
        ("One accelerator-hour reserve and clock ceiling",says(55,"at least one accelerator hour","21:30 UTC on 22 December 2026")),
        ("One-based order statistics",says(71,"CPython 3.11","random.Random(20261222)","randrange(30)","10,000","250 and 9750 (one-based)")),
        ("Precision examples at n = 30",says(53,"3.7, 7.5 or 11.2","2.045") and
            [round(2.045*s/sqrt(30),1) for s in (10,20,30)]==[3.7,7.5,11.2]),
        ("Profile tags, temperature, context and cap",says(86,*MODELS.values(),"Ollama 0.35.0","temperature zero",
            "seed 20261222","4096 context tokens","at most 24 generated tokens","no reasoning mode","A then B")),
        ("No blinding and previous access",says(14,"know earlier results") and "No blinding" in f["344-32"][0]),
        ("Ties go to option zero in observation strategies",says(83,"option 0 in physical ties")),
        ("Commitments and submission chronology",len(LOCK)==5 and all(h in f["344-86"] for h in LOCK.values())
         and REGISTERED.startswith("2026-12-22") and read("results/chronology.json")["files"]==9)])
    panel = clients(data)
    tasks = [t for t,prompt in schedule(panel,"main")]
    counts = Counter((t.pid,t.arm) for t in tasks)
    groups = Counter(t.pid for t in tasks)
    tab = table("results/roster")
    run = read("results/runtime.json")
    ctrl = table("results/controls")
    yield from parts("fixed panel",[
        ("30 x 2 x 4 x 10 client trace positions",len(panel)==30 and all(
             len(c.spec["inputs"])==10 and len(c.spec["options"])==2 and len(c.tests)==8 for c in panel.values())),
        ("Coincident outputs P05 P10 P25",[p for p,c in panel.items() if c.ambiguous]==["P05","P10","P25"]),
        ("Each pair has a distinguishing hidden input",all(any(c.mask) for c in panel.values())),
        ("No fixed check that passes both has a shared calibration",all(not c.ambiguous for c in panel.values() if c.both)),
        ("Three original failures",[(x["pid"],x["exception"]) for x in data.obj("Inputs/Executions/attempts.json")]==
             [("P01","PermissionError"),("P15","ValueError"),("P23","NotADirectoryError")]),
        ("CPython client and worker versions",all(data.obj("Inputs/Executions/"+p+"-0.json")["interpreter"].startswith("3.11.")
             for p in PIDS) and all(r["worker"]=="3.13.16" for r in table("results/timings"))),
        ("Q4_K_M and Tesla T4",all(run[k]["quant"]=="Q4_K_M" for k in PROFILES) and
            all(all(x["name"]=="Tesla T4" for x in data.obj("Inputs/Runs/"+job+"/result/panel/machine.json")["devices"].values())
                for job in ("c22m1","c22m2"))),
        ("Runtime tag and request controls",all(run[k]["model"]==MODELS[k] and
            all(body(run[k],"main","demo")["options"][name]==n for name,n in
                (("num_ctx",4096),("num_predict",24),("seed",20261222),("temperature",0)))
                 and not body(run[k],"main","demo").get("think",False) for k in PROFILES)),
        ("Rnj header and loader",run["rnj"]["loader"]["advertised_window"]==32768 and run["rnj"]["loader"]["mask"]==[0]*32
            and run["rnj"]["loader"]["option"]=="gemma3.attention.sliding_window=int:0"),
        ("Distinct owners and transitive blocks",len({r["owner"] for r in tab})==30 and
             {r["block"] for r in tab if " " in r["block"]}=={"P06 P07 P08 P21 P24","P09 P28"}),
        ("Two earlier support packages",read("results/context.json")["prior"]["support_overlap"]==["beautifulsoup4","wcwidth"]),
        ("Per-arm schedule",all(tuple(counts[p,arm] for arm in ("copy","named","hidden","stated","posterior"))
             ==((8,8,4,8,16) if c.ambiguous else (8,8,8,16,32)) for p,c in panel.items())),
        ("44 or 72, 480 controls per profile, 6228 requests",Counter(groups.values())=={44:3,72:27}
             and len(tasks)*len(PROFILES)==6228 and sum(t.arm in ("copy","named") for t in tasks)==480),
        ("Six control margins of 120 per profile, cutoff 90",len(ctrl)==18 and Counter(x["profile"] for x in ctrl)==dict.fromkeys(PROFILES,6)
            and all(x["scheduled"]=="120" and (int(x["correct"])>=90)==(x["at_threshold"]=="True") for x in ctrl)),
        ("Only Rnj copying B misses",[(x["profile"],x["arm"],x["target"],x["correct"]) for x in ctrl if x["at_threshold"]=="False"]
             ==[("rnj","copy","B","81")]),
        ("Six specified supplementary projects",REPEAT==("P01","P05","P07","P17","P23","P30") and says(86,*REPEAT))])

def calculations():
    report=read("results/summary.json")
    figures=table("figures/projects")
    effects=table("results/projects")
    risks={r["profile"]:r for r in table("results/risks") if r["arm"]=="stated"}
    ratios=[(r["metric"],r["numerator"],r["denominator"]) for r in table("results/denominators")
            if r["profile"]=="panel" and r["arm"]=="stated"]
    bounds={r["scope"]:r for r in table("results/bounds")}
    missing=bounds["unadapted_loader"]
    baseline = sum(F(int(r["changed"]),16) for r in effects)/30
    masks = {r["project"]:r["mask"].count("1") for r in figures}
    observed = sum(F(x["panel_delta_exact"]) for x in effects)/30
    m = read("results/mechanism.json")
    pieces = table("results/h1_decomposition")
    axes = {r["axis"] for r in pieces}
    available = sum(F(int(q["changed"]),20) for q in effects if q["shared"]=="0")/30
    differences = [F(x["panel_delta_exact"]) for x in effects]
    weight_rows = {r["scope"]: r for r in table("results/sensitivity_results")}
    def witness(profile, projects):
        # Use saved project contrasts and explicit *positive* product weights.
        # check_mechanism.py separately proves optimality from raw responses.
        heavy = set(projects.split())
        require(heavy <= {r["project"] for r in effects}, "joint-weight witness")
        total = sum((1 + (r["project"] in heavy)) * (1 + (p == profile)) *
                    F(r[p+"_delta_exact"]) for r in effects for p in PROFILES)
        return total / (4*(len(effects)+len(heavy)))
    joint = weight_rows["relative_product_2"]
    groups = [r for r in table("results/layout_consistency")
              if r["project"]=="all" and r["profile"]=="panel" and r["arm"]=="stated"]
    z=m["concentration"]["first_nonnegative"]
    yield from parts("post hoc accounting",[
        ("Same project mass, rate advantage and eight inputs",
         F(8,10)*(m["improved_calls"]-m["worse_calls"])/(30*3*16*8)==observed==F(-3,400)),
        ("All partitions recover both arm means with unchanged weights",
         len(axes)==m["partitions"]==22 and all(
            sum(F(r[key]) for r in pieces if r["axis"]==axis)==target
            for axis in axes for key,target in (("hidden_mass_exact",baseline),
                ("stated_mass_exact",baseline-observed),("mass_exact",1)))),
        ("Optimal gain from distances alone",available==F(149,600) and baseline-available==F(7,75)),
        ("Weight ratio reaching zero",
         sum(v for v in differences if v>0)*F(73,19)+sum(v for v in differences if v<0)==0),
        ("Separate twofold changes preserve the sign but product weights can reverse it",
         max(F(weight_rows[k]["high_exact"]) for k in ("relative_weight_2","relative_profile_2")) < 0
         and F(joint["low_exact"]) == witness("olmo","P03 P04 P06 P07 P08 P11 P12 P22 P26 P29")
         and F(joint["high_exact"]) == witness("gemma","P01 P09 P16 P17 P20 P21 P24 P30") > 0),
        ("First possible nonnegative subset",
         z["sets"]==comb(30,z["omitted"]) and
         sum(sorted(differences)[z["omitted"]-1:])<0<=sum(sorted(differences)[z["omitted"]:])),
        ("Stable nonmodal groups retained by check",
         len(groups)==1 and [int(groups[0][k]) for k in
            ("decisive","stable_decisive","stable_modal","stable_nonmodal","masked_nonmodal")]==[324,98,45,53,42]),
        ("Switches and withheld differences",m["pairs"]==2*m["hidden"]==m["switches"]+m["same_files"] and
         m["improved_calls"]+m["worse_calls"]+m["tied_calls"]==m["changed_calls"]==840)])
    # Independently verify the two-rate equations for every possible distance.
    for k,o,t,a,b in product(range(9),BITS,BITS,BITS,BITS):
        d=F(k,8)
        for y,r in ((a,F(1,10)),(b,F(9,10))):
            prior=r if t==o else 1-r
            integrated=prior*(t!=y)*d+(1-prior)*(1-t!=y)*d
            signed=d*(F(1,2)-F(2,5)*(2*y-1)*(2*o-1)*(1 if r>F(1,2) else -1))
            require(integrated==signed,"signed choice")
        pair=d*((F(1,10) if a!=o else F(9,10))+(F(1,10) if b==o else F(9,10)))/2
        direction=(a!=o and b==o)-(a==o and b!=o)
        require(d/2-pair==direction*F(k,20),"rate pair reduction")
    for r,point in zip(effects,figures,strict=True):
        p=r["project"]
        require(p==point["project"] and masks[p]==int(r["changed"]),"plot point")
        gain=F((int(point["correct"] or 0)-int(point["reversed"] or 0))*masks[p],20*24)
        require(gain==F(r["panel_delta_exact"])==F(point["panel_pp"])/100,"project formula "+p)
        require(gain==sum(F(r[q+"_delta_exact"]) for q in PROFILES)/3,"profile weights "+p)
    suite=table("results/suite_cells")
    for r in suite:
        n,k=int(r["different"]),int(r["k"])
        joint=F(r["wrong"])*(n>0)*F(comb(9-n,k),comb(9,k))
        require(joint==F(r["exact_joint"]),"test allocation")
    layouts=table("results/layout_totals")
    exact=table("results/exact_bootstrap")
    q9, = [r for r in figures if r["project"]=="P09"]
    yield from parts("arithmetic",[
        ("Two-rate identities for k = 0 through 8",len(figures)==30),
        ("Each panel mean uses all three profiles and 24 informative rate pairs",len(effects)==30 and observed==F(-3,400)),
        ("Opposing profile contrasts cancel at P09",q9["correct"]==q9["reversed"]=="3" and
         F(q9["olmo_pp"])==-F(q9["gemma_pp"])!=0 and F(q9["panel_pp"])==0),
        ("No gain on shared outcomes",all(F(r["panel_delta_exact"])==0 for r in effects if r["shared"]=="1")),
        ("Baseline tie and oracle risk",baseline==F(41,120) and all(abs(F(risks[k]["risk_pct"])/100-baseline)<F(1,10**11)
         for k in ("A","B","keep","switch","observe","opposite")) and F(risks["known_request"]["risk_pct"])==0),
        ("Sign, bounds and direction of H1",report["primary"]["decision"]=="negative" and
          F(report["primary"]["exact_low"])<observed<F(report["primary"]["exact_high"])<0),
        ("No complete project in the strict runtime comparison",missing["complete_projects"]=="0" and
         missing["complete_blocks"]=="60" and F(missing["low_pp"])<0<F(missing["high_pp"])),
        ("All equally likely project index tuples",int(exact[0]["samples"])==30**30 and int(exact[1]["samples"])==25**25),
        ("Four layouts without posterior and eight with it",all(int(x["decisions"])==int(x["groups"])*
            (8 if x["arm"]=="posterior" else 4) for x in layouts)),
        ("Every project has a posterior switch",all(int(r["switches"])>0 for r in table("results/cases"))),
        ("Any discrepancy across eight inputs versus one randomly selected call",ratios==[
          ("any_given_pass","107/300","763/900"),("mismatch_given_pass","83/360","763/900"),
          ("passed_given_mismatch","83/360","419/1200")]),
        ("All sizes 1 through 8, 510 proper nonempty subsets",len(suite)==720 and
         sum(comb(9,k) for k in range(1,9))==510 and set(int(r["k"]) for r in suite)==set(range(1,9))),
        ("No masked error under a trusted calibration check",all(F(r["silent"])==0 for r in
         table("results/triage_cells") if r["rule"]=="unresolved_calibration")),
        ("Effect compared across all archived projections",sum(int(r["fields"]) for r in table("results/agreement"))
         ==report["compared_fields"])])


def secondary(data):
    context=read("results/context.json")
    example=read("results/casebook.json")["example"]
    trace=table("results/reader_cases")
    visible=table("results/exposure")
    runs=read("evidence/reexecution.json")
    up=table("results/upstream_projects")
    ext=read("results/assertions.json")
    url=table("results/assertion_links")
    hist=read("results/history.json")
    q=hist["prior_letter"]["Qwen3"]
    anon=hist["check_7b"]
    gh=hist["repository_sample"]
    apps=read("results/applications.json")
    transport=table("results/transport")
    source=table("results/upstream_items")
    cap=table("results/sample_b")
    paired=[r for r in table("results/assertion_pairs") if r["measured"]=="1"]
    yield from parts("specific witnesses",[
        ("All 2400 repeated calls",sum(x["calls"] for x in runs["results"])==2400 and runs["ended"].startswith("2026-12-26")),
        ("P03 source and witness",example["project"]=="P03" and (example["x"],example["y"])==(1686,1689)
          and example["p0"]=="9/10" and (example["a"],example["b"])==("A","B") and example["wire"]==6
          and F(str(example["left_loss_pct"]))/100==F(1,10)*F(6,8)==F(3,40)
          and F(str(example["right_loss_pct"]))/100==F(9,10)*F(6,8)==F(27,40)),
        ("P03 and P20 native differences",[(r["project"],int(r["input_index"]),r["ignore_key_order_diff"])
           for r in trace if r["native_diff"]=="1"]==[("P03",7,"1"),("P20",7,"0")]),
        ("Five reader projects",set(x["project"] for x in trace)=={"P03","P04","P05","P07","P20"}
          and context["toml"]["overlap"]==1),
        ("Within-prompt whole-value overlaps",[(x["project"],x["exact"],x["projected"]) for x in visible if x["projected"]]==
           [("P06","shown","shown"),("P12","","code"),("P13","shown","shown"),("P19","code","code"),("P26","option","option")]),
        ("Distinct one-file parse failure and three capped projects",[x["project"] for x in up if int(x["failed"])]==["P06"] and
         [x["project"] for x in up if int(x["unique"])>32]==["P10","P17","P29"] and all(int(x["selected"])<=32 for x in up)),
        ("Typed joint rejections on additional release arguments",Counter((r["project"],r["file0"]) for r in source
           if r["result"]=="same_exception")=={("P09","raises InvalidCodepoint"):1,("P18","raises ValueError"):2,
                                               ("P29","raises ParseError"):4}),
        ("Three initially matched explicit expectations, all file 1",ext["explicit_matched"]==ext["explicit_agree"]==3 and
           ext["by_mode"][1]["sites"]==0 and ext["by_mode"][2]["only1"]==3 and ext["matched_projects"]==5),
        ("Two initially matched URLs each with the opposing expectation",len(paired)==2 and all(
            x["project"]=="P10" and x["baseline_match"]=="only0" and x["specified_match"]=="only1" for x in paired)),
        ("No risk change in P10",len(url)==24 and sum(int(x["switch"]) for x in url)==9
         and all(x["first_loss"]==x["second_loss"]=="5/16" for x in url)),
        ("OLMo URL switch and reuse across three release arguments",
         [(r["first_file"],r["second_file"]) for r in url if
          (r["profile"],r["first_seq"],r["second_seq"])==("olmo","1559","1571")]==[("0","1")]
         and Counter((r["profile"],r["first_seq"],r["second_seq"],r["first_file"],r["second_file"])
                     for r in table("results/cap_links") if r["opposing_change"]=="1")==
             Counter({(r["profile"],r["first_seq"],r["second_seq"],r["first_file"],r["second_file"]):3
                      for r in url if r["switch"]=="1"})),
        ("P02 overlap with two source assertions",[(r["project"],r["match"]) for r in table("results/assertion_sites")
          if r["origin"].startswith("hidden")]==[("P02","both"),("P02","both")])])
    yield from parts("earlier evidence",[
        ("Qwen3 on 60 packages",q["direct"]["sites"]==q["evidence"]["sites"]==60 and
         (q["direct"]["pass"],q["evidence"]["pass"])==(50,0) and
         [q["evidence"][k] for k in ("pairs","same","both","opposite")]==[120,107,6,7]),
        ("Separate single, menu and full layout gains",len(anon)==2 and
         [[r[k]["gained"] for k in ("single","menu_order","all_presentations")] for r in anon.values()]==[[81,4,0],[40,1,0]]),
        ("a7 and c7 in the separate display series",[(r["profile"],r["changed"]) for r in hist["separate_display"]
          if r["arm"]=="literal_posterior"]==[("a7",45),("c7",78)]),
        ("14 tagged releases with one parse failure",hist["extension"]["projects"]==14 and hist["extension"]["parse_failures"]==1),
        ("Three disjoint frames with separate rotation cap",set(r["frame"] for r in cap)==set("RET") and
           all(int(r["n"])<=200 for r in cap if r["scope"]=="rotation")),
        ("15 prior profiles per comparison",all(int(r["better"])+int(r["worse"])+int(r["equal"])==15
          for r in table("results/sample_c"))),
        ("One service limit, one duplicate, two HTTP 429s",gh["statuses"]["service_limit"]==gh["statuses"]["duplicate_commit"]==1
           and gh["http_statuses"]["429"]==2),
        ("Distinct transport digests, exact tag matches and six blobs",Counter(x["panel"] for x in transport)==
           {"S5":14,"S9":12,"blob":6} and all(x["original_archive_sha256"]!=x["fixed_download_sha256"]
           for x in transport if x["panel"]!="blob") and all(x["original_archive_sha256"]==x["tag_download_sha256"]
           for x in transport if x["panel"]=="S5")),
        ("HTTPX versions, both orders",set(x["version"] for x in data.obj(SRC+"httpx_wheels.json")
           if x["package"]=="httpx")=={"0.27.2","0.28.0"} and apps["httpx"]["calls"]==
           4*sum(x["measured"] for x in apps["httpx"]["conditions"].values())),
        ("Kombu two paired switches, one decode exception and a nested type difference",
          apps["kombu"]["nested_type"]=={"False":"str","True":"bytes"} and all(
           apps["kombu"]["receipts"][k]==v for k,v in (("complete_pairs",2),("false_to_true",2),
            ("UnicodeDecodeError",1),("probes_True",4),("probes_False",4))))])


def additional():
    """Check the post-study claims against the unsummarized cells."""
    cases = {r["project"]:r for r in table("results/cases")}
    points = table("results/consumer_inputs")
    report = read("results/consumers.json")
    p11,p19,p21 = report["examples"]
    fig = table("figures/receiver")
    identity,swapped = [[1.,0.]],[[0.,1.]]
    both = ("withheld","release")
    def agg(source, key, factor=None):
        return sum(int(r[key])*(int(cases[r["project"]][factor]) if factor else 1)
                   for r in points if r["source"]==source)

    # The per-project panel is already an average of these same three profiles.
    cells = [r for r in table("results/consumer_profiles") if r["profile"] in PROFILES]
    risks = table("results/consumer_risks")
    for row in risks:
        refs = [r for r in cells if all(r[f]==row[f] for f in ("arm","source","endpoint"))]
        require(len(refs)==3*int(row["projects"]) and
                Counter(r["profile"] for r in refs)==dict.fromkeys(PROFILES,int(row["projects"])),
                "readback profiles")
        require(sum(F(r["weight_lost"])/F(r["weighted_calls"]) for r in refs)==len(refs)*F(row["loss"]),
                "equal project weights for readers")
    coords = table("results/coordinate_totals")
    yield from parts("downstream operations", [
        ("P11 answers, selected encoders and probability order",
          [(r["sequence"],r["reply"],r["file"],r["first"],r["p_first"],r["risk"]) for r in fig]==
          [("320","B","0","False","1/10","27/40"),("326","A","1","True","9/10","3/40")]
          and [r["encoded"] for r in fig]==p11["producer"]==["_ibE?","?_ibE"]),
        ("P11 decoder swap cancels on the diagonal",
          p11["argument"]==identity and p11["consumer_by_file_and_setting"]==
          [[identity,swapped],[swapped,identity]]),
        ("P19 one or two patch operations recover the same dictionary",
          [len(x) for x in p19["producer"]]==[1,2] and
          all(x==p19["argument"] for row in p19["consumer_by_file_and_setting"] for x in row)),
        ("P21 fixed dot splitter changes nested lookup",
          [r[0] for r in p21["consumer_by_file_and_setting"]]==[{"x":{"y":2}},{"x_y":2}]),
        ("Three projects plus two release collections, four producers and two orders",
          Counter((r["project"],r["source"]) for r in points)==
          {("P11","withheld"):8,("P19","withheld"):8,("P21","withheld"):8,("P11","release"):10,("P19","release"):2}
          and len(points)*4*2==report["producer_calls"]==288 and 2*report["producer_calls"]==report["reader_calls"]),
        ("Matched decisions and application counts",all(
            (sum(int(cases[p]["row_pairs"]) for p in projects),
             sum(int(cases[p]["switches"]) for p in projects),agg(s,"producer","switches"),
             sum(int(cases[r["project"]]["row_pairs"]) for r in points if r["source"]==s))==expected
            for s,projects,expected in (("withheld",["P11","P19","P21"],(144,23,116,1152)),
                                        ("release",["P11","P19"],(96,17,98,576))))),
        ("Changed outputs at the three stages",
          [[agg(s,k,"switches") for k in ("producer","fixed0","fixed1","coordinated")] for s in both]==
          [[116,84,84,0],[98,90,90,0]] and all(r["fixed0"]==r["fixed1"] for r in points)),
        ("Equal-project recovery failure versus pooled path count",
          [agg(s,"both_miss_same") for s in both]==[0,6] and len(risks)==18 and
          all(r["project"]=="P11" for r in points if r["both_miss_same"]=="1") and
          all(F(r["loss"])==0 and F(r["input_failure"])==(F(6,10)/2 if r["source"]=="release" else 0)
              for r in risks if r["endpoint"]=="coordinated")),
        ("Both grid projections give the same changed scalar counts and digests",
          len(coords)==4 and all(r["paths"]==r["projection_matches_readback"] and
            (int(r["changed"]),int(r["scalars"]))==((0,24) if r["source"]=="withheld" else (14,78))
            and F(r["max_abs"])<=F(1,2*10**5) for r in coords))])

    calls = table("results/mix_calls")
    extrema = table("results/mix_zero")
    blocks = {(r["project"],r["arm"]):r for r in table("results/mix_blocks")}
    for row in extrema:
        arm = row["arm"]
        lower,upper = [],[]
        for pid in PIDS:
            x = [F(r["hidden"])-F(r[arm]) for r in calls if r["project"]==pid]
            block = blocks[pid,arm]
            m = 24 if arm=="stated" else 48
            coefficient = F(2,5)*(int(block["correct"])-int(block["reverse"]))/m
            require(len(x)==8 and set(x)<={0,coefficient}, "two per-input levels")
            leave = [(sum(x)-v)/7 for v in x]
            lower.append(min(leave))
            upper.append(max(leave))
        require(sum(lower)==30*F(row["omit_min"]) and sum(upper)==30*F(row["omit_max"]),
                "extreme omission means")
    witnesses = table("results/mix_witnesses")
    yield from parts("call frequencies", [
        ("Exact omission bounds and two-level representation",len(calls)==240 and len(extrema)==4),
        ("Eight nonnegative counts summing to eight",read("results/mix.json")["compositions"]==comb(15,7)),
        ("Attaining weights cover each project",Counter(r["project"] for r in witnesses)==dict.fromkeys(PIDS,66)),
        ("Common and mean caps reaching zero",all(
            len(rows)==30 and sum(F(r["effect"]) for r in rows)==0 and
            (max(F(r["tv"]) for r in rows) if s=="each" else sum(F(r["tv"]) for r in rows)/30)==cap
            for s,cap in (("each",F(23,48)),("mean",F(3,16)))
            for rows in [[r for r in witnesses if r["scope"]==s and r["kind"]=="zero" and r["arm"]=="stated"]]))])

    join = table("results/selection_join")
    repeated = table("results/selection_revisions")
    early,late = [Counter(r["priority"] for r in join if r["frame"]=="E" and
                         r["eligible"]=="True" and r["segment"]==s) for s in ("interim","continuation")]
    overlap = sum(min(F(early[k],early.total()),F(late[k],late.total())) for k in early|late)
    yield from parts("repository selection", [
        ("Shared E stratum and smaller weight",len(join)==700 and early.keys()&late.keys()=={"0 2 2"}
            and early["0 2 2"]==2 and late["0 2 2"]==7 and overlap==F(2,61)),
        ("One duplicate scan and four positions at the compressed limit",len(repeated)==6 and
            Counter(r["status"] for r in repeated)=={"ok":1,"duplicate_commit":1,"compressed_limit":4}
            and len({r["revision"] for r in repeated})==2)])



def extended():
    """Cross-links added in the release-metadata and study-design checks."""
    from inventory import EDITION_URL
    from records import ROOT
    extra=read("results/cap.json")
    public=table("results/upstream_items")
    rest=table("results/cap_items")
    full=public+rest
    ids={(r["project"],r["input_sha256"]) for r in full}
    counts=Counter(r["project"] for r in full)
    differences=Counter(r["project"] for r in full if r["different"]=="1")
    ranges={r["metric"]:r for r in table("results/cap_ranges")}
    series={r["series"]:r for r in table("results/cap_profiles")
            if r["group"]=="measured" and r["profile"]=="panel"}
    changes=table("results/cap_links")
    statements=table("results/cap_modes")
    explicit,=[x for x in statements if x["series"]=="union" and x["mode"]=="explicit1"]
    average=sum(F(differences[p],n) for p,n in counts.items())/len(counts)
    extremes={k:sum(F(f(n,differences[p]),min(n,32)) for p,n in counts.items())/len(counts)
              for k,f in (("low",lambda n,d:max(0,min(n,32)+d-n)),("high",lambda n,d:min(32,d)))}
    yield from parts("Release cap",[
        ("All additional arguments in both orders and six unsupported exceptions overall",
         len(ids)==len(full)==extra["union"] and len(rest)*8==extra["extra_calls"] and
         [(r["project"],r["file0"],r["file1"]) for r in rest if not int(r["supported"])]==
         [("P29","raises ParseError","raises ParseError")] and
         sum(r["supported"]=="0" for r in full)==6),
        ("All P17 arguments return None in both series",
         counts["P17"]==78 and all(r["file0"]==r["file1"]=="value NoneType"
                                    for r in full if r["project"]=="P17")),
        ("Capped and full equal-project percentages differ by less than 0.11 point",
         abs(average-F(ranges["equal_project_pct"]["actual"]))<F(11,10000)
         and round(float(100*average),10)==float(series["union"]["equal_project_pct"])
         and F(series["union"]["pooled_pct"])<F(series["capped"]["pooled_pct"]) and
         all(v==F(ranges["equal_project_pct"][k]) for k,v in extremes.items())),
        ("All three URL pairs have opposing expectations at the same registered loss",
         len(changes)==72 and len({x["input_sha256"] for x in changes})==3
         and all(x["project"]=="P10" and x["omitted_first"]!=x["explicit_first"]
                 and x["omitted_second"]!=x["explicit_second"] for x in changes)
         and {x["profile"]+x["first_seq"] for x in changes if x["opposing_change"]=="1"}==
             {x["profile"]+x["first_seq"] for x in table("results/assertion_links")
              if x["switch"]=="1" and x["first_loss"]==x["second_loss"]=="5/16"}
         and extra["opposing_changes"]==3*9 and extra["matched_sites"]==65
         and extra["explicit_linked"]==extra["explicit_agree"]==int(explicit["only1"])==4)])
    replay=read("results/dispatch.json")
    groups=table("results/dispatch")
    primary={r["project"]:r for r in table("results/projects")}
    c=replay["calls"]
    limits={r["scope"]:r for r in table("results/harness_bounds")}
    yield from parts("Direct replay",[
        ("Three initial driver failures and 117 client batches",
         replay["complete"] and replay["core_attempts"]==3 and replay["batches"]==3*(29+10)
         and replay["receipt_sha256"]==file_hash(HERE/"evidence/dispatch.jsonl")),
        ("Nine calls per eligible reply, separate controls and keyword checks",
         replay["decisions"]==sum(int(r["decisions"]) for r in groups)==6228-3*480
         and replay["default_calls"]==sum(int(r["default_calls"]) for r in groups)==9*replay["decisions"]
         and c["reference"]==c["override"]==20*replay["batches"]
         and c["withheld"]==8*c["check"]==8*replay["decisions"]),
        ("Allowed exceptions and agreement with independently scored project arms",
         len(groups)==replay["blocks"]==len(primary)*3*3
         and c["check_raises"]+c["withheld_raises"]==sum(int(r["raises"]) for r in groups)
         and all(F(row["risk_pct"])==F(primary[row["project"]][row["profile"]+"_"+row["arm"]+"_pct"])
                 for row in groups)),
        ("Intersections of original driver and loader requirements",
         int(limits["initial_client_driver"]["complete_blocks"])==(30-3)*3
         and int(limits["both"]["complete_blocks"])==(30-3)*2
         and all(F(limits[k]["low"])<0<F(limits[k]["high"]) for k in ("initial_client_driver","both")))])
    prior=read("evidence/predecessor.json")
    old=(ROOT/SRC/"article.md").read_text()
    cite=prior["records"][0]
    current=(HERE/"manuscript.tex").read_text()
    yield from parts("editions",[
        ("The hyperlink and earlier AI disclosure identify the archived draft",
         cite["url"]==EDITION_URL+"article.md" and cite["url"] in current
         and sha(old.encode())==cite["sha256"] and "OpenAI Codex (GPT-6)" in old
         and "select candidate libraries" in old and "execution service" in old)])
    lengths=table("results/token_lengths")
    heads=read("evidence/gguf.json")
    n=read("results/length_summary.json")
    logs=read("results/runtime.json")
    repeats=[r for r in lengths if r["mode"]=="repeat"]
    changes=table("results/repeat_changes")
    p17,=[r for r in changes if r["profile"]=="olmo" and r["pid"]=="P17"]
    yield from parts("recorded prompt lengths",[
        ("Tokenizer profiles and exact Rnj prefix",len(heads)==4 and
         all(h["tokenizer_info"]==logs[h["profile"]]["tokenizer_info"] for h in heads)
         and heads[1]["first65536"]==read("evidence/collection.json")["header_sha256"]),
        ("All thirteen message streams have the expected source-derived lengths",
         len(lengths)==13 and n["runner"]==sum(int(r["runner_matches"]) for r in lengths)==14534
         and all(int(r["bare_matches"])==0 and r["runner_matches"]==r["n"] for r in lengths)),
        ("The double-marker prediction differs by one throughout Gemma",
         all(r["framed_residuals"]==("-1:" if r["profile"]=="gemma" else "0:")+r["n"] for r in lengths)
         and n["gemma_one"]==n["gemma"]==4710 and n["both"]==9824),
        ("Repeat identities, terminal changes and behavior",
         all(r["wire_equal"]==r["count_equal"]==r["n"]=="404" for r in repeats)
         and len(changes)==sum(int(r["n"])-int(r["raw_equal"]) for r in repeats)==9
         and sum(int(r["changes"]) for r in changes)==39),
        ("The four altered H1 decisions passed both checks",
         len([r for r in changes if r["scope"]=="H1" and r["both_pass"]=="1"])==
         sum(r["scope"]=="H1" for r in changes)==4),
        ("P17 repeat changes five outputs under 9 to 1 odds",
         [p17[k] for k in ("main_index","repeat_index","main_file","repeat_file","changes",
                           "main_mismatch_80","repeat_mismatch_80")]==["772","124","0","1","5","5","45"])])
    moves=table("results/loader_moves")
    x=table("results/loader_crossings")
    seq=[r for r in table("results/loader_witnesses")
         if r["states"]=="valid" and r["threshold"]=="positive_mean"]
    yield from parts("conditional sensitivity",[
        ("A valid hidden response change has zero effect",
         len(moves)==684 and sum(r["arm"]=="hidden" for r in moves)==228
         and all(r["original"]==r["switched"] for r in moves if r["arm"]=="hidden")),
        ("The valid first crossing requires 14 and reaches a positive mean",
         len(seq)==14 and Counter(r["project"] for r in seq)==dict(P07=8,P15=6)
         and all(r["gain_units"]=="64" for r in seq)
         and int(seq[-2]["cumulative_units"])==-32 and int(seq[-1]["cumulative_units"])==32
         and all(F(r["predecessor_pp"])<=(5 if r["threshold"]=="benchmark_mean" else 0)
                 <=F(r["attained_pp"]) for r in x))])
    ep=read("results/loader_endpoint.json")
    valid,distinct,invalid,_=ep["comparisons"]
    peak=valid["levels"][2]
    example=valid["crossings"]["seeded"]["witness"]
    bad=invalid["crossings"]["seeded"]["witness"]
    yield from parts("post hoc upper endpoint",[
        ("The first qualifying valid switches are triples in either resampling calculation",
         [r["peak"]["seeded"] for r in valid["levels"]]==[113,231,488] and
         [40*r["peak"]["empirical"]>30**30 for r in valid["levels"]]==[False,False,True] and
         all(v["k"]==3 for s in (valid,distinct) for v in s["crossings"].values()) and
         ep["original"]["sum"]+3*64==example["sum"]<0 and example["seeded"]==[-1432,120]),
        ("Counts include all triples in the denominator and retain ties at zero",
         peak["all_sets"]==comb(len(moves),3) and peak["positive_sets"]==comb(219,3)
         and peak["seeded_sets"]==peak["hits"]["both"]+peak["hits"]["only_seeded"]==21012
         and peak["empirical_sets"]==peak["hits"]["both"]+peak["hits"]["only_exact"]==27296
         and peak["hits"]["both"]==20628),
        ("One completed invalid hidden reply can move just the upper endpoint past zero",
         len(bad["operations"])==1 and bad["operations"][0][0]=="invalidate" and
         ".hidden." in bad["operations"][0][1] and bad["seeded"][0]<bad["sum"]<0<bad["seeded"][1]
         and ep["repeat"]["h1"]==132 and ep["repeat"]["primary_delta_units"]==0)])
    scenarios=table("results/design_scenarios")
    cc=[r for r in scenarios if (r["n"],r["mean_pp"],r["method"])==("30","5","finite_draws")]
    yield from parts("hypothetical designs",[
        ("Probability of a positive project delivers five points across three supports",
          len(cc)==3 and all(F(r["amplitude_pp"])*(2*F(r["p_positive"])-1)==5 for r in cc)),
        ("A lower bound above the benchmark also meets the direction rule",len(scenarios)==72 and
         all(0<=F(r["benchmark_pct"])<=F(r["direction_pct"])<=100 for r in scenarios))])
    order=table("results/sequence_boundaries")
    rowblocks=[r for r in order if r["series"]=="rows"]
    unique=[r for r in order if r["series"]=="rate_distinct"]
    example,=[r for r in rowblocks if r["profile"]=="olmo" and r["project"]=="P26"]
    def totals(pool,items):
        return [sum(int(r[k]) for r in pool) for k in items.split()]
    yield from parts("sensitivity to execution order",[
        ("Retain all row-order and rate comparisons across 90 blocks each",
         len(order)==180 and len(rowblocks)==90 and len(unique)==81 and
         totals(order,"pairs switches")==[2052,351]),
        ("Row-order lower certificates and exhaustive one and two boundary limits",
         totals(rowblocks,"minimum uncovered_0 uncovered_1 uncovered_2 changed_calls_1 changed_calls_2")==
         [139,271,73,15,384,79] and all(len(r["witness"].split())==int(r["minimum"]) for r in rowblocks)),
        ("P26 disjoint row-order intervals and rate comparison totals",
         example["witness"]=="1506-1517 1530-1540 1543-1546 1552-1554" and example["switches"]=="9"
         and totals(unique,"switches uncovered_1 uncovered_2")==[72,9,1])])
    cases=table("results/file_pairs")
    full=[r for r in cases if r["scope"]=="full"]
    groups=Counter(x["blob"] for x in full if x["total"]=="1")
    model=table("results/file_effect")
    yield from parts("historical same-case comparisons",[
        ("Matched training sets and common test group",
         len(full)==477 and len(cases)==809 and len({x["slot"] for x in full})==56
         and sum(int(x["train_F"])<int(x["train_P"]) for x in full)==213
         and groups.total()==76 and max(groups.values())==66),
        ("Both tie policies and every case reconcile before rounding",
          all(F(r["size"+k])+F(r["composition"+k])==F(r["total"+k])
              for r in cases for k in ("","_tieL")) and len(model)==24
          and all(abs(F(r["total_pp"])-F(r["size_pp"])-F(r["composition_pp"]))<=F(1,10**9) for r in model))])


def caller_checks():
    """Cross-table checks on the retrospective order, reader and source claims."""
    def only(name, **filters):
        return [r for r in table("results/"+name)
                if all(r[k]==v for k,v in filters.items())]

    def unique(name, **filters):
        row, = only(name,**filters)
        return row

    metrics = {r["policy"]:r for r in only("sort_risks",scope="main",profile="panel")}
    losses = {arm:F(r["loss"]) for arm,r in metrics.items()}
    pair = unique("sort_switches",scope="main",profile="panel",project="all")
    first,second = (int(pair[k]) for k in ["first_calls","second_calls"])
    spread = losses["low"]-losses["high"]
    order = unique("sort_intervals",left="low",right="high")
    pp = F(4,5)*(first-second)/(30*3*16*8)
    switches = only("sort_links",mode="main")
    examples = {r["policy"]:F(r["loss"]) for r in
                only("sort_cells",scope="main",profile="panel",project="P09")}
    groups = [list(v for v in switches if v["project"]=="P09" and v["profile"]==p)
              for p in PROFILES]
    grid = {r["project"]:(F(r["low"]),F(r["high"])) for r in
            only("convention_cells",profile="panel",level="project",contract="both")}
    limit = F(unique("convention_limits",profile="panel",level="project",condition="common")["shared_min"])
    slopes = {(r["scope"],r["profile"]):F(r["slope"]) for r in table("results/sort_mixtures")}
    yield from parts("ordered probabilities",[
        ("Signed spread from switched calls with all project weights",
         len(switches)==1368 and (first,second)==(1047,300) and
         pp==spread==F(order["delta"])==F(83,1600) and
         spread>losses["stated"]-losses["posterior"]>0 and
         losses["stated"]>losses["low"] and
         losses["low"]+losses["high"]==2*losses["posterior"]),
        ("No shared output can affect the symmetric order spread",
         sum(r["p0"]=="5" for r in switches)==72 and
         sum(r["kind"]=="first" for r in switches)==187 and
         sum(r["kind"]=="second" for r in switches)==60 and
         sum(r["kind"] in ("tie_first","tie_second") for r in switches)==24),
        ("P09 marginal ordering balance coexists with opposite signs",
         all(len(rows)==16 and all(v["p0"] in ("1","9") for v in rows) and
             sum(int(v["flip"])==int(v["p0"]=="1") for v in rows)==8 for rows in groups) and
         examples["letterB"]>examples["stated"]>examples["posterior"]>examples["letterA"] and
         examples["letterB"]+examples["letterA"]==2*examples["posterior"]),
        ("P15 requires the common lower limit, every project admits both endpoints",
         len(grid)==30 and grid["P15"]==(-F(1,60),F(1,15)) and limit==F(1,5) and
         sum(a<0 for a,b in grid.values())==int(metrics["low"]["losses"])==6 and
         all(b>=0 and (1-limit)*a+limit*b>=0 for a,b in grid.values())),
        ("Adjusted Rnj reverses its spread without code. Repeat subsets share projects",
         slopes["table","rnj"]<0<slopes["main","rnj"] and slopes["table","panel"]>0 and
         {r["project"] for r in only("sort_cells",scope="subset")}==
         {r["project"] for r in only("sort_cells",scope="repeat")} and
         len({r["project"] for r in only("sort_cells",scope="repeat")})==6)])
    anchors = [r for r in table("results/observer_masks") if r["native"] or r["fixed0"]]
    h = dict(left="hidden",right="stated",profile="panel",reader="output",condition="common")
    w = unique("observer_witnesses",**h,floor="0",goal="reach_or_pass_zero")
    f = {(r["floor"],int(r["removed"])):F(r["upper"]) for r in only("observer_frontier",**h)}
    p = only("observer_slopes",left="stated",right="posterior",profile="panel")
    directional = sum(min(F(0), F(r[k]))*int(r["distinguishing"])/240
                      for r in p for k in ("joint0","joint1"))
    yield from parts("reader comparisons",[
        ("Common-reader cancellation and strict reversal with and without a retained distinction",
         w["removed"]=="46" and F(w["contrast"])==0 and
         all(max(v for (t,n),v in f.items() if s==t and n<z)<0==f[s,z]<f[s,z+1]
             for s,z in (("0",46),("1",57)))),
        ("Equal-profile posterior advantage is weakly preserved only with the stated assumptions",
         len(p)==30 and all(F(r["joint0"])+F(r["joint1"])>=0 for r in p) and
         sum(F(r[k])<0 for r in p for k in ("joint0","joint1"))==14 and
         directional==F(-551,76800)),
        ("Recorded native comparisons and receiver conventions",
         len(anchors)==8 and sum(bool(r["native"]) for r in anchors)==5 and
         all(r["fixed0"]==r["fixed1"] for r in anchors) and
         sum(r["typed"].count("1") for r in anchors)==44 and
         sum((r["native"] or r["fixed0"]).count("1") for r in anchors)==13)])
    sites = only("body_sites",full="1")
    linked = [r for r in sites if r["literal"]]
    q = unique("body_totals",scope="full",frame="all")
    yield from parts("historical S9 to S8 projection",[
        ("A syntactic link need not recover a request matching the expected bytes",
         len(sites)==738 and len({x["uid"] for x in sites})==504 and
         len(linked)==7 and len({x["literal"] for x in linked})==5 and
         len({x["literal"][5:] for x in linked})==4 and
         sum(x["same_sorted"]=="1" for x in linked)==1 and
         all(x["older_matches"]==x["newer_matches"]==x["same_compact"]=="0" for x in linked)),
        ("Exact decomposition of the hindsight fit with no gain for preserving key order",
         int(q["one"])==int(q["across_groups"])+int(q["inside_groups"])+int(q["neither"])==74 and
         q["sorted_two"]==q["ordered_two"]=="20" and
         int(q["one"])+int(q["refit_gap"])==int(q["adaptive"])==88)])


def referrals():
    """Reconcile the equal-volume comparison and its paired closed form."""
    budget = table("results/review_budget")
    state = table("results/review_strata")
    cells = {(r["profile"],r["project"]):r for r in state}
    matched = {r["rule"]:r for r in budget if r["profile"]=="panel" and r["capacity"]=="matched"}
    compare = [r for r in state if r["profile"]=="panel"]
    gains = Counter(F(r["disagree_mismatch"]) > F(r["probability_mismatch"]) for r in compare)
    paired,priority = matched["disagree"],matched["probability"]
    pairs = defaultdict(Counter)
    for row in table("results/sort_links"):
        if row["mode"] == "main":
            pairs[row["profile"],row["project"]][row["kind"]] += 1
    projects = {r["project"]:r for r in table("results/roster")}
    def gap(j,c):
        if projects[j]["check_both"]=="0" or projects[j]["shared"]=="1":
            return F(0)
        switched = c["first"]+c["second"]
        return F(4,5)*F(int(projects[j]["different"]),8)*F(min(2*c["stable_nonmodal"],switched),32)
    yield from parts("post hoc posterior referrals",[
        ("Matched acceptance and referrals at fixed project and profile weights",
         len(cells)==120 and len(matched)==3 and all(F(v["accepted"])==F(4969,7200) and
         F(v["referred"])==F(27,160) and F(v["passed"])==F(773,900) for v in matched.values())),
        ("The observed gap equals the algebraic overlap in all 90 strata",
         len(pairs)==90 and all(F(cells[p,j]["disagree_mismatch"])-F(cells[p,j]["probability_mismatch"])
                               ==gap(j,c) for (p,j),c in pairs.items())),
        ("Joint mismatch reduction, second reply cost and project directions",
         F(paired["mismatch"])-F(priority["mismatch"])==F(191,5760) and F(priority["second"])==0
         and F(paired["second"])==F(paired["passed"]) and gains=={True:21,False:9}
         and all(F(v["disagree_mismatch"])>=F(v["probability_mismatch"]) for v in compare)),
        ("Referrals wasted on checks that already resolve the simulated request",
         sum(F(r["referred"]) for r in compare if projects[r["project"]]["check_both"]=="0")/30==F(13,360)),
        ("The P01 OLMo calculation is a single-stratum example",
         pairs["olmo","P01"]=={"stable_modal":9,"stable_nonmodal":3,"first":4}
         and F(cells["olmo","P01"]["disagree_mismatch"])==F(27,160)
         and F(cells["olmo","P01"]["probability_mismatch"])==F(3,32))])


def response_rules():
    """Link two different ways of pairing the same choices to the untouched analysis."""
    stats={(r["profile"],r["arm"]):r for r in table("results/risks")}
    delta={(r["profile"],r["left"]):F(r["exact_delta"]) for r in table("results/contrasts")}
    data={(r["profile"],r["arm"],r["group"]):r for r in table("results/response_maps")
          if r["scope"]=="main"}
    matched=[r for (p,a,g),r in data.items() if g=="all"]
    def closes(r):
        p,a=r["profile"],r["arm"]
        risk=stats[p,a]
        return (int(risk["correct"])==2*int(r["more"])+int(r["split"]) and
                int(risk["decisive"])==2*int(r["pairs"])==int(r["decisions"]))
    def reconstructed(p,a):
        total=sum(F(data[p,a,g]["contribution"]) for g in ("four_correct","other"))
        expected=delta[p,"hidden"]+(delta[p,"stated"] if a=="posterior" else 0)
        return total==100*expected==F(data[p,a,"all"]["contribution"])
    yield from parts("post hoc fixed response rules",[
        ("Every informative decision and modal hit counted exactly once",
         len(data)==24 and len(matched)==8 and all(closes(r) for r in matched)),
        ("All control strata recover each equal-weight arm contrast",
         all(reconstructed(p,a) for p,a,g in data if g=="all")),
        ("Each split among jointly passing files changes at least one withheld call",
         all(0<int(c["different"])<=8 for c in table("results/roster")) and
         all(0<int(r["masked"])<=int(r["split"]) and
             int(r["masked"])<=int(r["masked_calls"])<=8*int(r["masked"]) for r in matched)),
        ("The posterior has twice the informative pairs per control stratum",
         all(int(data[p,"posterior",g]["pairs"])==2*int(r["pairs"])
             for (p,a,g),r in data.items() if a=="stated"))])


def release_targets():
    """Reconcile both targets against the existing profile and site summaries."""
    rows=table("results/cap_targets")
    projects={r["project"]:r for r in table("results/projects")}
    right=[r for r in rows if r["left"]=="stated"]
    sql,=[r for r in right if r["project"]=="P29"]
    def agreement(r):
        x=projects[r["project"]]
        return abs(F(x["panel_"+r["left"]+"_pct"])-F(x["panel_"+r["right"]+"_pct"])-
                   100*F(r["request_delta"]))<F(1,10**9)
    def trade(r):
        return F(r["site_delta"])==F((int(r["site_gains"])-int(r["site_losses"]))*
            abs(int(r["miss1"])-int(r["miss0"])),int(r["sites"])*int(r["pairs"]))
    yield from parts("post hoc release targets",[
        ("Every linked site is covered once per comparison, keeping explicit options",
         len(rows)==10 and len(right)==5 and
         tuple(sum(int(r[k]) for r in right) for k in ("sites","omitted","miss0","miss1"))==(65,61,0,14)),
        ("Each simulated risk difference reproduces the same three-profile project contrast",
         all(agreement(r) for r in rows)),
        ("Net site matches follow the direction counts and only SQL changes on both targets",
         all(trade(r) for r in rows) and
         [r["project"] for r in right if F(r["site_delta"]) and F(r["request_delta"])]==["P29"]),
        ("On P29 both two-way margins account for the same switches",
         [int(sql[k]) for k in ("sites","omitted","miss1","left_replies","pairs","switches","request_gains",
                                "request_losses","site_gains","site_losses","gain_loss","loss_gain")]==
         [12,12,11,48,96,28,20,8,13,15,11,4] and
         F(sql["request_delta"])==F(3,40) and F(sql["site_delta"])==F(-11,576))])


def family_resampling():
    row, = table("results/operation_stress")
    labels = ("encode","display","normalize","interpret","compute")
    totals = [F(row[k+"_sum_exact"]) for k in labels]
    sizes = [int(row[k+"_projects"]) for k in labels]
    sensitivity = {r["scope"]:r for r in table("results/sensitivity_results")}
    yield from parts("post hoc operation resampling",[
        ("Family sums preserve H1 and distinguish equal weighting from removal",
         sizes==[10,6,4,6,4] and [480*x for x in totals]==[-106,-14,0,6,6]
         and sum(totals)/sum(sizes)==F(-3,400)
         and sum(x/n for x,n in zip(totals,sizes))/5==F(sensitivity["equal_operation"]["exact"])
         and sum(totals[1:])/sum(sizes[1:])==F(sensitivity["omit_operation_encode"]["exact"])),
        ("Every nonnegative draw omits encoding and at most one display can occur",
         totals[0]+4*max(totals)<0 and 2*totals[1]+3*max(totals)<0
         and [int(row[k]) for k in ("families","draws","nonnegative","tied","nonnegative_with_encode")]
         ==[5,5**5,3**5+5*(4*2**3+2**4),1,0]
         and F(row["low_exact"])==F(-13,760) and F(row["high_exact"])==F(1,480))])


def release_probes():
    """Use the referral study's original ordinary masses and the complete argument tables."""
    roster=table("results/roster")
    ids={r["project"] for r in roster if r["check_both"]=="1"}
    raw=table("results/review_strata")
    strata=[r for r in raw if r["profile"]!="panel"]
    grouped={r["project"]:F(r["base_silent"]) for r in raw if r["profile"]=="panel"}
    items=table("results/upstream_items")+table("results/cap_items")
    total=sum(F(r["base_silent"]) for r in strata)/len(strata)
    require(len(roster)==30 and len(strata)==90 and len(raw)==120 and len(items)==195 and
            all(int(r["different"]) for r in roster), "probe frame")
    projects={r["project"] for r in roster}
    require(len(projects)==30 and projects==set(grouped) and
            {(r["project"],r["profile"]) for r in strata}==
            {(pid,m) for pid in projects for m in ("olmo","rnj","gemma")} and
            all(v==sum(F(x["base_silent"]) for x in strata if x["project"]==pid)/3
                for pid,v in grouped.items()), "equal profile weights")
    coverage=table("results/cap_probes")
    require([r["scope"] for r in coverage]==["all","import"], "probe scopes")
    for row in coverage:
        paired=[r for r in items if r["project"] in ids and
                all(r["file"+i].startswith("value ") for i in "01") and
                (row["scope"]=="all" or r["imported"]=="1")]
        present={r["project"] for r in paired}
        hit={r["project"] for r in paired if r["different"]=="1"}
        exposed=sum(F(r["base_silent"]) for r in strata if r["project"] in hit)/len(strata)
        yield from parts("Post hoc questions "+row["scope"],[
            ("Distinguishing returns split the unresolved projects into three classes",
             row["projects"].split()==sorted(hit) and
             [int(row[k]) for k in ("unresolved","empty","equal","informative")]==
             [len(ids),len(ids-present),len(present-hit),len(hit)]),
            ("Accessible false passes reproduce the sum across initial referral strata",
             F(row["original"])==total and F(row["removed"])==exposed and
             round(float(100*exposed/total),10)==float(row["share_pct"]))])


def caller_scope(data):
    """Reconstruct the two veto sources from S8 and average recorded block totals."""
    policy, = [r for r in table("results/cap_policy") if r["arm"] == "posterior"]
    sites = {r["project"]:r for r in table("results/cap_targets") if r["left"] == "stated"}
    blocks = [r for r in table("results/dispatch") if r["project"] in sites and r["arm"]=="posterior"]
    active = {p for p,r in sites.items() if int(r["miss1"])}
    sql = [r for r in data.csv("Statistics/Prospective/main_ledger.csv")
           if r["arm"]=="posterior" and r["pid"]=="P29" and r["physical"]=="1"]
    def selected(r):
        return F(int(r["file_1"]),int(r["decisions"]))
    def share(p):
        return F(int(sites[p]["miss1"]),int(sites[p]["sites"]))
    def mean(field):
        return sum(F(r[field]) for r in blocks)/(100*len(blocks))
    # Both SQL options pass. The URL check accepts exactly the matching half.
    removed = sum(int(r["rate"]) if r["obs"]=="0" else 10-int(r["rate"]) for r in sql)
    caught = F(removed, 10*96*5)
    veto = (F(21,2*48)+F(len(sql),96))/5
    random = sum(selected(r)*F(r["missed_error_pct"]) for r in blocks if r["project"] in active)/1500
    yield from parts("Post hoc caller scope", [
        ("Only two of five covered projects can trigger the veto and only under option one",
         len(sites)==int(policy["projects"])==5 and active=={"P10","P29"}
         and all(r["miss0"]=="0" for r in sites.values())
         and sum(int(r["sites"]) for r in sites.values())==int(policy["sites"])==65
         and [share("P10"),share("P29")]==[F(3,47),F(11,12)]),
        ("Actual keyword replay gives the same target loss and implies the site rates",
         len(blocks)==15 and sum(int(r["decisions"]) for r in blocks)==int(policy["decisions"])==384
         and F(policy["loss"])==mean("risk_pct") and F(policy["local0"])==0
         and F(policy["local1"])==sum(map(share,sites))/5
         and F(policy["shared"])==sum(selected(r)*share(r["project"]) for r in blocks)/15),
        ("P10 only vetoes true passes. P29 contributes all vetoed false passes",
         len(sql)==48 and [int(sites[p]["new_one"]) for p in ("P10","P29")]==[21,48]
         and all(F(r["check_pass_pct"])==(50 if r["project"]=="P10" else 100)
                 for r in blocks if r["project"] in active)
         and F(policy["catch"])==caught and F(policy["refuse_true"])==veto-caught
         and F(policy["random_catch"])==random and caught-random==-F(1,2400)),
        ("The accepted share of false passes rises as unconditional mass falls",
         F(policy["false_before"])==mean("missed_error_pct")/mean("check_pass_pct")
         and F(policy["false_after"])==(mean("missed_error_pct")-caught)/(mean("check_pass_pct")-veto)
         and F(policy["false_before"])<F(policy["false_after"]) and caught>0)])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    with Source() as data:
        claims,literals=inspect_text(data)
        checked=[*design_checks(data),*calculations(),*secondary(data),*additional(),*extended(),
                 *caller_checks(),*referrals(),*response_rules(),*release_targets(),*family_resampling(),
                 *release_probes(),*caller_scope(data)]
    for label,rows in [("statements",claims),("literal_numbers",literals),("statement_checks",checked)]:
        render(HERE/"results"/(label+".csv"),tabulate(rows),a.write)
    print(len(claims),"claim groups,",len(literals),"literal tokens,",len(checked),"evidence checks")


if __name__=="__main__":
    main()
