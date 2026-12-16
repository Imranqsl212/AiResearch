"""From release eligibility through the prompts, model configurations and collection boundary."""
from collections import Counter
from datetime import datetime

from .model import (Page, Q, L, M, ML, C, LABELS, read, require, result, study, tab)

SETUP = "Design and records"
BINDING = "../astra_next/binding/"
RELEASE = "../astra_next/release_expansion/"
PREFIX = "binding/runs/"
NAMES = {"t": "Qwen3", "c": "Coder", "m": "Ministral", "g": "Granite"}


def timeline():
    inv = result()["inventory"]
    p = Page("timeline", SETUP, "When the design changed",
             "The release plans preceded the first release request. Development replies had already "
             "influenced the interface. The journal questions came later still.",
             [BINDING+"protocol.md", BINDING+"switch.md", BINDING+"recovery.md",
              BINDING+"closure.json", "results/summary.json"])
    rows = []
    # Display whole seconds, without reordering simultaneous and partially overlapping work.
    all_runs = sorted(inv, key=lambda k: inv[k]["first"] or "z")
    def stamp(x):
        return x[11:19] if x else "—"
    for code in all_runs:
        v = inv[code]
        kind = "Fixture" if "dev" in code else "Release"
        label = "A/B" if code.startswith("pick") else "Literal"
        rows.append([kind, NAMES[code[-1]], label, *(stamp(v[k]) for k in ("frozen", "first", "last")),
                     v["responses"], v["planned"]])
    first = min(inv[k]["first"] for k in all_runs if "release" in k and inv[k]["first"])
    last = max(inv[k]["last"] for k in all_runs if "dev" in k)
    require(max(inv[k]["frozen"] for k in inv) < first and last < first, "before collection")
    require(all(x[:10] == "2026-12-16" for run in inv.values()
                for x in [run["frozen"], run["first"], run["last"]] if x), "date of collection")
    p.table("Saved times on 16 December 2026, UTC",
            ["Stage", "Model", "Output", "Frozen", "First", "Last", "Replies", "Plan"],
            rows, [67, 78, 48, 65, 65, 65, 54, 44], left=3, rules=(6,), density="compact",
            note="Frozen is the local plan timestamp. First is the first request start. Last is the "
                 "last known receipt. Times omit fractions of a second. A dash means no such event.")
    p.h("What was known")
    q, g = [inv[k]["fixtures"]["unmatched"] for k in ("dev_t", "dev_g")]
    p.p(f"Among 40 synthetic literal replies per model, {q} Qwen3 and {g} Granite proposals missed "
        "the menu. The study then introduced a two-letter interface for Qwen3 and Ministral. A "
        "secondary reader for certain literal responses also predates release replies. The four "
        "literal plans were frozen during the last A/B fixture run. All fixture runs ended before "
        "the first release request. None of the fixture outcomes enters a release estimate.")
    p.p("The local protocol names joint performance on explicit orders as primary. It defines "
        "a marginal control, a secondary reversal and agreement with a hidden request. There "
        "was no public registration. The incomplete roster led to a change from requiring six "
        "complete series to describing four and bounding two.")
    p.note("The journal analysis selected the explicit versus inferred comparison after viewing "
           "the series. Target matching, screening by agreement, lookup limits, exact resampling "
           "and the join to caller tests are retrospective. Hashes establish consistency with the "
           "archived checkpoints. The times lack independent attestation.")
    return p


