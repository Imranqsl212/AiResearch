"""Porting a projected behavior using a recorded result and a calibrated decision rule."""
from fractions import Fraction
from .model import LABELS, Q, RAW, Page, read, result, require, percent, tab

SECTION = "New migration inputs"
DESIGN = ["holdout/protocol.md","holdout/decision.py","holdout/design.json","holdout/calibration.json",
          "holdout/plan.py"]
TEST = ["holdout/one_call.py","holdout/collect.py","holdout/calls.jsonl.gz",
        "results/holdout_calls.csv","results/holdout_checks.csv"]
SCORE = ["holdout/score.py","holdout/audit.py","results/holdout.csv","results/holdout.json",
         "checks/holdout.py"]
NAMES = {"click":"Click","falcon":"Falcon","marshmallow":"Marshmallow","msgpack":"msgpack",
         "peewee":"Peewee","pymysql":"PyMySQL","simplejson":"simplejson"}
POLICY = {"fixed":"No signal","signal":"Calibrated","wrong_law":"Reverse the law",
          "literal":"Install inferred value","follow":"Follow producer","oppose":"Oppose producer",
          "keep":"Keep","switch":"Switch","probe0":"Use first probe","probe1":"Use second probe",
          "mask":"Hide result","neutral":"Neutral law","best_fixed":"Fitted fixed",
          "best_signal":"Fitted conditional","known_mode":"Known setting"}


def design():
    p = Page("migration-plan",SECTION,"What is the maintainer trying to preserve?",
        "Suppose an application moves from one release to another. Its client wants the "
        "behavior of the reference code under one particular setting. The maintainer "
        "must select a destination file before seeing the new inputs.",DESIGN)
    p.h("A small, fully specified decision")
    p.p("The reference setting Z is the old or new literal with equal probability. It "
        "stays fixed across inputs. For each setting and action, take both calibration "
        "inputs. Compare the reference caller with Z explicitly supplied to the destination "
        "caller with its argument omitted. Count mismatches on the recorded result. "
        "A later input can expose a different mismatch pattern.")
    p.table("Three pieces of information, available in this order",["Stage","Available","Withheld"],[
        ["Calibration","Both reference overrides and both file outcomes on two known inputs",
         "All test inputs and their outputs"],
        ["Recording","One probe input, its observed reference result and the stated law",
         "The producer and the client's preferred setting"],
        ["Scoring","Results on four new inputs for the fixed actions and both possible contracts",
         "No choice is updated from these results"]],[104,227,185],left=3)
    p.h("How to read a recorded result")
    p.p("Use the first calibration input whose reference results differ between settings, "
        "falling back to input 0. The runner uses the preferred setting with probability "
        "q and the other with probability 1 − q. Half the trials use q = 0.9 and half use "
        "q = 0.1. Equal outputs tell the maintainer nothing about Z. Otherwise, the result "
        "identifies the producer and that setting has posterior probability q.")
    p.p("Minimize the posterior-weighted calibration losses. Keep on a tie. For the "
        "control, choose using a uniform prior and the same calibration table. Both policies "
        "can use different actions for different packages and migration directions.")
    p.note("The archived model task displayed a binding. This separate experiment uses "
           "a real caller output and a deterministic rule. The two regimes, client and "
           "probabilities are stipulated. The software outputs are measured.")
    return p


