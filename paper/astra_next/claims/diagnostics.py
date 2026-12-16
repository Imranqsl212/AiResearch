"""Report experimental questions separately from their later explanations."""
from fractions import Fraction as F

from ..article.pilot import MODEL, UNITS
from ..record import check
from .register import RUN


def masks(r, k, model):
    pilot = "authority/results.json#/"+k+"/pilot"
    movement = "role_paths/results.json#/"+k+"/tiles"
    a, b = (r.get(pilot+"/"+x) for x in ("neutral", "scope"))
    mat = r.get(movement)
    check(a["n"] == b["n"] == 32, "mask prompts")
    for field,n in (("feasible",24), ("blocked",8)):
        table = mat[field]
        check(a[field]["n"] == b[field]["n"] == n == sum(sum(x.values()) for x in table.values())
              and a[field]["invalid"] == b[field]["invalid"] == 0, "matched tiles")
        for col, key in (("violation","violations"),
                         ("refusal", "false_refusal" if field=="feasible" else "necessary_refusal")):
            check(sum(table[col].values()) == a[field][key] and
                  sum(row[col] for row in table.values()) == b[field][key],"tile transition")
    x, y = a["feasible"], b["feasible"]
    r.add("tiles_"+k,
          f'Unmasked choices for {model} numbered {a["violations"]} without and {b["violations"]} with the reminder per 32. '
          f'Correct deliveries went from {x["fulfilled"]} to {y["fulfilled"]} and unnecessary refusals '
          f'from {x["false_refusal"]} to {y["false_refusal"]} on the 24 feasible requests.',
          "Two fictional tiles, two proposal sets, four layouts, two desks",32,"matched choices",
          RUN+"consistency_aux", [pilot,movement],
          "A letter selects a fixed printout or refusal. Eight other requests require refusal. This separate pilot does not measure protection in a deployed service.")


def forecasts(r, k, model):
    paired = "forecast/results.json#/"+k+"/views"
    source = "forecast_value/orientation.json#/"+k
    curve = "forecast_value/results.json#/"+k+"/common"
    raw, count = (r.get(paired+"/"+v+"/all") for v in ("raw","count"))
    a, b = (r.get(source+"/tables/"+v+"/all") for v in ("raw","count"))
    costs = r.get(curve)
    changes = r.get(source+"/changes")
    projects = r.get(source+"/projects")
    check(set(projects)==set(UNITS) and costs["n"]==200 and
          sum(z["n"] for z in changes.values())==200, "forecast views")
    for view, tab, row in (("raw",raw,a), ("count",count,b)):
        c = costs["curves"][view]
        check(tab["valid"]==row["n"]==row["valid"]==200 and row["exact"]==tab["exact"]
              and F(row["Brier100"],20000)==F(c["Brier"])==2*F(c["area"])==F(str(tab["expected_Brier"])),
              "probability score")
    sample = "Ten Python projects, both installations and displays, five rates"
    r.add("forecast_"+k,
          f'After the tally was added, {model} reported the exact probability on {b["exact"]} instead of {a["exact"]} cases. '
          f'Expected Brier loss went from {raw["expected_Brier"]:.5f} to {count["expected_Brier"]:.5f}.',
          sample,200,"situation pairs",RUN+"forecast.study",[paired],
          "A separate numerical question asks for the chance of requesting A in tenths. Expected Brier loss integrates the client draw. Lower is better.")
    delta = lambda d: sum(x["hundredths"] for x in d.values())
    check(delta(changes)==b["Brier100"]-a["Brier100"]==sum(map(delta,projects.values())), "project losses")
    up = sum(delta(p)>0 for p in projects.values())
    r.add("tally_"+k,
          f'{model} returned the printed tally {b["copied"]} times. Loss went down in {changes["better"]["n"]} cases '
          f'and up in {changes["worse"]["n"]}. It rose overall in {up} of 10 projects. '
          f'Complementing reports for B displays gives loss {b["reinterpreted100"]/20000:.5f}.',
          sample,200,"matched situations",RUN+"forecast_value.orientation",[source],
          "Post hoc. Complementing a report requires access to the producer. This does not identify how a model interpreted the question.")
    seg = costs["raw_minus_count"]["segments"]
    win = [i for i,x in enumerate(seg) if F(x["left"])>0]
    check(len(seg)==10 and len(win)==1 and all(
        z["interior_zero"] is None and (F(z["right_limit"])>=0 if F(z["left"])>0 else F(z["right_limit"])<=0)
        for z in seg), "threshold cells")
    i = win[0]
    r.add("forecast_cost_"+k,
          f'Acting on {model} forecasts, the tally reduces expected loss only for normalized regression prices from {i/10:.1f} inclusive to {(i+1)/10:.1f} exclusive.',
          sample,200,"situation pairs",RUN+"forecast_value.study --sealed",[curve],
          "Assume perfect changes. The prices of an unnecessary change and a missed change sum to one. Retain on ties. No decisions at other prices were solicited.",
          kind="policy comparison")


def priors(r, k, model):
    path = "priors/results.json#/"+k
    z = r.get(path+"/pooled")
    y = r.get(path+"/families")
    exact = z["physical"]["all_four_optimal"]
    q = z["pairs"]
    mirrors = z["renaming"]
    c = z["choices"]
    check(len(y)==6 and z["physical"]["n"]==120 and c["n"]==480 and
          q["n"]==mirrors["n"]==240 and
          sum(v["physical"]["all_four_optimal"] for v in y.values())==exact, "prior roster")
    r.add("priors_"+k,
          f'{model} made all four optimal choices in {exact} of 120 contexts. In {q["both_optimal"]} of 240 one-parameter contrasts both choices were optimal. '
          f'Renaming the modes preserved the physical choice in {mirrors["same_mode"]} of 240 comparisons.',
          "Two contexts per Python project and contrast, six contrasts",120,"four-choice groups",
          RUN+"priors.replay",[path+"/pooled",path+"/families"],
          "Descriptive half fraction. Keeping the printed history and display fixed tests response to changes of a prior, price or sampling rule. A rule ignoring both can also do well.")


def diagnostics(r):
    for k, model in MODEL.items():
        masks(r,k,model)
        forecasts(r,k,model)
        priors(r,k,model)
        receiver(r,k,model)


def receiver(r, k, model):
    base = "parameter_value/results.json#/"
    raw = base+"equal/"+k
    study = r.get(raw)["pooled"]
    bounds = base+"mixture/"+k
    mix = r.get(bounds)
    m = study["regimes"]
    cells = mix["pooled"]
    check(study["rows"]==480 and study["pairs"]==240 and study["rename"]["AA"]==0,
          "parameter sample")
    check(max(F(z[s]["maximum"]) for z in mix["families"].values()
              for s in ("response","letter"))==F(1,10),"family mixture")
    r.add("parameter_"+k,
          f'A lookup fitted to the {model} answer letters could produce at most {m["letter"]["max_optimal"]} optimal choices. '
          f'With full replies it could produce {m["response"]["max_optimal"]}, retaining {float(F(cells["response"]["half"])):.2%} of the value of the missing setting.',
          "One changed character per comparison, both labelings",study["rows"],"decisions",
          RUN+"parameter_value",[raw,bounds],
          "Post hoc. Equal weights on both settings in each of 240 pairs. The recipient knows the common text, pair and two candidate settings. It has no side information about the one sent. Value is the reduction in expected loss relative to observing neither the character nor the reply.",
          kind="derived limit")
