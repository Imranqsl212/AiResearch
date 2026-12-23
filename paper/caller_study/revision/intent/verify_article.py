"""Check all five main-text tables and selected claims against the released CSVs.

From the repository root use python3.11 -ISB paper/caller_study/revision/intent/verify_article.py
or provide the article path, extracted S8/Statistics and extracted S9/results.
This check imports neither the typesetter nor any of the scoring programs.
"""
from __future__ import annotations
import argparse
import csv
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
LOCAL=HERE.parents[1]/"output/Intent/Statistics"
NAMES={"Olmo 3":"olmo","Gemma 4":"gemma","Rnj-1":"rnj"}
ARMS=("hidden","stated","posterior")


def need(ok,label):
    if not ok:
        raise ValueError(label)


@lru_cache(maxsize=28)
def read(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def select(d,name,**terms):
    return [x for x in read(d/(name+".csv")) if all(x[k]==str(v) for k,v in terms.items())]


def one(d,name,**terms):
    matches=select(d,name,**terms)
    need(len(matches)==1,(name,terms))
    return matches[0]


def check_numbers(cell,*expected):
    numbers=re.findall(r"-?\d+(?:\.\d+)?",cell.replace("−","-").replace(",",""))
    need(len(numbers)==len(expected),(cell,expected))
    for printed,x in zip(numbers,expected):
        # Half a unit of the last printed place, allowing for tabular decimal rounding.
        error=D(0) if "." not in printed else D("0.00500001")
        need(abs(D(printed)-D(str(x)))<=error,(cell,x))


def check_repeat(p,repeat):
    """Pair repeats by the exact message before grouping either run by line order."""
    def keyed(mode):
        records=select(p,mode+"_ledger",arm="posterior")
        by_prompt={(r["profile"],r["prompt_sha256"]):r for r in records}
        need(len(by_prompt)==len(records),mode+" ambiguous prompt")
        return by_prompt
    original,again=keyed("main"),keyed("repeat")
    groups={}
    fixed=0
    for key,row in again.items():
        base=original[key]
        design=("pid","flip","menu","obs","rate")
        need(all(row[k]==base[k] for k in (*design,"first")),"repeated design")
        pair=groups.setdefault((key[0],*(row[k] for k in design)),{})
        need(row["first"] not in pair,"duplicate repeat member")
        files=[]
        for item in (base,row):
            need(item["state"]=="valid" and item["letter"] in ("A","B"),"repeat response")
            chosen=int(item["letter"]=="B") ^ int(item["flip"])
            need(str(chosen)==item["physical"],"repeat file")
            files.append(chosen)
        fixed+=files[0]!=files[1]
        pair[row["first"]]=files
    need(all(set(g)=={"0","1"} for g in groups.values()),"incomplete pair")
    before,after=[sum(g["0"][i]!=g["1"][i] for g in groups.values()) for i in (0,1)]
    same=sum(g["0"][0]!=g["1"][0] and all(v[0]==v[1] for v in g.values()) for g in groups.values())
    need((len(groups),fixed,same)==tuple(int(repeat[k]) for k in
         ("valid","fixed_prompt_changes","same_direction")),"fixed-order repetitions")
    need(before==same+int(repeat["original_only"])+int(repeat["opposite"]),"initial switches")
    need(after==same+int(repeat["repeat_only"])+int(repeat["opposite"]),"repeat switches")
    return before,after,fixed,len(again)


def verify(article,stats,repos):
    text=article.read_text(encoding="utf-8")
    tables={}
    for num,block in re.findall(r"^\*\*Table (\d+)\..+?\*\*\n\n((?:\|[^\n]+\n)+)",text,re.M):
        data=[[v.strip() for v in s.strip("|").split("|")] for s in block.splitlines()[2:]]
        need(int(num) not in tables and len({r[0] for r in data})==len(data),"duplicate row")
        tables[int(num)]={r[0]:r[1:] for r in data}
    need({k:len(v) for k,v in tables.items()}=={1:6,2:3,3:5,4:5,5:5},"main tables")
    checked=0
    def row(t,name,*values):
        nonlocal checked
        for cell,value in zip(tables[t][name],values,strict=True):
            check_numbers(cell,*(value if isinstance(value,tuple) else (value,)))
            checked+=1
    p,d,l=(stats/k for k in ("Prospective","Diagnostics","Legacy"))
    for name,profile in (NAMES|{"Mean":"panel","Copy example":"observe","Rate rule":"rate_rule"}).items():
        levels=[one(p,"risks",arm=a,profile=profile) for a in ARMS]
        r=levels[1]
        need(abs(D(r["false_pass_pct"])*100-D(r["conditional_pct"])*D(r["check_pass_pct"]))<D(".00001"),"ratio")
        row(1,name,*(q["risk_pct"] for q in levels),r["check_pass_pct"],r["false_pass_pct"],r["conditional_pct"])
    for name,profile in NAMES.items():
        margins=[]
        for arm,margin,targets in (("copy","letter","AB"),("named","letter","AB"),("named","setting","01")):
            scores=[one(p,"controls",profile=profile,arm=arm,margin=margin,target=k) for k in targets]
            need(all(s["scheduled"]=="120" for s in scores),"control denominator")
            margins.append(tuple(s["correct"] for s in scores))
        pairs=one(d,"rate_pairs_totals",profile=profile,arm="stated",shared=0)
        layouts=[a for a in select(p,"choice_stability",profile=profile,arm="stated") if a["observation"]!="2"]
        need(int(pairs["pairs"])==216 and len(layouts)==108,"informative problems")
        row(2,name,*margins,pairs["same"],pairs["both_correct"],sum(int(x["all_correct"]) for x in layouts))
    for name,arm,axis in (("Menu with rate","stated","menu"),("Menu with posterior","posterior","menu"),
                          ("Assignment only","posterior","mapping"),("Letters only","posterior","letter_exchange"),
                          ("Probability rows","posterior","row")):
        r=one(d,"transitions_summary",scope="all",profile="panel",arm=arm,axis=axis)
        row(3,name,*(r[k] for k in ("valid","switched","masked","outputs","introduced_pct","resolved_pct")))
    for name,unit in (("One choice","individual"),("Both menus","menus"),("Four displays","presentations"),
                      ("Reversal set","original"),("All eight","both_rates")):
        r=one(l,"layout_summary",group="all",unit=unit)
        need(int(r["after"])-int(r["before"])==int(r["gained"])-int(r["lost"]),"paired change")
        row(4,name,*(r[k] for k in ("n","before","after","gained","lost")),(r["delta_pp"],r["low_pp"],r["high_pp"]))
    for name,scope in (("Early E","first_E"),("Later E","later_E"),("All E","all_E"),("Topics","topic_R"),
                       ("Operations","operation_T")):
        r=one(repos,"continuation",scope=scope,condition="original")
        row(5,name,(r["scans"],r["scheduled"]),r["projects"],r["unique"],r["C_pct"],r["adaptive_pct"],
            r["mean_reduction_pp"],(r["q025_pp"],r["q975_pp"]))
    print("All five tables agree,",checked,"data cells")

    # Check the numerical order of the abstract, including the sign reversal.
    a=text.split("## Abstract\n\n")[1].split("\n\n")[0]
    cmp=one(p,"contrasts",profile="panel",left="hidden",right="stated")
    primary=[one(p,"risks",profile="panel",arm=k)["risk_pct"] for k in ARMS[:2]]
    base=one(p,"risks",profile="rate_rule",arm="stated")["risk_pct"]
    order=one(d,"transitions_summary",profile="panel",scope="all",axis="row",arm="posterior")
    repeat=one(d,"repeat_overview",profile="panel",axis="row",arm="posterior")
    original=sum(int(repeat[k]) for k in ("original_only","same_direction","opposite"))
    example=one(d,"toml_summary",reader="tomllib",scope="new")
    calls=sum(r["state"] in ("valid","invalid") for r in read(p/"main_ledger.csv"))
    projects=select(p,"inputs",requested=0)
    check_numbers(a,calls,len(projects),0.1,0.9,*primary,-D(cmp["delta_pp"]),95,-D(cmp["high_pp"]),
                  -D(cmp["low_pp"]),base,sum(int(z["mask_possible"]) for z in projects),order["switched"],
                  order["valid"],order["masked"],repeat["same_direction"],original,example["normalized_1"],example["distinct"])
    need("increased disagreement" in a and cmp["decision"]=="negative","direction in abstract")
    def contains(phrase):
        need(phrase in text,phrase)
    before,after,fixed,n=check_repeat(p,repeat)
    contains(f"changed the file in {before} of {n//2} pairs in the original run and {after} in the repeat")
    contains(f"repeating the identical prompt changed the file in {fixed} of {n} comparisons")
    old=[one(l,"robustness",profile=u) for u in ("c7","a7")]
    gains=sum(int(x["item_gained"]) for x in old)
    complete=sum(int(x["both_menus_gained"]) for x in old)
    need(all(x["item_lost"]==x["B_gains"]==x["all_presentations_after"]=="0" for x in old),"7B groups")
    contains(f"All {gains} gains occurred with A first")
    contains(f"The other {gains-complete} changed a pair")
    for x in old:
        contains(f"{x['item_before']}/960 to {x['item_after']}/960")
    ratios=one(d,"passing",profile="panel",arm="stated")
    contains(f"{float(ratios['joint_pct']):.2f}% of all weighted calls")
    contains(f"{float(ratios['passed_given_mismatch']):.2f}% of expected disagreements")
    joint=one(d,"httpx_public_pairs",unshared=1,nonempty=1)
    contains(f"remained in {joint['paired']} of {joint['projects']} eligible projects")
    need(("Olmo 3 Think" in text) and (("could not retrieve the response file" in text)
          == (not (p/"reason_ledger.csv").exists())),"secondary status")
    if (p/"reason_ledger.csv").is_file():
        reason=read(p/"reason_ledger.csv")
        invalid=[r for r in reason if r["state"]=="invalid"]
        limit=sum(r["finish"]=="length" for r in invalid)
        regular=sum(r["finish"]=="stop" for r in invalid)
        need(limit+regular==len(invalid),"Think finish codes")
        need(all(r["terminal"] and r["state"] in ("valid","invalid") for r in reason),"Think missing")
        usable=[r for r in reason if r["state"]=="valid"]
        decisions=[r for r in reason if r["arm"] in ARMS]
        chosen=[r for r in decisions if r["state"]=="valid"]
        need(len(usable)==10 and len(chosen)==1 and chosen[0]["arm"]=="posterior","Think answers")
        need(all(r["finish"]=="length" for r in decisions if r["state"]=="invalid"),"Think item budget")
        contains(f"All {len(reason)} calls to Olmo 3 Think")
        contains(f"{len(invalid)} final answer fields were empty")
        contains(f"a length limit for {limit} of these and a stop code for the other {regular}")
        contains(f"Only one of {len(decisions)} inference prompts yielded a file choice")
        # Empty vs. nonempty raw final fields are checked by S8 verify_counts.py.
        # A CSV alone only records parser status, selection, and finish code.
        for arm in ("hidden","stated"):
            task=one(d,"format_checks",mode="reason",arm=arm)
            need(task["valid"]=="0" and D(task["alt_pct"])==100 and not task["alt_valid_pct"],
                 "unit loss vs. no conditional estimate")
    print("Abstract and selected narrative claims agree with the tables")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths",nargs="*",type=Path)
    args=parser.parse_args()
    need(len(args.paths) in (0,3),"expected article, Statistics and results")
    verify(*(args.paths or (HERE/"article.md",LOCAL,LOCAL/"Repositories")))
