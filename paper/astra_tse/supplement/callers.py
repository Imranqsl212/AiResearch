"""Local source checks, normalized caller observations and their join to fixed decisions."""
from collections import Counter
import json

from .model import (Page, Q, L, M, ML, LABELS, RAW, read, require, result, short_date,
                    study, tab)

SECTION = "Source and behavior"
HIST = "../astra_next/"
FRAME = HIST+"release_expansion/cases.json"
DRIVER = HIST+"runtime_pairs/child.py"
LOG = HIST+"runtime_pairs/calls.json"
CROSS = "results/callers.csv"
LOCAL = "results/local.csv"
JOIN = ["results/suites.csv","results/selected.csv","analysis/callers.py",
        "checks/behavior.py","analysis/caller_design.md"]
VERDICT = {"switch_only":"Edit", "keep_only":"Original", "neither":"Neither", "both":"Both"}
VERSIONS = ("old","new")


def cases():
    return {c["project"]: c for c in study("release_expansion/cases.json")[:60]}


def sources():
    d = result()["callers"]["controls"]
    files = read("checks/verified_sources.json")
    receipts = study("source_patch/receipts.json")
    p = Page("source-files", SECTION, "What the tool can verify from source",
             "A valid decision chooses one of two typed values. A deterministic tool maps it "
             "to one of two files on the installed base. A correct location is supplied to the "
             "tool, so the evidence concerns the choice at that location.",
             [FRAME, HIST+"source_patch/receipts.json","checks/verified_sources.json",
              "analysis/source_design.md","checks/source_audit.py",HIST+"source_patch/edit.py"])
    p.h("From a source distribution to a byte range")
    p.p("Read the indicated member from the archive with the recorded digest. Confirm its "
        "own digest, the qualified function, the parameter, the signature and the typed "
        "literal. A keep decision returns the original bytes. For a change, splice in the "
        "literal for the other release, parse the file and compare the two syntax trees "
        "with the selected expression masked. The reader checks the surrounding bytes on "
        "both sides and the resulting file digest independently of the original editor.")
    rows = []
    for base in VERSIONS:
        cells = [r for r in files if r["base"]==base]
        size = [r["bytes_inserted"]-r["bytes_replaced"] for r in cells]
        spans = [r["bytes_replaced"] for r in cells]
        rows.append([base.title(),len(cells),min(spans),max(spans),
                     sum(t<0 for t in size),size.count(0),sum(t>0 for t in size)])
    p.table("All files by installed release", ["Base","Files","Min.","Max.","Shorter","Equal","Longer"],
            rows,[78,61,61,61,84,85,86], density="spaced",
            note="Min. and max. are lengths in bytes of the literal replaced. Shorter, equal "
                 "and longer compare the size of the edited file with its own original.")
    p.p(f'The {d["members"]} declarations include {d["methods"]} methods, {d["keyword_only"]} '
        f'keyword-only parameters and {d["decorated"]} declarations with decorators. These '
        'categories can overlap. As negative controls, the original checker tried each of '
        f'the two candidate files against the wrong request on each base. It rejected all '
        f'{d["wrong_literal_rejected"]} mismatches.')
    rows = []
    for base in VERSIONS:
        c = receipts["click"][base]
        r, = (v for v in files if v["case"]=="R009" and v["base"]==base)
        require((r["before"],r["after"]) == (c["keep_sha256"],c["patched_sha256"]), "click hashes")
        rows.append([c["version"],cases()["click"][base]["default"],c["start"],c["stop"],
                     c["patched_stop"],r["before"][:10],r["after"][:10]])
    p.table("R009  ·  Click, HelpFormatter.write_usage, parameter prefix",
            ["Release","Original","Start","End","New end","Keep","Switch"],rows,
            [63,75,50,50,65,98,115],left=2,
            note="Offsets start at zero and exclude the end byte. Both hashes show the first "
                 "ten hexadecimal digits of SHA-256. The space before the closing quote in "
                 "the old prefix is part of the value.")
    p.note("Both edits pass this source check. A body can interpret the new default differently "
           "from the release where it came from. A decorator can also affect the call. The "
           "test below is whether a specific caller can distinguish the two files.")
    return p


