"""Generate a readable, auditable summary using only the final tables."""
from collections import defaultdict
import csv
import json
from pathlib import Path
from urllib.parse import quote
import argparse

LABELS={"R":"Topic","E":"Assertion","T":"Operation"}
FRAME=LABELS
NAMES={"s":"SmolLM2 360M","g":"Granite 4.0 350M","q":"Qwen2.5-Coder 1.5B",
       "a05":"Qwen2.5 0.5B","c05":"Qwen2.5-Coder 0.5B","a15":"Qwen2.5 1.5B",
       "a7":"Qwen2.5 7B","c7":"Qwen2.5-Coder 7B","a14":"Qwen2.5 14B","c14":"Qwen2.5-Coder 14B",
       "gr2":"Granite 3.3 2B","gr8":"Granite 3.3 8B","m7":"Mistral 7B",
       "mn":"Mistral NeMo 12B","p4":"Phi-4 14B"}


def table(labels,rows):
    def line(cells):
        return "| "+" | ".join(map(str,cells))+" |"
    return "\n".join([line(labels),line(["---"]+["---:"]*(len(labels)-1)),
                      *(line(r) for r in rows)])


def num(v):
    return "—" if v in (None,"") else f"{float(v):.2f}".replace("-","−")


def interval(lo,hi):
    return num(lo)+" to "+num(hi) if lo not in (None,"") else "—"


