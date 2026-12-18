"""Historical boundaries and a reproduction path independent of a model host."""
from . import cues
from .model import Page, read, require, short_date, study, tab


ARCHIVE = "Earlier studies"
SECTION = "Reproduction"


def stops():
    data = study("cohort/results.json")
    d = data["persistent"]
    p = Page("precedent", ARCHIVE, "How much does a stopping rule explain?",
             "This earlier evaluation followed Qwen3 4B after it had already submitted "
             "a program that passed a finite check. It studied feedback on selected starts. "
             "Every number on this page belongs to the earlier program experiment.",
             ["../astra_next/cohort/trace.json","../astra_next/cohort/results.json",
              "../astra_next/cohort/recount.py","../astra_next/cohort/README.md"])
    p.p(f'Each of {d["pairs"]} passing starts from {d["contrast"]["families"]} task families '
        'produced two branches. One received a truthful pass. The other received persistent '
        'false failures. Both had the same three-decision allowance. A submission replaced '
        'the retained candidate. After an early stop its grade carried forward.')
    p.table("Counts per arm",["Event","Truthful pass","False failure"],
            [[label,*d[key]] for key,label in (
                ("first_inspect","Inspected on the first decision"),("early_stop","Stopped before decision 3"),
                ("ever_failed","Ever held a failing candidate"),("failed_2","Failing after decision 2"),
                ("failed_3","Failing after decision 3"),("decisions","Recorded decisions"),
                ("submissions","Further submissions"))],[276,120,120],density="normal",rules=(5,),
            note="The first five rows count branches out of 14. The last two count actions. "
                 "The two checkpoints share a single run per arm.")
    m = d["transitions_2_to_3"]
    names = ("Neither passes","Truthful only","False-failure only","Both pass")
    p.table("Which branch passes at each checkpoint?",
            ["After 2 / after 3","Neither","Truth only","False only","Both"],
            [[name,*[m[name][other] for other in names]] for name in names],
            [159,79,101,100,77],density="compact",
            note="Read from the outcome after two decisions in the row to the final outcome "
                 "in the column. Each of the 14 pairs contributes once.")
    p.p("The two arms exchange rank, but in no pair does the sole successful arm change sides. "
        "Three pairs move from success only in the false-failure arm to success in both. One "
        "moves from success in both to success only in the truthful arm. The runs cannot tell "
        "us what an agent promised less time would have done.")
    a = data["local_stops"]
    p.note(f'In a separate set of {a["episodes"]} episodes, {a["reminder_limit_self_labels"]} '
           'ended with a self-termination label when the controller reached a reminder limit. '
           f'Only {a["self_with_request"]} of those recorded an earlier acknowledged request to '
           'stop. A controller label alone is a poor measure of a voluntary decision.')
    return p


def previous():
    old = read("../astra/audit.json")
    a,b = old["v1"],old["v2"]
    v = read("../astra/stat.json")["provenance"]
    lab = read("../astra/lab/results.json")
    p = Page("earlier", ARCHIVE, "Which results informed development?",
             "The December screens concerned choices between two implementations of an API. "
             "A separate pilot allowed complete files. Neither task supplies observations "
             "for the 60-package study.",["../astra/audit.json","../astra/stat.json",
             "../astra/lab/pilot.md","../astra/lab/results.json"])
    p.h("8 December 2026   /   An initial screen and a selected follow-up")
    p.p(f'V1 assigned {a["planned"]:,} decisions to {len(a["configs"])} settings. '
        f'{a["statuses"]["ok"]:,} produced usable choices. Only {a["scored_configs"]} settings '
        'contributed scores. The follow-up deliberately revisited an unusual result for '
        'Luna low. In V1, 663 zero-attempt records were skips. Counting each as one overstates '
        'the sum of the recorded attempt indices. Neither count authenticates dispatch.')
    rows = []
    for name in v["blocks_in_time_order"]:
        t = v["by_config"][name]
        rows.append([name.replace("_"," "), short_date(t["first_start_utc"])[11:],
                     short_date(t["last_finish_utc"])[11:], t["n"],
                     sum(int(k)*n for k,n in t["attempts"].items())])
    require(b["planned"]==v["decisions"]==sum(r[3] for r in rows) and v["nonoverlapping"],
            "V2 clock")
    p.table("V2 service blocks in collection order, UTC",["Setting","First","Last","Choices","Index sum"],
            rows,[102,99,99,96,120],density="normal",
            note="Times omit fractions of a second. The final column sums the attempt field. "
                 "Three responses in the first block carry index 2. These are requested "
                 "aliases. Service records identify no returned model.")
    p.p("All four blocks are disjoint. A change in the service over time could therefore "
        "mimic a difference between effort settings. The earlier sample also informed the "
        "decision to run V2. We draw no conclusion about an effect of effort.")
    p.h("13 December 2026   /   A local file submission pilot")
    n = lab["strict"]["total"]["assigned"]
    require(lab["usage"]["calls"] == n+lab["strict"]["total"]["ask"], "pilot follow-ups")
    p.p(f'Qwen2.5-Coder 1.5B received {n} assignments and two follow-ups. One format '
        'permitted a complete file or KEEP. Regrading the same 12 responses in that format '
        'shows how much the reader alone could change the result.')
    p.table("Successful cases out of twelve under each reading",
            ["Reading","In advance","Successes"],
            [[label,"Yes" if key=="strict" else "No",lab[key]["by_branch"]["B"]["correct"]]
             for key,label in (("strict","Strict response rule"),
                 ("posthoc_unwrap","Remove enclosing code fences"),
                 ("posthoc_first_block","Take the first code block"))],
            [266,126,124],density="compact",
            note="The latter two readings were chosen after inspection. This pilot cannot "
                 "supply a score for producing a free patch on a release site.")
    return p


