"""Two complementary checks of the display and the visible deck."""
from .model import LABELS, Q, RAW, Page, require, result

SECTION = "Display and masking"
TITLES = {"high":"Nine H","low":"One H","mask":"Masked",
          "keep":"Order to keep","change":"Order to switch"}
SOURCES = ["analysis/display.md","results/display.csv","results/display.json",
           "analysis/display.py","checks/display.py"]


def panels():
    data = result("display")
    p = Page("allocation",SECTION,"When the display matches the installation",
        "Each group of four packages received all combinations of two base releases and "
        "two displays. We paired packages with the same base within each group.",
        SOURCES+["results/installations.csv","../astra_next/binding/plan.py"])
    p.p("The 15 groups give 30 pairs. Each side contributes 60 prompts per condition across "
        "two labelings. Keep means selecting the installed value, right or wrong.")
    r = data[Q]["conditions"]
    pairs = []
    for arm,title in TITLES.items():
        d = r[arm]
        hi,lo = d["aligned"],d["different"]
        require(hi["X"]==lo["X"]==0 and d["positive"]+d["zero"]+d["negative"]==30,
                "Qwen letters complete")
        pairs.append([title,hi["K"],lo["K"],d["keep_difference"],d["positive"],d["zero"],
                      d["negative"],str(d["delete_min"])+" to "+str(d["delete_max"])])
    p.table("Qwen3 letters. Keeps and differences by allocation",
        ["Condition","Match","Differ","Gap","More","Tie","Fewer","Drop one"],pairs,
        [113,53,50,41,53,44,56,106],density="compact",rules=(3,),
        note="Gap is Match minus Differ out of 60. More, Tie and Fewer compare keeps on the "
             "matching side with the other side in each pair. Drop one gives gaps out of "
             "56 after removing one group of four.")
    rows = []
    for series in RAW:
        out = data[series]["conditions"]
        for arm in ("high","low","mask"):
            d = out[arm]
            a,b = d["aligned"],d["different"]
            rows.append([LABELS[series],TITLES[arm],a["K"],b["K"],a["X"],b["X"],
                         d["base_differences"]["old"],d["base_differences"]["new"]])
    p.table("Separating keeps, invalid responses and the two base releases",
            ["Series","Deck","K+","K−","X+","X−","Old gap","New gap"],rows,
            [120,76,40,40,40,40,80,80],left=2,rules=(3,6,9),density="compact",
            note="Plus and minus denote matching and differing displays. K counts keeps "
                 "and X invalid replies, out of 60 in each column. The two base gaps have "
                 "denominator 30 apiece and add to the overall difference in counts.")
    p.p("For letters, the keep gap equals the count following the display minus 60. The "
        "optimal rule yields a positive gap with nine H cards and a negative gap with one.")
    p.note("These are different APIs. The two decks for a single API hold the display fixed.")
    return p


def triples():
    data = result("display")
    p = Page("mask-changes",SECTION,"Which choices change when the deck is visible?",
        "Compare each visible answer with its own masked answer. Within an installation "
        "and labeling, the display stays fixed across these three prompts. Scoring one "
        "mask under both regimes creates two comparisons from one recorded choice.",
        SOURCES+["results/pairs.csv","results/summary.json"])
    rows = []
    for s in RAW:
        d = data[s]["mask"]
        counts = [d[k] for k in ("unchanged","high_only","low_only","twice","incomplete")]
        require(sum(counts)==120,"triple roster")
        rows.append([LABELS[s],*counts])
    p.table("Changes from the masked decision in 120 triples per series",
            ["Series","Neither","High only","Low only","Both","Incomplete"],rows,
            [125,73,80,76,65,97],density="normal",
            note="High has nine H cards and low has one. Both means that the two visible "
                 "choices agree with each other but differ from the mask. Incomplete means "
                 "that at least one answer fails the primary reader.")
    q = data[Q]["mask"]
    p.p(f'Of the {q["unchanged"]+q["twice"]} Qwen3 letter pairs with the same visible '
        f'reply, {q["unchanged"]} retained the masked decision on both decks. The other '
        f'{q["twice"]} changed it twice. These double changes give one gain and one loss apiece.')
    rows = []
    for s in RAW:
        d = data[s]["mask"]
        for arm in ("high","low"):
            v = d[arm]
            rows.append([LABELS[s],TITLES[arm],v["KS"],v["SK"],v["KX"]+v["SX"],v["XK"]+v["XS"],
                         v["better"],v["worse"],v["tenths"]])
    p.table("From one masked answer to a visible answer for each of 120 menus",
        ["Series","Deck","K/S","S/K","Lose","Gain","Up","Down","Net"],rows,
        [111,70,44,44,48,47,42,57,53],left=2,rules=(2,4,6),density="compact",
        note="K/S changes keep to switch and S/K the reverse. Lose and Gain count "
             "loss or recovery of a valid answer. Up and Down count increases and "
             "decreases in expected agreement with the request. Net sums these changes in tenths.")
    p.p("A more likely action earns nine tenths, the opposite choice one tenth and an "
        "invalid answer zero. To get the visible minus masked difference in probability, "
        "add the two Net entries for a series and divide by 2,400.")
    p.note(f'For Qwen3 letters, {q["better"]} improvements and {q["worse"]} losses give '
           f'{q["tenths"]} tenths overall. The changes describe the saved replies. They '
           "do not identify which feature of the prompt triggered a change.")
    return p


def pages():
    return [panels(),triples()]
