"""Secondary software study. Reconstruct the scale of each comparison from integer counts."""
import gzip
import json

from ..article.pilot import MODEL
from ..record import ROOT, check
from .schema import Sheet, read


VIEWS = {"raw":"Raw","posterior":"Post","confirmed":"Told"}
SOURCES = ["js_transfer/README.md","js_transfer/results_t.json","js_transfer/results_g.json"]


def success(cell):
    return cell["kept_mass"] + cell["repaired_mass"]


def total_row(model, mode, view, item):
    guarded,strict = (item[a][view] for a in ("guarded","strict"))
    n = 56 if view=="confirmed" else 112
    for i,b in enumerate((guarded,strict)):
        check(b["rows"]==n and b["working_mass"]==b["faulty_mass"]==5*n,
              "JavaScript start masses")
        check(b["success"]==success(b)/(10*n) and b["neither"]==b["failed_files"]+i*b["invalid"],
              "JavaScript effective file")
    check(success(guarded)-success(strict)==guarded["invalid_working_mass"],"fallback difference")
    return [model,mode.title(),VIEWS[view],n,guarded["kept_mass"],guarded["repaired_mass"],
            success(guarded),success(strict),guarded["invalid"],guarded["failed_files"]]


def primary(study):
    p = Sheet("js_primary","other","Changing an option in a JavaScript adapter",
              "Can a probability statement improve the submitted file?",SOURCES+["js_transfer/score.py"])
    p.p("Exclude C07, already in the history panel. Take the first two remaining tasks in each of seven packages. These are authored wrappers calling released libraries. Each of 14 tasks crosses two installations and two displayed producers. One selects a behavior. Edit returns KEEP or a fenced module. Test each file on the visible input and seven further calls in isolation.")
    p.p("Raw gives the execution rows. Post adds counts and probabilities. Each uses one and nine matches per context. Told gives just one explicit client order at five matches. The prompts match in bytes within context. The interfaces differ in instructions, format and token budget.")
    rows = [total_row(model,m,v,study[k]["interfaces"][m]) for k,model in MODEL.items()
            for m in ("one","edit") for v in VIEWS]
    p.table("N replies. P, R, total and strict count tenths. Invalid and failed count replies",
            ["Model","Reply","View","N","P","R","Total","Strict","Invalid","Failed"],
            rows,3,[4,7,10],compact=True)
    p.p("Both preservation P and repair R divide by 5N. Total and Strict divide by 10N. The guard keeps the installation on an invalid submission. Strict gives no credit there. Parsed files failing to realize either mode count under Failed and receive zero with either rule.")
    p.call("Always keeping scores half in every row. With both reference modules the best possible expected score is 90% on Raw and Post and 100% on Told. The calls measure behavior on adapters. They do not establish repair performance inside the seven libraries.")
    return p


def differences(study):
    p = Sheet("js_deltas","other","Choice and editing by dependency",
              "Pair the evidence within a package, then drop each dependency once.",SOURCES)
    p.p("The first comparison asks whether adding probabilities helps. The second compares selecting a reference with delivering a file. Each package has 16 Raw and 16 Post replies per interface but only eight Told replies. Double the Told numerator to keep a common scale. Use the guard throughout.")
    for k,model in MODEL.items():
        report = study[k]
        cells = report["sensitivity"]
        def vector(record,n):
            a,b = record["posterior_minus_raw"],record["one_minus_edit"]
            values = [a["one"],a["edit"],b["raw"],b["posterior"],b["confirmed"]]
            result = []
            for item in values:
                x = item["success"]*n
                check(abs(x-round(x))<1e-7, "package contrast rounding")
                result.append(round(x))
            check(result[0]-result[1]==result[3]-result[2], "interaction")
            return result
        rows = {name:vector(d["project"],160) for name,d in cells.items()}
        all_ = vector(report["guarded"],1120)
        check(len(rows)==7 and list(map(sum,zip(*rows.values())))==all_, "dependencies")
        omitted = [vector(d["leave_project_out"],960) for d in cells.values()]
        for i,key in enumerate(rows):
            check([x+y for x,y in zip(rows[key],omitted[i])]==all_, "package omission")
        def fmt(values):
            return [f"{v:+d}" if v else "0" for v in values]
        p.table(model+"   /   Post minus Raw, then One minus Edit",
                ["Package","One","Edit","Raw","Post","Told"],
                [[name,*fmt(values)] for name,values in rows.items()] +
                [["All",*fmt(all_)],["Omit min",*fmt(map(min,zip(*omitted)))],
                 ["Omit max",*fmt(map(max,zip(*omitted)))]],1,[8],compact=True)
    p.p("Divide by 160 for a package, 1,120 for All and 960 for the omission range. A change of 16 in one package is ten percentage points. These numerators describe fixed assignments. Dependencies can share failure modes.")
    return p


