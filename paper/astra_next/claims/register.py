"""Traceable statements tied to exact JSON subtrees and semantic display identifiers."""
from ..record import ROOT, check, obj_hash
from ..consistency_edit.trace import read

ORDER = ("Luna_low","Luna_high","Sol_low","Sol_high")
MODELS = (("q","Coder"),("g","Granite"),("t","Qwen3"))
BASE = ROOT.parents[1]
PAST = "python3 -B -S -m paper.astra.replay"
RUN = "python3 -B -S -m paper.astra_next."
DESIGN = RUN+"replay --design"
PANEL = RUN+"replay --panel"


def pointer(obj,key):
    check(key.startswith("/"),"missing key")
    for field in key.split("/")[1:]:
        k = field.replace("~1","/").replace("~0","~")
        obj = obj[int(k)] if isinstance(obj,list) else obj[k]
    return obj


class Registry:
    def __init__(self):
        self.data = {}
        self.items = {}

    def get(self,key):
        path,section = key.split("#",1)
        if path not in self.data:
            p = ROOT/path
            check(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(BASE/"paper"),
                  "missing evidence "+path)
            self.data[path] = read(p.read_bytes())
        return pointer(self.data[path],section)

    def cite(self,key):
        path,section = key.split("#",1)
        return dict(output=(ROOT/path).resolve().relative_to(BASE).as_posix(),
                    key=section,sha256=obj_hash(self.get(key)))

    def add(self,name,claim,sample,denominator,unit,command,keys,limit,display=(),kind="measurement"):
        check(name not in self.items and name.isidentifier(), "claim name "+name)
        check(all(x.strip() for x in (claim,sample,unit,command,limit)), "incomplete claim")
        check(type(denominator) is int and denominator>0 and keys, "claim denominator "+name)
        self.items[name] = dict(id=name,claim=claim,sample=sample,denominator=denominator,
                                unit=unit,command=command,evidence=[self.cite(k) for k in keys],
                                scope=limit,display=list(display),kind=kind,
                                status="checked against local records")


def history(r):
    v1 = "../astra/audit.json#/v1"
    a = r.get(v1)
    check(a["planned"]==sum(a["statuses"].values())==2592,"V1 total")
    r.add("development",f"{a['statuses']['ok']:,} scorable responses across {a['scored_configs']} of 27 settings.",
          "V1 development screen",a["planned"],"scheduled choices",PAST,[v1],
          "Final assignment records. The legacy attempt field also counted skipped rows.")
    b = "../astra/stat.json#/"
    base = b+"planned/composition"
    c = r.get(base)
    v2 = "../astra/audit.json#/v2"
    total = r.get(v2)["statuses"]["ok"]
    check(total==3072 and c["keys"]==128 and c["histories"]==64,"V2 scope")
    exposed = c["keys"]-c["byte_identical_outside_current_execution_row"]
    check(exposed==110 and c["current_agrees"]["current10"]==0 and
          c["current_agrees"]["current90"]==exposed,"display change")
    r.add("display",f"The displayed output changed on {exposed} current endpoint pairs in each setting.",
          f"V2, {total:,} saved choices across four configurations",c["keys"],
          "paired assignments per setting",PAST,[v2,base],
          "The planned change combines a new history with a new displayed value on these rows.",
          ("pairings","effects"))
    for match,label,n in (("planned","Original pairing",128),("constant_producer","Fixed request",18),
                          ("producer_rematch","Fixed display",76)):
        refs = [b+match+"/"+k for k in ("composition","contrasts","conditional_bootstrap/overall")]
        design,scores,intervals = map(r.get,refs)
        check(design["keys"]==n,"number of contexts")
        differences = []
        for k in ORDER:
            x = scores[k]
            a1,a9,z1,z9 = x["followed"]
            d = a9-a1-z9+z1
            check(d==x["difference"] and x["n"]==n and abs(intervals[k]["estimate_pp"]-100*d/n)<1e-6,
                  "contrast "+k)
            differences.append(k.replace("_"," ")+f" {d:+d}/{n}")
        r.add(match,"Change in following under the current history minus the other change, in counts. "
              +", ".join(differences)+".",f"V2, {label.lower()}, {design['histories']} retained histories",
              n,"paired sets of four responses per setting",PAST,refs,
              "Multiply by 100 for percentage points. History resampling conditions on the selected tasks and retained assignments. Collection time varies with setting.",
              ("pairings","effects") if match=="planned" else ("pairings",))
    k = b+"outcomes/overall"
    s = r.get(k)["Sol_low"]["all"]
    check(s["repair"][1]==s["preservation"][1]==384,"outcome balance")
    r.add("historical_actions",f"Sol low repaired {s['repair'][0]} and preserved {s['preservation'][0]}.",
          "V2 menus, all assigned conditions",384,"assignments per start class",PAST,[k],
          "Both executable programs were supplied. These are selections.",("retention",))
    grid = b+"producer_rematch/movements"
    m = r.get(grid)["Luna_low"]["other"]["all"]
    r.add("two_way",f"For Luna low on the unrelated history, {m['toward']} switches favored the producer and {m['away']} opposed it.",
          "V2 rematch, fixed display",m["n"],"unrelated endpoint pairs",PAST,[grid],
          "The signed count can be small even when many individual choices change.")
    dupe = b+"duplicate_prompts/overall"
    counts = [r.get(dupe)[k] for k in ORDER]
    check(all(x["n"]==128 and x["KS"]+x["SK"]==x["disagree"] for x in counts),"repeat pairs")
    r.add("duplicate_prompts","Identical text yielded "+", ".join(str(x["disagree"]) for x in counts)
          +" disagreements in Luna low, Luna high, Sol low and Sol high respectively.",
          "V2, duplicate fair prompts",128,"pairs per setting",PAST,[dupe],
          "Two deliveries on the same text do not estimate fresh extreme-response reliability.",("stability",))
    look = "../astra/sensitivity.json#/three_columns_zero_based"
    rows = list(r.get(look).values())
    check(len(rows)==120 and all(x["follow_relevant90"]-x["follow_relevant10"]-
          x["follow_unrelated90"]+x["follow_unrelated10"]==128 for x in rows),"three columns")
    scores = [x["correct"] for x in rows]
    r.add("three_columns",f"Every triple with the display dictionary gives the 100-point contrast. Correct assignments range from {min(scores)} to {max(scores)} of 768.",
          "V2, retrospective rules",len(rows),"three-column subsets",PAST,[look,"../astra/audit.json#/lookup"],
          "A construction showing that the contrast can be attained. It does not describe the model's computations.",
          kind="construction")
    a = "anchors/results.json#/settings/Sol_low"
    hi = r.get(a+"/grid/neutral")
    x,y = [r.get(a+"/neutral/all/"+k) for k in ("invert","copy")]
    check(x["follow_current"]==y["follow_current"] and hi["contexts"]==128,"same observed change")
    r.add("partial_identification",
          f"Both completions give {x['follow_current']:+d}/128 in following. Preservation changes by {x['preserve_current']:+d} or {y['preserve_current']:+d} of 64 and repair by {x['repair_current']:+d} or {y['repair_current']:+d} of 64.",
          f"V2 Sol low, neutral anchors, {hi['missing']} missing messages",hi["contexts"],
          "current endpoint pairs",RUN+"anchors.study",[a+"/grid/neutral",a+"/neutral/all"],
          "These are constructed completions of the missing responses, holding observed choices fixed. No unrelated change is subtracted in this example.",
          ("incomplete",),kind="bounds")