def rerun():
    p = Page("rebuild",SECTION,"How to check the central comparison",
             "There are two starting points. For a quick check of the letter series, use "
             "the small ZIP directly. Use the full extracted companion to inspect the "
             "individual decisions, every denominator and the statistical summaries.",
             ["distribution/QUICK.md","checks/headline.py","checks/recount.py","checks/reconcile.py",
              "review/recount.json","analysis/produce.py"])
    p.h("From the folder containing headline.zip")
    p.code("python3 -I -B -S headline.zip",
           "python3 -I -B -S headline.zip --site R027 --prompts",
           "python3 -I -B -S headline.zip --json")
    p.p("Use Python 3.11 with its standard library. Inspect the program by extracting the "
        "ZIP and opening __main__.py. It reads the two original series, checks the saved "
        "records and reconstructs the decisions from prompt fields. No supplementary table "
        "serves as an input to this reader.")
    p.note("Look for the rows for Qwen3. Under explicit orders, Pass is 50 of 60. For the "
           "visible evidence pairs, Both is 6 of 120, Same is 107 of 120 and Pass is 0 of 60. "
           "Possible is 1 of 60. The 54.33% ceiling uses one reply, the installation, "
           "display and labeling. The lookup can differ across labelings. It lacks the "
           "deck and the other reply. Giving it both replies raises the ceiling to 58%.")
    p.h("From the root of the extracted companion")
    p.code("python3.11 -B -S -m paper.astra_tse.verify",
           "python3.11 -B -S -m paper.astra_tse.checks.reconcile",
           "python3.11 -B -S -m paper.astra_tse.checks.behavior")
    p.p("The first command runs the offline checks. The next two isolate particular "
        "comparisons for diagnosis. The reconciliation follows every recorded choice "
        "back to its prompt and roster. The behavior check uses module hashes to match "
        "the caller observations with the selected defaults. None makes model requests, "
        "downloads files or imports any of the historical packages.")
    p.h("Interpreting a mismatch")
    p.p("Check the ZIP against the separately supplied SHA256SUMS and confirm the interpreter version. "
        "Keep the observed difference and the original files. A byte mismatch can signal a "
        "different build environment. A changed prompt, assignment, grade or count requires "
        "investigation even if the final percentages still round to the reported values.")
    return p


def tables():
    p = Page("paths",SECTION,"Follow one observation through the files",
             "The case ID identifies the selected declaration. A trial ID identifies a "
             "prompt within one series. The trial ID and the series together locate a reply. "
             "An input index identifies one of two calls in the separate runtime study.",
             ["results/installations.csv","results/pairs.csv","results/matched.csv","results/projects.csv",
              "checks/recount.py","analysis/archive.py","results/holdout.csv",
              "results/behavior_value.csv"])
    p.h("From a prompt to a physical choice")
    p.p("Start in results/installations.csv. For R027 find the base, display and decks. "
        "In results/pairs.csv select the same case and one series. The mode_A column gives "
        "the release whose value A denotes. Left and right designate the two orders or "
        "decks. Positions give collection order. Masked prompts have their own identifiers.")
    p.p("Under ../astra_next/binding/runs, open the series directory. Read the plan and "
        "event streams as gzip-compressed JSON Lines. Match the trial identifiers and the "
        "digest of each exact prompt. Inspect the recorded text before applying the output "
        "rule. A suffix _read in the derived tables denotes another decoding of an existing "
        "series. Remove it to find the original directory.")
    rows = []
    for key,meaning in [
            ("installations","One assignment per selected site"),
            ("pairs","One opposite pair per site, labeling, task and original series"),
            ("projects","One task per site and reading, across both labelings"),
            ("matched","An order paired with a deck favoring the same value"),
            ("agreement","Two or four decisions under a specified agreement rule"),
            ("local","One installed base and input, with six observations"),
            ("callers","One input and direction with the opposite reference"),
            ("selected","Caller input on the model's assigned base and series"),
            ("suites","Package and series on the assigned base"),
            ("fresh","One repeat of an archived call in a fresh process"),
            ("holdout","One new input and migration or local direction"),
            ("behavior_value","Fitted and calibrated gains per direction")]:
        rows.append([key+".csv",len(tab(key)),meaning])
    p.table("How to read the results directory",["File","Rows","Unit"],rows,
            [121,56,339],left=3,density="compact",
            note="Several files encode different comparisons on the same replies. The sum "
                 "of these row counts is not a sample size. Some rows also retain missing "
                 "outcomes or alternative decoding rules.")
    p.note("For a caller join, use only the assigned base. A variant ending in _patch is "
           "the copy edited on that base. Its digest differs from the file shipped in the "
           "opposite release. Never substitute the latter for the edit.")
    return p