def limits(data,study):
    p = Sheet("js_limits","other","Does the reply ceiling transfer?",
              "Specified during collection, after the Python findings and before reading adapter replies.",
              ["js_handoff/PROTOCOL.md","js_handoff/results.json","js_handoff/score.py",
               "js_bound_check/README.md"])
    p.p("Pair one agreement with nine in each of 56 contexts. A decoder sees the Edit reply and the fixed context. Give it both reference behaviors, withhold all varying evidence and allow a separate lookup per context. Distinct strings can earn 18 tenths. Identical strings earn at most ten. This is a fitted ceiling on these replies.")
    p.eq("For J identical pairs, the ceiling is 1,008 − 8J tenths per 112 calls.")
    rows,errors,omission = [],[],[]
    for k,name in MODEL.items():
        for v,label in list(VIEWS.items())[:2]:
            row = data[k][v]["all"]
            c = row["bound"]
            original = study[k]["interfaces"]
            for mode in ("one","edit"):
                check(sum(row[mode])==success(original[mode]["guarded"][v]),"marginal")
            check(c["pairs"]==56 and c["different_delivery"]==0 and
                  c["text_cap"]==1008-8*c["same"] and c["gap"]==sum(row["tool"])-c["text_cap"],
                  "recheck the ceiling with finish metadata")
            check(sum(row["edit"])+c["delivery"]+c["ambiguity"]+c["intrinsic"]==1120,
                  "identity")
            rows.append([name,label,c["same"],sum(row["edit"]),c["text_cap"],*row["tool"],
                         sum(row["tool"]),f'{c["gap"]:+d}' if c["gap"] else "0"])
            errors.append([name,label,c["intrinsic"],c["ambiguity"],c["delivery"],
                           1120-sum(row["edit"])])
            by,leave = [[b["bound"]["gap"] for b in data[k][v][a].values()]
                        for a in ("by_package","leave_out")]
            check(len(by)==len(leave)==7 and sum(by)==c["gap"] and
                  all(x+y==sum(by) for x,y in zip(by,leave)), "deletion")
            omission.append([name,label,sum(x>0 for x in by),sum(x==0 for x in by),
                             sum(x<0 for x in by),min(leave),max(leave)])
    p.table("J per 56. Scores in tenths. Gap gives Tool minus Limit",
            ["Model","View","J","Edit","Limit","Tool P","Tool R","Tool","Gap"],rows,2)
    p.p("Tool uses One followed by a Boolean change when possible. P and R each divide by 560. The prediction required a strictly positive gap on Post for each model. Raw had no directional prediction. Told has no opposite pair.")
    p.table("Signs by package. Each omission gap uses 960 tenths",
            ["Model","View","Positive","Tie","Negative","Min","Max"],omission,2)
    p.table("Edit shortfall in tenths of 1,120",["Model","View","Uncertain","Identical","Rest","Total"],errors,2)
    p.p("Uncertainty costs 112 even with perfect transfer. Identical replies cost 8J. The remainder includes both choosing the wrong behavior and failing to implement it. Equal replies always gave the same deployed behavior within a pair.")
    return p