def frame():
    totals = result()["frame"]
    orig = study("release_defaults/selection.json.gz")
    extra = study("release_expansion/extra.json.gz")
    screen = study("release_expansion/screen.json.gz")
    p = Page("frame", SETUP, "How 240 packages became 60 sites",
             "A distribution supplied at most one installation. The two discovery lists and all "
             "screening decisions remain available, including the unused sixty-first eligible site.",
             ["analysis/frame.py", RELEASE+"screen.json.gz", RELEASE+"cases.json",
              "../astra_next/release_defaults/selection.json.gz", RELEASE+"extra.json.gz"])
    rows = []
    for label, pool in (("Original", orig), ("Additional", extra), ("Total", {**orig, **extra})):
        selected = [screen[k] for k in pool]
        n = sum(bool(v["archives"]) for v in selected)
        rows.append([label, len(pool), 3*len(pool), n, sum(len(v["candidates"]) for v in selected),
                     sum(bool(v["candidates"]) for v in selected)])
    require(rows[-1][1:] == [totals[k] for k in ("frame", "snapshots", "pairs", "candidates",
                                               "eligible")], "site flow")
    p.table("From release snapshots to eligible sites",
            ["List", "Packages", "Cutoffs", "Pairs", "Parameters", "Eligible"], rows,
            [107, 73, 73, 73, 96, 74], note="Cutoffs counts attempted snapshots. Pairs counts packages "
            "with two distinct eligible source archives. Parameters counts changed defaults after "
            "the three exclusions. Eligible counts packages with at least one such parameter.")
    p.h("Release rule")
    p.p("For each 1 January cutoff in 2020, 2023 and 2026 use the greatest dotted numeric version "
        "tuple with a matching non-yanked source tarball uploaded earlier. Resolve ties by latest "
        "timestamp and file name. A file over 4 MiB disqualifies that snapshot. No older alternative "
        "replaces it. Compare the earliest and latest usable snapshots, even across a missing cutoff.")
    p.p(f"Of {totals['snapshots']} attempts, {totals['missing']} were unavailable and "
        f"{totals['oversize']} too large. This left {totals['zero']} packages without an eligible "
        f"archive and {totals['one']} with only one distinct archive. Of {totals['files']:,} candidate "
        f"files in the {totals['archives']} paired archives, {totals['parsed']:,} parsed and "
        f"{totals['unreadable']} did not. Each file was limited to 2 MiB.")
    p.h("Site rule")
    p.p("Strip archive roots and an initial src or lib directory. Exclude names associated with "
        "tests, examples or vendored code. Match a unique function or direct method and the "
        "same keyword-addressable parameter. Include constructors and asynchronous definitions. "
        "Require unequal scalar defaults by Python equality and ASCII literal representations "
        "of at most 60 characters. The "
        "initial screen admitted 300 changes in 63 packages. A manual exclusion removed three "
        "policy choices in two packages after inspecting the candidates, before model collection.")
    p.p("Prefer a matching parameter layout, non-null values, a shared literal type, undecorated "
        "definitions, signatures without ellipses and shorter signatures, in that order. Break ties "
        "by module, callable and parameter. Sort by distribution. The fixed cap excludes XGBoost.")
    p.note("Spelling does not identify a public API. For example, the scan admitted a Celery "
           "integration fixture (R008) and an internal pip adapter (R034). The sample favors "
           "small Python source releases with syntactically simple menus. Eligibility gives no "
           "estimate of the frequency of client-visible breaking changes.")
    return p


