"""Trace the two endpoint changes without treating a mass as a sampled label."""
from fractions import Fraction as F
from ..record import check
from ..article.pilot import summary, VIEWS, MODEL
from .register import RUN


def edit_claims(r):
    prefix = "transfer/results.json#/by_profile"
    src = r.get(prefix)
    data, _ = summary({"by_profile": src})
    replay = RUN+"transfer.score"
    check(len(data)==7, "transfer interfaces")
    for profile, name in MODEL.items():
        key = prefix+"/"+profile+"/interfaces/"
        for mode in ("pair","one","edit"):
            arm = r.get(key+mode)
            for tag,n in VIEWS.items():
                row,strict = arm["guarded"][tag],arm["strict"][tag]
                check(row["rows"]==strict["rows"]==n,"assignment count")
                check(row["valid"]==strict["valid"] and row["valid"]<=n,"incorrect valid count")
                check(row["kept_mass"]-strict["kept_mass"]==row["invalid_working_mass"]
                      and row["repaired_mass"]==strict["repaired_mass"],"fallback arithmetic")
                check(row["invalid_working_mass"]+row["invalid_faulty_mass"]==10*(n-row["valid"]),
                      "invalid accounting")
        edit = r.get(key+"edit")
        raw, mask, confirmed = [edit["guarded"][v] for v in ("raw","masked","confirmed")]
        delta = [(raw[k]-5*mask[k]) for k in ("kept_mass","repaired_mass")]
        check(all(abs(dp/1000-edit["raw_minus_masked"][metric])<1e-11
                  for dp,metric in zip(delta,("preservation","repair"))),"endpoint difference")
        check(sum(edit["status"].values())==720,"dispositions")
        p,rp = (f"{v/10:+.1f}" if v else "0.0" for v in delta)
        test = ("met" if delta[0]>=50 and delta[1]>-50 else "missed")
        title = "main_edit" if profile=="t" else "alternate_edit"
        label = "Primary" if profile=="t" else "Alternate"
        r.add(title,
              f"{name} Edit {test} the joint point targets. Raw minus Masked gave {p} points of preservation and {rp} points of repair.",
              f"{label} pilot profile, 200 Raw responses and 40 Masked controls across ten projects",
              10,"paired projects",replay,
              [key+"edit/guarded",key+"edit/strict",key+"edit/sensitivity",key+"edit/status"],
              "Guarded delivery. For preservation and repair the respective numerators in tenths are "
              f"{raw['kept_mass']} and {raw['repaired_mass']} per 1,000 in Raw, "
              f"{mask['kept_mass']} and {mask['repaired_mass']} per 200 in Masked. "
              "Eligibility requires at least +5 points and strictly above −5 points respectively. No population test.",
              ("delivered","delivery"))
        counts = [confirmed[k] for k in ("kept_mass","repaired_mass")]
        check(all(x%10==0 for x in counts),"confirmation mass")
        r.add("confirmed_"+profile,
              f"{name} Edit preserved {counts[0]//10} of 40 and repaired {counts[1]//10} of 40 on binding requests.",
              "Client confirmation with a five-match log, guarded delivery",80,
              "explicit requests",replay,[key+"edit/guarded/confirmed",key+"edit/strict/confirmed"],
              "The requirement is supplied. A correct deployment can reflect the fallback after invalid delivery.",
              ("delivered",))
        slopes = []
        for mode in ("pair","one","edit"):
            rates = r.get(key+mode+"/rates/raw")
            check(set(rates)=={"1","4","5","6","9"} and all(x["rows"]==40 for x in rates.values()),
                  "follow denominators")
            slopes.append(rates["9"]["follow"]-rates["1"]["follow"])
        p1,p2,p3 = [f"{s:+d}" if s else "0" for s in slopes]
        r.add("follow_"+profile,
              f"For {name}, changing Raw agreement from one to nine changed producer following by {p1} of 40 for Pair, {p2} for One and {p3} for Edit.",
              "Ten projects, two starts and two producers",40,"matched endpoint pairs per interface",
              replay,[key+mode+"/rates/raw" for mode in ("pair","one","edit")],
              "A file implementing neither behavior never follows. The comparison measures delivered behavior under guard. It does not identify a failed file’s intended behavior.")
        for mode in ("pair","one","edit"):
            y = r.get(key+mode+"/guarded")
            counts = [y[v]["kept_mass"]+y[v]["repaired_mass"] for v in ("raw","count","posterior")]
            check(all(0<=c<=2000 for c in counts),"success masses")
            check(all(F(str(data[1+3*list(MODEL).index(profile)+("pair","one","edit").index(mode)][8+i]))
                      ==F(c,20) for i,c in enumerate(counts)),"success column")
        success = [r.get(key+mode+"/guarded/raw") for mode in ("pair","one","edit")]
        totals = [z["kept_mass"]+z["repaired_mass"] for z in success]
        r.add("interfaces_"+profile,
              f"{name} Raw achieved {totals[0]}/2,000 for Pair, {totals[1]}/2,000 for One and {totals[2]}/2,000 for Edit.",
              "Two starts, two producers, ten projects and five log histories",
              2000,"tenths of expected assignments per interface",replay,
              [key+mode+"/guarded" for mode in ("pair","one","edit")],
              "Each rate comes from 200 answers. Request weights come from the specified runner. No observed user labels.",
              ("delivered",))
