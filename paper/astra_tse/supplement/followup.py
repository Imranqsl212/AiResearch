"""Post-review sensitivity to information access and caller selection."""
from .model import LABELS, L, Page, Q, RAW, f, percent, require, result
from .comparison import MATCH
from .sensitivity import SECTION as ROBUST
from .callers import SECTION as SOFTWARE

BOTH = ["analysis/two_replies.md","analysis/combined.py","results/combined.csv",
        "results/combined.json","checks/combined.py"]
SELECTION = ["analysis/selection.md","analysis/selection.py","results/selection.csv",
             "results/selection.json","checks/selection.py"]


def two():
    out = result("combined")
    p = Page("two-answers", MATCH, "One decision from two labelings",
        "A consumer can request both labelings of one condition. It returns one binding. "
        "Two outputs per site must now be optimal. The earlier criterion required four "
        "correct outputs, each decoded alone.", BOTH)
    p.h("An exact fitted limit")
    p.p("Order the replies by the menu. The first presentation calls the displayed binding "
        "A and the second calls it B. The tool has no access to the changing order or deck, "
        "query metadata or replies to the opposite request. Allow it a separate fitted "
        "table for every site and task. The table can exploit any difference in the two "
        "response vectors, including a difference between two rejected literal replies.")
    rows = []
    for series in RAW:
        for task in ("direct","evidence"):
            t = out[series][task]
            a,b,c = (t["fitted"][k] for k in ("text","parsed","votes"))
            require(a["hits"]==60+a["complete"] and a["complete"]==sum(t["singles"][1:]),series)
            rows.append([LABELS[series],"Order" if task=="direct" else "Evidence",
                         a["complete"],b["complete"],c["complete"],a["hits"],f(a["mean_pct"])])
    p.table("How many sites permit two optimal outputs?",
            ["Interface","Task","Text","Parsed","Votes","Hits","Mean %"], rows,
            [114,86,53,63,63,51,86],left=2,rules=(2,4,6),density="normal",
            note="Text keeps the exact strings. Parsed replaces each reply by the binding "
                 "or a rejection symbol. Votes drops order after parsing. Hits count optimal "
                 "actions out of 120 with text. Mean is the corresponding agreement rate.")
    p.p("Let D of N sites have distinct response vectors for the opposing conditions. A "
        "lookup can make both choices correctly on those D sites. On each remaining site "
        "it can make one correct choice. The optimal action count is N + D. With credit p "
        "for a correct choice and 1 − p for the other, the best mean is 0.5 + (p − 0.5)D/N.")
    t = out[Q]["evidence"]
    a,b,c = t["singles"]
    p.note(f"In Qwen3 letters the evidence replies differ under neither labeling at {a} "
           f"sites, under one labeling at {b} and under both at {c}. Giving a lookup both "
           f"replies increases the fitted site limit from {c} to {b+c}. Replacing the pair "
           "by a tally loses pytest. Both its AA and BB vectors split the vote.")
    return p


def pooled():
    x = result("combined")[Q]
    direct,evidence = (x[k]["shared"] for k in ("direct","evidence"))
    p = Page("shared-rules", MATCH, "A rule shared by all installations",
        "Each Qwen3 letter vector has two possible outputs. D chooses the display. O "
        "chooses the other binding. We enumerate all 16 rules on the observed vectors. "
        "Eight treat AA and BB alike.", BOTH)
    rows = []
    for key,meaning in zip(("AA","AB","BA","BB"),("split","both D","both O","split"),strict=True):
        t = [k["counts"][key][target] for k in (direct,evidence) for target in ("D","O")]
        rows.append([key,meaning,*t])
    p.table("The first presentation calls the display A, the second B",
            ["Replies","Votes","Order D","Order O","High (D)","Low (O)"],rows,
            [66,76,93,93,94,94],left=2,density="compact",
            note="The last four columns count one vector per site for each optimal action. "
                 "Each sums to 60. A high deck favors the display.")
    rows = []
    for k in sorted(direct["rules"]):
        a,b = (s["rules"][k] for s in (direct,evidence))
        rows.append([k,"Yes" if k[0]==k[3] else "No",a["hits"],a["complete"],
                     b["hits"],b["complete"],f(b["mean_pct"])])
    p.table("All common rules, outputs in the order AA, AB, BA, BB",
            ["Rule","Votes only","Exp. hits","Exp. sites","Inf. hits","Inf. sites","Mean %"],
            rows,[61,85,75,79,69,69,78],density="compact",left=2,rules=(4,8,12),
            note="Hits count optimal actions out of 120. Sites require both actions to be "
                 "optimal. Mean is expected evidence agreement. All entries use the same "
                 "records. Choosing a best rule on them is retrospective.")
    p.note("DDOD keeps agreement and resolves a split in favor of D. ODOO resolves it in "
           "favor of O. The best order policy need not help on evidence. Ministral returns "
           "BB throughout, so every common rule has 60 hits and zero complete sites.")
    return p


