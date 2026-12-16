"""Trace the fixed histogram study independently from the initial 60-word intervention."""
from .register import RUN, MODELS, check


def paired(r):
    s = "paired_design/sizes.json#/"
    rows = [r.get(s+str(i)) for i in range(4)]
    check([v["m"] for v in rows]==[3,5,7,9] and
          [v["mixed_minimum"] for v in rows]==[12,40,140,504] and
          sum(v["sets_checked"] for v in rows)==52316, "mixed sizes")
    r.add("mixed_size","With five requests for each label, at least 40 distinct balanced executions are necessary and sufficient to exclude perfect fixed mixed five-position readers at the sharp adaptive four-position ceiling.",
          "Two equal label histograms and four or six agreements",40,"rows in the smallest such block",
          RUN+"paired_design",[s+str(i) for i in range(4)],
          "The proof treats odd group sizes. The program checks finite cases, including all 250 mixed projections for five positions per group.",kind="bound")
    data = "balanced_history/results.json#/"
    d = "balanced_history/pairing.json#/"
    scores, copies, swaps = [], [], []
    for k,label in MODELS:
        v = r.get(data+k)
        m = r.get(d+"profiles/"+k)
        check(v["all"]["n"]==v["all"]["valid"]==640 and
              v["all"]["optimal"]==m["primary"]==320+v["rate"]["6"]["follow"]-v["rate"]["4"]["follow"],
              "balanced history outcomes")
        check(m["n"]==320 and m["net"][:2]==[m["primary"]-320]*2 and
              m["missing"]==[0,0,0], "matching net")
        check(v["repeat_valid"]==len(v["repeats"])==128, "repeat validity")
        check(v["repeat_disagree"]==sum(not t["same"] for t in v["repeats"]), "repeat action")
        scores.append(f'{label} {m["primary"]}')
        copies.append(f'{label} {v["repeat_disagree"]}')
        lo,hi = m["gain"][:2]
        swaps.append(f"{label} {lo}" if hi==lo else f"{label} {lo} to {hi}")
    r.add("cycle_policy","With both letter histograms fixed, the counts of lower-risk decisions were "+", ".join(scores)+".",
          "16 code contexts, 40 execution rows each",640,"choices per profile",
          RUN+"balanced_history.study",[data+p+"/all" for p,_ in MODELS],
          "Each fixed decision gets 320. Four adaptive reads can reach 448. A different schedule precludes isolating an effect of letter counts.")
    r.add("later_repeats","Disagreements on preselected copies numbered "+", ".join(copies)+".",
          "Raw choices, Flags and extreme controls from the earlier study",128,"pairs per profile",
          RUN+"balanced_history.study",[data+p+"/repeats" for p,_ in MODELS],
          "The repeated rows were selected by index and do not cover the 40 new histories.")
    r.add("swap_range","Gains from inversion to following over all common single-swap matchings numbered "+", ".join(swaps)+".",
          "16 contexts and a shared perfect matching on 20 low and 20 high histories",320,"pairs per profile",
          RUN+"exchange_check --sealed",[d+"profiles",d+"contrasts",d+"matchings"],
          "Each matching reuses the same responses. Net agreement is invariant. The 16,829 matchings are not sampling replicates.",kind="bounds")


def fresh(r):
    from fractions import Fraction as F
    key = "reply_law/results.json#/profiles/"
    values = []
    for k,label in (("t","Qwen3"),("g","Granite")):
        d = r.get(key+k)
        w = d["context_witness"]
        same = F(w["mass"])
        rate = F(w["alternative"])
        n = len(w["contexts"])
        a = d["summary"]
        check((1-rate)**n==same==F(d["partitions"]["context"]["mass"]) and same>F(1,20),
              "joint response event")
        check(a["hit"]-2*n*rate==a["decoder"]+n*rate==F(w["each_mean"]),
              "service null")
        values.append(f"{label} {100*float(same):.2f}%")
    r.add("fresh_answers","Under a null of no positive mean advantage, the largest probabilities of reproducing each exact set of 160 answers are "+", ".join(values)+".",
          "Fixed confirmations and separate stochastic response laws for each profile",40,
          "independent contexts per profile",RUN+"reply_law.study",
          [key+k for k in "tg"],
          "Counterexamples with arbitrary dependence within each context. The numbers concern hypothetical service laws. No service variability was estimated.",kind="bound")
