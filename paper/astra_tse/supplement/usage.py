"""Static evidence from distributed test suites and a row-index counterexample."""
from .model import Page, LABELS, RAW, read, require, result, tab

SECTION = "Test source"


def counts():
    d = result("test_usage")
    v = d["pooled"]
    p = Page("test-usage",SECTION,"Which literals appear in distributed tests?",
        "After the model runs and a documentation audit, we checked how often the tests in "
        "the selected distributions spelled out either of the two defaults. The file and "
        "call filters were fixed before counting matches. This is a retrospective subset.",
        ["test_usage/plan.md","test_usage/locations.jsonl","test_usage/scan.py",
         "test_usage/audit_tokens.py","results/test_usage.json","checks/test_usage_records.py"])
    p.table("Test paths, parsed files, calls and packages",
        ["Measure","Older","Newer","Pooled"],
        [[title]+[format(d[age][field],",") for age in ("old","new","pooled")]
         for title,field in (("Archives with tests","releases_with_tests"),("Candidate files","tests"),
         ("No keyword bytes","no_bytes"),("Failed to parse","failed"),("Parsed files","parsed"),
         ("Files with a matching call","matched_files"),("Calls matching both names","calls"),
         ("Calls with the old literal","typed_old"),("Calls with the new literal","typed_new"),
         ("Packages with either literal","either"),("Packages with both","both"))],
        [259,83,83,91],density="compact",rules=(1,6,9),
        note="Each column starts from 60 packages. Pooled combines both archives per package. "
             "A package counts once in a row even when the tests recur.")
    p.p(f'Test paths occurred for {d["packages_with_tests"]} packages. We parsed Python files '
        'of at most 2 MiB after checking for the parameter bytes. A call must match the '
        'terminal function or constructor name and the explicit keyword. A literal must '
        f'match in type and value. Of {v["calls"]} calls in {v["matches"]} packages, '
        f'{v["other"]} used some other literal or expression.')
    rows = []
    for series in RAW:
        yes = d["series"]["either"][series]
        no = d["series"]["neither"][series]
        rows.append([LABELS[series],yes["direct"]["passes"],yes["evidence"]["passes"],
                     yes["evidence"]["same"],no["direct"]["passes"],no["evidence"]["same"]])
    p.table("Does the interface contrast persist in this subset?",
        ["Series","Orders","Inferred","Same","Other orders","Other same"],
        rows,[111,62,69,64,112,98],density="compact",
        note="First three scores cover 10 packages and 20 inference pairs. Other covers the "
             "remaining 50 and 100 pairs. Orders and Inferred count complete installations. "
             "Same counts identical raw replies. No series passed all four inferences elsewhere.")
    paired = d["qwen_concordance"]["either"]
    p.p(f'On these ten packages Qwen3 passed with both interfaces at {len(paired["both"])}, '
        f'only letters at {len(paired["letter_only"])}, only literals at {len(paired["literal_only"])} '
        f'and neither at {len(paired["neither"])}.')
    p.note("Matching names cannot identify an object's class. Aliases, wrappers, positional "
           "values and missing tests can hide uses. This check cannot establish client demand.")
    return p


def row_rule():
    d = result("shard")
    usage = result("test_usage")
    require(usage["selection"]["both"]==[d["case"]],"unique example")
    p = Page("shard",SECTION,"Equal part sizes can hide different rows",
        "Only Datasets passed the two-literal screen. One upstream test calls Dataset.shard "
        "with both settings of contiguous. We inspected this example after the screen. "
        "The analysis below predicts selected indices without executing the package.",
        ["test_usage/README.md","test_usage/shard.py","results/shard.json",
         "results/test_usage.csv","distribution/archives.csv"])
    p.h("Ten rows in the test shipped with Datasets "+d["releases"][1])
    p.p("In tests/test_arrow_dataset.py, test_shard checks row identifiers on lines "
        "2798 and 2807. Both calls set the keyword. Editing its default leaves those "
        "explicit values intact. Consider a caller who omits the keyword instead.")
    def shown(xs):
        return ", ".join(map(str,xs))
    p.table("Row membership under the two defaults",["Line","Parts","Part","Test sets","Expected","False","True"],
        [[r["keyword_line"],r["shards"],r["index"],str(r["explicit"]),shown(r["expected"]),
          shown(r["indices_if_omitted"]["False"]),shown(r["indices_if_omitted"]["True"])] for r in d["tests"]],
        [45,48,45,72,107,99,100],left=1,density="normal",
        note="Indices start at zero. Line gives the explicit keyword position. Last two columns "
             "give the rows selected under omission. The size check on lines 2811–2817 "
             "expects "+shown(d["sizes"])+". Both policies have exactly those sizes.")
    p.h("Why sizes cannot identify the mode")
    p.p("Write n = qs + r for n rows split into s parts, with 0 ≤ r < s. Taking every s-th "
        "row from i gives q rows plus one if i < r. Consecutive blocks have exactly these "
        "lengths and start at iq + min(i, r). Row positions agree for s = 1 or n ≤ s. "
        "Otherwise a part of length at least two has a different step. A singleton then "
        "requires q = 1 and i ≥ r > 0, with starting positions i and i + r.")
    p.p("We checked that both source bodies have the same parsed statements after the "
        "docstring. Neither a cache nor the returned dataset was tested. Identical row values "
        "could still conceal a change in row identity.")
    rows = []
    for series in RAW:
        direct,evidence = ([r for r in d["links"] if r["series"]==series and r["task"]==t]
                           for t in ("direct","evidence"))
        rows.append([LABELS[series]]+[sum(r[k] is True for r in trials)
                     for trials in (direct,evidence) for k in ("omission_membership","omission_size")])
    p.table("Original choices on this installation",["Series","Order rows","Order size","Inferred rows","Inferred size"],
            rows,[121,93,95,107,100],density="compact",
            note="Out of four each. Pair each optimal setting with its upstream example. "
                 "Rows check membership under omission. Size accepts any valid choice. "
                 "The models saw a signature and a binding. They never saw these tests.")
    return p


def pages():
    return [counts(),row_rule()]