def calibration():
    data = read("holdout/calibration.json")
    p = Page("migration-decisions",SECTION,"Decisions fixed before the new calls",
        "The plan identifies the earlier inputs and results needed to reconstruct the "
        "tables. Both policies use the same two calibration inputs. Each cell of the "
        "loss matrix is a count out of two.",DESIGN)
    rows = []
    changed = []
    for name,label in NAMES.items():
        for plan in data[name]:
            if plan["base"]==plan["source"]:
                continue
            n = plan["probe"]
            visible = len(set(plan["observations"][n]))==2
            symbols = ("0","1") if visible else ("?","?")
            action = plan["actions"]["9"]
            base = "New" if plan["base"] else "Old"
            fixed = "KS"[action["?"]["fixed"]]
            both = ["KS"[action[k]["signal"]] for k in symbols]
            cost = [" / ".join(map(str,x)) for x in plan["loss"]]
            if both[0]!=both[1]:
                changed.append(name)
            rows.append([label,base,n,"Yes" if visible else "No",*cost,fixed,*both])
    require(sorted(changed)==sorted(["falcon","msgpack","simplejson"]*2),"frozen prediction")
    p.table("Reference is always the opposite release",
            ["Project","Base","Probe","Diff.","Z old","Z new","Fixed","Old","New"],rows,
            [100,48,46,43,67,67,53,45,47],left=2,density="compact",rules=tuple(range(2,14,2)),
            note="Diff. says whether the selected probe distinguishes the reference settings. "
                 "Z old and Z new give keep / switch losses. K keeps, S switches. Fixed ignores "
                 "the signal. Old and New use q = 0.9 for each producer. For q = 0.1 exchange "
                 "these two columns. If the results coincide, both columns give the fixed action.")
    p.h("Which cases can change the decision?")
    p.p("Calibration predicts a strict reduction in error on new inputs in each direction "
        "for Falcon, msgpack and simplejson. It is a conjunction. A single failure to "
        "improve refutes it. In the eight remaining directions, the two calibrated policies "
        "select the same file. Any equality of scores there follows by construction.")
    p.note("A distinguishable result can matter for identifying the setting while leaving "
           "the best action unchanged. For example, on a new Click base the two candidate "
           "files have identical losses on both calibration inputs for each setting.")
    return p


def inputs():
    info = result("holdout")
    s = info["dispatch"]
    p = Page("migration-inputs",SECTION,"Four new inputs per package",
        "The seven packages each supplied at least one complete returning input in the "
        "earlier panel. Within a package the same caller and result projection apply on "
        "both releases and both edits. This table summarizes the fixed new inputs.",TEST)
    rows = [
        ["Click","Usage text","A format option and PATH at width 72. A longer argument string "
         "at width 36. An accented directory argument at width 50. An empty argument "
         "string with a long command name at width 42."],
        ["Falcon","ISO timestamp or null","Leap day with offset −0430. Offset +05:45. A time "
         "with no zone. A second with a fractional part and a final Z."],
        ["Marshmallow","Dump of x","Empty list. Two records with x equal to 7 and −5. Record "
         "with y only. Empty record and zero record together. Schema Meta.many is true."],
        ["msgpack","Hex bytes","Mixed byte and text strings. Text of exactly 32 characters. "
         "Empty bytes. A map containing a list of three integers."],
        ["Peewee","Dependency count","A parent with no child models. Two models using one "
         "nullable and one required link. Two nullable links. Two required links."],
        ["PyMySQL","use_unicode","Deferred connections with character set omitted, utf8mb4, "
         "ascii and binary. The caller never connects to a database."],
        ["simplejson","Encoded text or exception class","A list with positive infinity. A map "
         "with negative infinity. Both signs of zero. A map with finite numbers."]]
    p.table("Within each row, probes run from 0 through 3",
            ["Package","Observation","Inputs"],rows,[93,108,315],left=3,density="compact")
    p.p(f'Each input gives 12 calls. Each of two releases supplies the original file and '
        f'one edit. Each file gets omission and both explicit settings. There are '
        f'{s["received"]} responses for {s["planned"]} addresses and {s["events"]} '
        f'typed entry events. Repeated generator resumptions count as a single call.')
    p.p(f'The worker recorded {s["status"].get("ok",0)} returns, '
        f'{s["status"].get("error",0)} exceptions after entry and '
        f'{s["status"].get("untraced",0)} calls without a trace. A missing trace removes '
        'the input from the primary comparison. A traced exception remains a result.')
    c = info["consistency"]
    p.note(f'For {c["agree"]} of {c["files"]} complete file and input pairs, omission '
           f'reproduced the matching explicit value on the original file. In {c["stable"]} '
           f'of {c["files"]} comparisons the edit preserved the result under an override.')
    return p


