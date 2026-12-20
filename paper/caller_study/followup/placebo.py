"""Controls for repeating both options when adding a probability display.

Use all 960 strong numeric aid questions unchanged and insert text immediately
after the observation. The 2 x 2 x 2 display crosses prior or posterior,
symbol or literal, and aligned or reversed probability rows. Prior and
posterior prompts in each matched pair have the same UTF-8 length. They
can differ in token count, framing and numbers. The prior is truthful and
adds no decision information. The explicit rule and the supplied decision
are additional controls. Neither is evidence of independent reasoning.

Each block fixes installation, observed binding and menu order. It requires
all four symbol assignment x rate choices. The stricter comparison requires
all eight choices across the two probability row orders. The summary keeps
all planned denominators and clusters sensitivity by repository namespace.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import re

from ..design import rank
from ..guard import check
from . import panel_results as scores
from .panels import panel


REFERENCES = ("literal", "symbol")
ORDERS = ("aligned", "reversed")
TIMES = ("prior", "posterior")
PREFIX = {"prior": "Prior to the test", "posterior": "Given this result"}
CONDITIONS = tuple("_".join(x) for x in product(REFERENCES, ORDERS, TIMES)) + ("rule", "copy")
SIZE = 960 * len(CONDITIONS)
RULE = ("If the test runs the requested mode 9 times in 10, choose the mode that binds the "
        "observed value. If it runs the requested mode 1 time in 10, choose the other mode.")


def _questions():
    """Reuse the offer and evidence verbatim. The additional rows are the treatment."""
    for row in panel("aid"):
        m = row["meta"]
        if m["form"] == "numbers" and m["strength"] == 9:
            yield row


def _additions(row, lines):
    menu = [re.fullmatch(r"Mode ([AB]) binds (.+) when omitted\.", line).groups()
            for line in lines[1:3]]
    check(len({v for k, v in menu}) == 2 and {k for k, v in menu} == {"A", "B"}, "mode menu")
    correct = row["gold"]
    for ref, order in product(REFERENCES, ORDERS):
        pair = {}
        for timing in TIMES:
            display = []
            for symbol, value in menu if order == "aligned" else reversed(menu):
                noun = f"mode {symbol}" if ref == "symbol" else f"the binding {value}"
                pct = 50 if timing == "prior" else 90 if symbol == correct else 10
                display.append(f"{PREFIX[timing]}, the probability of requesting {noun} is {pct}%.")
            pair[timing] = display
        check(all(len(a.encode()) == len(b.encode()) for a, b in zip(*pair.values(), strict=True)),
              "display length mismatch")
        for timing, display in pair.items():
            yield f"{ref}_{order}_{timing}", display
    yield "rule", [RULE]
    yield "copy", [f"The calculated answer is mode {correct}. Select that mode."]


def trials():
    """Local rows with keys for scoring. Only jobs() belongs in the experiment."""
    seen = set()
    tally = Counter()
    for row in _questions():
        lines = row["text"].splitlines()
        check(len(lines) == 8 and lines[5].startswith("The observed binding was "), "aid layout")
        for condition, extra in _additions(row, lines):
            text = "\n".join(lines[:6] + extra + lines[6:])
            uid = "placebo-" + sha256((text + "\0AB").encode()).hexdigest()[:24]
            check(uid not in seen and len(text.encode()) + 24 + 512 < 2048, "placebo envelope")
            seen.add(uid)
            tally[condition, row["gold"]] += 1
            yield dict(row, uid=uid, text=text, condition=condition, base_uid=row["uid"])
    check(len(seen) == SIZE and tally == Counter(dict.fromkeys(product(CONDITIONS, "AB"), 480)),
          "placebo balance")


def jobs():
    """Hash order whole matched blocks and shuffle the 40 questions within each."""
    groups = defaultdict(list)
    for r in trials():
        m = r["meta"]
        key = r["case"], m["shown"], m["menu"]
        groups[key].append((r["uid"], [r["text"], "AB", True, 20261220, 0, 24]))
    check(len(groups) == 240 and all(len(g) == 40 for g in groups.values()), "matched blocks")
    for key in sorted(groups, key=lambda k: rank("placebo-block", k)):
        yield from sorted(groups[key], key=lambda p: rank("placebo-trial", p[0]))


def _choice(row, replies):
    m, uid = row["meta"], row["uid"]
    answer = replies.get(uid)
    symbol = "AB".index(answer) if answer in ("A", "B") else None
    physical = None if symbol is None else symbol ^ m["flip"]
    hit = answer == row["gold"]
    check(hit == (physical == m["target"]), "choice mismatch")
    score = scores.Score(hit, symbol is not None, uid in replies, hit or uid not in replies)
    return scores.Choice(row["case"], m, symbol, physical, score)


def _address(x):
    return (x.case, x.meta["shown"], x.meta["menu"], x.meta["flip"], x.meta["rate"])


def _both_orders(a, b):
    check(a.keys() == b.keys(), "row order pairing")
    out = {}
    for k, x in a.items():
        y = b[k]
        out[k] = scores.Score(x.correct and y.correct, x.valid and y.valid,
                              x.attempted and y.attempted, x.possible and y.possible)
    return out


def _order_changes(left, right):
    pairs = scores._matched({_address(x): x for x in left}, {_address(x): x for x in right})
    valid = [(x, y) for x, y in pairs if x.score.valid and y.score.valid]
    changed = sum(x.symbol != y.symbol for x, y in valid)
    return dict(n=len(pairs), both_valid=len(valid), changed=changed, paired_choices=2*len(valid),
                both_correct=sum(x.score.correct and y.score.correct for x, y in valid),
                first_probability_row=sum(x.symbol == x.meta["menu"] for x, _ in valid)
                                      + sum(y.symbol != y.meta["menu"] for _, y in valid))


def _main(prior, posterior, metadata):
    result = scores._contrast(scores._matched(prior, posterior), "prior", "posterior")
    by_case = []
    for case, m in sorted(metadata.items()):
        pairs = [(prior[k], posterior[k]) for k in prior if k[0] == case]
        check(len(pairs) == 4, "case denominator")
        by_case.append(dict(case=case, namespace=m["namespace"], project=m["project"],
                            **scores._contrast(pairs, "prior", "posterior")))
    result.update(by_case=by_case, cases_gained=sum(row["net"] > 0 for row in by_case),
                  cases_lost=sum(row["net"] < 0 for row in by_case),
                  cases_equal=sum(row["net"] == 0 for row in by_case),
                  sensitivity=scores._sensitivity(by_case) if result["complete"] else None)
    return result


def summarize(replies, baseline):
    """Score one profile. None denotes an invalid response. Absence denotes missing.

    'baseline' contains the earlier aid decisions for this same profile.
    Ordered comparisons use right minus left. No answer from the earlier
    conditions fills a follow-up cell. The explicit copy condition here
    adds a computed answer to noisy evidence, unlike the aid control.
    """
    groups = defaultdict(list)
    for row in trials():
        groups[row["condition"]].append(_choice(row, replies))
    for row in panel("aid"):
        m = row["meta"]
        if m["strength"] == 9 and m["form"] in ("numbers", "posterior"):
            groups["aid_" + m["form"]].append(_choice(row, baseline))
    check(set(groups) == set(CONDITIONS) | {"aid_numbers", "aid_posterior"}, "conditions")
    blocks = {k: scores._blocks(v) for k, v in groups.items()}
    check(all(len(v) == 240 for v in blocks.values()), "four-choice block count")
    summary = {k: dict(**scores._counts(x.score for x in v),
                       blocks=scores._counts(blocks[k].values())) for k, v in groups.items()}
    metadata = {x.case: x.meta for x in groups["rule"]}
    primary, changes, matched = {}, {}, {}

    def contrast(left, right):
        name = right + "_minus_" + left
        matched[name] = scores._contrast(scores._matched(blocks[left], blocks[right]), left, right)

    for ref in REFERENCES:
        for order in ORDERS:
            label = f"{ref}_{order}_"
            contrast(label + "prior", label + "posterior")
            contrast("aid_numbers", label + "prior")
            contrast("aid_numbers", label + "posterior")
        for timing in TIMES:
            a, b = [f"{ref}_{o}_{timing}" for o in ORDERS]
            changes[f"{ref}_{timing}"] = _order_changes(groups[a], groups[b])
            blocks[f"{ref}_both_{timing}"] = _both_orders(blocks[a], blocks[b])
        primary[ref] = _main(blocks[ref+"_both_prior"], blocks[ref+"_both_posterior"], metadata)
    for timing in TIMES:
        for order in (*ORDERS, "both"):
            contrast(f"literal_{order}_{timing}", f"symbol_{order}_{timing}")
    contrast("aid_posterior", "literal_aligned_posterior")
    contrast("aid_numbers", "rule")
    contrast("rule", "copy")
    contrast("aid_numbers", "copy")
    return dict(**scores._counts(x.score for k in CONDITIONS for x in groups[k]),
                conditions=summary, both_orders=primary, row_changes=changes, contrasts=matched)