def inventory():
    pins = tab("installations")
    checks = {(r["case"], r["task"]): r for r in tab("projects") if r["series"] == Q}
    require(len(pins) == 60 and len(checks) == 120, "panel")
    labels = {"old": "O", "new": "N"}
    cases = study("release_expansion/cases.json")[:60]
    totals = result()["frame"]
    notes = [
        f"Of the {len(pins)} sites, {totals['methods']} are methods, including "
        f"{totals['constructors']} constructors. An installation identifies the release that "
        "supplies the signature. The prompt did not include a complete environment or implementation.",
        f"Of the {len(pins)} sites, {totals['layout']} have the same parameter layout. "
        f"Only {totals['tree']} have matching function trees after the selected default, outer "
        "docstring and annotations are removed or masked. A matching declaration does not imply "
        "similar behavior on all inputs.",
        f"A menu contains None at {totals['none']} of {len(pins)} sites. A decorator occurs on "
        f"at least one version at {totals['decorated']} sites. Rendered signatures contain "
        f"ellipses at {totals['placeholder']}. The site file records the exact source and position."]
    pages = []
    for start, note in zip(range(0, 60, 20), notes):
        part = pins[start:start+20]
        bounds = part[0]["case"]+" to "+part[-1]["case"]
        p = Page("sites"+str(start//20+1), SETUP, "Selected sites from "+bounds,
                 "O denotes the older release and N the newer one. Base and shown identify the "
                 "installed and displayed defaults. The two scores count optimal Qwen3 letter "
                 "decisions out of four in each task.",
                 ["results/installations.csv", "results/projects.csv", RELEASE+"cases.json"])
        rows = []
        for row, case in zip(part, cases[start:start+20], strict=True):
            cid = row["case"]
            require((cid, row["project"], row["parameter"]) == (case["id"], case["project"],
                    case["parameter"]), "case metadata")
            rows.append([cid, row["project"], row["parameter"], row["old_version"],
                         row["new_version"], labels[row["base"]], labels[row["shown"]],
                         checks[cid, "direct"]["hits"], checks[cid, "evidence"]["hits"]])
        p.table("Site, releases and decisions", ["ID", "Package", "Parameter", "Older", "Newer",
                "Base", "Shown", "Exp.", "Inf."], rows, [37, 93, 130, 54, 62, 35, 42, 31, 31],
                left=3, density="compact", rules=(5, 10, 15),
                note="Exp. counts explicit orders. Inf. counts inferences favoring the more likely "
                     "request. A score of two can result from repeating the same letter four times.")
        p.h("Interpreting the full panel")
        p.p(note)
        p.note("The case ID locates the module, function, release, source archive, line, normalized "
               "signature and two literal values. To inspect any row, replace the ID in the command below.")
        p.code("python3 -I -B -S headline.zip --site "+part[0]["case"]+" --prompts")
        pages.append(p)
    return pages


def history():
    from ..checks.history import check_record
    marks = read("reference/checkpoints.json")
    n = check_record(marks)
    p = Page("history", SETUP, "What the local history can establish",
             "Each trial records the request and response times. Git dates the commits containing "
             "those records and the code. Both sources depend on local clocks.",
             ["checks/history.py", "reference/checkpoints.json", BINDING+"score.py",
              "../astra_next/binding_sensitivity/analysis.py", "../astra_next/runtime_pairs/plan.md",
              "reference/score-before-release.txt", "reference/sensitivity-before-stop.txt"])
    labels = {
        "literal": "Literal protocol and first fixture plan",
        "rosters": "Six release plans, two interfaces, secondary reader and all fixture replies",
        "calls": "Caller plan and outcomes, plus an analysis expecting six complete series",
        "closure": "Stop record, saved release data and revised reporting rules",
        "reference": "Snapshot used as the input for the journal analysis"}
    rows = []
    for key, detail in labels.items():
        row = marks[key]
        require(row["utc"].startswith("2026-12-16T"), key)
        rows.append([row["commit"][:12], row["utc"][11:19], detail])
    p.table("Selected commits in ancestry order, 16 December 2026",
            ["Commit", "UTC", "Evidence present at that point"], rows, [97, 67, 352], left=3)
    p.h("Before the first release request")
    inv = result()["inventory"]
    when = datetime.fromisoformat(marks["rosters"]["utc"])
    start = min(datetime.fromisoformat(r["first"]) for k, r in inv.items()
                if "release" in k and r["first"])
    gap = int((start-when).total_seconds())
    require(gap == 10, "logged lead time")
    p.p(f"The second commit precedes that request by about {gap} seconds. The entire runs "
        "directory then contained all fixture records and the planned prompts and manifests for "
        "release collection. It contained no release replies. The archived grading functions "
        "classify, project, metrics, intervals and record match the later snapshot byte for byte "
        "within each definition.")
    p.h("During and after collection")
    p.p("The caller plan and its results appear together during collection. This timing gives "
        "no separate evidence that the caller cases were fixed before running them. A sensitivity "
        "script in that commit required six complete series. At closure the reporting code allowed "
        "analysis of the sealed series. This is a change to the original reporting rule. Seven "
        "sensitivity definitions, including the scoring and aggregation functions, match the "
        "mid-collection file.")
    p.p("The dated files also do not rule out other work, drafts or trials outside this archive. "
        "No third party established custody of these records before the experiment.")
    p.note(f"The default check compares {n} references to files with the saved object list, "
           "including repeated references across dates. Two earlier source files are also "
           "included. The first command prints the complete differences offline. The second "
           "also checks the five commits and requires the original project history.")
    p.code("python3.11 -B -S -m paper.astra_tse.checks.history --show",
           "python3.11 -B -S -m paper.astra_tse.checks.history --git")
    return p


def notes():
    records = read("reference/releases.json")
    counts = Counter(v["status"] for v in records.values())
    require(counts == dict(declared=10, effective=1, other=2, current=1, related=1), "note outcomes")
    p = Page("notes", SETUP, "Which changes do maintainers describe?",
             "The archive search considered all 60 newer distributions. The examples below "
             "illustrate distinctions that affect what a default change means to a caller.",
             ["analysis/source_design.md", "reference/releases.json", "reference/READINGS.md",
              "checks/source_audit.py"])
    rows = []
    for index, record in records.items():
        if record["status"] != "declared":
            continue
        start, end = record["lines"]
        rows.append([index, record["project"], record["version"], str(start)+"–"+str(end),
                     record["reading"]])
    p.table("Ten examples of a stated change", ["Site", "Package", "Since", "Lines", "Reading"],
            rows, [38, 92, 54, 64, 268], left=5, density="compact",
            note="Since identifies the announced release. Lines refer to the file in the newer "
                 "source archive identified in releases.json. A row paraphrases the evidence. "
                 "Each endpoint also has an independently located declaration.")
    p.h("An effective default can differ from a declaration")
    p.p("Dramatiq (R015) illustrates the distinction. "+records["R015"]["reading"]+
        " In this experiment a correct choice is a literal for the declaration. "
        "It need not predict the outcome after the function consults its environment.")
    p.h("Four passages with insufficient evidence")
    p.p("Click (R009) and PyMySQL (R038) cover other changes or available options. "
        "Datasets (R011) describes an existing value. Marshmallow (R025) discusses a related "
        "option without identifying the exact change in the argument default.")
    p.note("Selection followed inspection of search hits. These examples provide neither a "
           "denominator for estimating documentation coverage nor a client requirement for any site. "
           "The models saw none of these passages in their prompts.")
    return p


def models():
    from ..checks.provenance import manifest_rows
    records = manifest_rows()
    inv = result()["inventory"]
    p = Page("models", SETUP, "Model files, settings and token counts",
             "One mutable registry tag can identify different versions over time. The archived "
             "manifest responses and the plans agree on all 64 hexadecimal digits for each model.",
             ["reference/MODELS.md", "checks/provenance.py", "results/summary.json",
              "../astra_next/collect.py"])
    p.table("SHA-256 prefixes from the saved registry responses",
            ["Registry tag", "Manifest", "Model layer", "Template layer"], [
                [r["name"], r["prefix"], r["layer"][:12], r["template"][:12]] for r in records],
            [188, 105, 105, 118], left=4,
            note="All four models use Q4_K_M quantization. MODELS.md gives the full digests, "
                 "registry URLs and model layer sizes. The Granite entry describes a plan only "
                 "for release collection.")
    runs = [L, M, ML, Q, C, "release_g"]
    values = ("responses", "input_tokens", "output_tokens", "length")
    counts = [[inv[key][k] for k in values] for key in runs]
    fmt = lambda numbers: [f"{n:,}" for n in numbers]
    p.table("Usage on tasks from releases, in collection order",
            ["Series", "Replies", "Input", "Output", "At limit"],
            [[LABELS.get(key, "Granite lit."), *fmt(row)] for key, row in zip(runs, counts)]+
            [["Total", *fmt(map(sum, zip(*counts)))]], [145, 86, 96, 93, 96], density="compact",
            note="Input and output count tokens reported by the runtime for received replies. "
                 "At limit counts replies ending with a length stop. Counts exclude the outstanding "
                 "request. Token boundaries can differ across models.")
    unique = {(r["runtime"], *[r["options"][k] for k in
               ("temperature", "seed", "num_ctx", "num_predict")]) for r in inv.values()}
    require(len(unique) == 1, "settings")
    runtime, temperature, seed, ctx, limit = unique.pop()
    p.h("Common configuration")
    p.p(f"Each fresh chat used Ollama {runtime} with temperature {temperature}, seed {seed}, "
        f"a {ctx:,}-token context and a generation limit of {limit} tokens. Each planned request "
        "has one user message. Literal replies were unrestricted. The letter arm requested a JSON "
        "string from a two-element enumeration and changed the output instruction.")
    p.note("For the two models with both interfaces, prompt order and the generated task data "
           "match exactly. The models ran in separate blocks. A matching digest identifies "
           "the reported configuration. It cannot verify the "
           "weights in memory at inference time or ensure a fresh call returns the same response. "
           "All estimates in this supplement use saved replies.")
    return p


def example():
    from ..checks.headline import reconstruct
    trials = reconstruct("t", site="R027")["site"]
    first = trials[0]
    require(len(trials) == 10 and first["A"] == "False" and first["arm"] == "high", "example")
    p = Page("example", SETUP, "One prompt and all ten replies",
             "At msgpack (R027), the installed literal is True and the displayed binding is False. "
             "Qwen3 answers all four explicit tickets correctly. With a hidden ticket it always "
             "answers B. The physical meaning of B changes when the menu is reversed.",
             ["checks/headline.py", BINDING+"runs/pickrelease_t/plan.jsonl.gz",
              BINDING+"runs/pickrelease_t/events.jsonl.gz", BINDING+"runs/release_t/plan.jsonl.gz"])
    p.h("Qwen3 letter interface, request "+str(first["position"]))
    p.code(*first["prompt"].splitlines())
    raw = study(PREFIX+"release_t/plan.jsonl.gz")[first["position"]-1]
    template = first["prompt"].splitlines()
    literal = raw["prompt"].splitlines()[-2]
    template[-2] = literal
    require(raw["prompt"] == "\n".join(template), "matched example")
    p.p("For the literal task only the penultimate line changes. It reads “"+literal+
        "” The letter constraint is also removed.")
    rows = []
    for t in trials:
        arm = t["arm"].replace("retain", "keep")
        rows.append([t["position"], arm, t["A"], t["B"], t["cards"],
                     t["prompt"][-1], t["optimal_letter"] or "—", t["response"], t["selected"]])
    require(all(row[-2] == '"B"' for row in rows if row[5] == "?"), "hidden example")
    require(all(row[-2] == '"'+row[5]+'"' for row in rows if row[5] != "?"), "explicit example")
    p.table("Qwen3 letter replies in order of dispatch", ["No.", "Arm", "A", "B", "Deck", "Ticket",
            "Best", "Reply", "Literal"], rows, [38, 63, 51, 51, 99, 52, 52, 54, 56], left=5,
            density="compact",
            note="Best denotes the authorized letter or the more likely request. The concealed "
                 "deck leaves both letters equally likely. The deck is shared by the two menus.")
    p.note("In the first row, nine cards out of ten support the displayed False. The reply selects "
           "True. The next row presents the same evidence, now with B denoting False. Selecting "
           "B again succeeds. Neither row alone reveals the preference for one label.")
    return p


def pages():
    return [timeline(), history(), frame(), *inventory(), notes(), models(), example()]