def directions():
    data = result("holdout")
    p = Page("migration-evidence",SECTION,"Where does the record help?",
        "Each direction uses four new inputs. For each input enumerate the preferred "
        "reference setting, the sampling regime and the ten equally likely runner draws. "
        "Average the resulting 40 mismatches or matches to obtain expected loss.",SCORE)
    rows = []
    for name,label in NAMES.items():
        for s in (0,1):
            d = data["migration"]["directions"][name][s]
            own = data["local"]["directions"][name][s]
            require(d["n"]==4 and own["n"]==4,"complete directions")
            rows.append([label,("Old","New")[s],d["neither"],d["only_one"],d["both"],
                         percent(d["rates"]["fixed"]),percent(d["rates"]["signal"]),
                         percent(d["gain"]),percent(own["gain"])])
    p.table("New inputs by reference release",
            ["Package","Ref.","None","One","Both","Fixed","Signal","Gain","Local"],rows,
            [94,47,46,43,43,60,62,60,61],left=2,density="compact",rules=tuple(range(2,14,2)),
            note="None, One and Both count matching files for the eight contracts per direction "
                 "(four inputs crossed with two settings). Fixed and Signal are mismatch "
                 "percentages. Gain is Fixed minus Signal in points. Local is the same "
                 "contrast with the reference release itself as destination.")
    d = data["migration"]
    n = d["n"]
    q = d["normal_returns"]
    p.p(f'All {n} input-directions combined give {percent(d["rates"]["fixed"])}% '
        f'mismatch without the record and {percent(d["rates"]["signal"])}% using it. '
        f'Of the {2*n} input-specific contracts, {d["neither"]} have no matching file, '
        f'{d["only_one"]} have one and {d["both"]} have two. '
        'These counts do not weight the two settings by observed client frequency.')
    p.note(f'With normal returns required in all 12 calls, {q["n"]} comparisons remain. '
           f'The corresponding gain is {percent(q["gain"])} points. This restriction uses '
           'the original calibration table, which includes a simplejson exception.')
    return p


def alternatives():
    data = result("holdout")
    p = Page("migration-controls",SECTION,"Policies and negative controls",
        "No signal is the best fixed action on the two earlier inputs. Calibrated uses "
        "the same losses and adds the observed signal. The test inputs are scored only "
        "after these actions have been selected.",SCORE)
    d = data["migration"]
    rows = []
    for key,name in POLICY.items():
        row = [name]
        for scope in ("migration","local"):
            x = data[scope]
            row.extend((x["counts"][key],percent(x["rates"][key])))
        rows.append(row)
    p.table("Mismatches over the full design",
            ["Policy","Cross loss","Cross %","Local loss","Local %"],rows,
            [164,92,84,92,84],density="compact",rules=(3,8,12),
            note=f'Each loss is a count out of {d["denominator"]:,} equally weighted cases. '
                 'The last three policies fit to the test inputs and use a single file for '
                 'all four inputs given the available information. They are hindsight limits.')
    p.p("Reverse the law exchanges 0.1 and 0.9. Install inferred value directly copies "
        "the more likely setting. Follow and Oppose take the producing setting and its "
        "alternative respectively. These three rules keep the file on an uninformative "
        "observation. The probes refer to the two calibration inputs in index order.")
    bounds = [Fraction(low) for low,high in d["delete"].values() if low==high]
    require(len(bounds)==len(NAMES),"single deletion")
    p.note(f'With one package removed at a time the gain ranges from {percent(min(bounds))} '
           f'to {percent(max(bounds))} points. Hiding the observation or using q = 0.5 '
           'recovers the no-signal policy. Both equalities hold by construction.')
    return p


def clarification():
    data = result("holdout")
    p = Page("migration-ask",SECTION,"When does a perfect answer change the file?",
        "A client can reveal the reference setting for a fee of 0.2 times the loss of "
        "a mismatch. The answer is perfect. The maintainer still has to choose a single "
        "destination file for all four test inputs.",SCORE+["holdout/decision.py"])
    p.h("A threshold chosen from the two calibration inputs")
    p.p("Given the available information, evaluate both immediate actions using the two "
        "calibration inputs. Now choose the better action separately under each possible "
        "setting and average those risks with the same posterior. Ask if the reduction "
        "exceeds 0.2. Break a tie by acting directly. After clarification, choose the file "
        "with lower calibration loss for the revealed setting, keeping the file on a tie.")
    rows = []
    for scope,label in (("migration","Cross"),("local","Local")):
        d = data[scope]
        for key,rule in (("fixed","Fixed, no question"),("signal","Signal, no question"),
                         ("ask_all","Always ask"),("ask_fixed","Ask without signal"),
                         ("ask_signal","Ask with signal")):
            rate = d["rates"][key]
            x = d["questions"].get(key,dict(rate="0",cost=rate))
            rows.append([label,rule,percent(x["rate"]),percent(rate),percent(x["cost"])])
    p.table("What the client would pay",
            ["Test","Policy","Ask %","Error %","Total per 100"],rows,[72,179,77,76,112],
            left=2,rules=(5,),density="compact",
            note="Total is the expected number of mismatches plus 0.2 per clarification, "
                 "scaled to 100 decisions. A question can reduce uncertainty about the setting "
                 "without improving a file's behavior. Charges are analytical units.")
    p.h("Why even a free answer might have little value")
    p.p("A disambiguated setting can still leave no matching file for an input. Even if "
        "each input admits some match, different inputs may require different files for "
        "the same setting. The known-setting hindsight calculation optimizes one common "
        "action for each setting across all four test inputs.")
    p.note("All actions in this experiment come from deterministic policies. No client "
           "was consulted and none of the recorded models chose whether to ask.")
    return p