def guide(out):
    def read(name):
        with (out/(name+".csv")).open(encoding="utf8",newline="") as f:
            yield from csv.DictReader(f)
    doc=json.loads((out/"summary.json").read_bytes())
    frames=doc["frames"]
    FRAME={k:v for k,v in LABELS.items() if frames[k]["flow"]["attempted"]}
    focus="T" if "T" in FRAME else "E"
    inv={r["repo"]:r for r in read("inventory")}
    sections=["# Guide to the new repository results",
        ("Collection stopped after the first 373 of 700 selected repositories, before aggregate scoring. "
         "All 120 R projects and the first 253 of 420 E projects were attempted. "
         "The remaining 167 E and all 160 T projects were never requested. "
         "The reported E comparison is descriptive for the observed prefix. The planned full comparison "
         "is incomplete. The ordering prioritized search matches, so the prefix is selective. "
         "See inputs/cutoff.json for the reason. " if focus=="E" else "")+
        "No model received a new prompt. "
        "A positive difference favors the local predictor or supplied probabilities. "
        "A dash denotes an undefined quantity. Rates are percentages and changes are percentage points.",
        "## From selection to analysis",
        table(["Selection","Selected","Attempted","Scanned","With tests","Test files","Other files","Parse failures"],
            [(FRAME[f],k["selected"],k["attempted"],k["scans"],k["tests"]["nonempty"],k["tests"]["files"],
                k["other"]["files"],k["tests"]["parse_failures"]+k["other"]["parse_failures"])
             for f in FRAME for k in [frames[f]["flow"]]]),
        "Inventory records include projects with no eligible tests. Each recorded exclusion keeps its "
        "original rank. Projects absent from the score denominators were never replaced.",
        "## A. Can other tests predict exact JSON bytes?",
        table(["Sample","Candidates","Occurrences","Distinct","With any","Eligible","Scored","Nonzero"],
              [(FRAME[f],frames[f]["flow"]["tests"]["A_candidates"],frames[f]["flow"]["tests"]["A_occurrences"],
                a["before_filter"],a["with_any"],a["projects"],a["unique"],a["nonzero"])
                 for f in FRAME for a in [frames[f]["A"]]]),
        table(["Sample","Legacy","Compact","Local","Best per case","Reduction","Central resamples","Sparse"],
              [(FRAME[f],num(a["L_pct"]),num(a["C_pct"]),num(a["adaptive_pct"]),num(a["oracle_pct"]),
                num(a["mean_reduction_pp"]),interval(a.get("q025_pp"),a.get("q975_pp")),
                "yes" if a["sparse"] else "no") for f in FRAME for a in [frames[f]["A"]]]),
        "Distinct expectations are deduplicated within projects. Eligibility requires two normalized "
        "payload groups. Nonzero counts projects with net gains or losses. The central 95% of "
        "10,000 project resamples describes sensitivity to composition. Sparse means fewer than "
        "20 eligible projects or fewer than ten with nonzero net change.",
        table(["Sample","Gain","Loss","Both correct","Both wrong","Better projects","Worse","Tied"],
              [(FRAME[f],*(frames[f]["A"][key] for key in ("gained","lost","both_right","neither_right",
                "improved","worse","equal"))) for f in FRAME]),
        "Each pair compares compact with the locally selected rule. The first four counts concern fixtures. "
        "The last three concern projects, each with its own error rate.",
        "### Sensitivity to a single change in the comparison"]
    def compares():
        for label,key in (("Primary weighting","mean_reduction_pp"),("Equal fixture weights","pooled_reduction_pp"),
             ("Tie to legacy","tie_L_reduction_pp"),("Equal owner weights","owner_pp"),
             ("Legacy minus local","legacy_minus_local_pp"),("Best possible improvement vs compact","attainable_pp")):
            yield [label,*(num(frames[f]["A"].get(key)) for f in FRAME)]
        yield ["Delete one project",*(interval(frames[f]["A"]["deletion_min"],frames[f]["A"]["deletion_max"]) for f in FRAME)]
        for label,key in (("Five or more groups","five_groups"),("Remove repeated test files","noncopied"),
                          ("Hold out files","file"),("Linked calls only","linked"),("No earlier payloads","new_payload"),
                          ("Other-project choice minus local","other_project_constant")):
            cells=[]
            for f in FRAME:
                r=frames[f]["A"]["sensitivity"][key]
                measurement=r["local_advantage_pp" if key=="other_project_constant" else "reduction_pp"]
                cells.append(num(measurement)+" ("+str(r["projects"])+")")
            yield [label,*cells]
    sections.extend([table(["Check",*FRAME.values()],compares()),
        "Parentheses give the number of contributing repositories for checks that can change eligibility. "
        "Linked calls and exclusion of earlier payloads were added during search. The other-project "
        "choice is the constant policy with lower mean error in the other eligible repositories.",
        "### What could missing archives change?",
        table(["Sample","Eligible","Unscanned","Lower (pp)","Upper (pp)","Break-even (pp)"],
              [(FRAME[f],r["observed"],r["unscanned"],num(r["lower_pp"]),num(r["upper_pp"]),
                num(r["break_even_pp"])) for f in FRAME for r in [frames[f]["A"]["attrition"]]]),
        "This exploratory check treats every unscanned project as potentially eligible, apart from "
        "known duplicate commits. The bounds allow each missing project any gain from −100 to 100 points. "
        "Break-even is the mean gain among them needed to cancel the observed sum if all qualified. "
        "A_attrition.csv covers every intermediate number of additional eligible projects. "
        "These hypothetical values are separate from the measured scores and resampling ranges.",
        "## B. Which encoding changes were observable?",
        table(["Sample","Cases","Projects","Bytes changed","Spaces only","Escaping only","Both factors","Decoded changes"],
            [(FRAME[f]+" "+arm,b["n"],b["projects"],b["byte_diff"],b["spaces"],b["escape"],b["both"],b["decoded_diff"])
             for f in FRAME for arm in ("rotation","all") for b in [frames[f]["B"][arm]]]),
        "Factors are mutually exclusive classifications of the cases that changed. Rotation is the "
        "original round-robin budget of up to 200 examples per sample. The full set includes those examples. "
        "These calls have no recorded byte target, so a change cannot establish an application failure.",
        table(["Sample","Changed (%)","Equal projects (%)","Distinct payloads","Largest project (%)","Legacy bytes","Compact bytes"],
            [(FRAME[f]+" "+arm,num(b["byte_diff_pct"]),num(b["project_byte_diff_pct"]),b["distinct_sorted"],
              num(b["largest_pct"]),b["legacy_bytes"],b["compact_bytes"]) for f in FRAME for arm in ("rotation","all")
             for b in [frames[f]["B"][arm]]]),
        "## C. Where do the two settings give different outputs?",
        table(["Sample","Operations","Projects","Inputs","Constructed","Project mean","Pooled","Unique"],
            [(FRAME[f]+" "+s,c["operations"],c["projects"],c["inputs"],num(c["old_pct"]),num(c["project_pct"]),
              num(c["micro_pct"]),num(c["unique_pct"])) for f in FRAME for s in ("tests","other","all")
             for c in [frames[f]["C"][s]]]),
        "Constructed uses four original inputs for each represented operation. Project mean gives "
        "projects equal weight within operations and then operations equal weight. Pooled gives every "
        "within-project distinct input equal weight. Unique counts shared typed inputs once per operation. "
        "All is the deduplicated union of tests and other files.",
        "### Operations in the "+FRAME[focus].lower()+" sample",
        table(["Operation","Projects","Inputs","Sensitive","Constructed (%)","Source (%)","Unique (%)"],
            [(r["api"],r["projects"],r["n"],r["sensitive"],num(r["old_pct"]),num(r["project_pct"]),
              num(r["unique_pct"])) for r in read("C_operations") if r["frame"]==focus and r["subset"]=="all"]),
        "### Expected loss for the same recorded decisions",
        f"The table uses the deduplicated union in {focus}. Prior and supplied are error rates on source inputs. "
        "Old gain compares the two displays on the original inputs for these same operations. "
        "Source gain changes only the inputs. The last column removes one operation at a time. "
        "The control uses both original scores out of 96, each with a threshold of 72."])
    scores={r["profile"]:r for r in read("C_profiles") if r["frame"]==focus and r["subset"]=="all"}
    sections.append(table(["Profile","Control","Prior","Supplied","Old gain","Source gain","Deletion range"],
            [(NAMES[k],"pass" if s["screen"]=="True" else "fail",num(s["raw_pct"]),num(s["provided_pct"]),
              num(s["old_benefit_pp"]),num(s["benefit_pp"]),interval(s["delete_min_pp"],s["delete_max_pp"]))
              for k in NAMES for s in [scores[k]]]))
    sections.extend(["## D. Predicting written ensure_ascii choices across files",
        table(["Sample","Projects","Files","Calls","True","False","Other projects","Local"],
             [(FRAME[f]+(" explicit" if a=="explicit" else " with omissions"),d["projects"],d["files"],d["n"],
                num(d["true_pct"]),num(d["false_pct"]),num(d["other_calls_pct"]),num(d["local_pct"]))
                 for f in FRAME for a in ("explicit","including_omitted") for d in [frames[f]["D"]["all"][a]]]),
        "The last four columns are mean project error rates in percent. The two constants always predict "
        "the indicated Boolean. The other-project predictor uses all calls from the remaining eligible "
        "projects. The local rule learns from other files only. Ties predict True. Including omissions "
        "uses the documented default for calls without this option.",
        "## Trace the primary comparison",
        "Each link points to the first recorded source location of the first distinct expectation by hash "
        "in an eligible E project. It illustrates the audit trail. The project statistics use every eligible "
        "expectation, including those elsewhere in the repository. See sites.csv and A_fixtures.csv for "
        "the complete locations and training counts."])
    trace=defaultdict(list)
    for r in read("sites"):
        if r["frame"]=="E" and r["panel"]=="A":
            trace[r["repo"]].append((r["key"],r["path"],int(r["line"])))
    def project_row(r):
        repo=r["repo"]
        k,path,line=min(trace[repo])
        path=path.removeprefix("./")
        url="https://github.com/"+repo+"/blob/"+inv[repo]["commit"]+"/"+quote(path,safe="/")+"#L"+str(line)
        link="["+repo+"]("+url+")"
        return [link,r["n"],r["groups"],r["C_errors"],r["adaptive_errors"],r["gained"],r["lost"],num(r["reduction_pp"])]
    eligible=[r for r in read("A_projects") if r["frame"]=="E" and r["eligible"]=="True" and r["split"]=="payload"]
    sections.append(table(["Repository","Cases","Groups","Compact errors","Local errors","Gain","Loss","Reduction"],
                           [project_row(r) for r in sorted(eligible,key=lambda t:t["repo"])]))
    return "\n\n".join(sections)+"\n"


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    (a.out/"FINDINGS.md").write_text(guide(a.out),encoding="utf8")
