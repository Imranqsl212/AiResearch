"""Compose a local author edition from verified ledgers, with no synthetic observations."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import csv
import json
from pathlib import Path
import re
from statistics import mean
from .stats import check
from .schedule import PROFILES,ARMS

HERE=Path(__file__).resolve().parent
OUTPUT=HERE.parents[1]/"output/Intent"
STAT=OUTPUT/"Statistics"
TEXT=HERE/"text"
WORK=HERE.parents[3]/".research-state/intent-20261222"
NAME={"olmo":"Olmo 3","gemma":"Gemma 4","rnj":"Rnj-1","panel":"Mean",
      "rate_rule":"Rate rule","observe":"Copy example","keep":"File 0","think":"Olmo 3 Think"}
SYMBOL={"hidden":"Hidden","stated":"Rate","posterior":"Posterior","copy":"Copy","named":"Named"}
DASH="—"

def rows(root,name):
    with (root/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))

def select(data,**props):
    return [r for r in data if all(r[k]==str(v) for k,v in props.items())]

def one(data,**props):
    selected=select(data,**props)
    check(len(selected)==1,"expected single row "+str(props))
    return selected[0]

def num(x,places=2):
    if x in ("",None):
        return DASH
    y=round(float(x),places)
    return f"{y if y else 0:.{places}f}".replace("-","−")

def count(n):
    return f"{int(n):,}"

def interval(r,lo="low_pp",hi="high_pp"):
    return num(r[lo])+" to "+num(r[hi]) if r.get(lo) not in (None,"") else DASH

def row(*entries):
    return "| "+" | ".join(map(str,entries))+" |"

def table(header,values):
    check(all(len(r)==len(header) for r in values),"table shape")
    return "\n".join([row(*header),row("---",*(["---:"]*(len(header)-1))),*(row(*r) for r in values)])

def text(name):
    return (TEXT/(name+".md")).read_text().strip()

def legacy():
    data=select(rows(STAT/"Legacy","layout_summary"),group="all")
    labels={"individual":"One choice","menus":"Both menus","presentations":"Four displays",
            "original":"Reversal set","both_rates":"All eight"}
    check(list(labels)==[r["unit"] for r in data],"layout labels")
    return "\n".join(row(labels[r["unit"]],*(count(r[k]) for k in ("n","before","after","gained","lost")),
                           num(r["delta_pp"])+" ("+interval(r)+")") for r in data)

def references(source):
    library=json.loads((HERE/"bibliography.json").read_bytes())
    cited=[]
    def mark(m):
        ids=[]
        for key in m.group(1).split(","):
            check(key in library,"citation "+key)
            if key not in cited:
                cited.append(key)
            ids.append(cited.index(key)+1)
        return "["+", ".join(map(str,sorted(ids)))+"]"
    source=re.sub(r"\[@([a-zA-Z0-9_,]+)\]",mark,source)
    check("[@" not in source,"unmatched reference")
    refs="\n\n".join(f"{i}. {library[k]}" for i,k in enumerate(cited,1))
    return source.replace("{{references}}",refs),cited

class Study:
    def __init__(self,root=STAT):
        self.root=root
        self.m=root/"Prospective"
        self.d=root/"Diagnostics"
        self.fit=rows(self.m,"contrasts")
        self.primary=one(self.fit,primary=True)
        self.risks=rows(self.m,"risks")
        self.controls=rows(self.m,"controls")
        self.pairs=rows(self.d,"rate_pairs_totals")
        self.layout=rows(self.d,"layouts_totals")
        self.transitions=rows(self.d,"transitions_summary")
        self.b=rows(self.d,"exact_bounds")[0]
        self.alt=rows(self.d,"alternate_endpoints")
        self.jobs=rows(self.m,"jobs")
        self.complete=self.primary["eligible"]=="True"
        self.adapted=any(j["mode"]=="main" and j["profile"]=="rnj" and
                         j["loader"]!="default" and int(j["launched"]) for j in self.jobs)
        self.replies=sum(int(j["terminal"]) for j in self.jobs if j["mode"]=="main")
        self.invalid=sum(r["letter"]=="X" for r in rows(self.m,"main_ledger"))
        self.passers=[p for p in PROFILES if all(s["complete"]==s["at_threshold"]=="True"
                   for s in select(self.controls,profile=p))]
        check(not self.complete or self.replies==6228,"incomplete study")
        check(all(len(select(self.controls,profile=p))==6 for p in PROFILES),"control cells")

    def risk(self,p,arm,key="risk_pct"):
        return num(one(self.risks,profile=p,arm=arm)[key])

    def coverage(self):
        if not self.complete:
            return (f"We retrieved {count(self.replies)} of 6,228 planned responses. "
                    f"The conservative bounds run from {interval(self.primary,'lower_bound_pp','upper_bound_pp')} "
                    "percentage points. The scheduled comparison is incomplete.")
        p=self.primary
        decision={"benchmark":"The lower endpoint met the five-point benchmark.",
           "positive":"The interval favored disclosure but its lower endpoint fell short of five points.",
           "negative":"The interval favored hiding the reliability.",
           "inconclusive":"The interval included zero. The registered comparison was inconclusive."}[p["decision"]]
        level=(f"Across the three profiles, expected disagreement was {self.risk('panel','hidden')}% with the rate hidden "
               f"and {self.risk('panel','stated')}% with the rate stated. ")
        if p["decision"]=="negative":
            return (level+f"Stating the rate increased disagreement by {num(-float(p['delta_pp']))} percentage points "
                    f"(95% project resampling interval {num(-float(p['high_pp']))} to {num(-float(p['low_pp']))}).")
        return (level+f"The mean reduction was {num(p['delta_pp'])} percentage points "
                      f"(95% project resampling interval {interval(p)}). {decision}")

    def primary_results(self):
        parts=[self.coverage()]
        if self.complete and self.primary["decision"]=="negative":
            parts[0]=(f"The mean expected disagreement increased from {self.risk('panel','hidden')}% with the rate hidden "
                      f"to {self.risk('panel','stated')}% with the rate stated. The registered difference, hidden minus stated, was "
                      f"{num(self.primary['delta_pp'])} percentage points (95% project resampling interval {interval(self.primary)}). "
                      "We had predicted a reduction. Both endpoints favored hiding the rate.")
        if self.complete:
            p=self.primary
            n=one(self.alt,profile="panel",method="normal_returns")
            extra=(f"Of 30 libraries, {p['wins']} had fewer expected mismatches, {p['losses']} had more and {p['ties']} were tied (Fig 2). "
                f"Omitting one library at a time gave signed differences from {interval(p,'loo_min_pp','loo_max_pp')} points. "
                f"Resampling the {p['linked_blocks']} dependency blocks gave a 95% interval of {interval(p,'linked_low_pp','linked_high_pp')} points. "
                f"Restricting the workload to ordinary returns gave a difference of {num(n['delta_pp'])} points. ")
            if self.invalid:
                extra+=(f"Of 6,228 responses, {self.invalid} were invalid. Assigning them unknown losses gave bounds of "
                        f"{interval(p,'invalid_unknown_lower_pp','invalid_unknown_upper_pp')} points.")
            else:
                extra+="All 6,228 replies parsed successfully, so the invalid-response sensitivity gave the same estimate."
            if self.adapted:
                parts.append("These results include the documented change to the Rnj-1 loader. "
                             f"With default loaders alone we observed 4,152 responses. Allowing all unobserved Rnj-1 losses to vary freely gives bounds of {interval(self.b,'strict_lower_pp','strict_upper_pp')} points. "
                             "That analysis cannot decide the direction of the three-profile effect.")
        else:
            parts[0]+=" Fig 2 shows the observed profile differences and the range allowed by missing outcomes."
        parts+=["Differences between profiles are descriptive (Table 1). A constant file, a constant letter, the observed setting and its opposite all had the same mean risk under the balanced workload. The simple rule using the rate reduced that risk by 24.83 points. It chose the more probable request when the example distinguished the settings and file 0 otherwise.",
                "**Table 1. Expected output mismatch and the limitations of a passing check.**"]
        data=[]
        for name in (*PROFILES,"panel","observe","rate_rule"):
            data.append([NAME[name],*(self.risk(name,a) for a in ARMS),
                    *(self.risk(name,"stated",k) for k in ("check_pass_pct","false_pass_pct","conditional_pct"))])
        parts.append(table(["Procedure","Hidden","Rate","Posterior","Pass","False pass","Of passes"],data))
        parts.append("All entries are percentages. The first three numerical columns give loss on withheld inputs. For the rate condition, Pass is the probability of passing the separate check, False pass is the joint probability of passing with one or more withheld mismatches, and Of passes divides the second by the first. Mean covers the three model profiles. Copy example chooses the observed setting or file 0 when ambiguous.")
        if self.complete:
            parts.append(extra)
        parts.append("**Fig 2. Effect of disclosing the example reliability in each library.** Each entry gives hidden minus stated expected loss in percentage points. Positive differences indicate fewer mismatches after disclosure. The project mean weights all three profiles equally. Libraries appear in the fixed roster order. An asterisk marks an example compatible with either setting. OpenAI Codex (GPT-6) wrote the plotting code, which reads the project estimates and checks coverage of the roster.")
        if self.complete:
            parts.append("### How much disagreement did a passing check conceal?")
            parts.append(f"With the rate stated, the selected file passed the check in {self.risk('panel','stated','check_pass_pct')}% of the weighted cases. "
                         f"Among those passes, {self.risk('panel','stated','conditional_pct')}% hid at least one mismatch with the requested behavior. "
                         f"For the simple rate rule the corresponding fraction was {self.risk('rate_rule','stated','conditional_pct')}%. "
                         "These probabilities refer to the constructed requests and checks.")
            if (self.d/"passing.csv").is_file():
                severity=one(rows(self.d,"passing"),profile="panel",arm="stated")
                parts.append("The false pass measure counts a file once whether it disagrees on one input or all eight. "
                    f"Counting the affected calls instead, {num(severity['joint_pct'])}% of all weighted calls disagreed with the reference despite a passing check. "
                    f"They accounted for {num(severity['passed_given_mismatch'])}% of expected disagreements with the rate stated "
                    f"(95% project resampling interval {interval(severity,'given_mismatch_low','given_mismatch_high')}%). "
                    "This exploratory estimate depends on the checks we selected (S7 File).")
        parts+=["### Direct instructions and changes of evidence",
                "For each informative observation we paired the two opposite rates at the same assignment and menu. Choosing the same file twice gives exactly one more-probable choice. A reversal can give two or none. We also grouped the four layouts at a fixed observation and rate (Table 2).",
                "**Table 2. Following direct instructions, responding to changed evidence and surviving four layouts.**"]
        performance=[]
        for p in PROFILES:
            def margin(a,k):
                r=sorted(select(self.controls,profile=p,arm=a,margin=k),key=lambda z:z["target"])
                return " / ".join(x["correct"] if x["complete"]=="True" else DASH for x in r)
            aid=one(self.pairs,profile=p,shared=0,arm="stated")
            layouts=one(self.layout,profile=p,shared=0,first=-1)
            done=int(aid["missing_pairs"])==0
            performance.append([NAME[p],margin("copy","letter"),margin("named","letter"),margin("named","setting"),
                              aid["same"] if done else DASH,aid["both_correct"] if done else DASH,
                              layouts["all_correct"] if done else DASH])
        parts.append(table(["Profile","Copy A / B","Name A / B","Name 0 / 1","Same","Both","All four"],performance))
        parts.append("In each control cell the denominator for either count is 120. Name refers to a requested setting, grouped by target letter or physical setting. Same counts repeated files and Both counts correct reversals among 216 informative rate pairs. All four counts the 108 fixed observation–rate combinations for which every layout selected the more likely setting. These columns use the stated rate without posterior lines.")
        if self.complete:
            parts.append("All three profiles met the six control thresholds." if len(self.passers)==3 else
                         (" and ".join(NAME[p] for p in self.passers) or "No profiles")+
                         " met all six thresholds. We limit interpretation of the remaining selections to interface behavior.")
            if (self.d/"profile_sensitivity.csv").is_file():
                subsets=rows(self.d,"profile_sensitivity")
                fail=one(self.controls,profile="rnj",arm="copy",margin="letter",target="B")
                check(fail["correct"]=="81" and set(self.passers)=={"olmo","gemma"},"review control interpretation")
                pair=one(subsets,subset="controls")
                high=one(subsets,subset="omit_olmo")
                low=one(subsets,subset="omit_gemma")
                parts.append(f"Rnj-1 copied B in {fail['correct']} of 120 trials, below the threshold of 90. "
                             f"The mean hidden-minus-stated difference for Olmo 3 and Gemma 4 together was {num(pair['delta_pp'])} points "
                             f"({interval(pair)}). Omitting Olmo 3 instead gave {num(high['delta_pp'])} points, and omitting Gemma 4 gave {num(low['delta_pp'])} points. "
                             "These comparisons change the set of profiles and are exploratory.")
        return "\n\n".join(parts)

    def movement(self):
        z=[("stated","menu","Menu with rate"),("posterior","menu","Menu with posterior"),
           ("posterior","mapping","Assignment only"),("posterior","letter_exchange","Letters only"),
           ("posterior","row","Probability rows")]
        data=[]
        for arm,axis,title in z:
            r=one(self.transitions,profile="panel",arm=arm,axis=axis,scope="all")
            switched=int(r["switched"])
            v=int(r["valid"])
            data.append([title,count(v),count(switched),count(r["masked"]),count(r["outputs"]),
                         num(r.get("introduced_pct")),num(r.get("resolved_pct"))])
        row_case=one(self.transitions,profile="panel",arm="posterior",axis="row",scope="all")
        masked=int(row_case["masked"])
        parts=["### When changing a display changed a file",
               f"Swapping only the two posterior lines changed the selected file in {count(row_case['switched'])} of "
               f"{count(row_case['valid'])} valid pairs. In {count(masked)} of those switches both files passed the check. "
               f"These cases involved {row_case['affected']} libraries. Across {count(8*int(row_case['valid']))} comparisons "
               f"of withheld inputs, {count(row_case['outputs'])} selected outputs differed (Table 3).",
               "**Table 3. Matched presentations in the new library panel.**",
               table(["Change","Pairs","Switches","Missed","Outputs","Added %","Resolved %"],data),
               "Pairs have two valid replies. Missed counts switches where both files passed the check and their withheld outputs differed. Outputs counts different results among eight comparisons per pair. Added and Resolved give expected percentages of all pairs in which a missed error appeared or disappeared, averaging within projects, then equally across projects and profiles. We move from A first to B first, file 0 assigned to A to file 1 assigned to A, or file 0 described first to file 1 described first. Letters only also reverses the menu so the settings stay in physical order. The same responses enter multiple rows."]
        if self.complete:
            order=rows(self.d,"order_intervals")
            movement=one(order,profile="panel",metric="switched")
            missed=one(order,profile="panel",metric="masked")
            net=one(order,profile="panel",metric="net10")
            first=one(order,profile="olmo",metric="switched")
            check(int(movement["first"])+int(movement["second"])==int(row_case["switched"]),"order direction")
            parts.append(f"In {movement['first']} switches the model picked the setting in the first probability line in both presentations. "
                         f"In the remaining {movement['second']} it picked the second in both. This pattern was most pronounced for Olmo 3 "
                         f"({first['first']} first and {first['second']} second). These counts condition on a switch. "
                         "They do not measure how often a model chose the first line overall.")
            parts.append(f"Giving each project equal weight, the file changed in {num(movement['pct'])}% of all paired presentations "
                         f"(95% project resampling interval {interval(movement,'low','high')}%). "
                         f"In {num(missed['pct'])}% of all pairs both files passed despite such a change ({interval(missed,'low','high')}%). "
                         f"Moving the probability for file 0 to the second line changed the expected frequency of false passes by "
                         f"{num(net['pct'])} percentage points ({interval(net,'low','high')}). Added and resolved errors partly offset each other.")
            pp=self.risk("panel","posterior")
            first=sum(int(one(self.layout,profile=p,shared=0,first=-1)["all_correct"]) for p in PROFILES)
            both=sum(int(one(self.layout,profile=p,shared=0,first=2)["all_correct"]) for p in PROFILES)
            gain=one(self.fit,profile="panel",left="stated",right="posterior")
            parts.append(f"Adding the two posterior probabilities lowered mean mismatch from {self.risk('panel','stated')}% to {pp}%, "
                         f"a difference of {num(gain['delta_pp'])} points ({interval(gain)}). This was a secondary comparison.")
            if (self.d/"matched_presentations.csv").is_file():
                grouped=select(rows(self.d,"matched_presentations"),subset="panel",group_size=4)
                a,b,ab=[one(grouped,posterior_first=j) for j in ("0","1","both")]
                check(int(ab["before"])==first and int(ab["after"])==both,"matched sets")
                parts.append(f"With the rate alone, the more probable choice was selected in all four layouts in {first} of 324 informative groups. "
                             f"Holding the number of layouts at four, the corresponding counts were {a['after']} when the posterior for file 0 appeared first and {b['after']} when file 1 appeared first. "
                             f"Only {both} groups succeeded under both orders. This last criterion requires eight correct choices. "
                             f"Relative to the original four, {ab['gained']} groups met the stricter criterion after previously failing, and {ab['lost']} previously successful groups failed it.")
                subset=one(rows(self.d,"profile_sensitivity"),subset="controls")
                parts.append(f"Among the two profiles meeting all control thresholds, swapping the probability lines changed the file in "
                             f"{subset['switched']} of {subset['posterior_pairs']} pairs. Both files passed the check in {subset['masked']} of those switches.")
            else:
                parts.append(f"On informative items the stated-rate count was {first} of 324 groups across four layouts and the posterior count was {both} across eight. S7 File also compares equal-sized groups.")
        return "\n\n".join(parts)

    def supplementary(self):
        source=self.d/"secondary.csv"
        if not source.is_file():
            return "The supplementary runs are pending. Their results cannot change the primary decision."
        data=rows(self.d,"secondary")
        s=select(data,mode="repeat")
        a=select(data,mode="table")
        f=select(data,mode="value")
        g=select(data,mode="reason")
        def total(group,k):
            return sum(int(r[k]) for r in group)
        def change(group):
            return count(total(group,"changed"))+" of "+count(total(group,"valid"))
        def loss(group):
            vals=select(group,arm="stated")
            if not vals or any(not r.get("alternate_pct") for r in vals):
                return ""
            x,y=(num(mean(float(r[k]) for r in vals)) for k in ("original_pct","alternate_pct"))
            return f" With the rate stated, expected loss averaged {x}% in the matched original and {y}% in this comparison."
        parts=["### How often did a switch recur?"]
        if s:
            parts.append("On six prespecified libraries we presented the same prompts a second time. The selected file changed in "+
                         change(s)+" matched decisions, including controls.")
        if (self.d/"repeat_overview.csv").exists():
            z=one(rows(self.d,"repeat_overview"),profile="panel",arm="posterior",axis="row")
            m=sum(int(z[k]) for k in ("same_direction","opposite","original_only"))
            n=sum(int(z[k]) for k in ("same_direction","opposite","repeat_only"))
            parts.append(f"On the same six libraries, exchanging the probability lines changed the file in {m} of {z['valid']} pairs in the original run and {n} in the repeat. "
                         f"With line order held fixed, repeating the identical prompt changed the file in {z['fixed_prompt_changes']} of {2*int(z['valid'])} comparisons. "
                         f"Of the {m} original switches, {z['same_direction']} recurred in the same direction. "
                         f"Both files passed the check despite differing elsewhere in {z['original_masked']} original switches, of which {z['repeated_masked']} recurred in the same direction (Table S7.10b).")
        if a:
            parts.append("Removing the client code while retaining the calibration table changed "+change(a)+
                         " matched choices across the full panel."+loss(a))
        if (self.d/"source_overview.csv").exists():
            z=one(rows(self.d,"source_overview"),profile="panel")
            m=sum(int(z[k]) for k in ("same","opposite","with_only"))
            n=sum(int(z[k]) for k in ("same","opposite","without_only"))
            parts.append(f"The counts of switches after exchanging the probability lines were similar with code ({m}) and without it ({n}), but the affected prompts differed. "
                         f"Of the {m} original switches, {z['same']} recurred in the same direction without code, {z['opposite']} reversed direction and {z['with_only']} disappeared. "
                         f"Another {z['without_only']} occurred only without code. This exploratory comparison matched {count(z['valid'])} pairs across formats (Table S7.10f).")
        if (self.d/"format_overlap.csv").exists():
            overlap=one(rows(self.d,"format_overlap"),profile="panel",arm="all")
            if int(overlap["usable"]):
                parts.append(f"We also compared the {overlap['usable']} inference items common to four runs on the six libraries. "
                             f"Relative to the original, the selected file changed {overlap['repeat_changes']} times on an identical repeat, "
                             f"{overlap['table_changes']} times without code and {overlap['value_changes']} times with a Boolean response. "
                             "The Boolean task changed the action descriptions and the answer format together. "
                             "We chose both cross-format comparisons after examining the first two profiles. The runs occurred at different times.")
        elif f:
            parts.append("On the six-project subset, using a Boolean response without letter labels changed "+change(f)+
                         " matched valid selections."+loss(f))
        if g:
            stop=total(g,"missing")
            if stop==0:
                # Claims about empty final fields require the raw-stream inventory from this edition.
                raw=one(rows(HERE,"reply_inventory_new"),alias="think",received=total(g,"n"))
                formats=select(rows(self.d,"format_checks"),mode="reason")
                limits=total(formats,"length_invalid")
                trials=[r for r in g if r["arm"] in ARMS]
                bad=total(g,"invalid")
                check((int(raw["received"]),int(raw["blank"]),int(raw["other"]))==
                      (total(g,"n"),bad,0) and limits==total(formats,"length"),"Think inventory")
                check(total(trials,"valid")==1 and one(g,arm="posterior")["valid"]=="1"
                      and total(g,"valid")==10,"review Think coverage")
                parts.append(f"All {total(g,'n')} calls to Olmo 3 Think [@think] finished, but {bad} final answer fields were empty. "
                             f"The service reported a length limit for {limits} of these and a stop code for the other {bad-limits}. "
                             f"Nine of the ten usable answers were controls. Only one of {total(trials,'n')} inference prompts yielded a file choice, with both probabilities shown. "
                             "The maximum losses in the hidden and stated conditions therefore reflect the penalty for an unusable answer. "
                             "We cannot compare the two Olmo profiles on the quality of their file choices (Table S7.10d).")
            else:
                parts.append(f"The separate Olmo 3 Think schedule [@think] had {stop} missing responses in 404 matched prompts. "
                             "We give coverage and comparisons on observed pairs in S7 File.")
        else:
            parts.append("We also submitted a separate Olmo 3 Think schedule [@think] on the six projects. "
                         "We could not retrieve the response file by the time of this analysis. "
                         "We report no estimate for those 404 scheduled prompts. They are outside the primary comparison.")
        if any(total(d,"missing") for d in (s,a,f)):
            parts.append("Some supplementary schedules were incomplete. S7 File gives coverage and the number of valid pairs in each arm.")
        return "\n\n".join(parts)

    def abstract(self):
        parts=["Two programs can pass the same test and disagree elsewhere. Does knowing how reliably an example reflects a request help a language model choose?",
          f"In a preregistered experiment, three model profiles returned {count(self.replies)} responses, including controls. For each of 30 Python libraries, two files differed in one default. The example used the requested setting with probability 0.1 or 0.9. We varied labels, menu order and probability line order independently. We compared the selected files with explicit reference calls on eight withheld inputs per library, weighting libraries and profiles equally.",
          self.coverage()]
        if self.adapted:
            parts.append("One profile required a loader adjustment and missed a control threshold. Without it the planned comparison is incomplete.")
        parts.append("A rule choosing the more probable setting reduced disagreement to 9.33% with the rate stated. In 21 libraries both files passed a separate check despite differing elsewhere, partly by design.")
        moves=one(self.transitions,profile="panel",scope="all",arm="posterior",axis="row")
        parts.append(f"When both request probabilities were given, swapping their order changed the chosen file in {count(moves['switched'])} of {count(moves['valid'])} pairs. Both files passed the check in {count(moves['masked'])} switches.")
        if (self.d/"repeat_overview.csv").exists():
            z=one(rows(self.d,"repeat_overview"),profile="panel",arm="posterior",axis="row")
            m=sum(int(z[k]) for k in ("same_direction","opposite","original_only"))
            if int(z["valid"])==264:
                parts.append(f"On six libraries, repeating the prompts reproduced {z['same_direction']} of {m} switches in the same direction.")
        x=one(rows(self.d,"toml_summary"),scope="new",reader="tomllib")
        check(x["disagreement"]=="0" and x["exact_0"]==x["distinct"] and
              int(x["normalized_1"])+int(x["exact_1"])==int(x["distinct"]),"external strings")
        parts.append(f"In an exploratory check, one TOML writer lost a carriage return in {x['normalized_1']} of {x['distinct']} strings from a separate test suite.")
        parts.append("Maintainers can test inputs that distinguish the alternatives and check what the caller receives.")
        return " ".join(parts)

def repository(out,final=True,diagnostics=None):
    rep=json.loads((out/"summary.json").read_bytes())
    timing=json.loads((out/"timeline.json").read_bytes())
    allrows=rows(out,"continuation")
    e=rep["frames"]["E"]["A"]
    main=one(allrows,scope="all_E",condition="original")
    later=one(allrows,scope="later_E",condition="original")
    novel=one(allrows,scope="later_E",condition="both_filters")
    scans=sum(v["flow"]["scans"] for v in rep["frames"].values())
    attr=e["attrition"]
    if final:
        check(timing["attempted"]>=428 and (out/"audit_commits.csv").is_file(),"repository verification")
    if timing["attempted"]==700:
        statuses=Counter()
        for f in rep["frames"].values():
            statuses.update(f["flow"]["status"])
        check(statuses==Counter(ok=523,compressed_limit=173,service_limit=1,transient=2,
                                 duplicate_commit=1),"account for every acquisition")
    content=["In the first 14 releases, seven projects contributed 17 eligible expectations. Using other tests to choose the encoding increased mean error from 14.29% to 21.43%. The initial prediction failed.",
       f"In the second search we attempted {timing['attempted']} of 700 selected repositories and completed {scans} scans. "+
       ("Of the other 177 positions, 173 reached the archive size limit, three encountered service or transfer problems, and one duplicated a commit. "
        if timing["attempted"]==700 else "")+"Table 5 separates the interim and later results.",
       "**Table 5. Holding out JSON expectations in public repository snapshots.**"]
    order=[("first_E","Early E"),("later_E","Later E"),("all_E","All E"),("topic_R","Topics"),("operation_T","Operations")]
    data=[]
    for name,label in order:
        x=one(allrows,scope=name,condition="original")
        data.append([label,x["scans"]+"/"+x["scheduled"],x["projects"],x["unique"],num(x["C_pct"]),
               num(x["adaptive_pct"]),num(x["mean_reduction_pp"]),interval(x,"q025_pp","q975_pp")])
    content+=[table(["Sample","Scans","Eligible","Cases","C %","Local %","Gain","95% interval"],data),
              "Scans are completed extractions out of selected positions. Eligible counts projects. Cases are distinct expected byte strings within each eligible project. C is the error rate under compact JSON. Local uses the other payload groups in the same project. Gain is C minus Local in percentage points. Intervals resample eligible projects. A dash indicates insufficient observations. Early E and Later E form the 420 assertion-enriched positions. The second plan specified a directional comparison for All E alone."]
    decision=({"met":"The mean difference favored the local rule.","not met":"The mean difference did not favor the local rule.",
              "inconclusive":"Too few projects qualified for a direction."}[e["decision"]]
              if main["scheduled"]==main["attempted"] else "The full-frame comparison remained incomplete.")
    content.append(f"{decision} Of {main['projects']} eligible projects, {main['improved']} improved, {main['worse']} worsened and {main['equal']} were tied. "
          f"At the level of individual expectations the rule corrected {main['gains']} mismatches and introduced {main['losses']}. "
          f"The legacy convention alone had {num(e['L_pct'])}% error. Holding out whole files gave a gain of "
          f"{num(e['sensitivity']['file']['reduction_pp'])} points across {e['sensitivity']['file']['projects']} eligible projects.")
    if int(later["projects"]):
        part=(f"The later, lower-ranked positions contributed {later['projects']} eligible projects. "
              f"The estimated reduction was {num(later['mean_reduction_pp'])} points. Its interval included zero. "
              f"The local rule improved {later['improved']} projects and worsened {later['worse']}. "
              f"After removing owners from the first 373 positions and normalized payloads seen there or in the first 14 releases, "
              f"{novel['projects']} projects remained eligible.")
        if int(novel["projects"]):
            part+=f" Their mean difference was {num(novel['mean_reduction_pp'])} points."
        if novel["sparse"]=="True":
            part+=" This filtered comparison was sparse."
        content.append(part)
    if (out/"shared_sensitivity.csv").exists():
        connected=rows(out,"shared_sensitivity")
        a=one(connected,scope="full",comparison="all_payload")
        b=one(connected,scope="full",comparison="compact_vs_file")
        c=one(connected,scope="unshared",comparison="all_payload")
        content.append(f"Exact copies of assertion files linked the {a['projects']} projects into {a['groups']} groups. "
                  f"Resampling whole groups gave an interval of {interval(a)} points for the local advantage. "
                  f"Removing shared files before fitting either rule left {c['projects']} eligible projects and a {num(c['delta_pp'])}-point advantage. "
                  f"When entire files were held out on the original sample, {b['improved']} projects improved and {b['worse']} worsened. "
                  f"The group interval for that comparison was {interval(b)} points (S7 File).")
    if attr["unscanned"]:
        content.append(f"If all {attr['unscanned']} unscanned, nonduplicate E projects qualified and each could contribute any difference between −100 and 100 points, the mean would lie between {num(attr['lower_pp'])} and {num(attr['upper_pp'])} points. The interval in Table 5 does not include this uncertainty.")
    if (out/"audit_commits.csv").is_file():
        audit=rows(out,"audit_commits")
        identical=sum(r["identical"]=="1" for r in audit)
        content.append(f"The separate commit replay matched the original extracted facts for {identical} of {len(audit)} hash-selected targets. S9 File retains the selected revisions and all retrieval statuses.")
    if all("B" in f for f in rep["frames"].values()):
        by_frame=[f["B"]["all"] for f in rep["frames"].values()]
        n_legacy=sum(r["n"] for r in by_frame)
        n_distinct=sum(r["byte_diff"] for r in by_frame)
        n_parsed=sum(r["decoded_diff"] for r in by_frame)
        check(n_parsed==0,"request readback")
        content.append(f"In a separate comparison of {count(n_legacy)} literal request bodies, counted once per distinct encoding "
            f"within a project, {count(n_distinct)} differed in bytes between the two conventions. "
            "Every pair decoded to the same JSON value. This is consistent with the restricted input domain and does not establish application compatibility.")
    if diagnostics and (diagnostics/"httpx_public_summary.csv").is_file():
        data=rows(diagnostics,"httpx_public_summary")
        z=one(data,scope="all",panel="A")
        r=one(data,scope="all",panel="B")
        misses=sum(int(x["forecast_error"]) for x in (z,r))
        checked=sum(int(x["measured"]) for x in (z,r))
        different=int(z["older_only"])+int(z["newer_only"])
        checks=rows(diagnostics,"httpx_public_pairs")
        unfiltered=one(checks,unshared=0,nonempty=0)
        filtered=one(checks,unshared=1,nonempty=1)
        singles=one(rows(diagnostics,"httpx_public_shapes"),panel="A",shape="single_list")
        content.append(f"We next sent the content reconstructed from all {z['measured']} eligible expectations through the two HTTPX releases. "
            f"Both clients matched the expected bytes in {z['both']} cases, only one matched in {different}, and neither matched in {z['neither']}. "
            f"Of {r['measured']} separate request literals in the same files, {r['byte_change']} produced different bytes. "
            f"The observed encodings agreed with the predictions on {checked-misses} of {checked} inputs (Table S7.19b).")
        content.append(f"In {z['masked_projects']} of {z['complete']} projects both clients matched one expectation but only one matched another with different content. "
            f"However, {unfiltered['empty_both']} of the {z['both']} common matches were empty arrays or objects. The other {singles['both_match']} were single-element arrays. "
            f"In an exploratory check excluding empty inputs and files copied across projects, the pattern remained in {filtered['paired']} of {filtered['projects']} eligible projects (Table S7.19c). "
            "These comparisons used our own receiver. They cannot tell us which client the projects used or which tests they would pass.")
    if "C" in rep["frames"]["T"]:
        c=rep["frames"]["T"]["C"]["all"]
        if c["inputs"]:
            content.append(f"The operation-enriched sample yielded {count(c['inputs'])} distinct project–operation–input combinations from {c['projects']} projects and {c['operations']} operations. "
              f"The settings differed in {c['sensitive']} cases ({num(c['micro_pct'])}%). "
              f"Weighting operations and then contributing projects equally raised this fraction to {num(c['project_pct'])}%, compared with {num(c['old_pct'])}% on the earlier constructed inputs for those operations. "
              "The two estimates answer different questions because JSON serialization alone supplied 968 cases. Neither measures how a model would answer on these repositories.")
    return "\n\n".join(content)

def boilerplate(study):
    if study.complete and all((TEXT/(tag+".md")).is_file() for tag in ("interpretation","conclusion")):
        return text("interpretation"),text("conclusion")
    if study.complete:
        diff=num(study.primary["delta_pp"])
        interp=(f"Making the selection process explicit changed expected mismatch by {diff} points in the direction of a reduction. "
                "The simple rule could use exactly the same information. The gap between that rule and the observed choices measures the cost of failing to take the more probable action, weighted by how much the two files differ.")
        conclusion=("The expected benefit of telling a model how an example was collected was small relative to what the same information allowed a lookup rule to achieve. "
                    "Preserving the evidence while moving two lines sometimes changed which file the model selected. A test that both files pass cannot protect against that change. Which discrepancies matter depends on what the caller does with the output.")
    else:
        interp="The registered comparison was incomplete. The observed profiles differed in direction. Their average cannot stand in for the planned three-profile comparison."
        conclusion="Changing the order of equivalent information sometimes changed a program choice without a change in the outcome of the fixed check. The incomplete primary schedule does not establish whether rate disclosure helps across the planned profiles."
    return interp,conclusion

def compose(study,rep,final=True):
    abstract=study.abstract()
    check(len(abstract.split())<=280,"abstract length")
    fallback=boilerplate(study)
    if final:
        check((TEXT/"interpretation.md").is_file() and (TEXT/"conclusion.md").is_file(),"author-facing interpretation")
        check(study.primary["eligible"]=="True" or (WORK/"collection-closed.json").is_file(),"ongoing study")
    sections=dict(abstract=abstract,primary=study.primary_results()+"\n\n"+study.movement(),
          secondary=study.supplementary(),legacy_table=legacy(),github=repository(rep,final,study.d),
          interpretation=text("interpretation") if final else fallback[0],
          conclusion=text("conclusion") if final else fallback[1])
    main="\n\n".join(text(part) for part in ["opening","methods","origins","client_results","archived_results","discussion"])
    for k,s in sections.items():
        key="{{"+k+"}}"
        check(main.count(key)==1,"section "+k)
        main=main.replace(key,s)
    main,refs=references(main)
    check("{{" not in main and "}}" not in main and main.count("**Table ")==5 and main.count("**Fig ")==4,"captions")
    for k in range(1,5):
        check(main.index("Fig "+str(k))<main.index("**Fig "+str(k)),"mention figure "+str(k))
    for k in range(1,6):
        check(main.index("Table "+str(k))<main.index("**Table "+str(k)),"mention table "+str(k))
    if final:
        check("runs are pending" not in main and "S9 File" in main,"incomplete tables")
    return main+"\n",refs,len(abstract.split())

def compose_to(study,repo,target,final=True):
    article,refs,n=compose(study,repo,final)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(article)
    print(target.name,"abstract",n,"words, body",len(article.split("## References")[0].split()),"references",len(refs),
             sha256(article.encode()).hexdigest())

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--preview",type=Path)
    ap.add_argument("--repos",type=Path)
    a=ap.parse_args()
    if a.preview:
        compose_to(Study(a.preview),a.repos or STAT/"Repositories",a.preview/"article-preview.md",False)
    else:
        compose_to(Study(),STAT/"Repositories",HERE/"article.md")
