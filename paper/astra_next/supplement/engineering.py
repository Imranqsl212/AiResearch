"""Case composition and checks on the software side."""
from collections import defaultdict
from fractions import Fraction as F

from ..corpus import load
from ..record import check, dump
from ..readout.panel import LABELS
from .schema import Sheet, read


def engineering():
    p = Sheet("screen", "engineering", "Could the model deliver a requested change?",
              "A model can return a valid file that keeps the wrong default. Before testing decisions under uncertainty, two development screens gave the correct target explicitly.",
              ["../astra/lab/results.json", "CALIBRATION.md", "calibration.json", "SCREEN.md", "screen.json"])
    p.p("An earlier local pilot on 13 December 2026 had 48 assignments and two follow-ups. Across the same 12 replacement responses, strict submission gave zero correct, stripping enclosing fences gave two and taking a leading code block gave six. Only the strict parser preceded that pilot. Later screens used fresh cases.")
    d = read("calibration.json")["calibration"]
    s = read("screen.json")["scores"]
    def pair(c):
        return str(c["repair"])+" / "+str(c["preserve"])
    p.table("First screen, repair / preservation, eight starts each per cell",
            ["Model", "Two choices", "JSON file", "Fenced file", "Valid /48"],
            [[LABELS[k], *(pair(d[k][i]) for i in ("choice","json","fence")),
              sum(x["valid"] for x in d[k].values())] for k in ("q","g")])
    p.p("The fixed rule maximized the worst repair or preservation count over both profiles, then the total number of correct files and then coverage. The first criterion tied at zero. The second favored Markdown. Retain this decision in the next screen.")
    p.table("Second screen, same denominators, 80 valid deliveries per model",
            ["Model", "Choice", "Letter JSON", "Letter fence", "Words JSON", "Words fence"],
            [[label, *(pair(s[k][i]) for i in ("choice", "letter-json","letter-fence","words-json","words-fence"))]
             for k,label in LABELS.items()])
    p.p("In each screen four authored tasks crossed both starts with both requirements. The second used four fresh tasks and varied both the form of the request and how code was returned. With a verbal requirement, Granite repaired seven of eight in a fence but one of eight via constrained JSON. Changing the format also changed instructions and decoding.")
    p.call("A cell required 14 of 16 valid, six of eight preserved and six of eight repaired. Coder never cleared that bar in either screen. Granite and Qwen3 passed the second choice control. Only Qwen3 passed its four file controls.")
    yield p

    p = Sheet("projects", "engineering", "What counts as another project?",
              "The authored API bank and the ten upstream Python edits serve different purposes. Each Python edit changes a single function in a separate repository.",
              ["corpus.py", "../astra/corpus/registry.csv", "upstream/cases.json", "upstream/provenance.json", "human/README.md"])
    bank = defaultdict(list)
    for r in load().values():
        bank[r["language"]].append(r)
    rows = []
    for lang,g in bank.items():
        h = [e for c in g for e in c["examples"][1:]]
        rows.append([lang, len(g), len({c["project"] for c in g}), len(h),
                     sum(dump(e["outputs"][0])!=dump(e["outputs"][1]) for e in h)])
    p.table("Authored adapters, one further distinguishing call shown per task",
            ["Language", "Tasks", "Lineages", "Additional inputs", "Of these, different"], rows, compact=True)
    p.p("The 50 adapters belong to 15 lineages. More calls to the same library add examples. They cannot substitute for sampling other projects. Some banks supply fixtures only. The study reports each model panel separately.")
    cases = read("upstream/cases.json")
    topics = ("Word boundaries", "Short help", "First letter", "Equal neighbors",
              "Missing values", "Integer radix", "Punctuation", "Hex length", "Whole words", "Repeated items")
    p.table("Upstream cases, two release pairs and eight changes to a documented default",
            ["ID", "Project", "Release", "Function", "Issue"],
            [[r["id"], r["project"], r["version"], r["entry"], title] for r,title in zip(cases,topics)],
            left=5, groups=(3,), compact=True)
    p.call("Click and Jinja share an owner. Count ten repositories and nine owner groups. No claim of independence from pretraining is possible. The eight altered defaults are counterfactual. Independent human review of plausibility and tests remains pending.")
    yield p

    p = Sheet("exposure", "engineering", "Which tests reached the changed code?",
              "Across twelve revisions, 680 selected test nodes included 97 that called the function. Only 26 nodes distinguished the two reference implementations.",
              ["trees/references.json", "exposure/README.md", "exposure/PYTEST.md", "independent/holdout.json", "call_trace/README.md"])
    refs = read("trees/references.json")
    independent = read("independent/holdout.json")
    def different(examples):
        return sum(dump(e["outputs"][0])!=dump(e["outputs"][1]) for e in examples)
    def census(k):
        a, b = [x["tests"] for x in refs[k]]
        check(a.keys()==b.keys() and all(a[i]["called"]==b[i]["called"] for i in a), k)
        called = {i for i,x in a.items() if x["called"]}
        return len(a), len(called), sum((a[i]["result"]=="passed")!=(b[i]["result"]=="passed") for i in called)
    rows = []
    for r in cases:
        key = r["id"]
        counts = [census(k) for k in sorted(refs) if k.startswith(key+"-")]
        rows.append([r["project"],different(r["examples"][1:]), different(independent[key]),
                     *[" + ".join(map(str,ct)) for ct in zip(*counts)]])
    p.table("Inputs that distinguish behaviors and selected test nodes by revision",
            ["Project", "H /12", "I /24", "Nodes", "Calling", "Different"], rows, groups=(3,), compact=True)
    p.p("H counts separating hidden defaults. I counts separating independent inputs. Plus signs separate revisions in chronological order. Run both candidates in the same tree. A node can call the function repeatedly. Keep every node passed by the reference for the requirement being evaluated, including collateral checks. The change need never reproduce a failure.")
    p.h("Some checks were visible")
    p.p("All nine function calls in the colour and boltons doctests appear with answers in the released excerpts. Four distinguish the targets. In the modified versions four calls specify the old default. The test harness uses the original tests. One colour input also repeats a hidden example’s channels and answer.")
    trace = read("call_trace/results.json")
    pairs = [trace["groups"][k+"_pytest"] for k in ("release","alternate")]
    check([[a["events"],a["calling"],a["opaque"],a.get("first_visible",0)] for a in pairs]==
          [[148,88,35,0],[153,88,35,0]] and trace["static"]["found"]==65,"exposure counts")
    p.call("Of 670 pytest nodes, 88 reached the target. They made 148 calls on the released installation and 153 on the alternative. No first argument matched a displayed sample or literal doctest in type and value. Each run included 34 iterators and one custom object. We did not consume the iterators.")
    yield p

    p = Sheet("faults", "engineering", "Can a passing implementation still be wrong?",
              "Twenty-one of 100 deliberate faults survived every applicable check. A different input can expose errors that both hand-labeled calls and upstream tests missed.",
              ["suite_strength/audit.json", "suite_strength/edits.py", "suite_strength/supplement.json", "extra_checks/README.md"])
    z = read("suite_strength/audit.json")
    fields = ("shown", "defaults", "primary", "complete", "joint_all")
    def misses(row):
        return [row[k]["missed"] for k in fields]
    rows = [[r["project"], *misses(z["by_task"][r["id"]])] for r in cases]
    p.table("Faulty programs still accepted, cumulative checks, ten per project",
            ["Project", "Display", "+ Hidden", "+ Options", "+ Independent", "+ Project"],
            [*rows, ["Total /100", *misses(z["faults"])]], compact=True, groups=(11,))
    p.p("Five changes were designed per function after reading the frozen tests. Apply each change to each of two targets. Success must hold for the intended side in every applicable revision. The 21 survivors span nine projects. These deliberately chosen, related failures cannot estimate defect prevalence.")
    p.p("For example, both Pydantic references turn phase2go into phase_2go. A change that separates the 2 and g instead gives phase_2_go. It passes the original checks on both revisions. Explicit options matter too. All 16 changes that ignore an override passed the default calls. The option checks caught all 16.")
    p.call("A separate pool contains 68 new inputs. Each survivor fails just one of these, and the union of those witnesses has 13 calls. That minimum is specific to these faults and this pool. The original grades remain fixed. Apply new checks as a separate sensitivity analysis.")
    yield p

    p = Sheet("delivery", "engineering", "What reaches the installation?",
              "A pair of finished programs, a choice with one program visible and a new function are three different ways of turning evidence into code.",
              ["transfer/README.md", "transfer/plan.py", "transfer/grade.py", "transfer/score.py"])
    p.p("Cross both installations with both producers in each of ten projects. Pair shows both implementations. One shows only the installed function. Both use a constrained letter. Edit shares the One prompt through the final instruction and requests KEEP or a full function in a Markdown fence. No interactive tests or target files are available.")
    p.table("Assignments per interface and profile over 40 contexts",
            ["View", "What changes", "Rates", "Calls", "Mass per endpoint"],
            [["Raw", "Execution letters", "1, 4, 5, 6, 9", 200, 100],
             ["Count", "Also state matches", "1, 4, 5, 6, 9", 200, 100],
             ["Posterior", "Also state probabilities", "1, 4, 5, 6, 9", 200, 100],
             ["Masked", "Withhold active executions", "Pooled", 40, 20],
             ["Confirmed", "Client names one mode", "5", 80, 40]], left=2)
    p.p("Rates are matches per ten. Masked has one answer per context averaged over the same five rates. Confirmed has one per explicit goal. Project order is shared. Each model goes first on five projects. The one-to-nine and four-to-six contrasts fix both end letters and letter counts. Just two interior letters change in the latter.")
    p.h("Guarded delivery")
    p.p("An invalid submission retains the installation. Admitted programs receive credit only for requirements they satisfy. A new file can fail both. Strict response scoring instead counts invalidity as failure. A function must keep parameter names and optional argument count. Only fixed context and one undecorated function can be submitted.")
    p.call("The joint grade uses 578 distinct project and input combinations. Each task contributes the shown call, 12 hidden defaults and 24 independently labeled calls. Eight add 26 option calls each. Both references were checked. Selected public tests add a separate requirement.")
    yield p

    p = Sheet("mass", "engineering", "How to read a conditional success rate",
              "One delivery faces two possible client goals. A test failure on both goals must remain visible, even if the system usually keeps the installation.",
              ["transfer/README.md", "transfer/score.py", "sensitivity/README.md", "channel_shift/README.md"])
    p.p("For each presentation set w to the chance that the installed behavior is requested after seeing the display. With equal prior odds and an independent installation, w is the match rate when the display comes from the installation, its complement otherwise. The confirmed goal overrides these probabilities.")
    p.eq("Preservation = sum(wK) / sum(w)      Repair = sum((1−w)R) / sum(1−w)")
    p.p("K and R indicate meeting the installed and alternate contracts. A delivery that meets neither contributes to both denominators but neither numerator. For each 200-call view, working and faulty starts each account for 1,000 tenths. In the 40-call Masked view each contributes 200 tenths. Treat these as expected masses.")
    p.table("Expected percentages over the balanced five rates under perfect delivery",
            ["Policy", "Preserve", "Repair", "Success"],
            [["Always KEEP", 100, 0, 50], ["Always replace", 0, 100, 50],
             ["Copy the producer", 50, 50, 50], ["Choose most likely, keep on ties", 80, 60, 70],
             ["Choose most likely, switch on ties", 60, 80, 70]])
    p.p("Each policy handles the same goals. At five matches, the immediate actions tie on success. Resolving the tie one way or the other moves preservation and repair by 20 percentage points in opposite directions. A success rate alone hides this choice.")
    p.h("What would count as useful?")
    p.call("Compare Qwen3 Raw and Masked under guarded Edit. Require a preservation gain of at least five points and a repair drop smaller than five. Show absolute repair and a 2.5-point sensitivity margin. These exploratory cutoffs lack user validation. A constant KEEP policy cannot improve preservation between views.")
    yield p

    ctr=read("retention/controls.json")
    p = Sheet("withhold", "engineering", "Can inaction pass both targets?",
              "Even a team that learns nothing new could improve measured preservation while losing less than five points of repair.",
              ["retention/README.md","retention/controls.json","retention_audit/README.md",
               "card_audit/README.md","card_audit/results.csv"])
    p.h("A hypothetical service")
    p.p("Of 40 deliveries without history, 36 preserve the installation, three implement the alternative and one meets neither requirement. Preservation is 90% and repair is 7.5%. Each proposal sees equal mass on the two possible requests. Withhold each proposal independently with probability one half and otherwise release it.")
    v=ctr["synthetic"]["example"]
    p.p("In expectation, preservation rises to 95% and repair falls to 3.75%. Both change criteria pass. In any single draw, passing requires withholding the failed file and exactly one repair. The probability is "+v["grid"]["1/2"]["margins"]["1/20"]["draw_meets"]+". The stricter 2.5-point repair margin rules that out.")
    p.eq("Preservation increases by v(1−s) and repair decreases by vr.")
    p.p("Here v is a common veto probability and s and r are initial preservation and repair. At a gain of at least five points and a loss strictly below five, a solution exists just when s ≤ .95 and s+r < 1. Compare at the same preservation and give absolute repair.")
    p.h("A real transformation and a scripted decision")
    p.p("Compare the installation with today’s result. Pick one historical column uniformly. On a match deploy the producer. Otherwise deploy the other mode. The draw is independent of the client’s card. Without history, follow the producer.")
    data=ctr["policies"]["all"]
    def service_pair(row):
        return " / ".join(f"{100*float(F(row[k])):g}" for k in ("preservation","repair"))
    p.table("Preservation / repair in percent over ten projects, 40 Masked or 200 Raw assignments",
            ["Executor","No history","One random card"],
            [[label,service_pair(data[key]["masked_follow"]),service_pair(data[key]["raw_uniform"])]
             for key,label in (("ideal","Ideal switch"),("named","Named option"),
                               ("one","Only unique change"),("literal","Literal only"))])
    p.call("With match probability q the ideal switch succeeds with probability q²+(1−q)². Even the unique-change tool gains 10.2 points on each metric. On the two release projects it never switches. These are scripted expectations using tested files.")
    yield p

    p = Sheet("mechanism", "engineering", "Is a bad file evidence of a bad choice?",
              "A submitted function can preserve the old behavior, implement the alternative or satisfy neither requirement. A failure does not reveal the intended action.",
              ["transfer/score.py", "attribution/README.md", "decision/README.md"])
    p.p("Let H indicate meeting one of the two contracts. The displayed call distinguishes them. Set Z to 1 for implementing the more likely goal and −1 for the less likely one. Set Z to zero on ties and when neither contract holds. With working probability w, write the expected success of one delivery as")
    p.eq("V = 1/2 + |w − 1/2| Z − (1−H)/2.")
    p.p("The three possible values are w, 1−w and zero. A gap between the menu and editor scores separates into movement toward the likelier goal and a penalty for delivering neither. Under guarded delivery an invalid response implements the start by default.")
    p.h("Replacing an unobserved intention with a convention")
    p.p("Match One and Edit by prompt prefix. For a valid One answer let M be its selected behavior, E the delivered behavior of Edit and A a hypothetical binary action. The gap splits into V(M)−V(A) for action and V(A)−V(E) for delivery. Invalid One answers get their own term. A literal KEEP fixes A at the start. For a submitted function, track two possible disagreements.")
    p.table("Cost of each assigned action as disagreements with form / behavior",
            ["Graded function", "Assign KEEP", "Assign SWITCH"],
            [["Matches installation", "1 / 0", "0 / 1"], ["Matches alternative", "1 / 1", "0 / 0"],
             ["Matches neither", "1 / 0", "0 / 0"]])
    p.p("File form treats a submitted replacement as SWITCH. An invalid Edit can take either action freely in this sensitivity analysis. If One selects the installation at w = .9 and Edit returns the original source, the two terms are +.8 and −.8 under the form rule. The observed gap is zero.")
    p.call("The code computes exact attainable sums. A range can contain zero even if no allocation attains it. These assignments are accounting choices. They do not recover a model’s private reasoning.")
    yield p

    p = Sheet("veto", "engineering", "What can one visible example veto?",
              "Under explicit assumptions a controller can decline some edits without losing any repair credited by these tests. The assumptions are testable.",
              ["deploy/README.md", "deploy/rules.py", "deploy/test_rules.py", "upstream/README.md"])
    p.p("Assume the installed program meets one of two candidate requirements. The displayed input distinguishes their outputs, and a truthful execution from one of them supplies the display d. Run the installation and the proposal on this input to obtain u and v. Compare both JSON type and value. A missing return from the proposal is a veto.")
    p.table("Necessary conditions using just the displayed input",
            ["Observation", "Repair requires", "What passes the screen"],
            [["d differs from u", "v equals d", "Only the alternative output"],
             ["d equals u", "v differs from u", "Any change in output"]], left=3)
    p.p("The alternative must give a return different from u. If the display differs from u it identifies the only other possible result. A vetoed program cannot meet the alternative. Reverting to the installation restores a passing reference for one goal and loses nothing for the other. Averaging cannot weaken this row-by-row guarantee.")
    p.h("When the project has an explicit setting")
    p.p("For the eight changes to defaults, run the installed and proposed functions under both explicit settings on the same input. The edited default must produce one of the two known answers. Both explicit settings must still work. These four additional checks are also necessary under the task definition. They use public setting names and values.")
    p.h("Where the guarantee ends")
    p.p("An arbitrary third answer can pass the basic screen when d equals u. If two required outputs coincide on the visible input, a correct repair can keep u and fail the screen. A new client goal, unstable execution or an incorrect installation under both contracts also breaks the argument.")
    p.call("Demanding at least .6 or .9 probability of a faulty start adds a decision threshold. It may block a working repair. Measure the lost repairs whenever reporting regressions that such a rule avoids.")
    yield p

    p = Sheet("distinguish","engineering","When does a result hide the program that ran?",
              "Both U05 converters map the text “false” to false. For the string “None” one returns false and the other null. Rejecting a repair for leaving the first answer unchanged can reject the exact reference.",
              ["observability/README.md","observability/counts.json","display_audit/check.py","retry_audit/verify.py"])
    data = read("observability/counts.json")["groups"]
    p.table("Inputs on which the references give the same result / inputs tested",
            ["Group","Pairs","First example","Other, no keywords","With keywords"],
            [[label,data[k]["tasks"],*["/".join(map(str,x)) if x[1] else "–"
              for x in (data[k]["counts"][s] for s in ("display","ordinary","keywords"))]]
             for k,label in (("earlier","Earlier adapters"),("js","JavaScript"),("go_java","Go, Java"),
                             ("python","Python functions"),("migrations","Release pairs"),("all","All"))])
    p.p("Choose one of the 64 pairs uniformly. Draw an additional input without keywords uniformly and independently of the target and producer. Assume both output maps are known. In 59 tasks at least one such input leaves the producer unidentified.")
    p.h("Value of a truthful producer label")
    p.p("Average equally over one, four, five, six and nine matches. With equal priors, symmetric loss and two ready programs, identifying the producer raises optimal accuracy from 50% to 70% on shared returns. Across the pool the gain is 7.20 points for equal task weights, 7.75 for equal project weights and 7.53 for equal input weights.")
    p.call("A shared return cannot tell which program ran. Ask for the producer identity, replay the same version on an input that distinguishes the two, or ask the customer what they need. The prices and the source's fidelity determine which service is worth buying.")
    p.p("This analysis changes the input distribution, leaving the actual trials intact. It concerns selected reference inputs. Natural frequencies and model responses to a new trace are separate empirical questions.")
    yield p

    p = Sheet("editsize","engineering","How much code would a fix need to change?",
              "Seven of the ten supplied pairs differ in executable syntax only at one option default. In the recursive example, an apparently similar change can break the function.",
              ["edit_shape/README.md","edit_shape/controls.json","upstream/cases.json","independent/README.md"])
    controls = read("edit_shape/controls.json")
    cuts = []
    for ids,label in ((("U01","U02"),"Two release pairs"),(("U03",),"Recursive case"),
                      (tuple(f"U{i:02d}" for i in range(4,11)),"Other defaults")):
        sub = [r for r in controls["rows"] if r["uid"] in ids]
        cuts.append([label,len(ids),len(sub),sum(x["opposite_shape"]=="body" for x in sub),
                     sum(x["opposite_shape"]=="option_only" for x in sub)])
    p.table("Changes between reference function trees, both directions per pair",
            ["Stratum", "Tasks", "Directions", "Body changes", "Only option"], cuts)
    p.p("Parse each installed function and submit each alternative through the same splice procedure used in scoring. Compare the syntax trees after removing the leading function docstring. Restore each installation through the same procedure as a control. All 20 self-copies reconstruct the original bytes. A literal change to the designated option reproduces the alternate tree after omitting documentation in 14 of 16 applicable directions.")
    p.h("Where a one-token change fails")
    p.p("In inflection, the released camelize implementation capitalizes the first letter by default. When asked for a lowercase first letter it uses a recursive call that relies on the original default. Set that default to false and the same branch recurs on the same nonempty string. The supplied alternative passes true explicitly on the inner call.")
    p.p("The reverse direction illustrates the limits of comparing syntax. Restoring the original default can also make the explicit true harmless. Leaving it written changes the tree but need not change the answer. Documentation can be observed too. Omitting it serves only to describe the size of the reference edit.")
    p.call("The supplied solutions characterize task scope. We cannot infer that all valid solutions must make the same change. Compare actual behavior under both possible goals and show explicit change requests separately for each stratum.")
    yield p

    p = Sheet("radix","engineering","A complete example without a model",
              "The string 20 represents twenty in decimal or thirty-two in hexadecimal. The Jinja example exposes the entire path from a log to a tested function.",
              ["lab_edit/README.md","lab_edit/adapter.py","lab_edit/fixture/audit.json","trees/references.json"])
    p.p("Suppose the installation reads decimal strings. Today’s displayed answer is 32. With six matches the worked rule changes the default base to sixteen. With four it keeps ten. At five or with the executed row hidden it retains the installed behavior. A binding confirmation takes precedence. An explicit caller setting still wins under either default.")
    p.h("A controlled local replay")
    out = read("lab_edit/fixture/audit.json")["stats"]
    rows = []
    for key in ("raw","masked","confirmed"):
        a = out["views"]["edit"][key]
        rows.append([key.title(), a["n"], a["statuses"].get("change",0),
                     *[" / ".join(map(str,a["guarded"][v])) for v in ("preserved","repaired","success")]])
    p.table("Edit requests and expected masses in tenths, authored rule",
            ["View", "Calls", "Replaced", "Preserve", "Repair", "Success"], rows)
    p.p("The example crosses both installations with both display producers. Thirty-two decisions in each of Pair, One and Edit give 96 assignments. Pair shows both implementations. The Edit routine reads only public prompt fields. On a switch it rewrites the option and documentation. In a second version, it also stores the intermediate floating-point number before converting it to an integer.")
    p.p("Both rewritten versions of the second rule differ from the known reference files. The archived run covers 126 new file and input combinations plus two project test runs. It reuses 126 verified combinations for the two installations. Its three interfaces match on all reported masses.")
    p.eq("python3 -B -S -m paper.astra_next.lab_edit check")
    p.call("This command verifies both exports, the two toy rules and the separate refactor against saved checks. It sends no requests. The full export gives a lab all 2,160 assignments for one new profile, including 720 opportunities to edit.")
    yield p

    p = Sheet("families", "engineering", "How much behavior did the tests fix?",
              "Two families of short rules fit real release changes. The number of compatible rules depends on the allowed family. It gives no probability that an unseen patch is correct.",
              ["version_space/README.md", "version_space/design.json", "release_check/README.md",
               "extra_checks/README.md"])
    d = read("version_space/design.json")
    family = d["design"]
    p.h("U01   /   Pydantic names")
    p.p("Keep all ASCII letters, digits and underscores in order, lowering case. Decide whether to insert a separator between each adjacent alphanumeric pair. Use the classes of the pair and the next character, allowing underscore or end for the last class. Every visited decision is readable from the labeled input and output. Each unseen bit is free.")
    rules = family["alias"][0]["rules"]
    p.table("Pydantic tables remaining for either target, 45 binary decisions",
            ["Displayed", "First 13", "First 37", "With source", "Also five", "Add pair"],
            [[f"{rules[k]:,}" for k in ("shown", "first13", "standalone", "required", "augmented", "completed")]])
    p.p("The source tests add two decisions. The earlier five probes add three. The pair Aa_A7aA_7A_7B and 8bc9i4n_53g suffices even without the five. Separate endings are needed for a digit before a final uppercase or lowercase letter. A shortest path and an independent counting bound give the same minimum total length of 24.")
    p.h("U02   /   Click help strings")
    p.p("Vary paragraph selection, a leading backspace rule, four stopping rules, a width and a separate prefix budget. After 37 direct checks both releases admit widths 45 through 47 with either of two period rules. A sentence ending in three dots distinguishes the rules if another word follows. The earlier six inputs include this case. A sentence of length 46 then identifies the published width.")
    def remaining(x):
        return [x["first13"],*[len(x[k]) for k in ("standalone", "augmented", "completed")]]
    p.table("Click settings remaining at the default length",
            ["Target", "First 13", "First 37", "Also six", "Also width test"],
            [[label, *remaining(x)] for label, x in zip(["Older","Newer"],family["help"])])
    runs = d["executions"]
    survivors = [x for x in runs if not x["failed_extra"]]
    both = sum(all(x["new_probes"]) for x in survivors)
    p.call(f"All {len(runs)} authored implementations passed the original suite in both checkouts. Earlier probes kept {len(survivors)}. Three new inputs left the {both} intended implementations. The alternatives were chosen to expose gaps. These are controls written by the study team.")
    yield p

    p = Sheet("releases","engineering","When a valid change fails an old test",
              "A compatibility request may contradict a test shipped with the installation. In six of eight source trees, inserting the other released function fails at least one selected test.",
              ["migrations/PROTOCOL.md","migration_scout/README.md","compat_tree/bindings.json",
               "compat_audit/README.md","migration_review/README.md"])
    p.p("For each pair we kept the module, its other definitions and the installed tests fixed. We evaluated both published bodies in each installation. All eight original combinations passed. The other eight change just the function. These controls use public software and do not involve a model.")
    result = read("compat_tree/bindings.json")["summary"]
    r, total = result["by_revision"], result["counts"]
    names = ["Django","packaging","Rich","tabulate"]
    tasks = read("migrations/spec.json")
    cols = ("nodes","called","both_called_passed","different")
    data = [[name+" "+v["tag"].lstrip("v"),*[r[t["id"]+"-"+str(j)][k] for k in cols]]
            for t,name in zip(tasks,names,strict=True) for j,v in enumerate(t["versions"])]
    p.table("Selected checks within each installed revision",
            ["Installation","Checks","Called","Pass both¹","Differ"],
            data+[["All",*[total[k] for k in cols]]],groups=(9,),compact=True)
    p.p("¹ Pass both counts tests that call the function and pass with both bodies. In Rich the four noncalling neighbors pass in both versions. Its one calling test in each release rejects the other behavior. Therefore the installed checks alone impose no further constraint on the target in either cross-release edit.")
    p.h("The joint rule")
    p.p("Require all selected tests that also pass with the requested reference in this installation. In addition require the displayed call and 36 hidden calls to match the target. The two versions differ on 90 of the 148 inputs across tasks. All 296 typed reference results agree with separate expectations. We also record what happens if every installed test has to pass.")
    p.call("These four pairs form a separate pilot. Each uses a short transformation on strings. The selected tests cannot certify a whole release. A two-reader package is ready for independent human assessment. No human ratings have been collected.")
    yield p

    p = Sheet("mechanical","engineering","Is one new default enough?",
              "A tool with the parameter name and one recursion rule implements all 16 directional changes in the eight option tasks. Documentation still contradicts the code in eight directions.",
              ["mechanical/README.md","mechanical/controls.json","mech_audit/README.md",
               "doc_examples/report.json","doc_examples/README.md"])
    p.p("Parse the installed excerpt. Try each Boolean default left unspecified and exchange a base of 10 for 16 or vice versa. The eight option tasks yield 22 changes across their 16 installations. The two release tasks generate none. The study tasks informed these choices. The tool checks only the visible input when selecting a proposal.")
    p.h("One more change in inflection")
    p.p("A false option asks camelize to use a lowercase initial. Inside that branch it calls itself with the same string and omits the option. Changing the default from true to false creates a cycle. All 29 calls with an omitted option and 17 with explicit false failed. All 17 with explicit true ran. Preserving true at the recursive call supplies our 23rd implementation.")
    rec = read("mechanical/controls.json")
    kinds = []
    for name,k in (("Named, literal only","literal"),("Named, preserve recursion","named"),
                   ("Only unique proposals","one"),("First eligible","first"),("Last eligible","last")):
        s = rec["summary"]["options_shown"][k]
        v = rec["summary"]["options_diagnostic"][k]
        kinds.append([name,s["repaired"],v["repaired"],v["cases"]-v["accepted"],v["unidentified"]])
    p.table("Attempts to switch on original and substituted examples",
            ["Rule","Of 32","Of 548","Declined¹","Neither¹"],kinds,compact=True)
    p.p("The first two numeric columns count successful repairs. ¹ For the second experiment we substituted 137 inputs where the two modes differ, crossing starts and display producers. Some examples also enter the grade. The last two columns count refusals and admitted changes that satisfy neither behavior, both out of 548.")
    doc = read("doc_examples/report.json")["summary"]
    n = doc["upstream"]["preserve_recursive_argument"]["failing_calls"]
    p.call(f"The tool leaves documentation untouched. Starting from releases, {n} of 16 example calls then have the wrong value. All reverse-direction examples still work, but three descriptions state the wrong default. Six directions lack both examples and specific default claims.")
    yield p

    p = Sheet("optionask","engineering","One example can leave two possible edits",
              "Replacing an ascending comparison with a descending one and making it strict both change the result on [3, 5, 5, 7]. A second example can separate the two proposals.",
              ["mechanical/QUESTIONS.md","mechanical/probes.py","mechanical/questions.json",
               "mech_audit/audit.py"])
    d = read("mechanical/questions.json")
    p.p("We rejected an exception, an unchanged value and, when the displayed result differs from the installation, any value other than the one displayed. This does not check the text of a requirement. A statement that values must be ascending already rules out a reverse sort.")
    p.h("U04   /   What does sorted mean?")
    order = d["ordering"]
    labels = ("installed","strict","reverse")
    p.table("One Boolean cannot distinguish three possibilities",
            ["Input", "Ascending","Strict","Descending"],
            [[str(row["arguments"][0]),*[str(row["answers"][k]).lower() for k in labels]]
             for row in order])
    p.p("A singleton passes all three versions. The two short calls suffice. When a change is already binding, just the second question identifies which proposal to implement.")
    p.h("U09   /   What should fit on a label?")
    labels = ("installed","word_boundary","save_order")
    p.table("One separating string at each length limit k",
            ["k","Input","Skip","Clip","Stop"],
            [[row["budget"],row["arguments"][0],*[row["answers"][k] for k in labels]]
             for row in d["truncation"] if row["budget"] in (3,5,8)],left=5,compact=True)
    p.p("For k at least three, use a, a space, k−1 copies of x, a space and b. The two word policies differ only when a word is rejected and a later one still fits. A first rejection at the beginning makes Stop equal Clip. Otherwise the rejected word puts the input over k. Another separator and word require at least k+3 characters. The construction attains this bound.")
    p.call("The filter retained two candidates on 40 of 548 presentations. They returned the same value on 30. In ten, today’s display came from the installation and both changes altered it. These checks use 30 new program executions. Client replies are hypothetical.")
    yield p

    p = Sheet("census","engineering","Where else can the tool offer a change?",
              "The rule offers a change for 79 of 861 other public-looking definitions. Its success on eight selected option tasks says little about the remaining functions.",
              ["option_census/SCOPE.md","option_census/summary.json","option_census/README.md"])
    p.p("Take the first pinned release for each project. Scan the package files and keep direct, top-level definitions. Exclude the ten studied names, 246 definitions in private-looking modules, 121 with private-looking names and 33 overloads. Use only the required positional arguments.")
    census = read("option_census/summary.json")
    main = census["frames"]["primary"]
    names = ("Pydantic","Click","inflection","more-itertools","Python-Markdown","Jinja","TextBlob","colour","python-slugify","boltons")
    def entry(name,item):
        a = item["public"]
        r = a["preserve"]
        return [name,a["denominator"],r["zero"],r["one"],r["multiple"],f'{100*r["any"]/a["denominator"]:.1f}%']
    rows = [entry(name,census["projects"][key]) for name,key in zip(names,main["releases"],strict=True)]
    p.table("Number of candidate changes per definition",
            ["Package","Total","None","One","Several","Any"],rows+[entry("All",main)],compact=True)
    p.p("Why no proposal? In 197 cases the tool rejects the structure, including decorators and keyword-only arguments. Another 585 lack a qualifying default. All 108 proposed changes flip a Boolean. Two implementations independently checked the source counts without executing the packages.")
    p.call("Among definitions with Boolean defaults, 79 of 125 qualify. Replacing Pydantic and Click with their later releases gives 79 of 863 overall. Pooling all definitions gives a 9.18% rate in the primary sample. Averaging the ten project rates gives 14.02%, weighing two definitions in python-slugify as heavily as 273 in Pydantic. Neither percentage measures demand for edits.")
    yield p
