"""Case composition and checks on the software side."""
from collections import defaultdict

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
              ["trees/references.json", "exposure/README.md", "exposure/PYTEST.md", "independent/holdout.json"])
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
    p.call("Of 670 pytest nodes, 88 reached the target. For 60 calling nodes we reconstructed 65 argument, option and return triples. None repeated an entire displayed sample or literal doctest. The 28 remaining nodes and semantic overlap limit the claim. Separate sensitivity analyses remove the two doctest projects.")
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