INPUTS = {
    "attrs": ("Point()", "Point(3)", "Attribute x after applying attr.s"),
    "bottle": ("sample.txt", "sample.json", "Status and content type of a local HEAD request"),
    "click": ("Empty arguments", "[FILE]", "Usage text for demo at width 80"),
    "falcon": ("Timestamp with Z", "Same time, +0200", "ISO string or null after conversion"),
    "marshmallow": ("List of one record", "One record", "Dump x = 3 with schema Meta.many set to True"),
    "msgpack": ("Bytes b'ab'", "String 'ab'", "Hex bytes produced by the Python packer"),
    "peewee": ("Required parent", "Nullable parent", "Dependency count for parent 1"),
    "pymysql": ("utf8", "latin1", "use_unicode on a deferred connection"),
    "pyyaml": ("Scalar 'ab'", "Scalar 'cd'", "Serialization type and text"),
    "simplejson": ("Nonfinite NaN", "Finite 1.5", "Encoded text or exception class"),
    "tqdm": ("Text stream", "Binary stream", "Representation of one progress update"),
    "werkzeug": ("/abc", "/abc/def", "Status code of the slash redirect")
}


def probes():
    p = Page("probes", SECTION, "Twelve callers and their observations",
             "The study selected examples that looked feasible using local Python source and "
             "the standard library. No service received a request. The table defines what "
             "each probe observes. It leaves unmeasured behavior outside the comparison.",
             [DRIVER, HIST+"runtime_pairs/plan.md", LOG, "results/installations.csv", FRAME])
    names = sorted(study("runtime_pairs/calls.json")["records"])
    require(names == sorted(INPUTS), "all callers specified")
    p.table("Two fixed inputs per package", ["Site","Input 0","Input 1","Recorded observation"],
            [[cases()[name]["id"]+"  "+name,*INPUTS[name]] for name in names],
            [114,107,104,191], left=4, density="normal",
            note="Falcon uses the date 2024-01-01 at 09:00:00 with the displayed suffix. "
                 "Both Bottle files contain the same pair of braces. See the caller script "
                 "for full arguments, objects, input construction and return projections.")
    p.h("How a call enters the record")
    p.p("Run each input on both releases and on each file edited toward its opposite. "
        "On every file, first omit the argument, then supply the old value and finally the "
        "new value. Observe entry into the exact module and qualified function from the test "
        "caller. Record the parameter type and its Python representation on every such entry.")
    p.p("The initial instrument also counted entries during import or recursion. After seeing "
        "this in attrs, simplejson and peewee, the study restricted the trace to "
        "direct calls and repeated the entire panel. A resumed generator can still have two "
        "entries in one invocation. All entries must have the intended binding.")
    p.note("The result is a JSON value or an exception class. For an import failure before "
           "entry, the driver also records the module name. Equality of projected observations "
           "does not imply equality of side effects, exception messages or complete objects.")
    return p


