"""Semantic identifiers, captions and exact input cells for the article."""
from collections import Counter
import json
from pathlib import Path

from ..record import ROOT,check
from ...astra.tables import S,NAMES,LABELS

DIR = Path(__file__).resolve().parent
FIGURES = {
    "decision": (True, "The same sorter and the same true display. Each history lists one use of each card by the active runner. A dark square is a match to the request above it. Only two letters change places. The preferred program reverses under equal prior odds, a fresh uniform draw and equal costs. This is a constructed illustration."),
    "effects": (True, "Original V2 change in following the producer by task and requested configuration. Each estimate uses 32 sets from 16 histories. Lines show conditional 95% percentile intervals from the paired history resampling. A line can collapse onto the point. The displayed value can change in this analysis."),
    "handoff": (True, "Binding orders on ten Python projects. Squares show Edit deliveries. Given only that reply and fixed context, even a perfect implementer cannot cross the diagonal. The tool uses One (circles) or the client letter (triangles). Compared with the Edit limit, One plus the tool gains on U04–U07 for Qwen3 and U03, U08 and U09 for Granite. Qwen3 loses on U10. All other comparisons tie. Post hoc counts."),
    "faults": (False, "Number of deliberately faulty functions still accepted as successive checks are added. The 100 edits were designed with access to the original tests. The last two layers catch 25 and two further faults respectively.")
}
EQUATIONS = {
    "posterior": r"\Pr(T=A\mid Z=A)=\frac{p q}{p q+(1-p)(1-q)}.",
    "edit": r"L_{\rm keep}-L_{\rm edit}=(1-w)(M d-k)-w[G(1-u)+k].",
    "query": r"L_{\rm ask}=c+(1-a)R_{\rm silent}+aR_{\rm reply}.",
    "contrast": r"D=100\,\overline{(Y_{C9}-Y_{C1})-(Y_{O9}-Y_{O1})}.",
    "success": r"E=\frac{\sum_i (w_i K_i+(1-w_i)R_i)}{n}.",
    "information": r"V=a w(1-w)[M d+G(1-u)]-c.",
}


def load(path):
    return json.loads((ROOT/path).read_bytes())


def pp(x):
    return f"{x:+.1f}" if x else "0.0"


def interval(item):
    lo,hi = item['ci95_pp']
    return f"{pp(item['estimate_pp'])} [{pp(lo)}, {pp(hi)}]"


def table(caption,rows,source,*,wide=False,pad=3.8,left=1,separators=()):
    data = [list(map(str,row)) for row in rows]
    check(len(data)>1 and all(len(row)==len(data[0]) for row in data),"bad table "+caption)
    return dict(caption=caption,rows=data,source=source,wide=wide,pad=pad,left=left,separators=list(separators))


def old():
    rows = [["Setting","Pairing","Sets","C1","C9","O1","O9","D in points [95% interval]"]]
    for (k,tag) in zip(NAMES,LABELS):
        for kind,label in (("planned","Same request"),("constant_producer","Same request and display"),
                           ("producer_rematch","Same display")):
            c = S[kind]["contrasts"][k]
            b = S[kind]['conditional_bootstrap']['overall'][k]
            a,u,v,w = c['followed']
            check(abs(b['estimate_pp']-100*(u-a-w+v)/c['n'])<1e-6,"wrong contrast")
            rows.append([tag,label,c["n"],*c["followed"],interval(b)])
    return table("V2 producer selections per indicated set count. Only the first pairing was planned. Intervals condition on interface and assignment pattern. For the 18 sets from nine histories, conditioning on interface alone gives [−11.1, +44.4] for Luna low and [+72.2, +127.8] for Luna high.",rows,"../astra/stat.json",wide=True,left=2,pad=6.8,separators=(4,7,10))


def screen():
    tab = load('screen.json')['scores']
    rows = [["User request","Delivery","Coder","Granite","Qwen3"]]
    for tag,inst,delivery in (("choice","Letter","Choice"),("letter-json","Letter","JSON"),
                              ("letter-fence","Letter","Fenced"),("words-json","Words","JSON"),("words-fence","Words","Fenced")):
        items = [tab[k][tag] for k in ("q","g","t")]
        check(all(r["n"]==r["valid"]==16 and r["preserve"]==8 for r in items),"screen denominators")
        rows.append([inst,delivery,*[str(r["repair"])+"/8" for r in items]])
    return table("Repairs among eight faulty starts per cell in the second development screen. Every cell also preserved all eight working starts.",rows,"screen.json",left=2,pad=3.1)


def history():
    rows = [["Context","Queries","1","2","3","4","5","6"]]
    data = load("identification/certificates.json")["schedules"]["quad60"]
    h = load("shortcuts/census.json")
    for label,kind in (("No count","fixed"),("No count","adaptive")):
        array = [r["errors"] for r in data["fixed"]] if kind=="fixed" else data["adaptive"]["errors"]
        rows.append([label,kind,*[60-e for e in array[1:7]]])
    for key,label in (("contains_block","Count, 180"),("avoids_blocks","Count, 72")):
        for kind in ("fixed","adaptive"):
            rows.append([label,kind,*h[key][kind][1:],60])
    return table("Most correct decisions per 60 histories. A count gives the number of executed A labels. The two counts of request strings partition all 252 balanced strings.",rows,["identification/certificates.json","shortcuts/census.json"],pad=3.0,left=2,separators=(3,))


