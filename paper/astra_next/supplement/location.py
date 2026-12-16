"""The effect of a path decision at different levels of editing ability."""
import gzip
import json

from ..article.pilot import MODEL
from ..record import ROOT, check
from .schema import Sheet, read


def located():
    p = Sheet("find-file","engineering","Can the editor find the right file?",
              "Three short modules separate a path decision from a working change.",
              ["module_scope/README.md","module_scope/RESULTS.md","module_scope/summary.json",
               "module_scope/grades.json.gz","consistency_edit/modules.json"])
    data = read("module_scope/summary.json")["profiles"]
    p.p("Given a behavior description, choose one of the numbered paths. For each revision with a choice, reverse the list and renumber it. The ten revisions cover eight projects. Two other projects have a single file. Neither supplies a real choice. A stable path can be wrong twice.")
    rows = []
    for k, name in MODEL.items():
        a = data[k]["location"]["totals"]
        check(a["multicandidate"] == 2*a["revisions"] == 20, "locator units")
        rows.append([name, a["hits"], a["both"], a["stable"], a["trivial_hits"], a["invalid"]])
    p.table("Path hits, correct twice, same path twice, one-file controls and invalid submissions",
            ["Profile","Hit /20","Both /10","Stable /10","Control /2","Invalid /22"],rows)
    p.p("Separately, open the correct file. Eligible projects fit 6,500 bytes per module. Pydantic has 94 or 97 files, TextBlob 25 and python-slugify five. The instruction names no function. Replace one definition or keep the file. Compare with the earlier excerpt containing the intended definition. Each profile has 12 explicit changes and 12 preservation orders.")
    rows = []
    for k, name in MODEL.items():
        for key, label in (("excerpt","Excerpt"),("open","Open"),("asc","Asc"),("desc","Desc")):
            part = data[k]["results"][key]["confirmed"]
            g, s = part["guarded"], part["strict"]
            check(g["working_mass"] == g["faulty_mass"] == 120 and g["rows"] == 24, "explicit support")
            rows.append([name,label,g["valid"],part["delivery"].get("not_sent",0),
                         s["kept_mass"]//10,g["kept_mass"]//10,g["repaired_mass"]//10])
    p.table("Asc and Desc reuse Open after a correct path choice in the respective order",
            ["Profile","Given","Valid /24","Miss /24","Strict P /12","Guard P /12","Fix /12"],rows,2,[4])
    p.p("Strict counts only valid deliveries. The guard keeps the installation after a missed path or invalid reply. Either rule requires a successful change for a fix. Opening the module also changes prompt length, wording and collection time. These are repeat tasks.")
    grades = json.loads(gzip.decompress((ROOT/"module_scope/grades.json.gz").read_bytes()))
    for k in MODEL:
        cells = grades[k]
        check(len(cells) == 84 and all(not c["valid"] or c["joint"] == c["start"] for c in cells),
              "retained implementation")
    check(sum(c["finish"] == "length" for c in grades["t"]) == 19 and
          sum(c["kind"] == "keep" for c in grades["g"]) == 84, "delivery summary")
    p.call("Across all evidence conditions, Granite returned KEEP on 84/84. Qwen3 named the correct function 60 times. Of the other 24 replies, 19 reached the output limit. The guard delivered the installed behavior on all 168. No path policy could rescue a repair by choosing between these replies and the installed code.")
    return p


def resource():
    p = Sheet("path-cost","engineering","What does opening the wrong file cost?",
              "Hold the explicit order fixed and change the editor behind the locator.",
              ["open_control/DESIGN.md","open_control/FOLLOWUP.md","open_control/README.md",
               "open_control/routing.json","open_control/ranks.json"])
    p.p("After observing the answers, try changing one Boolean or radix default in each compatible function. For the displayed input, both versions must return, their values must differ and one must be the display. If the client confirms the installation, keep it. Otherwise require a unique change. Also try breaking ties in definition order or supplying the true function name.")
    p.h("Two functions take the same input")
    p.p("In TextBlob, both strip_punc and lowerstrip can turn rock-and-roll into rockandroll. The requirement preserves letter case. In a further check, swap the case of the public argument. Require both versions to swap the case of their returns. This extra test rules out lowerstrip. The new input occurred in none of the hidden calls. We selected this test after seeing the ambiguity.")
    p.p("Each row reuses the same 24 orders. A location miss is invalid. Every service preserves 12/12 working starts with fallback. P counts strict preservation. The six repair columns each have 12 opportunities. Ideal assumes every order reaching the editor succeeds.")
    data = read("open_control/routing.json")["routes"]
    rows = []
    for key, name in (("open","Correct file"),("t_asc","Qwen3 asc"),("t_desc","Qwen3 desc"),
                      ("g_asc","Granite asc"),("g_desc","Granite desc"),
                      ("paths_asc","Paths"),("source_asc","Source")):
        d = data[key]
        rows.append([name,d["perfect"]["passed_path"],d["perfect"]["strict_keep"],
                     *(d[m]["repair"] for m in ("unique","first","last","filtered","named","perfect"))])
    check(all(data[k+"_asc"] == data[k+"_desc"] for k in ("paths","source")), "order-specific pipeline")
    p.table("Reached /24. All remaining columns count successes per 12 orders",
            ["Route","Reached","P","Unique","First","Last","Case","Name","Ideal"], rows,1,[1,3,5])
    p.p("Paths and Source use the same lexical ranking in either path order. Paths reads filenames alone. Source also reads 346 files in the ten multiple-file revisions, counting repeats. Across 20 lists the target ranked first three times with Paths and 14 with Source. All three path-only hits depended on ties. Source put TextBlob second. Only one file is opened.")
    p.call("The case test recovered all four TextBlob changes only when given its module. Both locators missed it both ways. In Pydantic even a correct path could not help a tool that only changes defaults. The four python-slugify repairs reuse two changes.")
    return p


def location():
    return [located(), resource()]
