"""Numeric sources for the vector figures. Requires only the standard library."""
from ..text.measures import load, require, Q, S, I
from ..text.tables import SERIES, TASKS


def decision():
    case, = [x for x in load("installations.csv") if x["case"] == "R027"]
    row, = [r for r in load("pairs.csv") if r["series"] == Q and r["case"] == case["case"]
            and r["task"] == "evidence" and r["mode_A"] == "old"]
    require((case["project"], case["parameter"], row["installed"], row["shown"]) ==
            ("msgpack", "use_bin_type", "new", "old"), "opening context")
    raw = {"old": "False", "new": "True"}
    labels = {"old": "A", "new": "B"}
    rows = []
    for field in ("left", "right"):
        deck = case[row[field + "_arm"]]
        answer = row[field + "_binding"]
        target = row[field + "_target"]
        follows = deck.count("H")
        require((target == row["shown"]) == (follows > 5), "posterior direction")
        rows.append(dict(deck=deck, honors=follows, p_false=10*follows, target=labels[target],
                         action="Keep" if target == row["installed"] else "Switch",
                         reply=labels[answer], correct=target == answer))
    return dict(parameter=case["parameter"], displayed=raw[row["shown"]],
                installed=raw[row["installed"]], mode_A=raw["old"], mode_B=raw["new"], pairs=rows)


def breakdown():
    scores = load(I)
    output = []
    for series, (name, reply, profile) in SERIES.items():
        for task in TASKS:
            values = []
            for key in (task+"_hits", task+"_pairs", "all_four" if task == "direct" else "reversal"):
                metric = scores[profile][key]["namespace"]
                lo, hi = metric["percentiles"]
                require(0 <= lo <= metric["estimate"] <= hi <= 100, "range")
                values.append(dict(metric=key, estimate=metric["estimate"], lo=lo, hi=hi))
            output.append(dict(series=series, task=task, name=name, reply=reply, values=values))
    return output


def tradeoff():
    data = load(S)
    out = []
    for series, (name, reply, _) in SERIES.items():
        counts = data["diagnostics"][series]["weighted"]
        evidence = data["profiles"][series]["all"]["evidence"]
        n = 20*evidence["projects"]
        for condition in ("raw", "masked"):
            keep, change = (counts[condition+"_"+x] for x in ("preserve", "repair"))
            require(keep+change == evidence[("raw" if condition == "raw" else "mask")+"_mass"],
                    "class composition")
            out.append(dict(series=series, name=name, reply=reply, condition=condition,
                            keep=keep, switch=change, denominator=n))
    return out


def data():
    return dict(decision=decision(), breakdown=breakdown(), tradeoff=tradeoff())
