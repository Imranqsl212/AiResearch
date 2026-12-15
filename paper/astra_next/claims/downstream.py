"""Keep distinct units for end-user orders, reply pairs and private draws."""
from collections import Counter
from fractions import Fraction as F

from .register import RUN
from ..article.handoff import points
from ..article.pilot import MODEL
from ..record import check


def delivery(r):
    for p, name in MODEL.items():
        root = "mailbox_control/results.json#/"+p
        value = r.get(root)
        d = points(value)
        n = d["pairs"]
        a, b = d["edit"]
        k, m = d["one"]
        u, v = d["client"]
        cap = d["boundary"][1]
        maximum = d["maximum"]
        common = "One binding letter changed, all other prompt bytes fixed"
        cmd = RUN+"mailbox_control.study"
        cite = [root+"/confirmed/sensitivity/all", root+"/views/confirmed"]
        obj = value["confirmed"]["sensitivity"]
        check(len(obj) == 10 and all(x["one"]["unique"]["success_gap"] > 0 for x in obj.values()),
              "owner sensitivity")
        target = "transfer/results.json#/by_profile/"+p+"/interfaces/edit/guarded/confirmed"
        tab = r.get(target)
        check([tab["kept_mass"],tab["repaired_mass"]] == [a*10,b*10], "guard drift")
        r.add("messages_"+p,
              f'{name} returned identical Edit text in {d["equal"]} of {n} pairs. The best decoder can satisfy {maximum} of {2*n} orders.',
              common, n, "pairs of opposing confirmations", cmd, cite,
              "Post hoc. Exactly the fixed context and literal reply are available. No varying letter, timing or index. A lookup fitted to all scored orders is allowed.",
              ("handoff",), "derived limit")
        r.add("repairs_"+p,
              f"{name} One plus a default-changing tool preserves {k} and repairs {m}. At that preservation the Edit reply limit is {cap} repairs. Direct Edit scores {a} and {b}. The client letter plus the tool scores {u} and {v}.",
              common, n, "orders per start class", cmd, [*cite,root+"/confirmed/sensitivity",target],
              "Post hoc comparison. The tool acts only on unambiguous switches, without a parameter name supplied by the investigator. It was developed on these functions.",
              ("handoff",))
        prices = "mailbox_control/prices.json#/"+p
        z = r.get(prices)
        cost = z["costs"]["all"]
        sizes = z["deletions"]["by_size"]
        check([int(cost[i]) for i in ("total","collisions","damage","missed")] ==
              [n, d["equal"], n-k, n-m] and sizes[2]["worst"] > 0 and sizes[2]["subsets"] == 36 and
              sizes[3]["tie"] == 1 and sizes[3]["subsets"] == 84 and sizes[3]["worst"] == 0,
              "ownership counterexample")
        lo, hi = cost["wins"]
        left, right = z["common_interval"]
        exc = z["exceptions"]
        r.add("costs_"+p,
              f"{name} One with the tool strictly beats the Edit limit for ratios in ({lo}, {hi}). "
              f"The interval shared by both weightings and all single-owner deletions is ({left}, {right}). "
              "All 36 two-owner deletions preserve the unit-price advantage. One of 84 triples gives a tie.",
              common, n, "pairs at a common damage to miss price ratio", RUN+"mailbox_control.prices",
              [prices+"/costs",prices+"/deletions",prices+"/common_interval"],
              "Post hoc reweighting of fixed choices and a best-in-sample decoder. Owner subsets have no sampling interpretation.",
              ("handoff",),"derived limit")
        r.add("conflicts_"+p,
              f'{name} One changed action in {len(exc["edit_cannot_reproduce_one_action"])} pairs with identical Edit text. '
              f'Edit changed text in {len(exc["one_action_cannot_reproduce_edit"])} pairs with identical One actions.',
              common, n, "pairs", RUN+"mailbox_control.prices",[prices+"/exceptions",prices+"/rows"],
              "Actions use the parsed letter. Exact text includes whitespace, failed replacements and KEEP.")
        views = []
        for view in ("raw", "count", "posterior"):
            x = value["views"][view]
            t = x["policies"]["one"]["unique"]
            check(x["per_endpoint"] == 1000, "hidden mass denominator")
            views.append(f'{view.title()} {t["kept"]+t["repaired"]} versus {x["replies"]["edit"]["ceiling"]}')
        r.add("hidden_limit_"+p, name+" One plus the tool versus the best Edit decoder. "+", ".join(views)+".",
              "Ten projects with two installations and producers at five agreement rates", 2000,
              "tenths of expected assignments per view", cmd, [root+"/views"],
              "In-sample upper bound with the varying evidence hidden. The restriction would fail if the decoder could reread the prompt.")