def limits(r):
    b = "balanced_history/schedules.json#/"
    req = r.get(b+"requested")
    words = r.get(b+"blocks/cycle40")
    def matches(x,y):
        return sum(i==j for i,j in zip(x,y,strict=True))
    pairs = [(x,y) for x in words for y in words if matches(x,req)==4 and matches(y,req)==6]
    check(len(pairs)==400 and max(matches(x,y) for x,y in pairs)==8 and
          all(x.count("A")==5 and x.count("B")==5 for x in words+[req]),"illustration")
    r.add("sorter","Swapping two executed labels can move the probability of requiring the displayed mode from 4/10 to 6/10.",
          "Constructed sorter example",10,"equally likely cards",RUN+"balanced_history.schedules",
          [b+"requested",b+"blocks/cycle40"],"Equal prior odds and a fresh uniform draw. Neither history is a measured response.",
          ("decision",),kind="construction")
    ref = "identification/certificates.json#/schedules/quad60"
    q = r.get(ref)
    check(q["fixed"][4]["errors"]==q["adaptive"]["errors"][4]==20 and q["n"]==60,
          "four-read ceiling")
    r.add("four_reads","At most 40 decisions can match the lower-risk policy under four binary reads per row, even with adaptive choice of positions.",
          "Balanced near-tie block",q["n"],"histories",DESIGN,[ref],
          "All other input is fixed. No side counts or token-derived statistics. This limits the specified rules, not model access.",
          ("access",),kind="bound")
    keys = ["shortcuts/census.json#/"+k for k in ("avoids_blocks","contains_block")]
    cases = list(map(r.get,keys))
    check([x["strings"] for x in cases]==[72,180] and all(x["adaptive"][4]==56 for x in cases),
          "count and four reads")
    r.add("histogram","With the total count of executed A labels and four adaptive reads, the ceiling rises to 56 of 60 in every balanced layout.",
          "Exhaustive request layouts",252,"balanced request strings",DESIGN,keys,
          "The count inspects a property of the entire varying field.",("access",),kind="bound")