def coverage():
    raw = study("runtime_pairs/calls.json")["records"]
    d = result()["callers"]["local_totals"]
    p = Page("coverage", SECTION, "Where a caller comparison is possible",
             "One input needs all three settings on all four files. A complete input can still "
             "raise an exception after entry. To compare returning releases we additionally "
             "require the two unedited omissions to return.", [LOG,LOCAL,CROSS,DRIVER])
    rows = []
    counts = Counter()
    for name, package in sorted(raw.items()):
        v = Counter()
        for tree in package.values():
            for r in tree["calls"]:
                seen = len(r["seen"])
                error = r["observation"][0]=="error"
                v.update(calls=1,traced=seen>0,entries=seen,miss=seen==0,
                         failed=seen>0 and error,ok=not error)
                require(seen or error, "missing entry and returned")
        rows.append([name,*v.values()])
        counts.update(v)
    rows.append(["Total",*counts.values()])
    require((counts["calls"],counts["traced"],counts["entries"]) ==
            (d["calls"],d["traced"],d["events"]), "coverage totals")
    p.table("The archived calls by package", ["Package","Calls","Traced","Entries","Before","After","OK"],
            rows,[117,61,70,70,71,67,60],density="compact",
            note="Traced counts calls with at least one direct entry. Entries counts every "
                 "sighting. Before and after count exceptions before and after the first "
                 "entry. OK counts normal returns. Calls equals before plus after plus OK.")
    failures = []
    for name, files in sorted(raw.items()):
        missing = {f for f,v in files.items() if any(not r["seen"] for r in v["calls"])}
        if missing:
            n = sum(len(files[f]["calls"]) for f in missing)
            bad = {tuple(r["observation"]) for f in missing for r in files[f]["calls"]}
            require(len(bad)==1 and all(not r["seen"] for f in missing for r in files[f]["calls"]),
                    "missing address")
            report = list(bad.pop())
            failures.append([name,", ".join(sorted(missing)).replace("_patch"," edit"),n,report[1],
                             report[2] if len(report)>2 else "—"])
    p.table("Missing traces on both inputs", ["Package","Affected files","Calls","Exception","Name"],
            failures,[81,132,49,169,85],left=5,density="compact",
            note="Name is the import name in the exception. These observations depend on the "
                 "selected source layout, interpreter and local permissions. They do not "
                 "establish faults in an installed distribution.")
    p.note("Only 14 of 24 inputs have all twelve traces. Both release omissions return on "
           "13. The remaining input is NaN for simplejson. Ten inputs cannot support a "
           "comparison across releases, although one base can still support a local check.")
    return p


def local():
    d = result()["callers"]["local_totals"]
    p = Page("same-base", SECTION, "Does the edit matter on its own base?",
             "On one input and one release, a local test needs only the original and edited "
             "files. This permits six-call comparisons even when a different release fails "
             "to import. We developed this check after inspecting the original results.",
             [LOCAL,HIST+"runtime_pairs/calls.json","analysis/caller_design.md","checks/behavior.py"])
    p.h("What to compare")
    p.p("With the argument omitted, each file should behave like its own default passed "
        "explicitly to the original. Both explicit settings should also stay stable across "
        "the two files. A successful change of the binding will be visible in this caller "
        "only if the two explicit settings yield different observations on the original.")
    K = ("n","complete","stable","own","edit","distinct","normal","visible")
    rows = []
    total = Counter()
    for name in sorted(INPUTS):
        v = Counter()
        for r in tab("local"):
            if r["project"]!=name:
                continue
            v["n"] += 1
            if int(r["complete"]):
                yes = int(r["distinct"])
                normal = int(r["six_returns"])
                v.update(complete=1,stable=int(r["stable"]),own=int(r["default_agrees"]),
                         edit=int(r["transferred_agrees"]),distinct=yes,normal=normal,visible=normal*yes)
        rows.append([name,*[v[k] for k in K]])
        total.update(v)
    require([total[k] for k in K] == [d[k] for k in ("attempts","all_sides","all_stable",
            "all_default_agrees","all_transferred_agrees","all_distinct","returns","returns_distinct")],
            "local evidence")
    rows.append(["Total",*[total[k] for k in K]])
    p.table("Each unit is one base and one input",["Package","Tried","Full","Stable","Own","Edit",
            "Diff.","OK","OK diff."],rows,[110,48,43,64,43,43,49,43,73],density="normal",
            note="Full requires six traces. Stable counts two explicit comparisons per full "
                 "unit. Own and edit count matching omissions as defined above. Diff. counts "
                 "units with distinct observations, allowing exception classes. OK requires "
                 "six returns. OK diff. counts units satisfying both criteria.")
    p.p(f'The {d["extra_sides"]} additional units come from the five packages with incomplete '
        f'cross-release traces. In {d["extra_distinct"]} of these the caller can tell which '
        'default was selected. The newer tqdm with a binary stream raises TypeError in every '
        'setting. Counting equality by exception class would treat both files as equivalent.')
    p.note("Werkzeug supplies a local positive example. Both older inputs change from 301 to "
           "308 after the edit. The missing module on the newer base prevents us from using "
           "that result as evidence for or against agreement with the newer release.")
    return p