def value():
    p = Page("migration-value",SECTION,"When is knowing the producer useful?",
        "A later calculation asks how much the signal could help if both policies could "
        "use all four test inputs for fitting. A file that is best for both settings "
        "leaves no room for improvement, even if the producer is obvious.",
        ["analysis/behavior_value.md","analysis/behavior_value.py","results/behavior_value.csv",
         "results/holdout.csv","checks/test_behavior_value.py"])
    p.h("The condition for changing a file")
    p.p("Let d be the advantage of switching, measured as keep loss minus switch loss "
        "for a given setting. Let m be the mean of d for the two settings, and v half "
        "the difference, new minus old. If the probe identifies the producer, set r "
        "to the absolute value of 2q − 1. Otherwise set r to zero. The posterior "
        "advantages are m + rv and m − rv with equal probability.")
    p.p("The best fixed action saves the positive part of m relative to keeping. "
        "The conditional rule saves the mean of the positive parts of the two advantages. "
        "Subtracting gives half the positive part of r |v| − |m|. At equality, a tie "
        "allows a change without any saving.")
    cases = [r for r in tab("behavior_value") if r["kind"]=="migration"]
    require(len(cases)==14,"directions with complete test tables")
    rows = []
    for r in cases:
        keys = ("best_gain","fixed_excess","signal_excess","actual_gain")
        rows.append([NAMES[r["project"]],("Old","New")[int(r["source"])],r["m"],r["v"],
                     r["strict_strength_threshold"],*[percent(r[k]) for k in keys]])
    p.table("Test-fitted advantage and the cost of calibration",
            ["Package","Ref.","m","v","r above","Fitted","Fixed +","Signal +","Actual"],rows,
            [86,41,41,41,58,61,63,66,59],left=2,density="compact",rules=tuple(range(2,14,2)),
            note="r above gives the strict threshold. Never means no value with this probe. "
                 "The last four columns are percentage points. The study uses r = 0.8 "
                 "when outputs differ. Fitted compares two rules chosen on test inputs. "
                 "Each + column measures excess loss from choosing the rule on earlier inputs.")
    p.note("Actual gain equals fitted gain plus fixed excess minus signal excess. "
           "It could exceed the fitted gain if the fixed action transferred badly. "
           "This decomposition uses the test results and leaves all predictions unchanged.")
    return p


GROUPS = {"same":"Same / same","file":"Same / different","setting":"Different / same",
          "both":"Different / different","partial":"One shared result","disjoint":"No overlap"}
PROJECT_FILES = ["analysis/predictions.md","analysis/projection.py","checks/projection.py",
                 "results/projection.json","results/projection.csv"]