def challenge(r):
    family = F(0)
    for p, name in MODEL.items():
        k = "reissue/results.json#/profiles/"+p
        x = r.get(k)
        n, a = x["n"], x["same_action"]
        f = 1-F(x["minimum_disagreement"])
        bound = f**n
        check(bound == F(x["all_match_bound"]) and bound <= F(1,40) < f**(n-1), "private threshold")
        check(x["rejects_restricted_class"] == (a == n), "private outcome")
        family += bound
        r.add("repeat_audit_"+p,
              f'{name} matched {a}/{n} earlier choices on {x["distinct"]} distinct histories. Maximum probability of a perfect match under the restriction is {float(bound):.6f} to six decimals.',
              "Private draws with replacement on one deliberately selected Go CSV context", n,
              "fresh draws", RUN+"reissue.score", [k],
              "Conditional on the earlier answers and without side information beyond four adaptive position reads per new draw. Imitation of choices is separate from task success.")
        g = "global_read/results.json#/"+p
        v = r.get(g)
        check(v["raw_matches"] == 60 and v["repeats"] == n and v["distinct_repeats"] == x["distinct"],
              "imitation")
        r.add("global_"+p,
              f'A post hoc prefix and count rule matches all 60 {name} choices and all {n} repeats. It chooses the lower-risk program {v["lower_risk"]} times in the original block.',
              "The same selected Go CSV context", 60, "original histories", RUN+"global_read.check", [g],
              "Counts can require all positions. The rule was chosen after inspecting the full block. Its exceptions reduced imitation on the other contexts.",
              kind="counterexample")
    check(family < F(49,1000), "joint upper limit")


def files(r):
    keys = [f"file_audit/counts.json#/{p}" for p in "gt"]
    counts = Counter()
    false_switches = 0
    for k in keys:
        x = r.get(k)
        counts.update(x["kinds"])
        endpoints = x["outcomes"]
        false_switches += endpoints["upstream"]["switch"]
        for label in ("delivered_shown","delivered_joint"):
            tab = endpoints[label]
            check(tab.get("switch",0) == 0 and tab["start"]+tab["neither"] == 720, "alternate input")
    check(sum(counts.values()) == 1440 and set(counts) == set("same cosmetic logic keep syntax context".split()),
          "source accounting")
    r.add("all_files",
          f'{counts["keep"]} KEEP, {counts["same"]} unchanged after insertion, {counts["cosmetic"]} formatting or documentation only, {counts["logic"]} other changes and {counts["syntax"]+counts["context"]} rejected. No delivered switch even on the displayed input.',
          "Both profiles, every Python pilot view",1440,"Edit replies",RUN+"file_audit.verify --grades",keys,
          "Independent semantic reconstruction on recorded inputs and splice patterns. An accepted change can satisfy neither behavior.")
    r.add("source_only",
          f"{false_switches} responses uniquely match the alternative by project tests alone but fail the displayed call.",
          "Both profiles, every Python pilot view",1440,"Edit replies",RUN+"file_audit.verify --grades",keys,
          "All cases come from one Python-Markdown direction. The reference already fails a test for Boolean parsing.")
    root = "file_audit/recovery.json#/"
    item, = r.get(root+"programs").values()
    good = item["alternative_passes"]
    check(good["named"] == [4,8] and good["override"] == [14,26] and
          sum(n for k,(s,n) in good.items() if k not in ("named","override") and s == n) == 29,
          "import recovery")
    r.add("salvage",
          "Restoring imports recovers 29/29 default calls but loses 16/34 explicit options and one project test.",
          "One recovered more-itertools function repeated across 36 replies",63,"client calls",
          RUN+"file_audit.recover",[root+"programs",root+"salvaged"],
          "Post hoc sensitivity only. All original rejection decisions remain fixed.")