def strings():
    evidence = result("selection")["deck"]
    d = evidence[Q]
    p = Page("deck-weights",ROBUST,"Does the repetition of card strings matter?",
        "Group installations by the ordered pair of high and low strings. First average "
        "within each group. Then give each distinct pair of strings equal weight. We "
        "retain the menu, display and all answers from each installation.",SELECTION)
    p.p(f'The 60 installations use {d["keys"]} distinct pairs. Of these, '
        f'{d["multiplicity"]["1"]} occur once, {d["multiplicity"]["2"]} occur twice, '
        f'{d["multiplicity"]["3"]} occurs three times and {d["multiplicity"]["4"]} occur '
        'four times. Identical strings across projects do not establish shared origins.')
    rows = []
    for code in RAW:
        for measure,label in (("per_site","Site"),("per_key","Strings")):
            stats = evidence[code][measure]
            rows.append([LABELS[code],label,*[percent(stats[k]) for k in
                ("direct","evidence","exact","one","two","delta")]])
    p.table("Means by unit of weighting",
            ["Interface","Unit","Exp.","Inf.","Repeat","One","Two","Gap"],rows,
            [107,66,55,55,63,54,54,62],left=2,density="compact",rules=(2,4,6),
            note="Exp. and Inf. are percentages of complete successes. Repeat is the share "
                 "of identical evidence pairs in percent. One and Two are percentages of "
                 "sites recoverable by fitted text lookups when decoding a single reply "
                 "and two replies respectively. Gap is visible minus masked agreement in points.")
    values = [("None",d["totals"])]
    for uid,name in (("R027","msgpack"),("R039","pytest"),("R009","click"),("R043","rich")):
        values.append((name,d["delete"][uid]))
    rows = [[label,60-int(label!="None"),r["direct"],r["evidence"],r["exact"],r["one"],r["two"]]
            for label,r in values]
    p.table("Example deletions, Qwen3 letters",["Removed","Sites","Exp.","Inf.","Repeat","One","Two"],
            rows,[105,64,62,61,85,67,72],density="compact",
            note="Raw counts. There are two repeat opportunities per installation. One and "
                 "Two count evidence sites. The data file gives every single deletion.")
    p.note("These variations describe the original panel. The experiment supplies the strings. "
           "They need not represent independent histories. Equalizing them "
           "cannot create within-site variation in the displayed binding.")
    return p


def selection():
    data = result("selection")
    ctrl = data["control"]["marks"]
    p = Page("caller-selection",SOFTWARE,"What changes when a caller is available?",
        "An explicit control score exists for all 60 sites. A caller test requires results "
        "from both releases. We can therefore examine selection even on packages that "
        "never returned a usable observation.",SELECTION+["results/suites.csv"])
    rows = []
    for group,label in (("all","Full study"),("attempted","Caller attempted"),
                        ("returning","Returning"),("excluded","No returning input")):
        t = ctrl[group]
        rows.append([label,t["n"],*[t["counts"][k] for k in RAW]])
    p.table("All four orders correct, by caller status",
            ["Panel","Sites","Qwen3 A/B","Qwen3 lit.","Min. A/B","Min. lit."],rows,
            [146,53,86,83,76,72],density="compact",
            note="The last two rows partition the 12 attempted packages. Returning requires "
                 "at least one usable between-release input. Min. denotes Ministral.")
    gaps = data["control"]["subsets"][L]["counts"]
    p.p(f'Across all {sum(gaps.values())} subsets of seven attempted packages, the Qwen3 '
        f'letter advantage on the control ranges from {min(map(int,gaps))} to '
        f'{max(map(int,gaps))} sites. The subset with returning calls gives a difference '
        f'of {ctrl["returning"]["counts"][Q]-ctrl["returning"]["counts"][L]}. The subset '
        'was determined by execution, so counting these subsets supplies no significance test.')
    rows = []
    full = data["proxy"]["full"]
    for key in ("keep","switch",*RAW):
        r = full["results"][key]
        label = LABELS.get(key,"Always "+key)
        rows.append([label,*[r[outcome][unit] for outcome in ("matched","intended")
                             for unit in ("inputs","suites")]])
    p.table("Would both responses to a switch request pass the release test?",
            ["Policy","Inputs","Suites","With order, inputs","With order, suites"],rows,
            [118,65,65,133,135],density="compact",rules=(2,),
            note="There are 13 inputs and seven package suites. The last two columns also "
                 "require both labelings to select the intended edit. An unusable response "
                 "fails. A suite requires every returning input to pass.")
    delete = data["proxy"]["delete"]["click"]
    a,b = (delete["results"][k]["matched"] for k in (L,"switch"))
    require(a==b,"click deletion")
    p.note(f'Without Click, Qwen3 literals and always switching both match on {a["inputs"]} '
           f'of {delete["inputs"]} inputs and {a["suites"]} of {delete["suites"]} suites. '
           'Click accounts for the apparent advantage of literals over always switching. '
           'There the literal answer kept the file despite the request to change it.')
    return p
