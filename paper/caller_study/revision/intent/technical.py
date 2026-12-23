"""Detailed supporting information. Read numerical values from source reports."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import mean
from .manuscript import (rows,select,one,num,count,table,interval,STAT,WORK,HERE,OUTPUT,
                         Study,NAME,SYMBOL,PROFILES,ARMS,DASH,references,text)
from .panel import cases
from .stats import check
from .support import attempts

def section(title,parts):
    return "\n\n".join(["## "+title,*parts])

def provenance(st):
    failed=attempts()
    notes={"P01":"Supply the known macOS platform string to a blocked name query.",
           "P15":"Preserve FigletString as a typed string in the output record.",
           "P23":"Expose the verified pypinyin dictionary files in a temporary directory."}
    data=[]
    for item in failed:
        k=item["pid"]
        r=json.loads((STAT/"Receipts"/(k+".json")).read_bytes())
        data.append([k,item["utc"][11:19],item["exception"],r["started"][11:19],notes[k]])
    m=rows(st.m,"main_ledger")
    slots=[r["launch"] for r in m if r["launch"]]
    dates=[json.loads(p.read_bytes())["repeat_end"] for p in (STAT/"Receipts").glob("P*.json")]
    check(max(dates)<min(slots),"model prompt before full panel")
    parts=["This supplement separates the registered study of 30 libraries from the retrospective analyses of earlier releases, the two studies of repository tests and the subsequent numerical checks. All times are UTC on 22 December 2026.",
        "The [OSF record](https://doi.org/10.17605/OSF.IO/XQ6EU) gives 14:24:45.901938 as the registration time. The first attempted execution started at 14:25:30. The record was still awaiting approval at 14:25:14 and had been verified as approved and public by 14:30. Thus data collection followed the submission timestamp but began before we verified public approval. The protocol had one registrant. It does not establish the byline of the article.",
        "The registered material includes SHA-256 commitments to the ordered input panel, panel.py, schedule.py, packages.json and models.json. S8 File contains these files, a transcription of the answers, identifiers and registration.py. The scripts verify the commitments, the input splits, client sources and message identities. The registration did not freeze every operating system detail or all analysis code.",
        "### Client execution",
        "For each project, we materialized two functions with a default and one function that requires an explicit argument. On each input we requested four calls, one per candidate and one per explicit request. We repeated the calls in reverse order. The total of 2,400 refers to complete records only. An interrupted attempt could have run part of a client before the record failed. No such partial result entered scoring.",
        "**Table S7.1. Technical stops before a complete client record.**",
        table(["ID","Stop","Exception","Restart","Change in harness"],data),
        "The original input, release, program body and reference call remained unchanged. We did not substitute a library. The three retries ran through compat.py. The other 27 ran directly through isolated.py. The technical records in S8 give the two complete passes for each client and the three earlier stops.",
        f"The last verification run ended at {max(dates)[11:19]}. The first model request in the main ledger was launched at {min(slots)[11:19]}. Preliminary hardware tests used unrelated inputs and made no task measurements. We saved launch and terminal records separately so that a failed call could not be silently replaced."]
    parts.extend(["**Table S7.1b. Which comparisons were fixed before their data were measured?**",
        table(["Evidence","Analytical unit","Information already available","Role in this article"],[
            ["Registered rate contrast","30 libraries","Prior studies and dummy checks","Primary test"],
            ["Additional schedules","Panel or six libraries","Prior studies and dummy checks","Descriptive checks"],
            ["Repeated and code-free swaps","Matched presentations","Results of some profiles","Exploratory pairing"],
            ["Qwen3 release contrast","60 installations","Both sets of answers","Motivation"],
            ["Four layouts","Same 60 installations","Previous 7B results","Exploratory regrouping"],
            ["First JSON sample","14 releases","Original case report","Earlier prediction"],
            ["Enriched search","420 of 700 positions","First 373 acquisition records before public timestamp","Later ranks also shown separately"],
            ["Receiver checks","Inputs reused within each application","Previous file choices or output comparisons","Examples and validation"]]),
        "The registration specified the comparison of hidden and stated rates. It also specified the repeat and alternative schedules. It did not prescribe every pairing reported here. A new grouping of earlier answers adds no observations. S5 and S6 retain the original repository measurements. S9 extends S6. We have received no external recalculation of the registered experiment."])
    _,cited=references(text("opening"))
    def study(name,key):
        return f"{name} (ref. {cited.index(key)+1})"
    parts.extend(["### Comparison with related evaluations",
        "**Table S7.1c. What is known when a model chooses a file?**",
        table(["Study","What varies in the earlier study","What we measure here"],[
            [study("Testora","testora"),"Tests compare program versions. The pull request describes the intended change.","We specify both possible requests and score the chosen client under each."],
            [study("BBCBench and BBCFixer","repair"),"An existing test fails after an upgrade. An execution trace helps locate the cause.","The edit location is given. We check for output differences even when the test passes."],
            [study("Ambig-SWE","ambigswe"),"An agent can ask about missing requirements before solving a coding task.","The observation stays fixed. A stated sampling rate can reverse which setting it favors."],
            [study("Zheng et al.","label"),"A choice can depend on the identifier attached to an option.","We trace the identifier to a physical file and compare its outputs with a reference."],
            [study("Pezeshkpour and Hruschka","row"),"Changing the order of answer options can change accuracy.","We exchange the two probability statements while leaving both options in place."]]).replace("---:","---"),
        "References use the numbering in the main article. This is a comparison of research questions. We did not rerun these benchmarks or compare their scores. The work on BBCBench and BBCFixer is a preprint."])
    return section("1. Chronology and frozen inputs",parts)

def clients(st):
    panel=cases()
    old=json.loads((HERE/"packages.json").read_bytes())
    versions={r["package"]:r["version"] for r in old}
    exposure=rows(st.m,"inputs")
    estimates=select(rows(st.m,"by_project"),profile="panel",left="hidden")
    data=[]
    for pid,c in panel.items():
        r=one(exposure,project=pid,requested=0)
        v=one(estimates,project=pid)
        data.append([pid,c.package+" "+versions[c.package],c.setting,
                     " / ".join(repr(x) for x in c.options),"Yes" if int(r["coincident"]) else "No",
                     "Yes" if int(r["check_both"]) else "No",r["hidden_changed"],
                     num(v["delta_pp"])])
    parts=["The roster was purposive. Eligibility required two distinct settings, a fixed version and deterministic observable outcomes across both complete passes. No project was removed for ambiguity, a tie, a weak control score or the direction of an effect.",
       "**Table S7.2. All targets, settings and per-project contrasts in fixed order.**",
       table(["ID","Distribution","Argument","File 0 / File 1","Shared","Pass","Diff.","Gain"],data),
       "Shared marks an indistinguishable calibration output. Pass means either candidate passes the separate check for either request. Diff. counts distinct outputs out of eight withheld comparisons. Gain is hidden minus stated expected loss in percentage points, with equal weight for each of the three profiles. The panel and the split files preserve punctuation, option types and input order.",
       "We compared normalized distribution names with the 240 prior selections, and owner/name identifiers with the earlier upstream, migration and 14-release samples and the 700 fixed repository positions. The 30 targets have distinct recorded repository owners. None of the 30 owner names was present in the saved earlier lists of repositories. Names cannot exclude all renames, forks, training overlap or shared provenance. Two pinned support packages, beautifulsoup4 and wcwidth, were present in the earlier package frame.",
       "Project links are connected components of shared installed dependencies or a common upstream owner. P06 and P07 use webencodings. P07, P08, P21 and P24 use six. P28 uses P09. This gives two nonsingleton groups and 23 singletons. We resample 25 groups with replacement, summing all their constituent project contrasts with multiplicity and dividing by the corresponding number of projects."]
    return section("2. Workload and project overlap",parts)

def runtime(st):
    meta=json.loads((st.m/"fingerprints.json").read_bytes())
    jobs=[]
    for key in ("equipment","main","table","repeat","value","reason"):
        for p in (*PROFILES,"think"):
            rs=select(st.jobs,mode=key,profile=p)
            if not rs:
                continue
            n=sum(int(v["launched"]) for v in rs)
            launched=sum(int(v["terminal"]) for v in rs)
            failed=sum(bool(v["issue"]) for v in rs)
            jobs.append([key,NAME[p],len(rs),max(int(r["offset"])+int(r["planned"]) for r in rs),
                 n,launched,failed])
    short=[[NAME[k],v["model"],v["quant"],v["manifest"][:12],v["template"][:12]]
           for k in (*PROFILES,"think") if (v:=meta.get(k))]
    parts=["We used a private notebook service with the NVIDIA Tesla T4 accelerator and Ollama 0.35.0. The primary runner requested one prompt at a time per service, temperature zero, seed 20261222, context 4,096 and up to 24 generated tokens. It used a JSON string enumeration ordered A then B. Separate requests do not include earlier messages. Storage of final answer text allows a second parser to check the scoring.",
        "**Table S7.3. Recorded model profiles.**",
        table(["Profile","Tag","Format","Manifest","Template"],short),
        "The last two columns give the first 12 characters of the stored SHA-256 values. The template field identifies what the service returned in its model information. Identical template hashes do not establish identical tokenization. The full manifests, layer digests, software and profile metadata are in S8 File. Some equipment checks preceded the main jobs. Passing an equipment check does not count as a measurement.",
        "### Rnj-1 compatibility decision",
        "A stock load failed in the equipment test and at the start of the first main notebook. Neither failure launched a study request for Rnj-1. The other two profiles used the unmodified launcher. A local technical decision was documented after the first load error and before examining new replies. That decision was outside the OSF deposit.",
        "The Rnj-1 file declared a sliding window of 32,768 while its mask disabled that mechanism for every layer. The [published model configuration](https://huggingface.co/EssentialAI/rnj-1-instruct/blob/main/config.json) indicates 32 full-attention layers. The loader assertion is also documented in [Ollama issue 18924](https://github.com/ollama/ollama/issues/18924). We verified the expected model manifest, data file, first 65,536 bytes, layer count and mask. A dedicated launcher passed the metadata option gemma3.attention.sliding_window=int:0 to the bundled server. It neither re-quantized the model nor changed the input or answer schema.",
        "An unrelated prompt verified this route at 15:55:13. See LOADER.md and rnj_loader.py for the check and the exact option. This is a deviation from the normal load procedure. It cannot demonstrate numerical equivalence to an executable path that failed before producing responses.",
        f"Treating this entire profile as unavailable leaves 4,152 measured main replies across the other two profiles. Allowing each unobserved loss to range from zero to one produces bounds of {interval(st.b,'strict_lower_pp','strict_upper_pp')} percentage points for the original three-profile contrast. A strict default-loader analysis is therefore incomplete.",
        "**Table S7.4. Model request coverage, including attempts that stopped during startup.**",
        table(["Schedule","Profile","Jobs","Planned","Launched","Returned","Issues"],jobs),
        "Jobs counts individual profile schedules, including initialization attempts in shared allocations. Issues counts schedules with a recorded error. Planned counts distinct scheduled prompts once. Returned includes malformed replies. Duration limits, the absolute stopping time and a reserve of one free accelerator hour applied independently of performance. No launched prompt was replaced."]
    if st.complete:
        parts.append("A temporary loss of access to the notebook service interrupted monitoring of Rnj-1. After access was restored, the completed ledger contained a launch and terminal record for each of 2,076 prompts. The main panel finished at 16:43:10. Supplementary submissions began after retrieval and verification of that panel. The service initially declined an additional simultaneous notebook at its two-session limit. That rejected submission generated no study calls.")
    return section("3. Model provenance and technical deviations",parts)

def estimands(st):
    audit=rows(st.d,"bootstrap_audit")
    exact=[one(audit,unit=k) for k in ("project","dependency")]
    check([int(r["blocks"]) for r in exact]==[30,25] and
          all(int(r["samples"])==int(r["blocks"])**int(r["blocks"]) for r in exact),
          "complete bootstrap enumeration")
    maximum=max(float(r["max_absolute_shift_pp"]) for r in exact)
    def bounds(r):
        return num(r["low_pp"],3)+" to "+num(r["high_pp"],3)
    data=[]
    for p in (*PROFILES,"panel"):
        for r in select(st.fit,profile=p):
            data.append([NAME[p],"H − S" if r["left"]=="hidden" else "S − P",num(r.get("delta_pp")),
                         interval(r),interval(r,"linked_low_pp","linked_high_pp"),
                         interval(r,"loo_min_pp","loo_max_pp")])
    rows2=[]
    for p in (*PROFILES,"panel"):
        vals=[one(st.alt,profile=p,method=name) for name in ("all_inputs","normal_returns","parsed_native")]
        rows2.append([NAME[p],*[num(r.get("delta_pp")) for r in vals]])
    parts=["One rate-hidden decision is scored using both possible rates. Let d be the fraction of eight inputs for which the candidates produce different outputs. Each file agrees with the corresponding explicit request. For a valid selection the loss is d times the conditional probability that the other file was requested. With no information about the rate, the average loss is therefore d/2 regardless of the answer.",
      "On a project with distinct calibration outputs and valid replies, let q be the proportion of stated decisions that select the more probable setting. The expected stated loss is d times (0.9 − 0.8q). Subtracting it from d/2 gives 0.8d(q − 0.5). For a shared calibration output the valid-choice contrast is zero. These identities also explain the size of the improvement available to the modal rule.",
      "An invalid answer incurs loss 1. With an invalid fraction u in an arm, compare that arm to the reference loss d/2. The excess attributable to invalidity is u(1 − d/2). The direct difference of invalid fractions is also stored. A missing launch or terminal result contributes an unknown loss. Bounds are applied to every scheduled response at its planned weight. Unsupplied evidence cannot be made informative by duplicating a hidden reply.",
      "### Independent arithmetic paths",
      "The primary script computes conditional probabilities. A second program iterates over equally weighted requests, both rates, ten possible runner draws, both letter assignments and both menu orders. It enumerates the two row orders where applicable. These 160 or 320 events per project and arm are arithmetic weights. They do not add samples or model calls. We compare estimated losses, checks, false passes, file matches, missing replies and invalid replies by cell.",
      "For the primary percentile interval we also represent the 30 contrasts as fractions, put them on a common integer denominator and sum the 30 scores for each seeded resample before any conversion to floating point. We compare order statistics 250 and 9,750 to the numerical implementation. A second scorer in Benchmark.zip uses integer tenths for requests and eight inputs per loss. These checks are separate implementations produced with the same assistant. They are not independent external validation.",
      ("As a numerical check after collection, we computed the entire empirical bootstrap distribution for the main contrast. For each successive draw we counted how many ordered samples produced each pair of integer totals for the contrast and the number of projects. Grouping by their ratio preserves multiplicity even when a dependency block contains several projects. We used the smallest value at which cumulative mass reached each target percentile. "
       f"The resulting 95% endpoints were {bounds(exact[0])} points for 30 project draws and {bounds(exact[1])} for 25 dependency block draws. The largest absolute shift from the simulated endpoints was {num(maximum,3)} points. This checks simulation error alone. Table S7.5 retains the seeded estimates."),
      "**Table S7.5. Composition and deletion checks in percentage points.**",
      table(["Procedure","Contrast","Mean","Projects","Blocks","Omit one"],data),
      "H, S and P denote hidden rate, stated rate and supplied posterior probabilities. Projects and Blocks give percentile intervals from resampling. Omit one gives the range of leave-one-project-out estimates. Only the three-profile H − S comparison with the project interval was designated primary. The other rows are descriptive.",
      "**Table S7.6. Alternative definitions of an output difference.**",
      table(["Profile","All outputs","Ordinary returns","After parsing"],rows2),
      "The entries are hidden minus stated loss in points. Ordinary returns retains an input only when both executions returned normally. After parsing covers five libraries and preserves mapping insertion order. The project composition therefore differs. A dash indicates an incomplete estimate."]
    if (st.d/"planning.csv").exists():
        from .precision import scenario
        simulation=rows(st.d,"planning")
        planned=[]
        for p in (*PROFILES,"panel"):
            sample=select(simulation,profile=p)
            if not sample:
                continue
            first=next((x["projects"] for x in sample if x["meets_grid_goal"]=="True"),DASH)
            planned.append([NAME[p],num(sample[0]["pilot_sd_pp"]),
                *[num(one(sample,projects=n)["q95_absolute_error_pp"]) for n in (10,30,60,120)],first])
        needed=[scenario(s) for s in (10,20,30)]
        parts.extend(["### Planning a new sample",
            "We explored precision after observing pilot results. Calibration distinguished the settings in 27 of 30 projects. We kept all 30 contrasts, including ties, for each profile with complete hidden and stated arms. For the joint estimate we resampled the fixed three-profile averages only when available. At each candidate size we drew 10,000 panels of independent projects with replacement from this empirical distribution. Sizes from 10 to 300 use nested draws from seed 133782. S8 File includes the entire grid.",
            "**Table S7.6b. Simulated absolute deviations of future means from the pilot mean, in points.**",
            table(["Profile","Pilot SD","10","30","60","120","First size"],planned),
            "Each numbered column gives the 95th percentile of the absolute deviation at that sample size. First size gives the smallest grid value within 2.5 points at this percentile, half the original design benchmark. A value of 10 is the lower limit of the grid. SD denotes the sample standard deviation across projects. These assumptions describe precision under a repeat of the pilot mix. They cannot justify the original sample size or rule out new sources of variation.",
            f"If independent project contrasts instead had standard deviations of 10, 20 or 30 points, the normal approximation for a 95% half-width of 2.5 points would require {needed[0]}, {needed[1]} or {needed[2]} projects, respectively. These values round (1.96 × SD / 2.5) squared up to the next integer. Shared dependencies and nonrandom selection can further limit the precision of any future estimate."])
    return section("4. Estimands and arithmetic checks",parts)

def changes(st):
    vals=[]
    for p in PROFILES:
        rate=one(st.pairs,profile=p,arm="stated",shared=0)
        posterior=one(st.pairs,profile=p,arm="posterior",shared=0)
        for name,entry in (("Rate",rate),("Posterior",posterior)):
            vals.append([NAME[p],name,entry["valid_pairs"],entry["same"],entry["both_correct"],
                         entry["both_wrong"],entry["missing_pairs"],entry["invalid_pairs"]])
    four=[]
    for p in PROFILES:
        group=select(st.layout,profile=p,shared=0)
        results=[]
        for first in (-1,0,1,2):
            v=one(group,first=first)
            results.append(v["all_correct"] if int(v["valid"])==int(v["scheduled"]) else DASH)
        four.append([NAME[p],*results])
    lines=[]
    for p in PROFILES:
        for arm,axis in (("stated","menu"),("posterior","menu"),("posterior","row")):
            r=one(st.transitions,profile=p,arm=arm,axis=axis,scope="all")
            lines.append([NAME[p],SYMBOL[arm],axis,r["valid"],r["switched"],r["masked"],
                          count(r["outputs"]),num(r.get("masked_pct"))])
    body=[
      "A rate pair holds the observation and layout fixed and changes r from 0.1 to 0.9. Repeating a file is necessarily wrong once on the 27 projects with distinct calibration outputs. On the three ambiguous projects the two actions remain equally likely. We retain them in expected loss and omit them from these correctness counts.",
      "**Table S7.7. Informative rate pairs.**",
      table(["Profile","Evidence","Valid","Same","Both right","Both wrong","Missing","Invalid"],vals),
      "Both right and Both wrong require a file switch. There are 216 rate pairs per profile and 432 posterior pairs per profile because the latter use both orders of the probability lines. Pairs involving an absent response take precedence over an invalid label in pair accounting.",
      "**Table S7.8. Number of problems solved in all presentations out of 108.**",
      table(["Profile","Rate only","File 0 first","File 1 first","All eight"],four),
      "The first score requires four correct choices with the rate but no posterior lines. The next two require the same four layouts with the probability for the designated file given first. The final score requires both sets. Each problem fixes a project, one of two observations and one rate. Both letter assignments and both menu orders must succeed.",
      "**Table S7.9. Changes in selected software by profile.**",
      table(["Profile","Evidence","Move","Pairs","Changed","Missed","Outputs","Missed %"],lines),
      "Menu means swapping two lines in the menu. Row means swapping the two probability lines. Changed counts physical file changes. Missed counts switches where both pass and hidden output differs. Outputs counts changes among eight paired inputs per valid pair. Missed % gives equal weight to projects. Counts refer to observed pairs, without reweighting. Ambiguous items remain in these rows.",
      "In the example shown in Fig 1, the two complete Olmo 3 user messages differ only on lines 16 and 17. The first replay returns character codes 97, 13, 10 and 98. The second returns 97, 10 and 98. The two strings agree after converting Windows line endings to Unix line endings. S8 includes the exact prompts, selectors, outputs and hashes in Diagnostics/toml_example.json. The five switches in 16 paired displays belong to one library and profile. They share the same two programs and the same set of inputs."]
    if (st.d/"profile_sensitivity.csv").is_file():
        omitted=rows(st.d,"profile_sensitivity")
        names=dict(panel="Full panel",controls="Passed controls",omit_olmo="Drop Olmo 3",
                   omit_gemma="Drop Gemma 4",omit_rnj="Drop Rnj-1")
        body.extend(["### Secondary checks after the primary estimate",
            "**Table S7.9b. Sensitivity to the choice of profiles.**",
            table(["Profiles","H − S","Project interval","Pairs","Switched","Missed"],
                [[names[v["subset"]],num(v["delta_pp"]),interval(v),count(v["posterior_pairs"]),
                  v["switched"],v["masked"]] for v in omitted]),
            "We kept the original project order and resampling rule. The contrast H − S uses hidden minus stated disagreement in percentage points. The remaining counts refer to paired posterior line exchanges. The two interfaces passing all six controls were Olmo 3 and Gemma 4. Their row repeats the comparison omitting Rnj-1. Limiting the set of models changes the estimand. Treating the unavailable default loader as missing in the original panel instead gives the bounds in section 3."])
        matched=select(rows(st.d,"matched_presentations"),subset="panel")
        annotated={"0":"0 first","1":"1 first","both":"Both"}
        body.extend(["**Table S7.9c. Correct groups with and without displayed request probabilities.**",
            table(["Group","Rows","Groups","Rate","Posterior","Gained","Lost","Retained"],
              [[v["group_size"],annotated[v["posterior_first"]],count(v["groups"]),v["before"],
                v["after"],v["gained"],v["lost"],v["retained"]] for v in matched]),
            "A single choice, a pair of menu orders with one assignment, or all four layouts make up the group. Counts cover 27 informative projects. The two fixed row orders compare groups of equal size. Both means that each member must succeed under both probability orders, a stricter requirement. Gained and Lost count transitions from failure to success and vice versa. The same original group appears in all three rows at a given size."])
        pos=rows(st.d,"position_cells")
        cuts=[]
        for j in (-1,0,1):
            for assignment in (0,1):
                for menu in ("A","B"):
                    vals=[one(pos,profile=p,file_A=assignment,menu_first=menu,posterior_first=j)
                          for p in PROFILES]
                    check(all(z["n"]=="108" and z["target_A"]=="54" for z in vals),"cell balance")
                    cuts.append([assignment,menu,"Rate only" if j<0 else j,
                        *[v["chose_A"]+" / "+v["correct"] for v in vals]])
        body.extend(["**Table S7.9d. Choices of A and correct choices by layout.**",
            table(["File A","Menu first","Row first",*[NAME[p] for p in PROFILES]],cuts),
            "Each profile entry reports the number of A replies followed by the number of more probable files selected, out of 108. The more probable file was A in exactly 54 cases per cell. File A and Row first are physical file indices. The first four rows give the rate alone. The next eight cross assignment, menu order and probability order independently. The order in the calibration table and the response schema stay fixed."])
        order=rows(st.d,"order_intervals")
        units={"switched":"File switches","masked":"Missed switches","output_changes":"Output changes",
               "net10":"Net false passes"}
        desc=select(order,profile="panel")
        by_model=[one(order,metric="switched",profile=p) for p in PROFILES]
        body.extend(["**Table S7.9e. Project sensitivity for the posterior line exchange.**",
            table(["Outcome","Mean","By project","By dependency","Omit one project"],
                [[units[v["metric"]],num(v["pct"]),interval(v,"low","high"),
                  interval(v,"linked_low","linked_high"),interval(v,"min_loo","max_loo")] for v in desc]),
            "The first two rows give percentages of all paired decisions. Output changes gives the percentage of their withheld outputs that changed. Net false passes is the expected increase in percentage points when the probability for file 0 moves to the second line. Within each project we average over pairs and three profiles, retaining ambiguous observations. Projects with ambiguous examples have eight pairs per profile. Other projects have 16. Equal project weights therefore differ from simply dividing the totals in Table 3.",
            "We used the primary resampling procedure for these exploratory intervals and also resampled the 25 dependency groups. Omit one project gives the range of the remaining means. No additional decision thresholds apply. For each switch, choosing file 0 then file 1 corresponds to selecting the setting in the first probability row both times. Choosing file 1 then file 0 corresponds to the second row both times. The respective counts were "+
            ", ".join(f"{x['first']} and {x['second']} for {NAME[x['profile']]}" for x in by_model)+
            ". A stable file occupies the first row once and the second row once."])
    return section("5. Reversals, presentation and selected files",body)

def extra(st):
    data=rows(st.d,"secondary") if (st.d/"secondary.csv").exists() else []
    body=[]
    if data:
        by_mode=[]
        for mode in ("table","repeat","value","reason"):
            group=select(data,mode=mode)
            if not group:
                continue
            for p in sorted({x["profile"] for x in group}):
                z=select(group,profile=p)
                total=lambda k:sum(int(r[k]) for r in z)
                rate=one(z,arm="stated")
                by_mode.append([mode,NAME[p],count(total("n")),count(total("valid")),count(total("changed")),
                         count(total("missing")),count(total("invalid")),num(rate.get("original_pct")),
                         num(rate.get("alternate_pct"))])
        body.extend(["**Table S7.10. Matched comparisons with the original schedule.**",
              table(["Mode","Profile","Plan","Valid","Moves","Lost","Bad","Base %","New %"],by_mode),
              "Plan counts paired prompts. Valid counts pairs with two valid choices. Moves counts changes of the file among them. Lost and Bad count pairs containing a missing or invalid response, respectively, and can overlap. The last two columns give scored loss on the matched stated-rate items only. A valid choice receives its expected disagreement. An invalid reply receives unit loss. Neither percentage is calculated for an incomplete matched arm."])
    else:
        body.append("No supplementary schedule is included in this interim calculation.")
    body.extend(["The table condition removes client code on all 30 projects. The repeat condition reuses the original prompts on P01, P05, P07, P17, P23 and P30. The value condition uses the same six projects, no direct controls, one mapping to the two Boolean settings and two possible orders of the settings. It returns a JSON Boolean. The original letter comparison is restricted to the same physical order and corresponding mapping. The reported labels in the value ledger are converted back to the matching file letters. Raw Boolean responses remain in S8.",
       "The separate reasoning profile uses Olmo 3 Think and permits up to 768 generated tokens, with the same 4,096-token context. Only final text is retained and scored. We parse the final answer even at the length limit. An unparseable reply is invalid. No model rationale is treated as data. The comparator is Olmo 3 Instruct on exactly the same prompts. This is a comparison of interfaces, including their output budgets, on a small subset.",
       "The supplementary runs cannot change the primary decision. Within an allocation, the code-removal, repeat and Boolean schedules share verified model files. Each starts a new service and has its own application-level launch and completion ledger. The reasoning schedule has its own allocation."])
    if not select(st.jobs,mode="reason"):
        body.append("This edition contains only verified response files. The 404 scheduled Olmo 3 Think prompts are absent from the tables. An authentication interruption prevented retrieval. We cannot infer how many usable responses exist from service progress messages.")
    else:
        job=one(st.jobs,mode="reason")
        body.append(f"A second interruption affected monitoring of Olmo 3 Think. We recovered the original ledger with {job['launched']} launches and {job['terminal']} terminal records. The run ended at {job['finished'][11:19]} UTC, before the 21:30 cutoff. We did not rerun any of these prompts.")
    if (st.d/"repeat_overview.csv").is_file():
        repeated=select(rows(st.d,"repeat_overview"),profile="panel")
        axes={"menu":"Menu","row":"Rows","mapping":"Assignment","letter_exchange":"Letters"}
        values=[]
        for r in repeated:
            values.append([SYMBOL[r["arm"]],axes[r["axis"]],r["valid"],r["neither"],r["original_only"],
                      r["repeat_only"],r["same_direction"],r["opposite"],
                      r["repeated_masked"]+" / "+r["original_masked"]])
        body.extend(["### Repeating the same paired comparison",
              "For each pair of presentations, four selections are available when both answers in both runs are valid. We counted whether the file changed in neither run, one run or both. The extra classification in REPEATS.md was specified locally after seeing the first two profiles and before collecting repeats. The six projects themselves were registered.",
              "**Table S7.10b. Reproducibility of a file switch under the same display change.**",
              table(["Arm","Move","Sets","None","First","Next","Same","Opp.","Missed"],values),
              "First and Next are switches only in the main or repeat run. Same and Opp. count switches in both runs in the same or opposite direction. Missed gives the number of same-direction switches where both files pass and differ on a withheld input, divided by the number of original switches with that property among valid sets. Zero over zero is undefined. Rows overlap. The six projects and three profiles do not constitute independent replications of the full experiment."])
        z=one(repeated,arm="posterior",axis="row")
        body.append(f"In an exploratory breakdown by row position, {z['original_first_row']} original switches on this subset "
            f"selected the first probability row twice and {z['original_second_row']} selected the second row twice. "
            f"The repeat reproduced {z['same_first_row']} and {z['same_second_row']} of those patterns, respectively. "
            f"Including switches seen only in the repeat or in the opposite direction, its totals were "
            f"{z['repeat_first_row']} first and {z['repeat_second_row']} second.")
    if (st.d/"format_checks.csv").is_file():
        fmt=rows(st.d,"format_checks")
        infer=[r for r in fmt if r["arm"] in ARMS]
        for mode in ("table","repeat","value","reason"):
            sub=select(infer,mode=mode)
            if not sub:
                continue
            for p in sorted({r["profile"] for r in sub}):
                check(len(select(sub,profile=p))==3,"matched arms")
        data=[]
        for mode in ("table","repeat","value","reason"):
            for p in sorted({r["profile"] for r in select(infer,mode=mode)}):
                by_arm=[one(infer,profile=p,mode=mode,arm=k) for k in ARMS]
                data.append([mode,NAME[p]]+[num(r[k]) for r in by_arm for k in ("base_pct","alt_pct")])
        body.extend(["### Decisions and the response budget",
            "**Table S7.10c. Scored loss in the original and matched additional prompts.**",
            table(["Mode","Profile","H base","H new","S base","S new","P base","P new"],data),
            "The pairs of columns give percentages for the hidden rate (H), stated rate (S) and stated rate with posterior lines (P). The base comparison uses the identical design cells in the primary schedule. Within each arm, projects have equal weight. An invalid answer receives unit loss. A dash marks an unavailable estimate. The Think comparison uses the Instruct profile as its base."])
        reason=select(fmt,mode="reason")
        if reason:
            cells=[]
            for task in ("copy","named",*ARMS):
                r=one(reason,arm=task)
                cells.append([SYMBOL[task],r["n"],r["length"],r["length_invalid"],r["alt_malformed"],
                              r["alt_unknown"],num(r["retained_pct"]),
                              num(r["base_valid_pct"]),num(r["alt_valid_pct"])])
            body.extend(["**Table S7.10d. Response limits and matched valid selections for Olmo 3 Think.**",
                table(["Task","Plan","Limit","Both","Invalid","Lost","Kept %","Base %","Think %"],cells),
                "Limit counts responses with a length finish code. Both counts those also invalid. Invalid includes any received final answer the parser rejected. Lost counts missing replies. Kept is the fraction of planned weight with valid selections from both Olmo profiles. We renormalized that weight to compute the last two percentages. They measure error for controls and expected mismatch for inference. A dash means no retained weight. The retained prompts can differ systematically from the others.",
                "No choice was available on any of the 44 hidden or 88 stated-rate questions. A score of 100% in those conditions counts the unit penalty on every trial. The single usable posterior response was on P30. That one prompt represents 0.52% of the posterior weight. The two profiles chose the same file on it. Their only difference among the ten jointly valid pairs was on a letter-copy control.",
                "The raw response audit in verify_counts.py found an empty final field on all 374 length stops. Each reported 768 generated tokens. Of 30 calls with a stop code, 20 also returned an empty field. Finish codes alone cannot identify the cause. We retained the original parsing rule and made no further attempts.",
                "This exploratory check was specified locally during startup of the additional schedules, after the primary results. A second calculation used physical file indices and integer units of one eightieth. It reproduced the paired counts and complete project losses. Treating missing and invalid selections as unknown gives the following ranges for Think, in percent. "+
                ", ".join(SYMBOL[k]+" "+interval(one(reason,arm=k),"alt_lower_pct","alt_upper_pct") for k in ARMS)+
                ". These are arithmetic bounds, without resampling. They do not predict the effect of a longer response budget. S8 File contains the complete format_checks.csv table."])
    if (st.d/"format_overlap.csv").is_file():
        compared=select(rows(st.d,"format_overlap"),arm="all")
        body.extend(["### Comparing changes across the same inference items",
            "**Table S7.10e. File changes on the inference items common to four runs.**",
            table(["Profile","Plan","Valid","Repeat","No code","Boolean","Stable","No code*","Boolean*"],[
                [NAME[p] if p!="panel" else "All",r["planned"],r["usable"],r["repeat_changes"],r["table_changes"],
                 r["value_changes"],r["unchanged_repeat"],r["table_only_vs_repeat"],r["value_only_vs_repeat"]]
                for p in (*PROFILES,"panel") for r in [one(compared,profile=p)]]),
            "Each row uses a common set of inference prompts from the six repeat projects with file 0 assigned to A in the original. Valid requires four usable selections. Repeat, No code and Boolean count changes from the original. Stable counts unchanged repeats. The starred columns count changes in the two alternative formats among these stable cases. The additional Think profile is outside this comparison. This descriptive analysis followed inspection of the first two profiles. Differences in recording time or hardware may also contribute. FORMATS.md and format_overlap.csv give the matching rule and breakdown by task."])
    if (st.d/"source_overview.csv").is_file():
        comparison=rows(st.d,"source_overview")
        body.extend(["### Does the same probability swap matter without the client code?",
            "**Table S7.10f. File switches when probability lines trade places, with and without client code.**",
            table(["Profile","Sets","Valid","Neither","With","Without","Same","Opp.","Missed"],[
                [NAME[p] if p!="panel" else "All",r["sets"],r["valid"],r["neither"],r["with_only"],
                 r["without_only"],r["same"],r["opposite"],r["same_masked"]+" / "+r["with_masked"]]
                for p in (*PROFILES,"panel") for r in [one(comparison,profile=p)]]),
            "We matched the same two orders of the probability lines across two versions of the prompt. Each valid set contains four selections. With and Without count switches confined to that version. Same and Opp. count switches in both versions in the same or opposite direction. Missed gives same-direction switches over original switches when both files passed and differed on a withheld input. Each pair counts once. Removing code changes message length and leaves setting values and example outputs available. This exploratory comparison followed inspection of the first two profiles. SOURCE_CHECK.md describes the matching."])
    return section("6. Supplementary schedules",body)

def checks(st):
    quality=rows(STAT/"Readback","readback")
    table_rows=[]
    for name in sorted(set(d["package"] for d in quality)):
        a=select(quality,package=name,role="withheld")
        check(len(a)==8,"readback inputs")
        table_rows.append([name,8,*(sum(int(q[t]) for q in a)
                                   for t in ("text_changes","native_changes","unordered_changes"))])
    alt=rows(st.d,"check_set_means")
    parts=[
        "We used an explicit client call as the oracle for each setting. We counted a value and an exception as different, and distinguished exception classes. Native comparisons preserve the specified output type and representation. They do not infer that every different byte or character matters to the recipient.",
        "**Table S7.11. Withheld input pairs distinguishable after reading a serialized result.**",
        table(["Client","Inputs","Serialized","Parsed","Ignoring map order"],table_rows),
        "Serialized compares returned output text. Parsed compares typed values with order preserved or the chosen HTML tree representation. The final column repeats this comparison after disregarding mapping-key order recursively. This is a sensitivity analysis over different receivers. It provides no basis for dropping a primary outcome.",
        "**Table S7.12. Fraction of alternative test sets that miss every difference.**",
        table(["Checks drawn","Projects","Miss all %","Detect at least one %"],[
                 [r["checks"],r["projects"],num(r["mean_hide_pct"]),num(r["mean_catch_pct"])] for r in alt]),
        "For each project and set size k we enumerated all k-element subsets of the eight withheld inputs. If d of the eight inputs distinguish the files, the miss fraction equals the number of ways to choose k from 8 − d divided by the number of ways to choose k from 8. We averaged the fractions equally across the 30 projects. No check was drawn from production or substituted for the fixed check."]
    if (st.d/"toml_summary.csv").is_file():
        fixture=rows(st.d,"toml_summary")
        effects=rows(st.d,"toml_effects")
        q=one(fixture,scope="all",reader="tomllib")
        n=one(fixture,scope="new",reader="tomllib")
        for reader in ("tomllib","tomlkit"):
            z=one(fixture,scope="new",reader=reader)
            check(z["exact_0"]=="236" and z["normalized_1"]=="3" and z["exact_1"]=="233"
                  and z["disagreement"]=="0","TOML outcomes")
        check(sum(int(t["zero_to_one"]) for t in effects if t["reader"]=="tomllib")==9 and
              sum(int(t["one_to_zero"]) for t in effects if t["reader"]=="tomllib")==1,"TOML directions")
        pos=next(i for i,v in enumerate(parts) if v.startswith("**Table S7.12."))
        parts[pos:pos]=[
            "### Checking P03 against strings from a separate test suite",
            f"We took all 262 expected outputs under tests/valid in toml-test v2.2.0, including both specification versions. We extracted string values recursively, omitting key names. The {q['occurrences']} occurrences in {q['fixtures']} fixtures represented {q['distinct']} distinct strings. Excluding the empty string left {n['occurrences']} occurrences of {n['distinct']} strings in {n['fixtures']} fixtures. Each string became the sole value of a document written by our two P03 files. This check reuses test data. It does not evaluate the original documents for conformance.",
            "**Table S7.11b. File choices and exact string preservation on the 236 additional strings.**",
            table(["Profile","Pairs","False","True","F to T","T to F","Losses","Restorations"],
                [[NAME[p],r["pairs"],r["file0"],r["file1"],r["zero_to_one"],r["one_to_zero"],r["introduced"],r["resolved"]]
                 for p in PROFILES for r in [one(effects,profile=p,reader="tomllib")]]),
            "False and True count choices across both presentations. The next columns count changes when the probability for False moves from first to second. Losses and restorations count changes in exact preservation among 16 pairs × 236 strings per profile. Three strings account for every change. The same choices recur across the strings. Neither these combinations nor the two readers supply independent observations.",
            f"The two writers produced different documents for {n['wire']} new strings. Both readers recovered each original under False. All {n['crlf']} new strings with a carriage return immediately before a line feed lost that carriage return under True. The change affected {n['changed_occurrences']} occurrences across {n['changed_fixtures']} fixtures. No other value changed, no reader raised an exception and no type changed. Reversing the order reproduced all measurements. Results including the empty string were identical except for the denominator. S8 gives per-string digests, measurement times, four summaries and the link to all 48 pairs.",
            "### Drawing alternative checks from the registered inputs"]
    if (st.d/"passing.csv").is_file():
        severity=rows(st.d,"passing")
        order=rows(st.d,"passing_order")
        values=[]
        for p,arm in [("panel",a) for a in ARMS]+[("rate_rule","stated")]:
            r=one(severity,profile=p,arm=arm)
            name=SYMBOL[arm] if p=="panel" else NAME[p]
            values.append([name,num(r["loss_pct"]),num(r["detected_pct"]),num(r["joint_pct"]),
                           num(r["mismatch_given_pass"]),interval(r,"given_pass_low","given_pass_high"),
                           num(r["passed_given_mismatch"]),interval(r,"given_mismatch_low","given_mismatch_high")])
        parts.extend(["### How often does a passing choice disagree on another call?",
            "We asked this question after examining the main results. Let W denote disagreement on a randomly selected withheld input and C agreement on the fixed check. Both comparisons use the same request. For every project, conditional on an incorrect choice, the proportion of disagreements is the number of distinguishing inputs divided by eight. We multiplied this fraction by the false pass probability in that project. As a cross-check, the joint probability is zero if the separate check distinguishes the files and equals total disagreement otherwise.",
            "**Table S7.12b. Disagreements on withheld calls, split by the fixed check.**",
            table(["Choice","All","Fail","Pass","W given C","95% interval","C given W","95% interval"],values),
            "Entries are percentages. All is the probability of W. Fail and Pass split that probability over choices failing and passing the fixed check. W given C measures mismatch among calls on passing choices. C given W is the share of disagreements that passed the check. Each is a ratio after averaging across the workload. We resampled whole projects and recomputed both ratios in each of 10,000 draws. The first three rows average the three model profiles. The final row uses the simple rule with the rate stated.",
            "**Table S7.12c. Change in the joint probability of passing and disagreeing after exchanging the posterior lines.**",
            table(["Profile","Pairs","Missed","Higher","Lower","Tied","Signed","Absolute"],[
                [NAME[p] if p!="panel" else "All",count(q["pairs"]),q["both_pass_switches"],q["higher"],q["lower"],
                 q["equal"],num(q["signed_pp"]),num(q["absolute_pp"])]
                for p in (*PROFILES,"panel") for q in [one(order,profile=p)]]),
            "Moving the probability for file 0 from first to second raises, lowers or preserves expected disagreement in the indicated number of missed switches. The two final columns give the mean change and mean absolute change in the joint probability, in percentage points. They include all pairs, with zeros for unchanged choices or checks that distinguish the files. They weight projects and profiles equally. These outcomes measure the extent of a change across inputs. The directional counts in Table 3 of the article instead ask whether any output differs."])
    return section("7. Output representation and test selection",parts)


def earlier():
    source=STAT/"Legacy"
    rows7=rows(source,"robustness")
    models=rows(OUTPUT.parent/"Combined/Statistics","profiles")
    mix=rows(source,"profile_weights")
    by_tag=[]
    for tag in ("Qwen2.5","Granite","Mistral","Phi-4","SmolLM2"):
        sub=one(mix,weighting="only",tag=tag,unit="individual")
        group=[one(mix,weighting=m,tag=tag,unit=k) for m in ("only","omit") for k in ("individual","presentations")]
        by_tag.append([tag,sub["profiles"],sub["passed"],*(num(r["delta_pp"]) for r in group)])
    e,f=(one(mix,weighting="balanced",unit=k) for k in ("individual","presentations"))
    check((num(e["delta_pp"]),num(f["delta_pp"]))==("7.72","0.25"),"tag weights")
    table1=[]
    for cfg in models:
        p=cfg["id"]
        v=one(rows7,profile=p)
        lab=cfg["profile"].replace("Qwen ","Qwen2.5 ")
        table1.append([lab,v["item_before"],v["item_after"],v["all_presentations_before"],
                       v["all_presentations_after"],v["all_presentations_gained"],v["all_presentations_lost"]])
    check(len(table1)==15,"legacy profiles")
    for idx,ref in ((1,7191),(2,8251),(3,289),(4,288),(5,118),(6,119)):
        check(sum(int(r[idx]) for r in table1)==ref,"legacy sum")
    menus=rows(source,"paired_menu")
    table2=[]
    for p,lab in (("c7","Coder 7B"),("a7","General 7B"),("all_profiles","All 15")):
        for key in ("A","B"):
            v=one(menus,profile=p,menu=key)
            table2.append([lab,key,num(v["delta_pp"]),interval(v),v["wins"],v["ties"],v["losses"]])
    pairs=rows(source,"switch_summary")
    table3=[]
    for mode in ("literal_prior","literal_posterior","symbol_prior","symbol_posterior"):
        for axis in ("menu","probability_order"):
            v=one(pairs,arm=mode,axis=axis)
            table3.append([mode.replace("_"," "),"Menu" if axis=="menu" else "Rows",
                    count(v["changed"]),count(v["any_output"]),count(v["output_changes"]),
                    num(v["pct_different"]),interval(v)])
    reader=rows(STAT/"Diagnostics","kombu_receivers")
    cases=[]
    for k,label in (("upstream","Public object"),("0","Binary"),("1","Text"),("2","Mapping"),("3","Integers")):
        a,b=[one(reader,case=k,binary_type=value) for value in (True,False)]
        def verdict(r):
            if r["matches"]=="1":
                return "Same"
            return "Changed" if r["status"]=="value" else "Error"
        cases.append([label,a["observed_bytes"],b["observed_bytes"],verdict(a),verdict(b)])
    check(len(reader)==10 and [r[-1] for r in cases]==["Same","Error","Same","Changed","Same"]
          and all(r[-2]=="Same" for r in cases),"Kombu comparisons")
    return section("8. Matching decisions to earlier records",[
        "The retrospective extractor reconstructs the original prompt and joins it to a recorded request. It retains the original identifiers. A separate count uses the masked choice file. The two named Qwen2.5 profiles contributed two displays of 960 inference responses and two sets of 480 controls each. We counted only the 1,920 matched inference pairs for the comparison of gains. The 1,920 B-first answers count both members of 960 of those pairs.",
        "**Table S7.13. Changes in individual decisions and in complete sets of four.**",
        table(["Profile","Rate","Post.","Four R","Four P","Gain","Loss"],table1),
        "Rate and Post. are correct decisions out of 960 before and after the probabilities were added. Four R and Four P give complete successes out of 240. Gain and Loss refer to entire groups. Qwen2.5 includes the general and Coder variants. The archived Mistral, Granite and other profiles retain their original settings. S4 File gives the full tags, quantization and hardware records.",
        "**Table S7.13b. Changing the representation of the five model groups.**",
        table(["Tag prefix","N","Pass","Single","Four","Rest single","Rest four"],by_tag),
        "N counts profiles. Pass counts those meeting the 75% copy and named control screen. Single and Four give the change in percentage points after adding posterior probabilities, first for individual decisions and then for decisions correct under all four presentations. The last two columns omit the listed group and give each remaining profile equal weight. We group tags by name, keeping the general and coding Qwen2.5 variants together, both Granite generations together, and Mistral and Mistral NeMo together.",
        (f"Weighting each of the five groups equally gave a change of {num(e['delta_pp'])} points for single decisions (95% namespace interval {interval(e)}) and {num(f['delta_pp'])} points for all four presentations ({interval(f)}). Full results appear in profile_weights.csv. "
         "The identical endpoints for SmolLM2 reflect the observed data in that single profile. They do not bound variation on other projects. These retrospective groups serve to vary weights. They cannot establish that architectures are independent or explain the group differences."),
        "**Table S7.14. Effect of displaying posterior probabilities by first menu letter.**",
        table(["Profile","First","Gain","95% interval","Better","Tied","Worse"],table2),
        "Entries give the change in single-choice accuracy in percentage points across 60 installations. We resampled 54 repository namespaces. The last three columns count installations, carrying all profiles in a group together. The posterior lines followed the menu in this experiment, so the contrast cannot separate changes to their order.",
        "The exploratory grouping motivated by the supplied script fixes the observation and the rate. With two letters and two possible menus, each single answer affects exactly one pair of menus and one group of four presentations. There is no reason for the count of switches to equal the count of new complete groups. In particular, an item gain can turn a group with no correct answers into one with one correct answer.",
        "### Seven earlier installations with recorded executions",
        "**Table S7.15. Matched changes in the independent row-order experiment.**",
        table(["Display","Move","Files","Any","Outputs","%","95% interval"],table3),
        "Each row includes 1,680 pairs and 6,720 input comparisons across the same seven installations. Files counts switches and Any counts pairs with a difference on at least one input. Percentages and intervals describe individual input comparisons. Literal and symbol identify the two representations in the original tasks. Prior and posterior identify which probabilities were displayed. Rows refers to exchanging the two probability statements. The four comparisons using each axis share observations.",
        "We formed all 823,543 ordered samples of seven installations with replacement, keeping the original pairing and every profile in the same sample. We reported the empirical 2.5th and 97.5th percentiles. This calculation removes Monte Carlo variation from the resampling step. It cannot solve the problem of having only seven installations.",
        "To test for a possible missed error we held the requested setting fixed and checked whether one input would pass under both candidates while another would pass under just one. The test is existential over ordered pairs of inputs. It differs from the single fixed check in the registered experiment. The MessagePack illustration applies the recorded choice to bytes from the candidates and decodes them again. S8 File also gives the original trace identifiers, observed bytes and decoded outcomes.",
        "### A round-trip check from an existing client",
        "We extracted literals from the serialization tests in Kombu 5.6.0 and verified that its stored message decoded to the expected object. Using msgpack 1.1.2 we encoded the object again with either setting, then compared the values recovered by Kombu with the one recovered from the stored message. For the remaining rows the target was the original typed input. We used no broker or external service.",
        "**Table S7.15a. Encoded length and agreement after reading through Kombu.**",
        table(["Input","Bytes T","Bytes F","Read T","Read F"],cases),
        "T means use_bin_type=True, the explicit setting used by Kombu. F is a hypothetical substitution with False. Same means agreement at the receiver. Changed means a different type or value. Error denotes a DecodeError wrapping a UnicodeDecodeError. The first row tests the equality from the public test. The other four rows retain the inputs of the archived comparison in Fig 4. Both encodings reproduced every corresponding archived byte sequence on those four inputs. A second process reversing both input order and candidate order reproduced every measurement.",
        "This example was selected after the earlier MessagePack results were known. It measures the reach of one assertion under a controlled substitution. The code for Kombu remained unchanged. S8 File includes fingerprints, the two receipts, the versions and instructions for repeating the calls in KOMBU.md."])

def repositories(root,diagnostics=None):
    report=json.loads((root/"summary.json").read_bytes())
    when=json.loads((root/"timeline.json").read_bytes())
    frames=report["frames"]
    cont=rows(root,"continuation")
    data=[]
    btable=[]
    dtable=[]
    for name in "RET":
        frame=frames[name]
        item=frame["flow"]
        if not item["attempted"]:
            continue
        a=frame["A"]
        data.append([name,item["attempted"],item["scans"],item["tests"]["parse_failures"],
                     item["other"]["parse_failures"],a["with_any"],a["projects"],a["unique"]])
        b=frame["B"]["all"]
        btable.append([name,b["projects"],count(b["n"]),count(b["byte_diff"]),count(b["decoded_diff"]),
              num(b.get("project_byte_diff_pct")),num(b.get("project_decoded_diff_pct"))])
        d=frame["D"]["all"]["explicit"]
        dtable.append([name,d["projects"],count(d["n"]),num(d["true_pct"]),num(d["false_pct"]),
                       num(d["other_projects_pct"]),num(d["local_pct"])])
    a=frames["E"]["A"]
    deltas=[]
    for key,caption in (("original","All"),("novel_payload","New payload"),("different_owner","New owner"),
                        ("both_filters","Both")):
        v=one(cont,scope="later_E",condition=key)
        deltas.append([caption,v["projects"],v["unique"],num(v["C_pct"]),num(v["adaptive_pct"]),
                       num(v["mean_reduction_pp"]),interval(v,"q025_pp","q975_pp")])
    sensitivities=[]
    for key,caption in (("five_groups","Five payload groups"),("noncopied","No shared test blobs"),
                        ("file","File holdout"),("linked","Linked assertions"),("new_payload","Unseen payloads")):
        x=a["sensitivity"][key]
        sensitivities.append([caption,x["projects"],x["fixtures"],num(x["C_pct"]),num(x["adaptive_pct"]),
                              num(x["reduction_pp"]),num(x["oracle_pct"])])
    o=a["sensitivity"]["other_project_constant"]
    dep=rows(root,"shared_sensitivity")
    layouts={"all_payload":"All vs compact","compact_vs_payload":"Payload vs compact",
            "compact_vs_file":"File vs compact","payload_vs_file":"File vs payload"}
    cluster=[]
    for row in dep:
        cluster.append(["All" if row["scope"]=="full" else "Unique",layouts[row["comparison"]],
                        row["projects"],row["groups"],row["cases"],num(row["delta_pp"]),
                        interval(row),num(row["equal_group_pp"])])
    common=rows(root,"matched_file")
    pair=one(common,left="payload",right="file")
    members=select(rows(root,"shared_groups"),scope="full",unit="compact_vs_file")
    largest={r["repo"] for r in members if int(r["size"])==max(int(z["size"]) for z in members)}
    points=rows(root,"matched_file_projects")
    introduced=sum(int(r["increased"]) for r in points)
    resolved=sum(int(r["reduced"]) for r in points)
    corrected="one error" if resolved==1 else f"{resolved} errors"
    dominant=sum(int(r["increased"]) for r in points if r["repo"] in largest)
    requests=rows(STAT/"Diagnostics","httpx_receivers")
    check(len(requests)==6 and sum(int(r["locations"]) for r in requests)==3,"HTTPX tasks")
    body=[
      "### Separate receiver check on released HTTPX packages",
      "We sent the two historical payloads and four constructed controls to a WSGI application written for this analysis. Each wheel ran the six inputs in forward and reverse order in fresh processes. The comparison concerns six inputs and two versions. Repetitions do not add cases. We verified the bodies against the saved assertions and checked decoded values separately. No live request left the process. This check followed inspection of the Starlette change and was outside the repository protocols.",
      "**Table S7.15b. Request bodies received in the application.**",
      table(["Input","Assertions","0.27.2 bytes","0.28.0 bytes","Text differs","Value differs"],[
          [name,r["locations"],r["legacy_bytes"],r["compact_bytes"],"Yes" if int(r["different_body"]) else "No",
           "Yes" if int(r["different_decoded"]) else "No"] for name,r in zip(
           ("Direct body","Nested string","Empty array","Two integers","One Greek letter","Letter and integer"),requests,strict=True)]),
      "Assertions counts the edited checks associated with the input. Two checks share one request. All 12 combinations of input and version agreed across execution orders. Two initialization failures before any request required loading a standard Python module earlier and supplying certificate data as files. HTTPX.md in S8 File records the changes. The two released packages were used only in this retrospective example. The corpus measurements below use a static reconstruction of each encoding policy.",
      "### Selection and timing",
      "The first comparison used 14 release archives. We kept it separate after its predicted direction failed. The next search drew public snapshots from three frames, first R for topics, then E for JSON assertions and T for operation names. Projects retained their earliest assigned position. The roster was fixed before retrieving archives. Search results and source snapshots can refer to different revisions.",
      f"On 22 December (UTC), local records place the second plan at {when['local_plan'][11:19]}, the first stored search page at {when['first_search_record'][11:19]} and the first archive attempt at {when['first_attempt'][11:19]}. The public GitHub commit is dated {when['posted'][11:19]}. By then 373 positions already had acquisition records. The initial cutoff was {when['interim_stop'][11:19]}. Eligibility counts were known during collection. Local file metadata dates the saved interim summary to 12:47:12. We have no separate timestamp for first viewing the estimates.",
      f"We knew the interim results before recording the continuation at {when['restart'][11:19]}. The last attempt ended at {when['last_attempt_finished'][11:19]}. A total of {when['local']} positions were handled locally and {when['cpu']} on a remote CPU. We retained rank order, the archive and source limits, and the original static extraction rules. No project was replaced.",
      "We read archives of at most 32 MiB. The source limit was 512 KiB per eligible file and 64 MiB for tests, with a separate 64 MiB for other Python source. A failed parse could exclude a file from a completed scan. We did not build, import or execute any target repository. S9 File identifies the search terms, eligibility checks, commits and contributing locations.",
      "**Table S7.16. From repository positions to usable expectations.**",
      table(["Frame","Tried","Scans","Test errors","Other errors","Any","Eligible","Cases"],data),
      "Errors counts files with a parse failure. Any counts projects with at least one expected byte string and Eligible requires two distinct normalized payloads. Cases counts distinct byte strings within eligible projects. Unavailable projects may have had different conventions.",
      "### Holding out JSON payloads",
      "For each fixture we remove every expectation with the same normalized payload, even if its spacing, escaping or file differs. On the remaining examples we compare legacy and compact encoding errors, breaking ties in favor of compact. We then score the held-out byte strings separately. Projects receive equal weight. The condition involves knowledge of the expected payload. It tests the representation of a supplied value.",
      "**Table S7.17. Later E ranks 374–540 under additional exclusions.**",
      table(["Restriction","Projects","Cases","C %","Local %","Gain","95% interval"],deltas),
      "New payload removes normalized values seen in the original releases or the first 373 positions. New owner removes projects with an owner in the first 373. We recompute eligibility and training sets after each filter. Dashes indicate unavailable estimates. As in the public plan, fewer than 20 eligible projects or fewer than ten changing projects makes a comparison sparse.",
      "**Table S7.18. Alternative comparisons on available E projects.**",
      table(["Selection","Projects","Cases","C %","Local %","Gain","Best %"],sensitivities),
      "C is compact error and Local is error using other expectations. Gain is their difference in points. Best is the error if one could choose the better candidate for every individual fixture with knowledge of its expected bytes. It is a lower bound for these two choices. File holdout removes the evaluation path as well as its normalized payload. It counts distinct path–expectation pairs.",
      f"The equally weighted difference by owner was {num(a.get('owner_pp'))} points and the difference giving equal weight to fixtures was {num(a.get('pooled_reduction_pp'))} points. Breaking ties in favor of legacy gave {num(a.get('tie_L_reduction_pp'))} points. Leaving out one eligible project at a time gave {num(a.get('deletion_min'))} to {num(a.get('deletion_max'))} points. Selecting the constant convention on all other projects instead of fixing compact gave a difference of {num(o.get('local_advantage_pp'))} points in favor of the local rule when positive.",
      "### Are the file comparisons independent?",
      f"The file holdout changes which projects and examples qualify. We therefore rescored exactly {pair['cases']} path–fixture pairs in {pair['projects']} projects using both rules. "
      f"Removing the evaluated payload alone gave {num(pair['left_pct'])}% error. Also removing the rest of the evaluated file gave {num(pair['right_pct'])}%. "
      f"The file holdout corrected {corrected} and introduced {introduced}. One group of {len(largest)} projects linked by identical tests contributed {dominant} of the new errors. This paired analysis followed inspection of both holdouts.",
      "**Table S7.18b. Effect of counting shared test files together.**",
      table(["Files","Method vs reference","Projects","Groups","Cases","Gain","Group interval","Equal"],cluster),
      "All vs compact applies the original payload rule to all eligible projects for the stated file filter. The other three comparisons use identical path–fixture pairs. Payload removes all occurrences of the evaluated content. File also excludes the evaluated path from training. Positive gains in percentage points favor the first method named. Unique removes files whose full test digest also occurs in another sampled repository and repeats eligibility and scoring.",
      "In this exploratory analysis, two contributing projects are connected when a byte-identical test file supplies an assertion to both. We retained transitive links, gave unconnected projects their own groups and drew whole groups with replacement. We used 10,000 draws in order of the first repository name in each group, using Python Random(20261222).choices and ranks 250 and 9,750. Within each draw we kept projects equally weighted. Equal gives each group mean equal weight instead. Related files with even a single byte changed can evade this check.",
      "### Other repository measurements",
      "**Table S7.19. Literal request bodies under two encodings.**",
      table(["Frame","Projects","Inputs","Bytes","Parsed","Bytes %","Parsed %"],btable),
      "We retained literal arrays and objects with a supported representation and compact encoding up to 4,096 bytes. The count columns report how many distinct request bodies within projects differ in bytes or in the decoded result. The two percentages average project fractions. S9 File separates escaping from separator spaces, and includes a rotating subsample of up to 200 examples per frame. Neither a wire difference nor the presence of an assertion proves a migration broke a test.",
      "**Table S7.20. Predicting an explicit ensure_ascii setting across files.**",
      table(["Frame","Projects","Calls","True %","False %","Other %","Local %"],dtable),
      "We predict an explicit Boolean argument in a different source file of the same project. The columns give project-averaged error rates of the two constants, a majority from other projects and a majority of calls in the remaining files of that project. Ties favor True. S9 File also counts omitted arguments as the default in a separate analysis. Written settings need not match what a programmer wanted."]
    if diagnostics and (diagnostics/"httpx_public_summary.csv").is_file():
        response=rows(diagnostics,"httpx_public_summary")
        requested=[]
        checks=[]
        for scope,label in (("R","R"),("E","E"),("later_E","Later E"),("T","T"),("all","Total")):
            a=one(response,scope=scope,panel="A")
            b=one(response,scope=scope,panel="B")
            requested.append([label,a["complete"]+" / "+a["projects"],a["measured"]+" / "+a["planned"],
                              a["both"],a["older_only"],a["newer_only"],a["neither"],
                              a["masked_projects"],b["byte_change"]+" / "+b["measured"] if int(b["measured"]) else "—"])
            if scope=="all":
                checks=[a,b]
        totals=lambda k:sum(int(row[k]) for row in checks)
        pos=next(i for i,v in enumerate(body) if v.startswith("**Table S7.20."))
        body[pos:pos]=["**Table S7.19b. Which public JSON expectations did the released HTTPX clients match?**",
            table(["Frame","Projects","Inputs","Both","Older","Newer","Neither","Paired","Requests"],requested),
            "Projects gives complete over eligible projects. Inputs gives observed over planned expectations. Older and Newer count matches confined to HTTPX 0.27.2 and 0.28.0, respectively. Paired counts complete projects with one expectation met by both clients and another, with different normalized content, met by just one. Requests gives the number of actual request literals that produced different bytes over those measured in the same files. A dash means there were no eligible requests. Later E belongs to E and is counted once in the total.",
            f"We grouped 325 source locations by 249 file hashes, checked file bytes against the earlier extraction and recovered literals at the recorded syntax positions. Both clients posted each of {totals('measured')} inputs to our local echo application in two orders, for {count(4*totals('measured'))} calls. "
            f"Of these inputs, {totals('forecast_error')} produced bytes inconsistent with the predicted encodings, {totals('s9_error')} had a different classification from S9, {totals('read_change')} failed to preserve the decoded value or key order and {totals('repeat_change')} gave a different measurement on repetition. "
            "This exploratory check followed inspection of S9. S8 retains the input identifiers, hashes, lengths and recovery procedure in HTTPX_PUBLIC.md. The request subset is restricted to the same files. Correspondence with a particular assertion is not assumed."]
        pairs=rows(diagnostics,"httpx_public_pairs")
        filters=[("All",0,0),("Unshared",1,0),("Nonempty",0,1),("Both filters",1,1)]
        pos=next(i for i,v in enumerate(body) if v.startswith("**Table S7.20."))
        body[pos:pos]=["**Table S7.19c. Sensitivity of the paired HTTPX example to empty inputs and copied tests.**",
            table(["Filter","Projects","Inputs","Both","Empty","Paired","Same file"],[
                   [label,v["projects"],v["expectations"],v["both"],v["empty_both"],v["paired"],v["same_path"]]
                   for label,u,n in filters for v in [one(pairs,unshared=u,nonempty=n)]]),
            "Unshared removes occurrences in files that contributed expectations to more than one project. Nonempty excludes empty arrays and objects. We retained projects with two or more distinct normalized payloads after filtering. Both counts expectations matched by both encoders. Empty counts the empty inputs among those matches. Paired has the meaning in Table S7.19b. Same file counts projects with such a pair in one source file. We chose these exclusions after inspecting the total paired count.",
            "Of 16 expected values that were arrays of length one, seven matched both clients. The other nine did not. All four request literals giving identical bytes under both versions were empty containers. These additional descriptions use the outermost container only. Nested values can require further separators."]
    if frames["T"]["flow"]["attempted"]:
        summary=frames["T"]["C"]["all"]
        if summary["inputs"]:
            operation=select(rows(root,"C_operations"),frame="T",subset="all")
            body.extend(["### Changing the input weights for archived choices",
               "**Table S7.21. Which observed inputs distinguish two settings?**",
               table(["Operation","Projects","Inputs","Distinct","Equal project %","Pooled %","Previous %"],
                  [[r["api"],r["projects"],count(r["n"]),count(r["sensitive"]),num(r["project_pct"]),
                    num(r["pooled_pct"]),num(r["old_pct"])] for r in operation]),
               "Distinct counts inputs on which the outputs differ. Each percentage uses its own denominator. Project weighting first averages input indicators within project and operation. Pooled gives each input equal weight within its operation. Previous uses the original four constructed inputs for that operation. The static extractor omitted those four inputs and the calibration example. The main text also reports the raw proportion across all 1,106 project–operation–input combinations. Sorting and accumulation supply just ten combinations, all of which distinguish the settings. Giving their operations the same weight as JSON serialization increases the overall estimate.",
               "We held the archived choices, evidence and rate fixed. On each distinguishing input, a choice of the more likely request costs 0.1 and a choice of its opposite costs 0.9. Otherwise both cost zero. Invalid answers cost one. These calculations ask what the same choices would cost on a different input distribution. S9 File reports all profile and operation results, including the sensitivity to deleting operations."])
    return section("9. Public test files and input sensitivity",body)

def build(st,repo,target):
    title="# Supporting methods and results for the study of Python defaults"
    sections=[provenance(st),clients(st),runtime(st),estimands(st),changes(st),extra(st),checks(st),earlier(),
              repositories(repo,st.d)]
    doc="\n\n".join([title,*sections])+"\n"
    check(doc.count("\n## ")==9 and "{{" not in doc,"supplement sections")
    target.write_text(doc)
    print(target.name,"words",len(doc.split()),"tables",doc.count("**Table S7."))

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--preview",type=Path)
    ap.add_argument("--repos",type=Path)
    a=ap.parse_args()
    if a.preview:
        build(Study(a.preview),a.repos or STAT/"Repositories",a.preview/"s7-preview.md")
    else:
        build(Study(),STAT/"Repositories",HERE/"supplement.md")