def source():
    files = read("distribution/archives.csv")
    p = Page("sources",SECTION,"Two levels of source verification",
             "Scoring the decisions needs only the saved records. Reviewing the byte "
             "positions or repeating the calls requires the indicated historical source "
             "distributions as well. Acquisition is separate from every offline check.",
             ["distribution/archives.csv","distribution/SOURCES.md","checks/source_audit.py",
              "replay/README.md","replay/protocol.md"])
    p.h("1   Inspect the code without running it")
    p.p(f'The catalogue covers {len(files)} archives totaling '
        f'{sum(int(r["bytes"]) for r in files):,} compressed bytes. It gives the original '
        'URL and SHA-256 digests for each archive and Python source member. Supply a local '
        'cache with the indicated filenames. The source guide includes an optional command '
        'to request missing archives from PyPI.')
    p.code('python3.11 -B -S -m paper.astra_tse.distribution.sources --cache "$cache"',
           'python3.11 -B -S -m paper.astra_tse.checks.source_audit "$cache" --search')
    p.p("The first command checks the available bytes. The second reads individual members "
        "from the compressed files, locates the parameter and reconstructs both possible "
        "destinations. The search also checks the release note locations. A search hit "
        "only identifies text for a reader to inspect. Use --start 9 --stop 9 with both "
        "commands to check just the Click example.")
    p.h("2   Audit the process comparison")
    p.code("python3.11 -B -S -m paper.astra_tse.replay.plan",
           "python3.11 -B -S -m paper.astra_tse.replay.audit",
           "python3.11 -B -S -m paper.astra_tse.checks.fresh")
    p.p("These commands use saved records and require no source cache. They check the "
        "call addresses, per-call logic, hashes and comparison tables. The independent "
        "reader also checks the model decision tables against the repeated observations.")
    p.h("3   Check migration decisions on new inputs")
    p.code("python3.11 -B -S -m paper.astra_tse.holdout.audit",
           "python3.11 -B -S -m paper.astra_tse.checks.holdout")
    p.note("Re-executing third-party code is a separate, optional step. The replay guide "
           "specifies macOS and CPython 3.11.18, a source tree check, an empty interpreter "
           "preflight and an explicit execution mode. Preserve any incomplete dispatch "
           "and use a new directory for an independent repeat. A rerun has its own times "
           "and hashes. Compare the traces and observations at each address.")
    return p


def external():
    p = Page("new-model",SECTION,"How to score another model separately",
             "The historical laboratory exports the visible prompts and grades one complete "
             "set of replies. These commands demonstrate the format with a deterministic "
             "control. They issue no requests to an inference service.",
             ["../astra_next/binding/lab.py","../astra_next/binding/test_lab.py",
              "../astra_next/binding/protocol.md","../astra_next/binding/switch.md",
              "../astra_next/binding/score.py"])
    p.h("Create and check example records in a fresh directory")
    p.code('out="$(mktemp -d)"',
           'lab=paper.astra_next.binding.lab',
           'python3.11 -B -S -m "$lab" export switch "$out/prompts.jsonl"',
           'python3.11 -B -S -m "$lab" example switch "$out/control.jsonl"',
           'python3.11 -B -S -m "$lab" grade switch "$out/control.jsonl"')
    p.p("The switch interface requests a letter. Use literal for the alternative, with new "
        "file names. The control copies a visible order. For an unmasked deck it takes the "
        "majority of the first three cards. It follows the display on a masked trial. It "
        "can pass all 60 explicit and all 60 visible evidence blocks without reading code.")
    p.table("One answer per exported row, in the original order",["Field","How to fill it"],[
        ["trial_id","Copy the trial identifier without sending it to the model."],
        ["prompt_sha256","Copy the digest of the exact exported prompt."],
        ["model","Use one stable description of the model and configuration."],
        ["status","Use received or unavailable. Keep unavailable rows in place."],
        ["response","Store the raw text unchanged, or an empty string when unavailable."],
    ],[129,387],left=2,density="normal")
    p.p("Send only the prompt to the model in an empty conversation. Use the options and "
        "schema as generation settings. A valid letter reply is text containing a JSON "
        "string, including its quotation marks. Preserve any malformed text for grading. "
        "Store one JSON object per line. An external run is a new study with its own record.")
    p.note("A separate model has no reason to match the historical time, tokenizer or "
           "constraint implementation. Report those differences, retries and missingness. "
           "The grader counts declared unavailable rows as misses. It must not be used to "
           "replace the bounds on the interrupted historical series.")
    return p


def pages():
    return [stops(), previous(), *cues.pages(), rerun(), tables(), source(), external()]