def deployment(data):
    p = Sheet("js_shortcut","other","One column and a Boolean edit",
              "A purpose-built rule can use the evidence even when a proposed module cannot.",
              ["js_handoff/README.md","js_handoff/dispatch.json","js_handoff/controls.json.gz",
               "js_handoff/dispatch.py","js_handoff/results.json"])
    checks = json.loads(gzip.decompress((ROOT/"js_handoff/controls.json.gz").read_bytes()))["data"]
    r = read("js_handoff/dispatch.json")
    c = r["choices"]
    controls = checks["results"]
    for key,rec in controls.items():
        start = int(key.split("/")[1])
        check(rec["primary"]==rec["ninth"]==(start if rec["declined"] else 1-start),"toggle behavior")
    check(len(controls)==28 and sum(not rec["declined"] for rec in controls.values())==23
          and len(checks["entries"])==23*9,"Boolean execution count")
    check(r["triples"]==120 and [h["optimal"] for h in r["single"]]==[56]+[112]*8+[56],
          "column counts")
    check(c==r["single"][1] and c["preserved"]==514 and c["repaired"]==414 and
          c["success"]==928 and c["orders"]==56 and c["declined"]==10, "dispatch counts")
    p.p("Run the installed adapter on the public input. Matching the display identifies that adapter as the producer. A mismatch identifies the alternative. Each public input separates the two references. With one agreement only the first position matches. With nine only the last differs.")
    p.p("Follow the display if the second column agrees and invert it otherwise. Keep on an order for the installed behavior. On a switch, flip a single Boolean option when the syntax rule permits. The tool receives neither the reference replacement nor a test oracle.")
    p.table("Control on 112 Raw situations. Scores in tenths on the original inputs",
            ["Read","Best choice","P /560","R /560","Total /1120"],
            [[name,y["optimal"],y["preserved"],y["repaired"],y["success"]]
             for name,y in (("First or last",r["single"][0]),("Any interior",c))])
    p.p("All 120 triples also yield the better decision by majority. The edit applies in 23 of 28 directions. One changes the comments setting to true in place of the reference string. All 23 changes passed eight inputs and the additional probe. Ten of 56 requested switches are declined. Always keeping earns 560. Perfect reference delivery earns 1,008.")
    rows = []
    for k,model in MODEL.items():
        for v,label in VIEWS.items():
            d = data[k][v]["all"]
            check(d["tool"]==d["tool_ninth"],"different Boolean outcome")
            rows.append([model,label,d["calls"],d["switch_orders"],d["declined"],
                         sum(d["one"]),sum(d["tool"])])
    p.table("Actual mode choices. Reference and Tool in tenths per N replies",
            ["Model","View","N","Switch","Declined","Reference","Tool"],rows,2,[4])
    direct = [d["confirmed"]["all"] for d in data.values()]
    check(all(r["direct"]==r["direct_ninth"]==[280,230] for r in direct),"direct control")
    p.call("On Told, sending the order directly to this tool preserves all 28 and repairs 23. The syntax rule was written for the authored sources. It makes no predictions about arbitrary code.")
    return p


def compatibility(study,extra):
    p = Sheet("js_ninth","other","Does an extra input change the grade?",
              "One additional case per task. All original scores remain fixed.",
              ["js_compat/README.md","js_compat/secondary.json.gz","js_evidence/README.md",
               "ninth_check/verify.py"])
    p.p("A separate input for each of the 14 adapters was specified without using responses. Check both authored references first. On each task their two returns have to match the separate implementation of the expected outputs and disagree with each other.")
    p.p("Retest every parsed module, including exact copies and primary failures. A file must keep the same behavior across all nine checks. A failure cannot be rescued. KEEP and invalid submissions retain their original treatment.")
    rows,summary = [],[]
    check(extra["overall"]["rows"]==560,"JavaScript opportunities")
    for k,model in MODEL.items():
        profile = extra["by_profile"][k]
        for v,label in VIEWS.items():
            cell = profile["by_condition"][v]
            old = study[k]["interfaces"]["edit"]["guarded"][v]
            delta = cell["guarded"]["delta"]
            check(cell["rows"]==old["rows"] and cell["passed_8"]==cell["files"]-old["failed_files"]
                  and cell["passed_9"]+cell["losses"]==cell["passed_8"],"ninth pass accounting")
            check(all(cell["guarded"]["primary"][m]==old[m] for m in delta),"lost grades")
            losses = [-delta[m]*5*cell["rows"] for m in ("preservation","repair")]
            check(all(abs(t-round(t))<1e-7 and t>=0 for t in losses),"mass loss")
            rows.append([model,label,*[cell[key] for key in
                         ("rows","invalid","keep","copies","changes","passed_8","passed_9")]])
            summary.append([model,label,cell["files"],cell["losses"],*map(round,losses),round(sum(losses))])
    p.table("Edit assignments. KEEP is explicit. Pass counts refer only to parsed files",
            ["Model","View","N","Invalid","KEEP","Copy","Change","Pass 8","Pass 9"],
            rows,2,[4],compact=True)
    p.table("Files tested and passes lost. P and R losses count expected tenths",
            ["Model","View","Files","Lost","Lost P","Lost R","Both"],summary,2,[4])
    p.p("The lost mass for one file can be zero if a confirmed order already required the opposite behavior. P and R each divide by 560 tenths on Raw and Post and by 280 on Told. Losses in tenths must be identical for strict and guarded delivery.")
    p.call("A ninth example is a finite sensitivity check. Different settings can still agree. For C16, only the combination of examples separates the tested widths. The panel does not contain a human judgment of the adapters.")
    return p