def short_observation(name, text):
    kind,value = json.loads(text)
    if kind=="error":
        return value
    if name=="falcon" and value is not None:
        require(value.startswith("2024-01-01T09:00:00"),"timestamp")
        return value.split("T")[1]
    if name=="click":
        return value.rstrip("\n") or "LF"
    return json.dumps(value,separators=(",",":"),ensure_ascii=False)


def compare():
    p = Page("other-base", SECTION, "What the caller actually returned",
             "Read the first pair of results as the two unmodified releases. Compare the old "
             "file after editing with the new original. Then reverse direction and compare the "
             "new file after editing with the old original. All four calls omit the argument.",
             [LOG,DRIVER,CROSS,"analysis/caller_design.md","checks/behavior.py"])
    groups = {}
    for r in tab("callers"):
        if r["status"]=="incomplete":
            continue
        groups.setdefault((r["project"],r["probe"]),{})[r["base"]] = r
    rows = []
    for (name,probe), pair in sorted(groups.items()):
        require(all(pair[side]["reference"] == pair[other]["original"] for side,other in
                    (("old","new"),("new","old"))), "opposite reference")
        content = [short_observation(name,pair[base][key])
                   for key in ("original","edited") for base in VERSIONS]
        rows.append([name+" "+probe,*content])
    p.table("Complete inputs in the fixed panel",["Package, input","Old","New","Old edited","New edited"],
            rows,[92,106,106,106,106],left=5,density="compact",rules=(2,4,6,8,10,12),
            note="LF means a single line feed. The other Click strings omit the last line feed. "
                 "Falcon strings omit the common date 2024-01-01. JSON null indicates an "
                 "ordinary null result. ValueError is an exception. A quoted NaN is a string.")
    p.h("Three distinctions visible in the table")
    p.p("The msgpack change matters for bytes. The text input accepts either file. Using only "
        "text as a test would miss a failure to change the binding. For marshmallow, an older "
        "base cannot match the new result using either choice. In the opposite direction the "
        "edited file agrees on both inputs.")
    p.p("With PyMySQL both releases have a true attribute. A change on the new base makes "
        "the attribute null. Connection creation is deferred in this test. The result says "
        "nothing about communication with a database.")
    p.note("For simplejson input 0, matching an exception class would add two directions in "
           "which only the edited file passes. These are kept separate from all summaries "
           "that require two returning release omissions.")
    return p


def suites():
    p = Page("suites", SECTION, "What would the test accept?",
             "A pass requires the result from the other unedited release. Edit means only "
             "the edited file passes. Original means only the unchanged file passes. Both "
             "and neither give the same verdict for the two actions.",[CROSS,
             "results/package_directions.csv","results/installations.csv","analysis/callers.py"])
    p.h("Two different uses of a test")
    p.p("A test can distinguish the two files yet favor preserving the current default. "
        "To verify a switch request by itself, the test must accept the edited file and "
        "reject the original. A passing test that accepts both files cannot do this.")
    assigned = {r["project"]:r["base"] for r in tab("installations")}
    rows = []
    for r in sorted(tab("package_directions"),key=lambda x:(x["project"],VERSIONS.index(x["base"]))):
        key,side = r["project"],r["base"]
        signals = {int(t["probe"]):VERDICT[t["release_test"]] for t in tab("callers")
                   if t["project"]==key and t["base"]==side and t["status"] in ("same","different")}
        require(len(signals)==int(r["probes"]), "suite members")
        rows.append([key, side, "Yes" if side==assigned[key] else "—", signals.get(0,"—"),
                     signals.get(1,"—"), VERDICT[r["release_test"]]])
    p.table("Passes on each returning input and on the full suite",
            ["Package","Base","Assigned","Input 0","Input 1","Suite"], rows,
            [111,54,76,87,87,101],left=6,rules=(2,4,6,8,10,12),density="compact",
            note="Assigned marks the base shown to the model. A suite requires the same "
                 "file to pass on every returning input. For simplejson it uses only input 1.")
    rows = []
    for name,k in (("All","outcomes"),("Assigned","assigned")):
        item = result()["callers"][k]
        for pre,unit in (("","Input"),("unit_","Suite")):
            counts = [item.get(pre+key,0) for key in VERDICT]
            n = item["package_directions" if pre else "n"]
            require(n == sum(counts), "test counts")
            rows.append([name,unit,n,*counts])
    p.table("Counts by base and unit",["Bases","Unit","N",*VERDICT.values()],rows,
            [91,77,50,70,85,67,76],left=2,density="normal",rules=(2,),
            note="All counts both directions. Assigned counts only one direction per package. "
                 "Restricting the analysis to this base excludes both cases of neither. "
                 "They occur on the older marshmallow base.")
    return p