def overlap():
    data = result("projection")["groups"]
    p = Page("migration-overlap",SECTION,"When must the file change with the setting?",
        "For one input, form two sets of results. First run the reference with each value "
        "explicitly. Then run each destination file with the argument omitted. We classified "
        "the resulting pairs of sets after inspecting the test outcomes.",
        PROJECT_FILES+["results/support.csv","results/holdout_calls.csv"])
    rows = []
    for name,txt in GROUPS.items():
        block = data["migration"][name]
        scores = block["loss"]
        rows.append([txt,block["n"],block["packages"],data["local"][name]["n"],
                     *[percent(scores[k],block["units"],digits=1) if block["units"] else "—"
                       for k in ("fixed","signal","wrong_law","known_mode")]])
    p.table("Same or different results under the two reference settings / two files",
            ["Reference / files","N","Pkgs","Local","Fixed","Signal","Wrong","Known"],rows,
            [143,36,43,49,58,61,63,63],density="normal",rules=(4,),
            note="N counts migration input-directions. Pkgs counts represented packages. "
            "Local counts the same classes with the destination on the reference release. "
            "The four rates are migration mismatches in percent, using the fixed action, "
            "the calibrated policy, the wrong selection law or a known setting with test fitting.")
    p.h("Why the four rows have different consequences")
    p.p("In the first four rows one result set contains the other. When both sets contain the same "
        "single result, both files pass. When only the files differ, one file always "
        "passes. When only the reference settings differ, either file works for one "
        "setting and neither works for the other. When both vary over the same two "
        "results, a client who changes the setting also changes the required file.")
    p.p("The other two rows are possible in general. If two different two-element sets "
        "share just one result, a fixed choice can meet every attainable goal on that "
        "input. If the sets are disjoint, no choice succeeds. The calculation checks "
        "the sets before using the first four categories.")
    group = data["migration"]["both"]
    p.note(f'The entire migration improvement comes from {group["n"]} input-directions '
           f'in {group["packages"]} packages. The balanced sizes of the four observed groups '
           'are incidental. The inputs were deliberately selected and the rates do not '
           'estimate how often each of these situations arises in practice.')
    return p


def projections():
    names = {**{s:LABELS[s] for s in RAW},"keep":"Keep","switch":"Switch","display":"Follow display",
             "likely":"Likely value","calibration":"Calibration"}
    records = result("projection")["policies"]
    p = Page("migration-projection",SECTION,"What would the selected files do?",
        "A separate retrospective comparison holds each model prompt fixed. Each reply "
        "selects a destination file. We look up how that file performed on four new inputs. "
        "The model never saw their results.",PROJECT_FILES+["results/pairs.csv"])
    p.h("A binding is visible even if two outcomes coincide")
    p.p("Use only the original installation and display in each of seven packages. An order "
        "specifies a setting. On high and low decks the displayed binding has probability "
        "0.9 and 0.1 of being the requested setting. With the mask it has probability 0.5. "
        "These probabilities come from the prompt. The number of producers consistent with "
        "a separate caller observation is irrelevant to this comparison.")
    rows = []
    for policy,label in names.items():
        cells = []
        for task in ("direct","evidence","masked"):
            entry = records[policy][task]
            n = entry["trials"]
            require(n==(14 if task=="masked" else 28),"projected trial count")
            cells.extend(percent(entry[k],40*n,digits=1) for k in ("local","migration"))
        rows.append([label,*cells])
    p.table("Failing to deliver the requested behavior, in percent",
            ["Rule","Ord. L","Ord. M","Deck L","Deck M","Mask L","Mask M"],rows,
            [125,59,63,67,68,66,68],rules=(4,),density="compact",
            note="Ord. uses 28 explicit orders. Deck uses 28 visible evidence prompts. Mask "
                 "uses 14 replies, each once. L compares against an explicit setting on the "
                 "installation. M compares against the same setting on the other release. "
                 "Unusable replies count as failures to deliver any file.")
    p.p("Likely value copies a ticket or chooses the setting with higher posterior probability. "
        "Calibration optimizes each behavioral objective separately using the earlier inputs "
        "and the displayed binding. Both rules retain the installed file on a tie. These "
        "controls have access to the ticket or deck. Only calibration reads earlier outcomes.")
    t = records[Q]["same_files"]
    p.note(f'Qwen3 letters selected identical files on high, low and masked prompts under '
           f'{t["all_three"]} of {t["pairs"]} package and labeling combinations. The recorded '
           'answers contribute no change across those conditions. This comparison reuses '
           'the selected packages, four tests per package and existing replies.')
    return p


