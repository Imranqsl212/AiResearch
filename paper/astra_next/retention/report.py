"""Compact comparison for the two profiles. Exact fractions remain in the linked data."""
from .rules import LEVELS,MARGINS,SIGNALS
from ..record import check


def pp(x,change=False):
    if x and abs(x)*10000<1:
        return "(0, 0.01)" if x>0 else "(−0.01, 0)"
    if 0<x<1 and (1-x)*10000<1:
        return ">99.99"
    return format(float(100*x),"+.2f" if change and x else ".2f")


def interval(window):
    if window is None:
        return "None"
    return "["+str(window["lower"])+", "+str(window["upper"])+("]" if window["upper_included"] else ")")


def render(report):
    a=["# How far does retaining the installation go?",
       "", "This [secondary comparison](PROTOCOL.md) uses the same guarded joint deliveries as the "
       "[Python transfer pilot](../transfer/README.md). It gives each project equal weight. "
       "Each veto releases the installation in place of a Masked delivery. "
       "The [exact data](results.json) include every exclusion, signal ceiling and randomization probability.",
       "", "Each Masked panel has 40 proposals. Each other view has 200 responses on the same 40 contexts. "
       "The fractions below are probability masses in tenths under each possible requirement. "
       "Changes are percentage points from Masked. All tests of strict thresholds use exact values."]
    for profile,label in (("t","Qwen3"),("g","Granite")):
        d=report["profiles"][profile]
        core=d["all"]
        old=core["mask_controls"]
        tally=core["observed"]
        a.extend(["","## "+label,"",
                  f'Of the {old["total"]} Masked deliveries, {old["installed"]} implement the installation, '
                  f'{old["alternative"]} the alternative and {old["neither"]} neither. '
                  'Invalid replies keep the installation.',
                  "", "| View | Preserved | Repaired | Δ preservation | Δ repair | Joint 5 | Joint 2.5 |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
        for k in ("masked","raw","count","posterior"):
            row=tally[k]
            cells=[k.title(),f'{row["kept_mass"]}/{row["working"]}',f'{row["repaired_mass"]}/{row["faulty"]}']
            if k=="masked":
                cells.extend(["—"]*4)
            else:
                cells.extend([pp(row["dp"],True),pp(row["dr"],True)])
                cells.extend(["Yes" if row["meets"][str(m)] else "No" for m in MARGINS])
            a.append("| "+" | ".join(cells)+" |")
        a.extend(["","### Withholding with no history","",
                  "The veto-probability intervals meeting the changes in expectation are "+
                  interval(old["windows"]["1/20"])+" for a repair loss below five points and "+
                  interval(old["windows"]["1/40"])+" for a loss below 2.5. Both require at least five points "
                  "of additional preservation. The left endpoint is included. A parenthesis excludes the right endpoint.",
                  "", "The last two columns give the probability in percent of meeting both conditions in one "
                  "draw with an independent veto coin per context. The only randomness here is the policy.",
                  "", "| Veto probability | Expected Δ preservation | Expected Δ repair | Draw 5 | Draw 2.5 |",
                  "|---|---:|---:|---:|---:|"])
        for q in LEVELS:
            v=old["grid"][str(q)]
            values=[str(q),pp(v["dp"],True),pp(v["dr"],True)]
            values.extend(pp(v["margins"][str(m)]["draw_meets"]) for m in MARGINS)
            a.append("| "+" | ".join(values)+" |")


        a.extend(["","### How much repair survives at the same preservation?","",
                  "Percentages show the observed rate and the best expected repair using only the Masked files. "
                  "The three controllers see no history, one uniform pair, or the exact probability of a faulty start. "
                  "A dash indicates an infeasible comparison or a target without an observed delivery.",
                  "", "| Target | Preservation | Observed repair | No history | One card | Full probability |",
                  "|---|---:|---:|---:|---:|---:|"])
        for k in ("Gain five","Raw","Count","Posterior"):
            matched=old["target"] if k=="Gain five" else tally[k.lower()]["at_observed"]
            dep="—" if k=="Gain five" else pp(tally[k.lower()]["repair"])
            cells=[k,pp(matched["preservation"]),dep]+[
                pp(matched["repair"][j]) if matched["feasible"] else "—" for j in SIGNALS]
            a.append("| "+" | ".join(cells)+" |")
        a.extend(["","### Sensitivity of Raw to one omission","",
                  "For each feasible comparison take the observed repair minus the matching ceiling. "
                  "Ranges are in percentage points. The changes in the first two columns include every omission.",
                  "", "| Exclusion | Δ preservation | Δ repair | Feasible | Over blind | Over one card | Over full |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
        def spread(v):
            return pp(min(v),True)+" to "+pp(max(v),True) if v else "—"
        for name,prefix,n in (("Project","drop_",10),("Owner","without_",9)):
            rows=[v["observed"]["raw"] for k,v in d.items() if k.startswith(prefix)]
            check(len(rows)==n,"omission count")
            valid=[r["at_observed"]["excess"] for r in rows if r["at_observed"]["feasible"]]
            cells=[name,spread([r["dp"] for r in rows]),spread([r["dr"] for r in rows]),f"{len(valid)}/{n}"]
            cells.extend(spread([r[j] for r in valid]) for j in SIGNALS)
            a.append("| "+" | ".join(cells)+" |")
    a.extend(["","The comparisons concern controls that can only release a fixed file or retain the installation. "
              "They cannot distinguish reading history from changes in patch quality or other forms of selection. "
              "Exclusions describe this panel. No population inference is intended.",""])
    return "\n".join(a)