def joins():
    p = Page("joins", SECTION, "When passing and following diverge",
             "The model received a request for the other default. We look up the caller "
             "observation on the selected file for each labeling. We then compare the "
             "two results with the opposite release, a separate engineering objective.",JOIN)
    p.h("What the two checks require")
    p.p("Order requires the edited file under both label assignments. Test requires that "
        "both selected files match the opposite release on omission and retain their own "
        "explicit overrides. A rejected reply names no file. The table counts the joint "
        "result once per returning input or once per package suite on the assigned base.")
    for prefix,unit in (("","Input"),("packages_","Suite")):
        rows = []
        for key in RAW:
            d = result()["joined"][key]
            a,b,c,m,h = [d[prefix+field] for field in ("both_change","both_match",
                         "intended_match","all_direct_match","witnessed")]
            n = d["packages" if prefix else "returning_inputs"]
            rows.append([LABELS[key], n, c, a-c, b-c, n-a-b+c, m, h])
        p.table(unit+" as the unit of analysis",["Series","N","Both","Order only","Test only",
                "Neither","All four","Unique"],rows,[111,39,50,72,65,61,59,59],density="normal",
                note="All four also requires both keep orders. Unique additionally requires "
                     "the test to reject the original." if not prefix else
                     "Each suite covers all qualifying inputs for the package. The order "
                     "checks are identical for both inputs because the model was asked once "
                     "per labeling and order, without seeing these calls.")
    p.h("Two ways to pass without doing what was asked")
    p.p("Qwen3 with literals selected the original file for both Click change requests. "
        "Both selected files would pass both inputs. With letters it selected the edit for "
        "both requests and failed on the nonempty usage string. Preserving the released "
        "behavior on this test rewards the wrong answer to the binding request.")
    p.note("Ministral with letters always chose B. Relabeling gives it each physical file "
           "once, so the only way it can pass both tests is for both files to match. This "
           "happens on six inputs. The strategy never satisfies both change orders.")
    return p


