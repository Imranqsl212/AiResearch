"""Semantic table IDs used by the manuscript, renderer and checks."""
from pathlib import Path
import json

HERE=Path(__file__).parent
S=json.loads((HERE/"stat.json").read_bytes())
A=json.loads((HERE/"audit.json").read_bytes())
NAMES=S["parameters"]["configurations"]
TASKS=["configparser","decimal","statistics","textwrap"]
LABELS=["Luna low","Luna high","Sol low","Sol high"]


def pp(v):
    return f"{v:+.1f}" if v else "0.0"


def interval(m,n):
    r=S[m]["conditional_bootstrap"]["overall"][n]
    a,b=r["ci95_pp"]
    return f"{pp(r['estimate_pp'])} [{pp(a)}, {pp(b)}]"


def tables():
    rows={
        "endpoints":[["Setting","C1","C9","O1","O9","D (pp), 95% interval"]],
        "matching":[["Setting","Fixed both","C1","C9","O1","O9","Fixed display D (pp)"]],
        "stability":[["Setting","K/K","K/S","S/K","S/S","Different","Expected"]],
        "outcomes":[["Policy","Correct / 768","Repair / 384","Preserve / 384","Deck (%)"]],
        "selection":[["Alias and effort","Scored","Blocks","D (pp)","Missing status"]],
        "clock":[["Setting","Start UTC","End UTC","Attempts","Median reasoning"]],
        "effects":[["Contrast","Original D (pp)","Fixed display D (pp)"]],
    }
    for label,n in zip(LABELS,NAMES):
        for key,m in (("endpoints","planned"),("matching","producer_rematch")):
            b=S[m]["contrasts"][n]
            fixed=pp(S["constant_producer"]["contrasts"][n]["D_pp"])
            rows[key].append([label]+([fixed] if key=="matching" else [])+list(map(str,b["followed"]))+[interval(m,n)])
        r=S["duplicate_prompts"]["overall"][n]
        rows["stability"].append([label]+[str(r[k]) for k in ("KK","KS","SK","SS","disagree")]+[f"{r['expected_independent_n']:.2f}"])
    for label,n in zip(LABELS+["Keep","Copy","Invert","Majority"],NAMES+["KEEP","copy","invert","current_majority_KEEP_tie"]):
        r=S["outcomes"]["overall"][n]["all"]
        rows["outcomes"].append([label,str(r["correct"]),str(r["repair"][0]),str(r["preservation"][0]),f"{r['deck_expected_correct_pct']:.2f}"])
    for k,v in A["v1"]["configs"].items():
        missing="access" if not v["n"] else "invalid" if v["n"]<96 else "none"
        rows["selection"].append([k,str(v["n"]),str(v["groups"]),pp(v["delta_pp"]) if v["groups"] else "n/a",missing])
    for n in S["provenance"]["blocks_in_time_order"]:
        r=S["provenance"]["by_config"][n]
        rows["clock"].append([LABELS[NAMES.index(n)],r["first_start_utc"][11:19],r["last_finish_utc"][11:19],
                              str(sum(int(k)*v for k,v in r["attempts"].items())),str(r["tokens"]["reasoning_output_tokens"]["median"])])
    for label,n in zip(["Luna high - low","Sol high - low","Luna - Sol changes"],
                       ["Luna_high_minus_low","Sol_high_minus_low","Luna_change_minus_Sol_change"]):
        rows["effects"].append([label,interval("planned",n),interval("producer_rematch",n)])
    pilot=json.loads((HERE/"lab/results.json").read_bytes())["strict"]["by_branch"]
    rows["pilot"]=[["Format","Valid","Correct","Hit token limit","Questions"]]
    for k,format_name in zip("ANBC",["Code choice","No code","File","Clarification"]):
        r=pilot[k]
        rows["pilot"].append([format_name,str(r["valid"]),str(r["correct"]),str(r["length"]),str(r["ask"]) if k=="C" else "n/a"])
    rows["omit"]=[["API removed",*LABELS,"Rematched n"]]
    for task,title in zip(TASKS,["ConfigParser","Decimal","Statistics","Textwrap"]):
        estimates=S["planned"]["conditional_bootstrap"]["omit_"+task]
        count=S["producer_rematch"]["conditional_bootstrap"]["omit_"+task]["n_histories"]
        rows["omit"].append([title]+[pp(estimates[n]["estimate_pp"]) for n in NAMES]+[str(count*2)])
    settings=["gpt-6-luna low","gpt-6-luna high","gpt-6.2-sol low","gpt-6.2-sol high"]
    sm=json.loads((HERE/"sensitivity.json").read_bytes())["by_setting"]
    rows["sensitivity"]=[["Weight or restriction",*LABELS]]
    for label,k in (("4 APIs","equal_api"),("32 same start","same_start"),("6 differing starts","different_start")):
        rows["sensitivity"].append([label]+[pp(sm[n][k]) for n in settings])
    return rows


def format_table(key):
    h,*body=tables()[key]
    return "\n".join("| "+" | ".join(r)+" |" for r in [h,["---"]*len(h),*body])


def generate(source):
    text=source.read_text()
    for k in tables():
        text=text.replace("{{"+k+"}}",format_table(k))
    if "{{" in text:
        raise ValueError("unresolved table")
    return text


if __name__=="__main__":
    for src in HERE.glob("*.src"):
        src.with_suffix(".md").write_text(generate(src))
    for key in tables():
        print(key,format_table(key),sep="\n")
