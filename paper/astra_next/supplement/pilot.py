"""Exact denominators and cross-checks for the two Python editing series."""
from fractions import Fraction as F
from .schema import read, Sheet
from ..record import check
from ..article.pilot import summary, UNITS, PROJECTS, MODEL

STYLES = {"masked":"Masked","raw":"Raw","count":"Count","posterior":"Posterior","confirmed":"Told"}


def point(x):
    return f"{x*100:+.2f}".replace("-","−") if x else "0.00"


def rate(n,d):
    return f"{100*n/d:.1f}"


def contrast(y):
    return [point(y[k]) for k in ("preservation","repair","success")]


def outcomes(records):
    _,projects = summary(records)
    profiles = records["by_profile"]
    def block(k,mode="edit"):
        return profiles[k]["interfaces"][mode]
    p = Sheet("primary-pilot","engineering","What happens to every file request?",
              "Each model receives 720 editing assignments, including 80 with a binding request. We count the mass of each target in tenths of an expected assignment.",
              ["transfer/README.md","transfer/results.json","transfer/score.py","central/README.md"])
    p.p("Each history admits two possible requirements. Before receiving a binding request, each target contributes its probability under the stated runner. At five agreements the two targets contribute five tenths apiece. The displayed value fixes the producer in these cases.")
    rows = []
    for k,model in MODEL.items():
        m = block(k)
        for tag,name in STYLES.items():
            a = m["guarded"][tag]
            b = m["strict"][tag]
            n = a["rows"]
            pw,pr = a["kept_mass"],a["repaired_mass"]
            check(pw + a["unsatisfied_working_mass"] == 5*n == a["faulty_mass"], "total targets")
            check(pw-b["kept_mass"] == a["invalid_working_mass"] and pr==b["repaired_mass"],
                  "guard charges")
            rows.append([model,name,n,5*n,pw,5*n-pw,pr,b["kept_mass"],rate(pw+pr,10*n)])
    p.table("Edit deliveries. N counts calls. D gives the denominator for each of P, lost, R and strict P.",
            ["Model","Evidence","N","D","P","Lost","R","Strict P","E %"],rows,left=2,groups=[6])
    p.p("P is working mass preserved. Lost includes every working start that fails the requested behavior. R is faulty mass repaired. E divides P + R by 2D. Strict P denies all credit on invalid deliveries. Repair is the same with either rule. The two known targets in Told each have 40 actual calls per model.")
    p.h("The comparison fixed before the pilot")
    rows = []
    for k,model in MODEL.items():
        for rule in ("guarded","strict"):
            a,b = [block(k)[rule][v] for v in ("raw","masked")]
            diff = [a[j] - 5*b[j] for j in ("kept_mass","repaired_mass")]
            test = lambda loss: "Yes" if diff[0]>=50 and diff[1]>-10*loss else "No"
            rows.append([model,rule.title(),*[point(x/1000) for x in diff],
                         point(sum(diff)/2000),test(5),test(2.5)])
    p.table("Raw minus Masked in points. Each joint gate needs P gain ≥ 5 and R gain above the stated margin.",
            ["Model","Delivery","P","R","E","Joint (−5)","Joint (−2.5)"],rows,left=2,groups=[3])
    p.call("Read guarded Qwen3 first. The alternate model, strict scoring and the narrower repair tolerance are diagnostic. The gates describe this observed set of ten projects.")
    yield p

    p = Sheet("delivered-status","engineering","Which answers delivered a behavior?",
              "A reply that cannot be admitted retains the installation under the guard. An admitted file that fails both contracts stays a failure.",
              ["transfer/grade.py","transfer/results.json","recount_transfer/README.md","consistency_edit/README.md"])
    rows = []
    for k,model in MODEL.items():
        m = block(k)
        for tag,name in STYLES.items():
            a = m["guarded"][tag]
            n,ok = a["rows"],a["valid"]
            changed = a["edited"]
            keep = a["formal_keep"]
            same = a["unchanged"]-keep
            s = a["retained"]-(n-ok)-keep-same
            d = a["identified"]-a["retained"]
            miss = n-a["identified"]
            check(min(n-ok,keep,same,s,d,miss)>=0 and keep+same+changed==ok and s+d+miss==changed,
                  "inventory of Edit submissions")
            rows.append([model,name,n,n-ok,keep,same,s,d,miss])
        check(sum(x[2] for x in rows if x[0]==model)==720,"editing denominator")
    p.table("Counts per assignment. The last three columns distinguish the changed files.",
            ["Model","Evidence","N","Invalid","KEEP","Same","Old","Other","Neither"],
            rows,left=2,groups=[6])
    p.p("A replacement identical to the installation is Same. Old means a changed file satisfying the installed contract. Other satisfies the opposite one. A file in Neither fails both contracts. These are test outcomes. A model may have tried to deliver something different.")
    p.h("Where did the replies stop?")
    rows = []
    for k,model in MODEL.items():
        s = block(k)["status"]
        values = [s.get(kind,0) for kind in ("invalid","rejected","keep","same","change")]
        check(sum(values)==720, "unknown status")
        rows.append([model,*values,profiles[k]["usage"]["edit"]["lengths"]])
    p.table("All 720 per model. Hitting the generation cap is also shown and can overlap the other counts.",
            ["Model","Unparsed","Denied","KEEP","Same","Changed","At cap"],rows)
    p.p("Unparsed includes replies without an acceptable answer format. Denied includes proposed changes outside the permitted function replacement. An invalid answer belongs to one of these two categories.")
    p.call("KEEP is a direct instruction. A delivery that preserves installed behavior can also be a fallback, a copy or a change. The grouped counts should not be interpreted as stated preferences.")
    yield p

    p = Sheet("producer-follow","engineering","Does the file follow the display?",
              "A producer match in a menu means choosing the producer. A match in Edit means delivering its behavior. Every denominator includes all assigned prompts.",
              ["transfer/README.md","transfer/results.json","paired/README.md"])
    rows = []
    for k,model in MODEL.items():
        for mode in ("pair","one","edit"):
            a = block(k,mode)
            for tag in ("raw","count","posterior"):
                y = a["rates"][tag]
                follow = [y[str(i)]["follow"] for i in (1,4,5,6,9)]
                diff = [follow[j]-follow[i] for i,j in ((0,4),(1,3))]
                check(all(d==a["paired"][tag][pair]["net_follow"]
                          for d,pair in zip(diff,("1_9","4_6"))),"matched producer changes")
                check(all(r["rows"]==40 for r in y.values()),"unpaired counts")
                rows.append([model,mode.title(),STYLES[tag],*follow,
                             *[(f"{d:+d}" if d else "0").replace("-","−") for d in diff]])
    p.table("Follows per 40 at each match count. The last two columns are net changes per 40 pairs.",
            ["Model","Reply","Evidence","1","4","5","6","9","9 − 1","6 − 4"],rows,
            left=3,groups=range(4,19,3),compact=True)
    p.p("Pair shows both programs. One and Edit show only the installation. In every condition the displayed value stays fixed across match counts within a pair. The same execution can mean keeping in one pair and changing in another.")
    p.h("Read the contrasts within rows")
    p.p("The interval from one to nine matches changes eight internal positions. Four to six changes two. The outside positions and the histogram of the executed labels are fixed within each comparison. Count adds the number of matches and Posterior adds the corresponding request probabilities.")
    p.call("A greater tendency to match the producer at high rates is consistent with the runner rule. It does not by itself show that either program was read.")
    yield p

    p = Sheet("project-weights","engineering","Which projects carry the comparison?",
              "The paired observations belong to ten repositories from nine owners. An owner contributes both projects or neither when that owner is left out.",
              ["transfer/results.json","upstream/provenance.json","sensitivity/README.md",
               "sensitivity/RESAMPLING.md"])
    rows = []
    for i,(label,uid) in enumerate(zip(PROJECTS,UNITS)):
        cells = []
        for k in MODEL:
            x = block(k)["by_project"][uid]
            for v,d in (("masked",20),("raw",100)):
                item = x[v]
                check(item["working_mass"]==item["faulty_mass"]==d,"project denominators")
                cells.append(f'{item["kept_mass"]}/{item["repaired_mass"]}')
            check(tuple(F(x["raw"][field]-5*x["masked"][field],1) for field in
                        ("kept_mass","repaired_mass"))==projects[k][i],"plotted pair")
        rows.append([uid,label,*cells])
    p.table("Working and faulty successes in tenths, P / R. Denominators per endpoint are 20 for M and 100 for Raw.",
            ["ID","Project","Qwen3 M","Qwen3 Raw","Granite M","Granite Raw"],rows,left=2,groups=[3])
    p.p("Each project contributes 20 Raw calls and four Masked controls per model. M denotes Masked. The first two cases compare real releases. The other eight alter an option default. Click and Jinja share the same owner.")
    rows = []
    for label,tag in (("Ten projects",None),("Nine owners","equal_organization"),
                      ("Two releases","historical"),("Eight defaults","alternate_default")):
        cells=[]
        for k in MODEL:
            m = block(k)
            a = m["sensitivity"][tag] if tag else m["raw_minus_masked"]
            cells.extend(contrast(a)[:2])
        rows.append([label,*cells])
    for label,tag,n in (("One project out","leave_project_out",10),("One owner out","leave_organization_out",9)):
        cells = []
        for k in MODEL:
            drops = block(k)["sensitivity"][tag]
            check(len(drops)==n,"deletion count")
            for field in ("preservation","repair"):
                z = [d[field] for d in drops.values()]
                cells.append(point(min(z))+" to "+point(max(z)))
        rows.append([label,*cells])
    p.table("Raw minus Masked in points. Final rows give the ranges across all single omissions.",
            ["Weight","Qwen3 P","Qwen3 R","Granite P","Granite R"],rows,groups=[5],compact=True)
    p.call("An owner average gives half of one owner’s weight to each of the two shared projects. The single omissions give a sensitivity check within this particular set.")
    yield p


def pilot():
    yield from outcomes(read("transfer/results.json"))