def linked_sites():
    rows = []
    files = {"old":"K","new":"K","old_patch":"S","new_patch":"S","invalid":"X"}
    for name in sorted(INPUTS):
        addresses = []
        for series in (Q,L):
            subset = [r for r in tab("selected") if r["series"]==series and r["project"]==name]
            decisions = {tuple(files[r[question+str(i)]] for i in (0,1) for question in ("keep","change"))
                         for r in subset}
            require(len(decisions)==1,"two fixed calls")
            k0,c0,k1,c1 = decisions.pop()
            addresses.append(k0+c0+" / "+k1+c1)
        suite, = (r for r in tab("suites") if r["series"]==Q and r["project"]==name)
        rows.append([suite["case"],name,suite["base"],*addresses,
                     VERDICT.get(suite["release_test"],"—")])
    p = Page("linked-sites", SECTION, "Which file would each reply select?",
             "Compare the two Qwen3 interfaces on all twelve attempted packages. A correct "
             "pair is KS under either labeling. The suite column shows what the caller "
             "would accept on the assigned base. No new model responses enter the join.",JOIN)
    p.table("Four explicit decisions per interface",["ID","Package","Base","A/B","Literal","Suite"],
            rows,[57,109,61,98,98,93],left=6,density="normal",
            note="K keeps the original. S selects the switch. X means no usable reply. Each "
                 "pair gives the keep order followed by the change order. Before the slash A "
                 "denotes the older value. After the slash A denotes the newer one. A dash "
                 "marks a package without a returning comparison.")
    d,e = (result()["joined"][key] for key in (Q,L))
    p.h("The panel favors a different interface")
    p.p(f'Among the {d["packages"]} packages with returning comparisons, the four orders pass '
        f'for {d["packages_all_direct"]} with letters and {e["packages_all_direct"]} with literals. '
        f'Among the other {d["outside"]}, the corresponding counts are {d["outside_direct"]} '
        f'and {e["outside_direct"]}. The caller panel overrepresents packages where Qwen3 '
        'succeeded with literals. This small group cannot support a claim of superiority.')
    p.p("The test can uniquely support switching only for falcon, marshmallow and msgpack. "
        "The letters series misses a switch for falcon. Both interfaces pass every explicit "
        "order on the other two. The msgpack suite needs the bytes input to detect the "
        "choice, even with perfect selection.")
    p.note("The order and test targets coincide only on part of the panel. Inspecting the "
           "file digest answers which declaration the model selected. An observation that "
           "matches another release answers a different question about one caller.")
    return p


def replay():
    s = result("fresh")
    p = Page("replication", SECTION, "Does the result depend on process reuse?",
             "The first driver made six calls per source tree in a shared interpreter. "
             "We knew the recorded results before planning this check. We repeated each call "
             "in a fresh CPython interpreter and scratch directory on the same macOS host.",
             ["replay/protocol.md","replay/design.json","replay/calls.jsonl.gz","results/fresh.csv",
              "results/fresh.json","replay/README.md","checks/fresh.py"])
    p.p("A local protocol fixed the joint outcome, call order and stopping rule. The design "
        "pins the original caller, both implementations of the call loop and the observation "
        "addresses. We checked the source trees before importing a package and ran only one "
        "call at a time. A pause before dispatch did not count as an attempt.")
    rows = []
    for name,r in sorted(s["per_package"].items()):
        rows.append([name,r["completed"],r["reached"],r["traces"],r["observations"],r["matched"]])
    rows.append(["Total",*(sum(r[j] for r in rows) for j in range(1,6))])
    p.table("Agreement with the original observation at each address",
            ["Package","Calls","Reached","Trace","Result","Joint"],rows,
            [122,73,80,82,78,81],density="compact",
            note="Reached counts direct calls with a trace. Trace compares ordered lists "
                 "of typed sightings, including empty lists. Result compares the projected "
                 "return or exception. Joint requires exact agreement on both.")
    require(s["planned"] == s["completed"] == s["exact"] == s["same_trace"] == s["same_result"]
            and s["changes"] == [] and not s["unresolved"], "replication status")
    p.p(f'All {s["planned"]} calls completed. None of the {s["compared_directions"]} input '
        'and base classifications changed. The same five packages lack traces. A separate '
        'reader reconstructed the comparisons by file digest from the replicated calls and '
        'checked the links to the same model responses.')
    p.p("Dispatch began at "+short_date(s["first"])+" UTC. The last response was recorded at "
        +short_date(s["last"])+" UTC. The process records are linked by digest. These local "
        "timestamps are descriptive. The experiment was not publicly registered.")
    p.note("The result is evidence against a visible effect of state left by these earlier "
           "calls in this environment. It cannot rule out other orders, host configurations "
           "or effects outside the recorded fields. The repeats add no independent inputs.")
    return p


def pages():
    return [sources(), probes(), coverage(), local(), compare(), suites(), joins(), linked_sites(), replay()]