def empirical(r):
    screen = "screen.json#/scores"
    rows = r.get(screen)
    check(all(rows[k][v]["valid"]==16 and rows[k][v]["preserve"]==8
              for k,_ in MODELS for v in ("choice","letter-json","letter-fence","words-json","words-fence")),
          "screen coverage")
    values = [f"{name} {rows[k]['letter-fence']['repair']}/8" for k,name in MODELS]
    r.add("file_screen","Letter-specified changes delivered through a fenced function yielded "+
          ", ".join(values)+". All cells preserved all eight working starts.",
          "Second development screen",8,"faulty starts per profile and format",RUN+"replay --quick",
          [screen],"Different formats can change both wording and decoding. The cases helped select the primary profile.",
          ("screen",),kind="calibration")
    refs = ["recount_panel/results.json#/profiles/panel_"+p for p,_ in MODELS]
    results = list(map(r.get,refs))
    check(all(x["deliveries"]==x["assignments"]==3680 for x in results),"complete panel")
    r.add("panel_coverage","All three local profiles returned 3,680 responses each.",
          "Near-tie panel including controls and repeats",11040,"scheduled calls",PANEL,refs,
          "Repeated presentations within a context and across profiles share case material.")
    measures = []
    matched = []
    for (p,label),receipt in zip(MODELS,results):
        readout = "readout/panel.json#/"+p+"/views/code"
        overall = "panel.json#/"+p+"/decks/code/overall"
        a,b = r.get(readout),r.get(overall)
        check(b["valid"]==b["n"]==960 and a["agree"]==b["optimum"]==480+a["at6"]-a["at4"],
              "raw code contrast")
        check(a["expected"]==b["expected_correct_numerator"]==3840+2*a["agree"],"expected success")
        measures.append(f"{label} {a['agree']}")
        matched.extend((readout,overall))
        repeat = receipt["repeats"]["all"]
        check(repeat["both_valid"]==repeat["n"]==224 and repeat["unequal_text"]==0,"repeated string")
    r.add("raw_policy","Agreement with the lower-risk decision was "+", ".join(measures)+".",
          "Four adapters with four contexts each and 60 Raw histories",960,"choices per profile",PANEL,
          matched,"A constant choice agrees on 480. No accepted rule of reasoning is inferred from either score.",
          ("observed",))
    r.add("repetition","All repeated choices returned identical response text within each profile.",
          "Local panel, scheduled repeats",224,"pairs per profile",PANEL,[k+"/repeats/all" for k in refs],
          "These are repeated greedy requests within the same collection. They cannot guarantee future agreement.")
    m = "readout/panel.json#/t/matched/map"
    m2 = refs[-1]+"/paired/code_raw_to_map_raw"
    p,q = map(r.get,[m,m2])
    check(q["n"]==p["n"]==960 and p["up"]-p["down"]==q["delta_agree"] and
          p["up"]+p["down"]==q["disagree_both_valid"],"map accounting")
    r.add("map_changes",f"Replacing code with explicit outputs corrected {p['up']} decisions and spoiled {p['down']}.",
          "Qwen3, same contexts and active histories",p["n"],"pairs of Raw and Map choices",PANEL,
          [m,m2],"The display dictionary also changes the prompt. A small net difference can conceal opposing switches.",
          ("observed",))


def grading(r):
    base = "suite_strength/audit.json#/"
    k = base+"faults"
    f = r.get(k)
    tasks = r.get(base+"by_task")
    passed = f["joint_all"]["missed"]
    affected = sum(x["joint_all"]["missed"]>0 for x in tasks.values())
    check(len(tasks)==10 and passed==sum(x["joint_all"]["missed"] for x in tasks.values()),"fault grouping")
    r.add("survivors",f"The displayed check missed {f['shown']['missed']} faults. The joint requirements missed {passed} across {affected} functions.",
          "Authored fault controls",f["joint_all"]["tested"],"deliberately incorrect changes",
          RUN+"suite_strength.audit",[k,base+"by_task"],
          "Faults were chosen after inspecting the tests. These fractions cannot estimate model errors.",
          ("faults",),kind="control")
    base = "version_space/design.json#/"
    alias = r.get(base+"design/alias")
    check(len(alias)==2 and alias[0]["rules"]==alias[1]["rules"] and
          alias[0]["rules"]["required"]==4096 and alias[0]["rules"]["completed"]==1,"alias space")
    r.add("alias_space","Twelve boundary decisions remain free after the required tests. Two calls fix all twelve.",
          "Pydantic, both targets",45,"binary boundary decisions per target",DESIGN,[base+"design/alias"],
          "ASCII alphanumeric pairs with one class of lookahead and preserved underscores.",kind="bound")
    hp = r.get(base+"design/help")
    check(all(len(x["standalone"])==6 and len(x["completed"])==1 for x in hp) and len(hp)==2,"Click family")
    r.add("sentence_space","Six settings per target survive. Two additional calls identify each published target and three distinguish all six.",
          "Click release rules at the default length",37,"initial direct calls per target",DESIGN,
          [base+"design/help"],"The claim concerns four stopping rules, paragraph and marker flags and integer width budgets.",
          kind="bound")
    tests = r.get(base+"executions")
    older = [x for x in tests if not x["failed_extra"]]
    final = [x for x in older if all(x["new_probes"])]
    check(len(tests)==18 and all(x["tree"]==[True,True] for x in tests),"source test controls")
    r.add("release_controls",f"All passed the original checks in both checkouts, {len(older)} remained after the earlier probes and {len(final)} after all extensions.",
          "Constructed release implementations",len(tests),"distinct files",RUN+"version_space.controls",
          [base+"counts",base+"executions"],"Four intended implementations and fourteen deliberately confusable alternatives.",
          kind="control")