def materials():
    study = {k:read(f"js_transfer/results_{k}.json") for k in MODEL}
    hand = read("js_handoff/results.json")["profiles"]
    raw = gzip.decompress((ROOT/"js_compat/secondary.json.gz").read_bytes())
    return study,hand,json.loads(raw)["data"]["summary"]


def adapters():
    study,hand,extra = materials()
    return [primary(study), differences(study), limits(hand,study), paired_interfaces(), deployment(hand),
            compatibility(study,extra),missing_line(),service()]

def missing_line():
    p = Sheet("js_import","other","When a replacement omits one line",
              "Restoring a missing import makes all 66 files run. Which behavior do they deliver?",
              ["js_import/README.md","js_import/receipt.json.gz","js_import/results.json",
               "js_import/study.py"])
    d = read("js_import/results.json")["profiles"]
    x = d["t"]
    check(x["all"]["wrapped"]==x["all"]["exceptions_before"]==66 and
          x["all"]["exceptions_after"]==d["g"]["all"]["wrapped"]==0, "exception counts")
    p.p("After seeing failures, select a response if the parsed source begins with the exported transform function declaration. Restore prepends the import from the first line of the installed adapter and one blank line. Keep retains the original module on exactly the same calls. Both policies leave all other deliveries alone. Neither consults the order or a test when deciding.")
    p.p("Of 280 Qwen3 opportunities, 66 met the condition. All threw exceptions on every primary input. No Granite response met the condition. Five distinct restorations were tested on all nine inputs.")
    def counts(row):
        return [row["transitions"].get("neither_"+m,0) for m in ("keep","change","neither")]
    p.table("Results among the 66 selected files. Same and Switch refer to behavior",
            ["Task","Selected","Same","Switch","Neither"],
            [[uid,r["wrapped"],*counts(r)] for uid,r in x["tasks"].items() if r["wrapped"]] +
            [["All",66,*counts(x["all"])]],1,[5])
    p.table("Every Qwen3 Edit call. Preservation and repair in tenths, each out of 5N",
            ["View","N","Edit P","Edit R","Restore P","Restore R","Keep P","Keep R"],
            [[label,r["n"],*r["joint"],*r["restored"],*r["fallback"]]
             for k,label in VIEWS.items() for r in [x["views"][k]]])
    diff = {uid:sum(v["fallback"])-sum(v["restored"]) for uid,v in x["tasks"].items()}
    check({uid:g for uid,g in diff.items() if g}=={"C23":100},"one contributing task")
    p.p("Across 280 assignments Restore adds seven expected repairs but preserves 17 fewer working starts than Keep. The difference in total success comes entirely from C23. On the 46 other selected files, restoring the import reproduced one of the reference modules exactly.")
    p.h("Three ways to write the same query")
    p.p("In C23 the public example contains the colors red and tan. The references repeat the hue key or number the values with indices. All 20 selected bodies used brackets without numbers. The resulting string differs from both. Across the nine inputs this third option matches each reference only three times.")
    p.call("Rescuing an incomplete file can increase repairs while reducing total success compared with declining that same file. This was a follow-up on the observed failures.")
    return p

def paired_interfaces():
    p = Sheet("js_reversals","other","Which reversals reached the file?",
              "Post hoc. Pair One and Edit at both evidence levels, giving four separate calls per context.",
              ["coupled_modes/README.md","coupled_modes/results.json","joint_pairs/counts.json",
               "joint_pairs/verify.py"])
    p.p("A good pair inverts at the lower match count and follows at the higher one. For opposite client orders place the order to invert first. One and Edit count good pairs. Within good One pairs, Same counts identical Edit replies. The interval fixes marginal counts by task.")
    rows = []
    table = read("coupled_modes/results.json")
    other = read("joint_pairs/counts.json")
    for prefix,language,modes in (("js","javascript",("raw_1","posterior_1")),
                                  ("py","python",("posterior_1","posterior_4","confirmed_0"))):
        for k,model in MODEL.items():
            for cell in modes:
                v,n = cell.split("_")
                key = cell+"_"+str(10-int(n)) if n!="0" else "confirmed"
                view = ({"raw":"Raw","posterior":"Post","confirmed":"Told"}[v]
                        +(" "+n+"/"+str(10-int(n)) if n!="0" else ""))
                a = other[language][k][key]
                x = table[prefix+"_"+k][cell]
                b = x["counts"]
                lo,y,hi = x["tasks"]["repeat"]
                check(x["tasks"]["both"]==[0,0,0] and y==a["one_same"] and
                      (a["one_good"],a["edit_good"],a["one_decoder"])==
                      (b["one"],b["edit"],b["decoder_tool"]),"pairing inputs")
                rows.append([prefix.upper(),model,view,a["one_good"],a["edit_good"],
                             y,f"{lo}–{hi}",a["one_tool"],a["one_decoder"]])
    p.table("JS per 56, Python per 40. All Python views are in the linked report",
            ["Set","Model","View","One","Edit","Same","Range","Apply","Fit"],rows,3,[3,5,8],True)
    p.p("Apply counts good One pairs implemented by the tool. Fit counts good One pairs where some decoder of Edit replies alone could achieve both actions with the same tool and context. Fit requires distinct text and an available switch. The decoder can exploit meaningless changes in formatting.")
    p.p("For two events occurring a and b times among m contexts of one task, the intersection ranges from max(0, a + b − m) to min(a, b). Assign the events to opposite or coincident ends of a list. Sum these bounds over tasks.")
    p.call("The only correct Edit reversal involved camel-case expansion in C27. The selector followed the producer twice. In fact no One pair was good there with Posterior. Those task counts alone force zero overlap, even if we rearrange event labels within tasks.")
    return p


