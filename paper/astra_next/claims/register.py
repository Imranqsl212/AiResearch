"""Traceable statements tied to exact JSON subtrees and semantic display identifiers."""
import gzip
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
            raw = p.read_bytes()
            self.data[path] = read(gzip.decompress(raw) if p.suffix==".gz" else raw)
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
          "Both executable programs were supplied. These are selections.")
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
          [b+"requested",b+"blocks/cycle40"],"Equal prior odds and a fresh uniform draw. These rows also occur in the 40-row diagnostic. The sorter illustrates the decision rule without measuring a model on this example.",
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


def tools(r):
    src = "lineage/report.json#/"
    sizes = r.get(src+"sizes")
    projects = r.get(src+"projects")
    check(sizes["unordered_programs"]==[64,64] and sizes["files"]==[128,125] and
          len(projects)==29 and sizes["arguments"]==[1140,1095],"reference overlap")
    r.add("tasks","The corpus has 29 project roots. All 64 program pairs are distinct. Of 128 single programs, 125 are byte-distinct.",
          "Adapters and upstream tasks",64,"task pairs",RUN+"lineage.verify",
          [src+"sizes",src+"projects",src+"common_github_owners"],
          "Six adapters repeat the earlier pilot. Mirror and fork metadata do not prove independence.",kind="inventory")
    src = "mechanical/controls.json#/"
    data = r.get(src+"rows")
    directions = [v for v in data if v["option"] is not None]
    check(len(directions)==16 and len(data)==20,"directions")
    literal = sum(v["literal"]["joint"]==1-v["start"] for v in directions)
    named = sum(v["alternatives"][v["option"]]["joint"]==1-v["start"] for v in directions)
    check(literal==15 and named==16,"automatic toggles")
    r.add("automatic",f"A single token changed the default successfully in {literal} directions. Preserving recursive bindings achieved {named}.",
          "Eight default-setting tasks, both directions",len(directions),"directional edits",
          RUN+"mechanical.control",[src+"rows",src+"executions"],
          "The parameter is supplied. These are constructed controls on the same projects used to design the intervention.",
          kind="control")
    key = src+"summary/options_diagnostic"
    a = r.get(key)
    check(a["one"]["accepted"]==a["one"]["repaired"]==508 and a["one"]["cases"]==548 and
          a["one"]["ambiguous"]==40 and a["first"]["unidentified"]==24 and a["last"]["unidentified"]==16,
          "visible ambiguity")
    r.add("arguments","The visible-output filter admitted one correct change in 508 scenarios and two candidates in 40.",
          "137 distinguishing option calls crossed with two starts and two display producers",
          548,"switch scenarios",RUN+"mechanical.control",[key,src+"rows"],
          "The rule ignores language that may disambiguate the candidates. The inputs also contribute to grading.",
          kind="control")
    src = "option_census/summary.json#/frames/"
    c = r.get(src+"primary")
    p = c["public"]["preserve"]
    check(c["public"]["denominator"]==861 and p["one"]==60 and p["multiple"]==19
          and p["any"]==79 and p["boolean_proposals"]==108 and p["integer_proposals"]==0 and
          c["public_boolean"]["denominator"]==125 and c["public_boolean"]["preserve"]["any"]==79
          and r.get(src+"alternate/public")["denominator"]==863 and
          r.get(src+"alternate/public")["preserve"]["any"]==79,"other functions")
    r.add("census","The tool can propose a change for 79 of 861 other public-looking functions in the ten packages.",
          "Direct definitions after excluding the ten selected names, private names and paths, and overloads",
          861,"function definitions",RUN+"option_census.census",
          [src+"primary",src+"alternate"],
          "A static check of the selected packages with no optional arguments supplied. No client need or repair outcome is observed.",
          kind="control")
    src = "doc_examples/report.json#/summary/"
    d = r.get(src+"all")
    check(d["coverage"]["directions"]==16 and d["coverage"]["no_calls_or_default_claim"]==6 and
          d["preserve_recursive_argument"]["directions_flagged"]==8,"documentation controls")
    r.add("stale","After preserving recursion, eight directions retain a wrong example or an explicit claim about the previous default.",
          "Docstrings in the two starting functions for each option task",16,"directions",
          RUN+"doc_examples",[src+"upstream",src+"counterfactual",src+"all"],
          "Six directions lack both kinds of documentation. One input per side required resolving a named helper.",
          kind="control")
    src = "compat_tree/bindings.json#/summary/"
    points = r.get(src+"by_revision")
    check(len(points)==8 and sum(v["different"]>0 for v in points.values())==6 and
          sum(v["different"] for v in points.values())==9,"legacy requirements")
    r.add("legacy","In six installations a selected upstream check fails with the other published function.",
          "Four additional release pairs",len(points),"installations",RUN+"compat_tree.suite",
          [src+"counts",src+"by_revision"],
          "Only the selected historical tests were run. Both functions come from published releases.",kind="control")
    src = "eight_audit/certificate.json#/"
    values = r.get(src+"independent")
    check(sum(s.startswith("base ") for s in values)==17 and
          sum(int(s.split()[1]) for s in values if s[0].isdigit())==373241939,"eight position census")
    r.add("fixed_eight","Twenty-four histories suffice to force one error from any fixed eight-position classifier. No set of 23 suffices.",
          "Four or six ones, every other field fixed",420,"possible histories",DESIGN,
          [src+"independent",src+"plain",src+"sha256"],
          "Use the exhaustive target for the lower bound. Standard replay checks only the witness and terminal cases.",
          kind="bound")
    src = "depth_lab/compact.json#/"
    a,b = (r.get(src+k) for k in ("small-5","even-5"))
    check((a["low"],a["high"],b["low"],b["high"])==(6,13,10,10) and
          all(x["adaptive_sole"]==x["size"] and x["adaptive"][5:7]==[1,0] for x in (a,b)),
          "five-query witnesses")
    r.add("adaptive_five","The smallest test forcing an adaptive five-read tree to make at least one error has 19 histories. With equally many histories of both classes it takes 20.",
          "Ten positions with exactly four or six matches and constant side information",420,"possible histories",DESIGN,
          [src+"small-5",src+"even-5"],
          "Single deterministic tree and a hard query cap. The minimum uses two finite verifiers plus shared restrictions in the written proofs.",
          kind="bound")
    src = "challenge/supports.json#/"
    a = r.get(src+"adaptive")
    check(a["low"]==a["high"]==49 and a["adaptive_sole"]==98 and a["adaptive"][8:10]==[1,0]
          and max(r.get(src+"largest_97"))==1699 and r.get(src+"full")["adaptive"][8]==70,
          "adaptive eight position census")
    r.add("adaptive_eight","The smallest test forcing one error from an adaptive eight-read tree has 98 histories. Every history in the construction can be its sole error.",
          "Ten bits with weight four or six and fixed side information",420,"possible histories",DESIGN,
          [src+"adaptive",src+"largest_97",src+"full"],
          "A hard limit per path and one tree across the set. The lower bound uses two computer-assisted verifiers with shared reductions.",
          kind="bound")
    src = "challenge/bounds.json#/by_even_depth/8"
    a = r.get(src)
    from fractions import Fraction as F
    check((a["n"],a["k"],a["s"])==(57,4,4) and F(a["predecessor"]["upper"])<F(4,5)
          and F(a["null"]["reject"])<=F(1,40) and F(a["alternative"]["reject"])>=F(4,5),
          "private question horizon")
    r.add("private","Fifty-seven private questions suffice to separate an eight-read strategy from at least 95% conditional agreement, with size at most .025 and power at least .80.",
          "Fresh independent uniform histories, with replacement, in one fixed context",57,"maximum trials",RUN+"challenge",
          [src,"challenge/supports.json#/full"],
          "Planning calculation only. Binary scores, one prespecified test, conditional assumptions after every past. The comparison reader can change across trials.",
          kind="bound")
    s="pivots/old.json#/"
    m="pivots/menu.json#/"
    p=r.get(m+"priors")
    check(r.get(s+"total")==dict(rows=480,correct=460,contexts=120,perfect=110) and
          r.get(s+"ceiling")==460 and len(r.get(s+"mixed"))==4 and p["distinct"]==480
          and p["perfect"]==120 and p["correct"]==480,"prior menu")
    r.add("prior_menu","Eight non-execution fields permit 460 correct decisions and 110 perfect quartets. A batch reader of unlabeled questions with contract length can get all 480.",
          "Earlier prior, price and source assignments per profile",480,"questions",DESIGN,
          [s+"total",s+"mixed",s+"ceiling",m+"priors"],
          "Constructed after inspecting the designs. Each model receives one question at a time. The batch reader knows the whole menu.",
          kind="bound")
    paths=["pivots/length_effect.json#/"+k+"/bounds" for k in "gt"]
    b=r.get(m+"pivot")
    check(b["ceiling"]==b["correct"]==720 and b["perfect"]==0 and b["groups"]==60 and all(
          [r.get(key)[u]["total"]["read_2"] for u in ("none","plain","byte","byte+plain")]==
          [720,816,912,912] for key in paths),"crossed menu")
    r.add("crossed_menu","With two adaptive factor reads the ceiling is 720 correct. Free calibrated user-message length raises it to 816 in tokens and 912 in bytes.",
          "Two labelings of sixty project and parameter combinations per profile",960,"questions",DESIGN,
          [m+"pivot",*paths],
          "Question design only. The hypothetical reader gets a separate calibration in every cube. Token counts use pinned user-message vectors without chat wrappers.",
          kind="bound")
    fixed="depth_lab/fixed.json#/"
    adaptive="depth_lab/compact.json#/"
    certificate="fixed_short/certificate.json#/"
    controls=[]
    for prefix,kind,sizes in (
            (fixed,"fixed-",[3,4,5,6,9,12,16,24]),(fixed,"fixedbalanced-",[4,4,6,6,10,12,16,24]),
            (adaptive,"small-",[3,4,7,10,19,30,50,98]),(adaptive,"even-",[4,6,8,10,20,30,50,98])):
        for d,n in enumerate(sizes,1):
            key=prefix+kind+str(d)
            row=r.get(key)
            objective="fixed" if prefix==fixed else "adaptive"
            check(row["size"]==row[objective+"_sole"]==n and row[objective][d:d+2]==[1,0],
                  "one-error witness "+key)
            check(not row["balanced"] or row["low"]==row["high"],"balanced witness")
            if d in (6,7):
                controls.append(key)
    check(r.get(fixed+"fixed-7")["adaptive"][:5]==[8,6,4,2,0] and
          any(x.startswith("7 7 9 12096279 ") for x in r.get(certificate+"plain")),"projection enumeration")
    r.add("read_gap","At six reads the smallest tests forcing an error have 12 histories for a fixed projection and 30 for an adaptive tree. At seven the minima are 16 and 50. Four adaptive reads solve the 16-row example.",
          "Four or six matches among ten positions and constant side information",420,"possible histories",DESIGN,
          [*controls,certificate+"sha256",certificate+"plain",certificate+"orbits_sha256"],
          "The proof uses written reductions and finite searches. Run the exhaustive target for native enumeration. Each budget restricts a common deterministic rule.",
          kind="bound")
    x="shortcuts/menus.json#/"
    cell=r.get(x+"transfer")
    check(cell["rows"]==40 and cell["shared"]==[0,100] and cell["combined"]==[5,110]
          and cell["error"]["adaptive"][:4]==[20,5,2,0] and cell["error"]["fixed"][:6]==[20,5,4,2,1,0],
          "shared transfer gate")
    r.add("raw_layout","With a known producer, one three-read tree chooses the lower-loss mode on 40/40 non-tie cells. Omitting each project from fitting gives 35/40.",
          "Fixed active histories of the Python plans",40,"project and rate combinations",RUN+"shortcuts.menus",
          [x+"transfer"],"Fitted after inspecting layouts. Assumes a perfect executor and gives no evidence of the procedure used by any model.",kind="control")
    cell=r.get(x+"clarification")
    panel=cell["per_profile"]
    check(cell["decisions_checked"]==2000 and panel["ask_gate"]["fixed"]==[[3,8,9]] and
          [(panel["open"][k]["correct"],panel["open"][k]["mean_loss"]) for k in ("always","fixed")]
          ==[(120,"30"),(160,"38")] and cell["uniform"][3][0]=="25/28","Open layout")
    r.add("ask_agreement","Without a producer cue, increasing optimal-action hits from 120 to 160 raises the lowest mean loss from 30 to 38.",
          "Open questions per profile, equally weighted producer pairs",200,"decisions",RUN+"shortcuts.menus",
          [x+"clarification"],"A comparison of scripted policies. The actual action shuffle can provide an additional cue.",kind="bound")
    x="retention/controls.json#/"
    service=r.get(x+"policies/all/one")
    check(service["raw_uniform"]["success"]=="301/500" and service["raw_uniform"]["preservation"]=="727/1000"
          and service["contrasts"]["masked_follow"]["dr"]==service["contrasts"]["masked_follow"]["dp"]=="51/500",
          "uniform card control")
    r.add("uniform_card","Sampling one active pair and releasing only an unambiguous change improves preservation and repair by 10.2 points each against Masked following.",
          "Ten projects, 200 Raw and 40 Masked assignments per profile",10,"projects",RUN+"retention.study",
          [x+"policies/all/one",x+"policies/release/one",x+"policies/option/one"],
          "Scripted expectation. Independent reader and client draws. The automatic executor declines on two releases and was designed with access to these tasks.",kind="control")
    check(r.get(x+"synthetic/example/grid/1~12/margins/1~120/draw_meets")=="3/16","veto example")
    r.add("veto_only","A blind half-probability veto can meet both change criteria in expectation while meeting them with probability 3/16 in one panel.",
          "Hypothetical 36 installed, 3 alternative and 1 neither",40,"initial deliveries",RUN+"retention.study",
          [x+"synthetic/example"],"One independent coin per equally weighted context. This example uses no model replies.",kind="control")
    x="observability/counts.json#/groups/all"
    obs=r.get(x)
    check(obs["counts"]==dict(display=[0,64],ordinary=[295,784],keywords=[75,84])
          and obs["tasks_with_shared"]==59 and obs["unit"]["task"]["free_identity_gain"]=="19351/268800",
          "observable input inventory")
    r.add("shared_display","The two references agree on 295 of 784 additional calls without keywords. Each of the 64 designated displays separates its pair.",
          "Additional no-keyword calls from the 64 pairs",784,"task and input combinations",
          RUN+"observability.study",[x,"observability/counts.json#/tasks"],
          "Selected reference calls. Some use identical inputs across tasks. No operational frequency or model success claim.",kind="inventory")
    r.add("id_value","Across five rates a free producer label raises expected optimal accuracy by 19,351/268,800, about 7.2 percentage points.",
          "Equally weighted tasks with a random additional input, five match rates",64,"pairs",
          RUN+"observability.study",[x+"/unit","observability/counts.json#/rates"],
          "Assumes known return maps, equal priors, symmetric errors, no question option and inputs independent of the runner and request.",kind="bound")
    x="card_law/summary.json#/panel"
    y="card_law/design.json#"
    panel=r.get(x)
    check(sum(row["rows"] for row in panel.values())==960
          and all(d["exact_inversions"]==d["strict_reversals"]==456 for d in panel.values()),
          "constant card counterexample")
    r.add("missing_requests","If cards can run a constant mode, 912 of 960 log rows also allow the opposite preference with the same margin.",
          "Code with raw histories per profile",960,"planned decisions",RUN+"card_law.report",
          [x,"card_check/evidence.json#/classes"],
          "Stress test with an exactly fair producer marginal. The actual prompt excludes constant cards.",kind="bound")
    design=r.get(y+"/ideal_corners")
    check(design==[["30","30"],["122/5","34"],["22","38"]]
          and design[::-1]==r.get("coupled_check/results.json#/shared/frontier")
          and [r.get(y+"/"+k) for k in ("shared_probes","pin_probes","separate_probes")]==[140,220,400],
          "shared policy corners")
    r.add("shared_questions","With 20-point questions, always asking costs 30. The nominal optimum costs 22 and can reach 38 under an unknown rule.",
          "50 logs, each shared across both starts and both displayed modes",200,"planned decisions",
          RUN+"card_law.report",[y+"/ideal_corners",y+"/shared_by_count","coupled_check/results.json#/shared"],
          "Perfect deployment. Fair marginal, deterministic cards and one completion per project and rate. No model responses.",kind="bound")
    x="power_limits/bounds.json#/"
    check(r.get(x+"first_possible/first_owner_count")==12
          and r.get("floor_check/records.json#/minimum_even_owners/contamination")==72
          and r.get(x+"point_ceiling/9")=="0.038783205400","attainability")
    r.add("pilot_power","At nine independent owners any test controlling its level across all admissible laws has at most 3.88% power at the planning point.",
          "Theoretical mean changes of .05 in preservation and zero in repair",9,"hypothetically independent owners",
          RUN+"power_limits.report",[x+"point_ceiling",x+"first_possible","floor_check/records.json#/certificates/contamination"],
          "Complete grade laws allowing independent substitution of a whole owner. Uniform level .025 for the joint claim. No pilot power was measured.",kind="bound")
    y="worst_check/certificate.json#/"
    check(r.get(x+"simple_bracket")==[4124,4200] and r.get(x+"even_minimum_range")==[4126,4126] and
          r.get(x+"sharp/minimum")==4126 and r.get("triple/certificate.json#/necessity/n")==4125 and
          r.get("owner_limit/certificate.json#/joint_power")=="0.800006612811" and
          r.get(y+"obstruction/owners")==4122 and r.get(y+"construction/owners")==4200 and
          r.get(x+"paired_480")=="0.048580694388","uniform power")
    r.add("uniform_power","The minimum for uniform 80% power at the planning means with a suitable randomized grade test is 4,126 independent owners.",
          "Five-point preservation gain and unchanged repair",4126,"owners in the sufficient construction",
          RUN+"power_limits.report",[x+"sharp","triple/certificate.json#/necessity","power_limits/integer.json#/upper_expression",
          "owner_limit/certificate.json#/joint_power","owner_limit/certificate.json#/null_grid"],
          "Arbitrary independent complete grade laws. An existence proof distinct from the registration draft. No collection proposal.",kind="bound")
    x="usage_evidence/releases.json#/"
    y="usage_evidence/matrix.json#/"
    matched = [z["client"]["same_as_target"][2] for z in r.get(x+"patterns")]
    check(matched==[23,26] and r.get(x+"domain")==19596 and r.get(y+"summary/counts/2.8.1")[2]==23,
          "actual hybrid release")
    called = [z for group in r.get(y+"raw/trees").values() for z in group[2]["tests"].values()]
    check(len(called)==71 and all(z["result"]=="passed" for z in called) and sum(t["called"] for t in called)==35,
          "later code against both project suites")
    r.add("third_release","The 2.8.0 Pydantic function passed all 71 selected project tests across both earlier revisions. Its returns matched 2.6.4 on 26 of 37 client calls.",
          "Cross-version installation on the two pilot revisions",71,"revision and test pairs",
          RUN+"usage_evidence.suites",[x+"patterns",y+"summary",y+"raw/trees"],
          "Selected tests only. These two versions were evaluated as possible requested behaviors. No model responses.",kind="control")
    check(r.get(x+"posterior/2")==["3/5","2/5"] and r.get(x+"posterior/3")==["3/10","7/20","7/20"],
          "more than two behaviors")
    r.add("outside_pair","At an honor rate of 0.4, adding a third released behavior can reduce the request probability for 2.5.3 from 0.6 to 0.3 on exactly the same display.",
          "Uniform request and uniform selection of another producer on a mismatch",3,"distinct behaviors",
          RUN+"usage_evidence.releases",[x+"answers",x+"posterior"],
          "Hypothetical service on ASCII letters, digits and underscores. No caller preferences estimated.",kind="construction")
    x="order_audit/lottery.json#/"
    check(r.get(x+"best")=={"standard":7,"tighter":8} and r.get(x+"n")==40,"position maxima")
    check(abs(r.get(x+"k/7/p_standard")-.05815775463193642)<1e-14,"position gate")
    r.add("position_probability","The highest chance of meeting both point targets with one fixed binary slot rule is 5.82% under independent uniform block permutations.",
          "Forty Edit blocks with 18 slots each",40,"idealized independent permutations",
          RUN+"order_audit.lottery",[x+"k",x+"best"],
          "A preselected slot rule in a hypothetical reshuffle. This is separate from searching the realized order or estimating model errors.",kind="bound")

    x = "retirement/final.json#/"
    usage = r.get(x+"combined")
    check([usage[k] for k in ("assigned","received","no_record","unresolved","input_tokens","output_tokens")]
          == [50060,31398,18662,0,13282008,798752],"closed assignments")
    r.add("actual_usage","Of 50,060 scheduled assignments, 31,398 replies were recorded and 18,662 assignments were never sent. No send remains unresolved.",
          "Local rosters, including conditional and withdrawn work",50060,"scheduled assignments",
          RUN+"retirement.close",[x+"combined",x+"combined_by_profile",x+"retired","wording/final.json#/wording"],
          "29 complete rosters and two prefixes. Counts exclude the historical panel and separate lab examples.")
    prefix = "wording/results.json.gz#/"
    check(r.get(prefix+"status")=="partial","incomplete instructions")
    for k,model,passed,net in [("t","Qwen3",[1,2,10,7],[-9,11]),("g","Granite",[0,3,10,10],[-7,13])]:
        base = prefix+"profiles/"+k+"/results/all/"
        items = [base+a+"/guarded/cells/"+cell for a in ("repair","preserve") for cell in ("000","111")]
        check([r.get(i)["passed"] for i in items]==passed and
              all(r.get(i)["observed"]==r.get(i)["missing"]==10 for i in items) and
              r.get(base+"repair/guarded/focus/net_bounds")==net,"partial instructions")
        r.add("wording_"+k,f"From the initial ticket to all three instructions, {model} repaired {passed[0]} then {passed[1]} and kept {passed[2]} then {passed[3]} working starts.",
              "First five projects in the scheduled instruction study, guarded scoring",10,"observed orders per goal and cell",
              RUN+"wording_audit.audit --sealed",items+[base+"repair/guarded/focus",base+"preserve/guarded/focus"],
              "Ten other orders per cell and goal remain missing. No direction is established on the full schedule.")

    hc = "referee_checks/history.json#/"
    h = hc+"same_request_and_display/"
    low,high = (r.get(h+"Luna_"+effort) for effort in ("low","high"))
    check(low["api_only"]["ordered_draws"]==6912 and
          low["api_only"]["interval95_pp"]==[-11.1,44.4] and
          high["api_only"]["interval95_pp"]==[72.2,127.8],"resample intervals")
    r.add("history_strata","Resampling within interface alone gives 95% intervals of −11.1 to +44.4 points for Luna low and +72.2 to +127.8 for Luna high.",
          "V2 with the same request and display",9,"histories contributing two sets each",
          RUN+"referee_checks.history",[hc+"same_request_and_display"],
          "Exact inverse empirical quantiles over 6,912 ordered resamples. Assignment pattern counts may vary. Retrospective sensitivity.")
    bounds = [hc+"drop_requested_and_executed",hc+"drop_executed"]
    check([r.get(p)["max_numerator"] for p in bounds]==[4,52],"residual bounds")
    r.add("stable_text","The maximum signed contrast is 4/128 after removing all runner rows and 52/128 after removing executions only.",
          "Original V2 endpoint assignments",128,"sets per setting",RUN+"referee_checks.history",bounds,
          "One stable action per exact remaining prompt. A retrospective restriction on decisions.",kind="bound")
    e = "referee_checks/edit.json#/"
    for k,label,a,b,j,l,cost in (("t","Qwen3",20,2,1,23,-16.360),("g","Granite",9,0,-1,10,-15.632)):
        cmd = RUN+"referee_checks.edit"
        base = e+k+"/"
        z = base+"python/"
        check([r.get(z+m)["one_changed"] for m in "AB"]==[a,b] and not r.get(z+"strict_changed"),
              "direction or strict outcome")
        r.add("one_direction_"+k,f"{label} One selected {a} requested changes from A and {b} from B.",
              "Explicit Python changes, by installed letter",20,"orders per direction",cmd,
              [z+"A",z+"B"],"Letter and physical direction are not separated within project. Retrospective split.")
        release = r.get(z+"release")
        check(release["ceiling"]==release["tool_total"]==8 and release["tool_changed"]==0,"releases")
        r.add("release_split_"+k,f"{label} One with the tool tied the Edit limit at 8 correct orders on the two release projects.",
              "Python release changes",16,"orders",cmd,[z+"release",z+"default"],
              "There is no eligible default change on those projects. The aggregate gain concerns constructed defaults only.")
        r.add("same_action_"+k,f"{label} had the same strict behavioral grade under Masked and the five Raw rates in each context.",
              "Python Edit",40,"project, start and producer contexts",cmd,
              [z+"strict_changed",z+"guarded_changed"],"Same grade allows distinct replies and different reasons for failing.")
        js = [base+"javascript/"+m+"_one" for m in "AB"]
        check([r.get(p)["gain"] for p in js]==[j,l],"JS order")
        r.add("adapter_direction_"+k,f"{label} One gained {j:+d} lower-risk decisions for target A and {l:+d} for B with Posterior versus Raw.",
              "JavaScript adapters",56,"assignments per preferred letter",cmd,js,
              "The split is retrospective. It does not identify an independent letter effect.")
        q = base+"always_ask"
        means = r.get(q)["mean"]
        check((means["immediate_cost"],means["perfect_net"],means["delivered_net"])==(30,9.12,cost),"fixed action")
        r.add("always_ask_"+k,f"Always asking saves 9.120 points with perfect delivery and loses {-cost:.3f} with {label} files.",
              "Standard against a free coin matching demand for changes",200,"decisions",cmd,[q],
              "Reuses twenty tickets. With perfect changes the best immediate decision costs 30 points on average.",kind="construction")
    projects = [e+k+"/python/U"+f"{i:02}" for k in "tg" for i in range(1,11)]
    scores = [r.get(p)["surplus"] for p in projects]
    check(scores==[0,0,0,2,2,2,1,0,0,-1, 0,0,2,0,0,0,0,1,2,0],"project signs")
    r.add("tool_overlap","One plus the tool beats the Edit reply limit on four projects for Qwen3 and three for Granite. No project gains for both profiles.",
          "Eight orders per project and profile",10,"Python projects",cmd,projects,
          "Post hoc. Qwen3 loses one on U10. All other differences outside the seven gains are zero.",("handoff",))
    tile = e+"g/tiles"
    check(r.get(tile)["changed_to_a"]==r.get(tile)["changed"]==9,"format positions")
    r.add("format_letter","Granite changed nine decisions, all to A. Always A produces eight violations and eight correct decisions.",
          "Fictional format task",32,"paired choices",RUN+"referee_checks.edit",[tile,e+"t/tiles"],
          "Two tiles. The observed change does not establish rule comprehension.")