def stability():
    rows = [["Setting","K/K","K/S","S/K","S/S","Differ","Expected"]]
    for k,tag in zip(NAMES,LABELS):
        r = S["duplicate_prompts"]["overall"][k]
        check(r["KS"]+r["SK"]==r["disagree"] and r["n"]==128,"transition count")
        rows.append([tag,*[r[f] for f in ("KK","KS","SK","SS","disagree")],f"{r['expected_independent_n']:.2f}"])
    return table("V2 transitions on 128 pairs of identical prompts per setting. K keeps the installation and S switches it. The last column gives expected disagreements for independent pairing at the observed margins.",rows,"../astra/stat.json",pad=2.45)


def incomplete():
    a = load("anchors/results.json")["settings"]
    rows = [["Setting","52 gaps","110 gaps","Preserve","Repair"]]
    def pair(lo, hi):
        return f"[{lo}, {hi}]".replace("-", "−")
    for k,tag in zip(NAMES,LABELS):
        d = a[k]
        z = d["neutral"]["all"]
        coverage = [pair(*d["sensitivity"][j]["follow"]) for j in (0,58)]
        x,y = z["invert"], z["copy"]
        check(x["follow"] == y["follow"] and x["correct"]-y["correct"] == 52,"anchor examples")
        moves = [f'{x[field]:+d} / {y[field]:+d}'.replace("-", "−")
                 for field in ("preserve_current","repair_current")]
        rows.append([tag,*coverage,*moves])
    return table("Holding each neutral display fixed. Brackets give sharp bounds on the producer contrast in counts per 128 slots. The last two columns give changes from C1 to C9 per 64 starts of each type, inverting / copying on the 52 unseen texts.",rows,"anchors/results.json",pad=2.2)


def observed():
    summary = load("readout/panel.json")
    rows = [["Model","Raw","Map","Flags","Up","Down","Flat"]]
    for k, model in (("q","Coder"),("g","Granite"),("t","Qwen3")):
        scores = summary[k]["views"]
        moves = summary[k]["matched"]["map"]
        a,b,c = [scores[x]["agree"] for x in ("code","map","flags")]
        check(moves["n"] == 960 and a + moves["up"] - moves["down"] == b, "map shifts")
        rows.append([model, a,b,c,moves["up"],moves["down"],scores["code"]["constant"]])
    return table("Decisions agreeing with the lower-risk program out of 960 per presentation. Raw shows code and logs. Map replaces code with outputs. Flags gives match indicators with code. Up and Down count decisions corrected and spoiled by substituting Map for Raw. Flat counts contexts with one unchanged Raw decision across 60 histories, out of 16.",rows,"readout/panel.json",pad=2.6)


def delivered():
    from .pilot import summary
    cells, _ = summary(load("transfer/results.json"))
    return table("Outcomes on ten projects. P and R give percent preserved and repaired per 20 expected starts of each type for Masked and per 100 for Raw. Gains are Raw minus Masked in points. E is expected percent correct over 200 replies for each evidence format. Post gives both request probabilities. Told gives successes out of 40 binding requests per start type. All rows include delivery failures under the guard.",cells,"transfer/results.json",wide=True,pad=2.1,left=2,separators=(4,))


def fees():
    from .pilot import MODEL
    path = "fee_value/results.json"
    data = load(path)["profiles"]
    rows = [["Model","Switch","Keep","Repair","Fee","Net"]]
    for k, profile in MODEL.items():
        for arm, label in (("selection","Ideal"),("implementation","Files")):
            section = data[k]["standard"][arm]
            a, b = (section["results"][m] for m in ("observed","matched"))
            n = section["n"]
            check(n == 200 and a["orders"] == b["orders"] and b["fee"] == 0,
                  "order rate or price drift")
            keep, repair = (a[m]-b[m] for m in ("kept","repaired"))
            net = keep + repair - a["fee"]
            check(net == b["loss"] - a["loss"] == -b["saved"], "fee identity")
            amounts = (keep, repair, a["fee"], net)
            check(all((x*100) % n == 0 for x in amounts), "fee table rounding")
            rows.append([profile, label, *(format(x/(10*n),".3f") for x in amounts[:-1]),
                         format(net/(10*n),"+.3f")])
    return table("Value of questions in Standard, in expected points per decision over 200 situations. "
                 "Keep and Repair give gains over independent orders at the same switch probability. "
                 "Net subtracts all fees, including three log queries for Granite. Errors cost 100. "
                 "Post hoc analysis.", rows, path, pad=2, left=2, separators=(3,))


def binding_table():
    from .bindings import rows
    return table("Release defaults in 60 Python distributions. Keep and Change count successes per 120 explicit orders of each type. All four requires both orders under both labelings. Identical counts exact reply matches per 120 opposite pairs. Reversal requires both optimal implicit choices under both labelings. Gain compares expected Raw and Masked accuracy in percentage points with a project bootstrap interval.",
                 rows(), "binding/results.json",wide=True,pad=3,left=2,separators=(3,))


def tables():
    return {"pairings":old(),"screen":screen(),"access":history(),"stability":stability(),
            "observed":observed(),"incomplete":incomplete(),"delivered":delivered(),"fees":fees(),"bindings":binding_table()}