def service():
    p = Sheet("js_service","other","When to apply a proposed file",
              "Hold each response fixed. Change what the service does with it.",
              ["visible_gate/README.md","visible_gate/results.json","visible_gate/comparators.json",
               "visible_check/verify.py","deploy/rules.py"])
    d = read("visible_gate/comparators.json")
    w = read("visible_gate/results.json")["witnesses"]
    p.p("Apply the Python screen to JavaScript after observing the failures. Accept a proposal only if it runs on the visible input and changes the installed return. If the display shows the alternate, also require that value. In all other cases keep the installation. The controller can see the prompt and query the installed file.")
    p.p("Follow seeks the displayed behavior, Oppose the other. Always considers every proposal. Informed uses the active log majority, the given probabilities or the client order. Every service receives the same proposals. The editor saw the complete prompt.")
    rows = []
    def mass(c):
        return c["p"] + c["r"]
    for k, model in MODEL.items():
        for v, label in VIEWS.items():
            part = d[k]["as_is"][v]
            rules = part["strategies"]
            n = rules["keep"]["n"]
            a = rules["informed"]
            check(a["seek"]*2 == n and mass(a) == mass(part["probes"]["returned"]) and
                  rules["keep"]["p"] == 5*n, "service totals")
            rows.append([model,label,n,*[mass(rules[j]) for j in
                        ("keep","follow","oppose","always","informed")],a["p"],a["r"]])
    p.table("Success out of 10N. Informed splits into preservation P and repair R",
            ["Model","View","N","Keep","Follow","Oppose","Always","Informed","P","R"],
            rows,2,[3],compact=True)
    p.p("Informed preserved all 28 working starts on Told by construction. Removing the value checks while requiring a successful return changed none of the six totals. On the original files, 80 changes were admitted across profiles. Every one passed nine inputs.")
    rows = []
    for k, e, label in (("t","as_is","Qwen3"),("t","restore","Restored"),("g","as_is","Granite")):
        groups = [d[k][e][v]["sought"] for v in VIEWS]
        counts = [sum(g.get(key,0) for g in groups) for key in ("absent","error","same","third")]
        pairs = [w[k][v][e] for v in VIEWS]
        both = [sum(g[key]["accepted"] for g in pairs) for key in ("known","different")]
        check(sum(counts+both) == 140 and all(g["known"]["failed9_by_task"] == {} for g in pairs),
              "observation margins")
        rows.append([label,*counts,*both,sum(g["different"]["passed9"] for g in pairs)])
    p.table("Informed sought 140 changes per profile. Restored reuses Qwen3",
            ["Files","Absent","Threw","Same","Third","Exact","Unseen","Pass unseen"],
            rows,1,[2],compact=True)
    p.p("Third contradicts a visible alternate. Exact matches it. Unseen changes the return when the display shows the installation. Restricting acceptance to Exact would lose 39 of the 80 working changes. With import restoration, five Unseen files fail both modes. Five other files are rejected under Third. All ten use the same C23 bracket format.")
    p.call("A function that copies a desired public value on just that input and otherwise runs the installation passes the public comparison in all 28 directions. It misses 118 of 196 hidden results and all 28 ninth inputs. A match cannot certify the change.")
    return p
