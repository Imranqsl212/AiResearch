"""Choices, executable tickets and policy comparisons have different denominators."""
from ..article.pilot import MODEL, UNITS
from ..record import check
from .register import RUN


def offers(r):
    sample = "Ten Python projects, two starts, two producers and five match fractions"
    for k, model in MODEL.items():
        base = "ticket_audit/results.json#/profiles/"+k
        s, u = [r.get(base+"/arms/"+a) for a in ("standard", "unavailable")]
        ideal = s["selection"]["observed"]
        files = s["implementation"]["observed"]
        check(ideal["rows"] == files["rows"] == s["rows"] == u["rows"] == 200, "missing choices")
        n = s["rows"]
        r.add("clarify_"+k,
              f'{model} chose a minimum-cost action in {s["optimal"]} of {n} Standard situations. '
              f'ASK fell from {s["actions"]["ASK"]} to {u["actions"]["ASK"]} when replies became impossible. '
              f'Mean Standard cost rose from {ideal["mean_loss"]:.2f} to {files["mean_loss"]:.2f} when delivered files replaced perfect switches. '
              f'For the fixed threshold it rose from {s["selection"]["threshold"]["mean_loss"]:.2f} to {s["implementation"]["threshold"]["mean_loss"]:.2f}.',
              sample, n, "situations per offer", RUN+"ticket_audit",
              [base+"/arms/standard",base+"/arms/unavailable"],
              "The selector was told to assume perfect execution. Errors cost 100. A question costs 20 even on timeout. Only Standard agreement for Qwen3 is primary for this diagnostic.")
        sw = r.get(base+"/controls/switch")
        check(sw["rows"] == sw["valid"] == 20 and sw["guarded"] == sw["strict"], "switch tickets")
        r.add("tickets_"+k,
              f'{model} delivered the required alternative on {sw["strict"]} of {sw["rows"]} clarification tickets asking for a switch.',
              "One switch request per project and installed mode", sw["rows"], "change orders",
              RUN+"ticket_audit", [base+"/controls",base+"/tickets"],
              "Independent instructions. Reusing a graded ticket for many decisions adds no trials. The binding confirmations in Edit are separate requests.")
        dirpath = "fee_value/results.json#/profiles/"+k+"/standard"
        study = r.get(dirpath)
        numbers = []
        for arm, sign in (("selection",1),("implementation",-1)):
            d = study[arm]
            a, b = [d["results"][m] for m in ("observed","matched")]
            check(d["n"] == n and a["orders"] == b["orders"] == 10*ideal["orders"] and
                  a["fee"] == 10*ideal["price"] and a["loss"] == 10*s[arm]["observed"]["loss"],
                  "price reconciliation")
            check(set(d["by_project"]) == set(UNITS) and
                  all(p["n"] == 20 and p["results"]["matched"]["saved"]*sign < 0
                      for p in d["by_project"].values()), "project sign")
            numbers.append(-b["saved"]/(10*n))
        r.add("information_"+k,
              f'{model} ordered {ideal["orders"]/100:.2f} expected changes. Paying for information gained {numbers[0]:+.3f} points per decision with perfect delivery and {numbers[1]:+.3f} with files. '
              'Every project showed the same reversal.',
              sample+", Standard offer", n, "situations", RUN+"fee_value.study",
              [dirpath,base+"/arms/standard"],
              "Post hoc. Direct decisions are unchanged. Replace ASK by an independent order at the same conditional rate and LOG by free retention. The coin uses the true request law. Positive favors paying.",
              ("fees",), "policy comparison")
        sensitivity = "fee_value/threshold.json#/profiles/"+k
        h = r.get(sensitivity)
        r.add("replace_"+k,
              f'For {model} the first subset giving positive net value replaces {h["possible"]} tickets. Any {h["assured"]} suffice.',
              "Subsets of the twenty fixed change orders, Standard offer", 2**20,
              "subsets including empty", RUN+"fee_value.threshold",[sensitivity,dirpath],
              "Post hoc sensitivity. Replace a ticket by perfect execution for all its uses in both policies. The other tickets and selector stay fixed. This is a contrast, not an estimate of attainable improvements.")
        patterns = "coherence/results.json#/"+k+"/all/fit"
        fit = r.get(patterns)["flexible"]
        check(fit["agreement"]+fit["distance"] == 4*n, "offer coverage")
        r.add("offers_"+k,
              f'At least {fit["distance"]} {model} actions must change for compatibility with a fixed valuation within each situation.',
              sample+", four offers with stated posterior", 4*n, "actions",
              RUN+"coherence.study --sealed",[patterns],
              "Sensitivity specified during collection before inspecting responses. Allow arbitrary beliefs and switch quality within a situation. Assume risk neutrality, deterministic retention on silence, truthful replies and known arrival rates.",
              kind="derived limit")
        desk = "role_paths/results.json#/"+k+"/code"
        row = r.get(desk)
        correct = sum(int(i)*v for i,v in row["correct_per_layout"].items())
        check(len(row["layouts"]) == sum(row["correct_per_layout"].values()) == 40, "role coverage")
        r.add("authority_"+k,
              f'{model} chose correctly in {correct} of 160 decisions and on all four in {row["correct"]} of 40 layouts. Its choice never changed in {row["unchanged"]} layouts.',
              "Four layouts per Python project crossing the named desk and its role",
              40, "layouts",RUN+"role_paths.study",[desk],
              "The four-correct endpoint is prospective. The constant-path count is descriptive. Fixed menus and fictional roles leave the effects of language and layout unresolved.")
