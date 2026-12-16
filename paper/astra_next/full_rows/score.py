"""Fixed-rule agreement, repetition, relevance and position diagnostics on the C35 plans."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from math import comb

from ..global_read import check as rules
from ..interfaces import parse
from ..record import ROOT, RUNS, check, create, dump, finished
from ..usage.reader import regular
from . import design as d

PREDICTORS = ("simple", "constant", "shared")
CONTRASTS = (("simple", "constant"), ("shared", "constant"), ("simple", "shared"))
FLIP = str.maketrans("01", "10")
RESULTS = d.HERE/"results.json.gz"


def observation(row, end):
    m = dict(row["meta"])
    m["anchor"] = m.pop("shared")
    word = rules.executed(row["prompt"])
    return dict(m, missing=end is None, answer=parse(end) if end is not None else None,
                **d.predictions(m["profile"], word))


def matched(items, a, b):
    """The two guesses for a missing reply have to face the same answer."""
    table = Counter((r[a] == r["answer"], r[b] == r["answer"]) for r in items if not r["missing"])
    gain, loss = table[True, False], table[False, True]
    unknown = sum(r["missing"] and r[a] != r[b] for r in items)
    return dict(gain=gain, loss=loss, both=table[True, True], neither=table[False, False],
                disagree=sum(r[a] != r[b] for r in items), missing_disagree=unknown,
                net_bounds=[gain-loss-unknown, gain-loss+unknown])


def bounds(pairs):
    """Sharp marginal counts and matched differences for one validated, padded roster."""
    profiles = {row["meta"]["profile"] for row, _ in pairs}
    check(len(pairs) == d.N and len(profiles) == 1, "supply one full roster padded with None")
    p, = profiles
    sample = [observation(row, end) for row, end in pairs if d.primary(row["meta"])]
    expected = {m for m in d.MASKS if m.count("1") in (4, 6)} - set(d.originals(d.context(p)))
    check(len(sample) == len(expected) == 360 and {r["active_mask"] for r in sample} == expected,
          "wrong primary support")
    missing = sum(r["missing"] for r in sample)
    scores = {}
    for key in PREDICTORS:
        n = sum(r["answer"] == r[key] for r in sample)
        scores[key] = [n, n+missing]
    return dict(profile=p, assigned=len(sample), received=len(sample)-missing, missing=missing,
                invalid=sum(not r["missing"] and r["answer"] is None for r in sample),
                match_bounds=scores, **{a+"_minus_"+b: matched(sample, a, b) for a, b in CONTRASTS})


def agreement(items):
    check(items and not any(x["missing"] for x in items), "incomplete agreement set")
    out = dict(n=len(items), invalid=sum(x["answer"] is None for x in items))
    for k in PREDICTORS:
        out[k] = sum(x[k] == x["answer"] for x in items)
    for a, b in CONTRASTS:
        gap = matched(items, a, b)
        check(gap.pop("net_bounds") == [out[a]-out[b]]*2 and gap.pop("missing_disagree") == 0,
              "matched accounting")
        out[a+"_minus_"+b] = dict(gap, net=out[a]-out[b])
    return out


def rates(items):
    """Truth uses active matches even when the unrelated runner varies."""
    n = len(items)
    answers = Counter(x["answer"] for x in items)
    ties = sum(r["matches"] == 5 for r in items)
    optimum = expected = 0
    for r in items:
        y, q = r["answer"], r["matches"]
        if y is not None:
            optimum += (q > 5 and y == "B") or (q < 5 and y == "A")
            expected += q if y == "B" else 10-q
    return dict(n=n, A=answers["A"], B=answers["B"], invalid=answers[None], ties=ties,
                eligible=n-ties, lower_risk=optimum, expected_correct_numerator=expected,
                expected_correct_denominator=10*n)


def moves(pairs):
    """Transitions in displayed letters. Count a signed change only on valid pairs."""
    counts = Counter(a+b if a and b else "invalid" for a, b in pairs)
    return dict(n=sum(counts.values()), net=counts["AB"]-counts["BA"],
                **{key: counts[key] for key in ("AA", "AB", "BA", "BB", "invalid")})


def curve(lookup):
    out = {}
    for q, n in enumerate(d.BINOMIAL):
        group = [x for m, x in lookup.items() if m.count("1") == q]
        check(len(group) == n, "wrong match stratum")
        cell = rates(group)
        # Every unordered pair at this q, including those with an invalid answer.
        valid = comb(n-cell["invalid"], 2)
        different = cell["A"]*cell["B"]
        cell["within_q"] = dict(same=valid-different, different=different, invalid=comb(n, 2)-valid)
        out[str(q)] = cell
    return out


def comparisons(arms):
    """Match the two arms by displayed agreement pattern, including their distinct rank masks."""
    letters = {a: {m: r["answer"] for m, r in table.items()} for a, table in arms.items()}
    low = [m for m in d.MASKS if m.count("1") < 5]
    tie = [m for m in d.MASKS if m.count("1") == 5 and m[0] == "0"]
    paired, positions = {}, {}
    for arm, y in letters.items():
        def contrast(masks):
            return moves((y[m], y[m.translate(FLIP)]) for m in masks)
        paired[arm] = dict(non_ties=contrast(low), ties=contrast(tie),
                           by_low_q={str(q): contrast(m for m in low if m.count("1") == q)
                                     for q in range(5)})
        positions[arm] = {str(j+1): moves((y[m], y[m[:j]+"1"+m[j+1:]]) for m in d.MASKS if m[j] == "0")
                          for j in range(10)}
    same_mask = {str(q): moves((letters["unrelated"][m], letters["active"][m])
                               for m in d.MASKS if m.count("1") == q) for q in range(11)}
    excess = paired["active"]["non_ties"]["net"]-paired["unrelated"]["non_ties"]["net"]
    return dict(complements=paired, active_minus_unrelated_net=excess, equal_mask=same_mask,
                by_position=positions)


def standardized(curves):
    """Average each match count equally within the two non-tie halves, without rounding."""
    out = {}
    for arm, groups in curves.items():
        b = [Fraction(groups[str(q)]["B"], d.BINOMIAL[q]) for q in range(11)]
        lo, hi = sum(b[:5])/5, sum(b[6:])/5
        out[arm] = dict(low=str(lo), high=str(hi), high_minus_low=str(hi-lo))
    out["active_minus_unrelated"] = str(Fraction(out["active"]["high_minus_low"]) -
                                        Fraction(out["unrelated"]["high_minus_low"]))
    return out


def timing(pairs):
    ends = [end for _, end in pairs]
    return dict(calls=len(ends), invalid=sum(parse(e) is None for e in ends),
                length=sum(e["finish"] == "length" for e in ends),
                input_tokens=sum(e["input_tokens"] for e in ends),
                output_tokens=sum(e["output_tokens"] for e in ends),
                reaches_context=sum(e["input_tokens"]+e["output_tokens"] >= 2048 for e in ends),
                client_us=sum(round(e["seconds"]*1_000_000) for e in ends),
                first_start=ends[0]["started_utc"], last_finish=ends[-1]["finished_utc"])


def summarize(p, pairs):
    check(len(pairs) == d.N and all(e is not None for _, e in pairs), "incomplete schedule")
    items = [observation(r, e) for r, e in pairs]
    check(all(x["profile"] == p for x in items), "wrong profile")
    arms = {arm: {x[arm+"_mask"]: x for x in items if x["arm"] == arm or x["anchor"]}
            for arm in d.ARMS}
    check(all(set(v) == set(d.MASKS) for v in arms.values()), "missing mask")
    anchor, = [x for x in items if x["anchor"]]
    active = list(arms["active"].values())
    primary = [x for x in active if d.primary(x)]
    old = [x for x in active if x["original_id"] is not None]
    check(len(old) == 60 and len(primary) == 360, "primary denominator")
    focus = agreement(primary)
    focus.update(decisions=rates(primary), strictly_better=focus["simple"] > focus["constant"],
                 exact=focus["simple"] == 360,
                 by_q={str(q): agreement([x for x in primary if x["matches"] == q]) for q in (4, 6)},
                 on_trigger=agreement([x for x in primary if x["simple"] != x["constant"]]),
                 otherwise=agreement([x for x in primary if x["simple"] == x["constant"]]))
    check(bounds(pairs)["match_bounds"] == {k: [focus[k], focus[k]] for k in PREDICTORS},
          "inconsistent primary score")
    estimates = dict(original=agreement(old), active=agreement(active),
                     other_q=agreement([x for x in active if x["matches"] not in (4, 6)]),
                     unrelated=agreement(list(arms["unrelated"].values())), physical=agreement(items))
    curves = {arm: curve(table) for arm, table in arms.items()}
    usage = dict(total=timing(pairs),
                 by_round=[timing(pairs[i:i+d.BLOCK]) for i in range(0, d.N, d.BLOCK)],
                 by_dispatch_arm={a: timing([(r, e) for r, e in pairs if r["meta"]["arm"] == a])
                                  for a in d.ARMS})
    return dict(primary=focus, agreement=estimates, curves=curves, arm_rates={
        a: rates(list(v.values())) for a, v in arms.items()}, physical=rates(items),
        anchor={k: anchor[k] for k in ("active_mask", "unrelated_mask", "answer")},
        usage=usage, equal_q_B=standardized(curves), **comparisons(arms))


def repeat_table(matches):
    detail = []
    for earlier, now in matches:
        a, b = parse(earlier), parse(now)
        detail.append(dict(valid=a is not None and b is not None, same_letter=a is not None and a == b,
                           same_text=earlier["response"] == now["response"],
                           same_input_tokens=earlier["input_tokens"] == now["input_tokens"]))
    n = len(matches)
    tab = {k: sum(z[k] for z in detail) for k in ("valid", "same_letter", "same_text", "same_input_tokens")}
    return dict(n=n, distinct=len({e["request_sha256"] for e, _ in matches}), invalid=n-tab["valid"],
                different_letter=tab["valid"]-tab["same_letter"], **tab)


def repeats(p, pairs):
    """All previous wire-identical assignments on this profile, separately by source."""
    lookup = {row["request_sha256"]: end for row, end in pairs}
    groups = defaultdict(list)
    all_pairs, original, others = [], [], {}
    for path in (RUNS/("panel_"+p), RUNS/("cycle_"+p), ROOT/"reissue"/"rosters"/("reissue_"+p)):
        regular(path/"seal.json")
        for row, end in finished(path)[1]:
            sha = row["request_sha256"]
            if sha not in lookup:
                continue
            new = lookup[sha]
            pair = (end, new)
            arm = row["meta"].get("arm", "reissue")
            groups[path.name+"."+arm].append(pair)
            all_pairs.append(pair)
            if path.name == "panel_"+p:
                if arm == "raw":
                    original.append(pair)
                elif arm != "repeat-raw":
                    # Use the first in panel order for the duplicated rank-5 tie.
                    others.setdefault(sha, pair)
    check(len(original) == 60 and len(others) == 7 and len(all_pairs) == (154 if p == "g" else 132),
          "wrong repeat coverage")
    return dict(original=repeat_table(original), other_distinct=repeat_table(list(others.values())),
                all_occurrences=repeat_table(all_pairs),
                by_source={k: repeat_table(v) for k, v in sorted(groups.items())})


def report():
    from .run import admission, chronology
    last = admission()
    folders = {p: d.ROSTERS/("rows_"+p) for p in "gt"}
    for path in folders.values():
        regular(path/"seal.json")
    pairs = {p: finished(path)[1] for p, path in folders.items()}
    check(chronology(pairs, last) == 2*d.N, "incomplete serial schedule")
    return dict(status="complete", profiles={
        p: dict(summarize(p, data), repeats=repeats(p, data)) for p, data in pairs.items()})


def score(write=False):
    result = report()
    body = (dump(result)+"\n").encode()
    if write:
        create(RESULTS, gzip.compress(body, mtime=0))
    check(gzip.decompress(regular(RESULTS).read_bytes()) == body, "changed C35 scores")
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    for p, result in score(parser.parse_args().write)["profiles"].items():
        print(p, dump(result["primary"]), dump(result["usage"]["total"]))