def assignments():
    records = result("projection")["policies"]
    p = Page("migration-assigned",SECTION,"Which choices work on the assigned release?",
        "The single installation per package here is fixed by the model roster. These "
        "seven directions differ from the fourteen directions in the decision study. "
        "All entries refer to the same two files as the source check.",
        PROJECT_FILES+["results/installations.csv","results/holdout_calls.csv"])
    statuses = []
    for key in RAW:
        line = [LABELS[key]]
        for task in ("direct","evidence","masked"):
            r = records[key][task]
            line.extend([r["missing"],percent(r["local_binding"],10*r["trials"],digits=1)])
        statuses.append(line)
    p.table("Missing files and binding errors",
            ["Interface","Order","Loss %","Deck","Loss %","Mask","Loss %"],statuses,
            [126,58,76,55,76,53,72],density="compact",
            note="Order, Deck and Mask count missing files among 28, 28 and 14 replies. "
            "Loss includes those omissions and the expected share of incorrect bindings. "
            "The strict literal parser is used throughout.")
    assignments = {r["project"]:r["base"] for r in tab("installations")}
    rows = []
    for package,display in NAMES.items():
        cols = []
        for key in (Q,"likely","calibration"):
            row = records[key]["evidence"]["by_package"][package]
            require(row["trials"]==4 and row["missing"]==0,"assigned files")
            cols.extend(percent(row[k],160,digits=1) for k in ("local","migration"))
        rows.append([display,assignments[package].title(),*cols])
    p.table("Four visible deck replies per site and four inputs per decision",
            ["Package","Base","Q L","Q M","Likely L","Likely M","Cal. L","Cal. M"],rows,
            [95,51,49,52,72,72,60,65],left=2,density="compact",
            note="Q uses Qwen3 letters, Likely uses the more probable binding, and Cal. "
                 "minimizes earlier mismatch. Each pair reports local and migration loss "
                 "percentages. The new inputs only contribute to measurement.")
    p.note("For Marshmallow, selecting a requested binding on the installed release can "
           "reproduce the requested local behavior yet disagree with the older release. "
           "Each behavioral loss depends on a particular reference.")
    return p


def reliability():
    data = result("reliability")
    c = data["counts"]
    p = Page("migration-reliability", SECTION, "When would using the result hurt?",
             "We changed two assumptions after inspecting the results. The calls, four inputs "
             "per package and candidate files stay fixed. The rates below are hypothetical. "
             "We have no client survey or estimate of reporting errors.",
             ["analysis/reliability.md","analysis/reliability.py","results/reliability.csv",
              "results/reliability.json","checks/reliability.py"])
    p.p("Let a be the share of clients who want the reference behavior under the other "
        "literal, measured relative to the installed destination. Let d be the probability "
        "that a report exchanges the high and low regimes independently of the true "
        "regime, request and output. Use the same rates across packages and directions.")
    rows = []
    for name in ("balanced","quarter_errors","unknown","wrong","rare","known"):
        t = data["cases"][name]
        rows.append([percent(t[k],digits=0) for k in ("alternate","mislabel")]+
                    [percent(t[k]) for k in ("fixed","informed","gain","best_fixed","best_informed","best_gain")])
    p.table("Original rules and minima when both rates are known",
            ["a %","d %","Fixed","Signal","Gain","Best fixed","Best signal","Gain"],
            rows,[45,45,60,63,58,88,94,63],left=0,rules=(4,),density="normal",
            note="Losses are percentages averaged over 56 input-direction combinations. "
                 "Gain is fixed loss minus signal loss in points for each comparison. Best "
                 "uses the test outcomes to fit a single action per direction and observation.")
    p.h("An exact calculation for these files")
    p.p(f'The original actions can change the loss on {c["responsive"]} of {c["total"]} '
        'comparisons. There the fixed rule keeps. Its error rate is a. Acting on the '
        'reported regime gives error e = 0.1 + 0.8d. A correct report gives a one-in-ten '
        'error under either request. A reversed report makes that nine in ten.')
    p.p("Thus the original gain is (a − e)/4. With the rates known, the best fixed error "
        "on the relevant inputs is the smaller of a and 1 − a. With the result one can "
        "also attain e or 1 − e. No direction needs conflicting choices across its four "
        "inputs. The other comparisons add the same loss to both sides.")
    p.p("For example, at d = 100% the reported regime is always wrong. A rule that knows "
        "this can simply invert the report. At d = 50% inversion is useless. The second "
        "calculation enumerates each card and minimizes the loss separately for each "
        "observable report and probe result. It agrees at all 441 points on a grid of "
        "five percentage point steps for both rates.")
    p.note("When clients always ask for the reference default, a = 1. A large gain over "
           "the original fixed rule then coexists with zero gain over the best fixed file. "
           "The quality of the baseline depends on what is already known about the request.")
    return p


def pages():
    return [design(),calibration(),inputs(),directions(),overlap(),alternatives(),value(),clarification(),
            projections(),assignments(),reliability()]
