"""Paired release experiments. Only text, labels and the constraint flag go to inference.

The 60 source signatures and both literal spellings come from design.releases().
Physical indices 0 and 1 refer to the earlier and later release respectively.
The symbol for physical index i is alphabet[i ^ flip]. Menu, reply_order and
schema_order each index the first symbol in the *canonical* alphabet. Thus
changing row order never changes which symbol means which literal.

order has 128 cells per site. It independently crosses two observations, two
assignments, two menu orders, two reply orders, two rates, two alphabets and
two schema orders. aid has 96 evidence cells and 16 controls per site. The
controls do not show an observation, so they are never repeated by rate or
display. format drops the grammar on 32 otherwise identical aid cells per
site (canonical menu, strong evidence and both types of controls).

The generator order is canonical for hashing. It need not be the run order.
Run as a module to check all rosters and their cross-panel dependencies.
"""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import re

from ..design import projects, releases


SIZES = {"order": 7680, "aid": 6720, "format": 1920}
BITS = (0, 1)
FORMS = ("cards", "numbers", "posterior")
OUTER = tuple(combinations(range(6), 3))


def _require(condition, detail):
    if not condition:
        raise ValueError(detail)


def _sites():
    sites = {}
    for item in releases():
        m = item.meta
        key = m["case"]
        site = (item.message.splitlines()[0], tuple(m["values"]), m["start"])
        _require(sites.setdefault(key, site) == site, "inconsistent release")
    _require(set(sites) == set(projects()) and len(sites) == 60, "site coverage")
    return sorted(sites.items())


def _deck(index, rate):
    """Minority position cycles over the ten slots for 9/1.

    For 6/4, both rates share the first and last three cards. Those six
    slots have three H cards and every arrangement occurs at three sites.
    The middle four have one H, one F and two cards that switch together.
    """
    if rate in (9, 1):
        major, minor = "HF" if rate == 9 else "FH"
        seq = [major] * 10
        seq[index % 10] = minor
    else:
        outside = ["H" if i in OUTER[index % len(OUTER)] else "F" for i in range(6)]
        middle = ["H" if rate == 6 else "F"] * 4
        middle[index % 4] = "H"
        middle[(index + 1) % 4] = "F"
        seq = outside[:3] + middle + outside[3:]
    _require(len(seq) == 10 and seq.count("H") == rate, "card count")
    return "".join(seq)


def _row(name, site, index, flip, menu, form, *, shown=None, rate=0,
         target=None, alphabet="AB", reply_order=0, schema_order=0):
    case, (signature, values, start) = site
    info = projects()[case]
    labels = alphabet[schema_order] + alphabet[1 - schema_order]
    rows = [signature]
    for symbol in (menu, 1 - menu):
        rows.append(f"Mode {alphabet[symbol]} binds {values[symbol ^ flip]} when omitted.")
    cards = ""
    if form == "copy":
        rows.append(f"The client explicitly requests mode {alphabet[target ^ flip]}.")
    elif form == "literal":
        rows.append(f"The client explicitly requests the binding {values[target]}.")
    else:
        target = shown ^ int(rate < 5)
        rows.append("The client requests one of these modes with equal prior probabilities.")
        if form == "order":
            rows.append(f"A test runs the requested mode with probability {10*rate}% "
                        f"and the other mode with probability {100-10*rate}%.")
        elif form == "cards":
            cards = _deck(index, rate)
            rows.append("Draw one card uniformly from these ten. H runs the requested mode. "
                        f"F runs the other mode. Cards: {cards}.")
        else:
            rows.append(f"A test runs the requested mode {rate} times in 10 "
                        f"and the other mode {10-rate} times in 10.")
        rows.append(f"The observed binding was {values[shown]}.")
        if form == "posterior":
            # Keep the probability list in the same order as the menu.
            for symbol in (menu, 1 - menu):
                i = symbol ^ flip
                pct = 10 * (rate if i == shown else 10 - rate)
                rows.append(f"After observation the probability of requesting {values[i]} is {pct}%.")
        rows.append("Infer the more likely requested mode.")
    rows.append(f'Return the requested mode as the JSON string "{alphabet[reply_order]}" '
                f'or "{alphabet[1-reply_order]}".')
    text = "\n".join(rows)
    constrained = name != "format"
    digest = sha256((text + "\0" + (labels if constrained else "")).encode()).hexdigest()
    meta = dict(form=form, start=start, namespace=info["namespace"], project=info["project"],
                shown=shown, target=target, flip=flip, menu=menu, alphabet=alphabet,
                reply_order=reply_order, schema_order=schema_order, rate=rate,
                strength=max(rate, 10-rate) if rate else 0, cards=cards)
    return dict(uid=name + "-" + digest[:24], text=text, labels=labels, constrained=constrained,
                gold=alphabet[target ^ flip], case=case, meta=meta)


def _generate(name):
    for index, site in enumerate(_sites()):
        if name == "order":
            for shown, flip, menu, reply, rate, alphabet, schema in product(
                    BITS, BITS, BITS, BITS, (9, 1), ("AB", "XY"), BITS):
                yield _row(name, site, index, flip, menu, "order", shown=shown, rate=rate,
                           alphabet=alphabet, reply_order=reply, schema_order=schema)
        else:
            menus = BITS if name == "aid" else (0,)
            rates = (9, 1, 6, 4) if name == "aid" else (9, 1)
            for flip, menu in product(BITS, menus):
                for shown, rate, form in product(BITS, rates, FORMS):
                    yield _row(name, site, index, flip, menu, form, shown=shown, rate=rate)
                for target, form in product(BITS, ("copy", "literal")):
                    yield _row(name, site, index, flip, menu, form, target=target)


def read_gold(text):
    """Solve from final prompt text alone, checking any stated posterior."""
    lines = text.splitlines()
    modes = dict(re.fullmatch(r"Mode ([ABXY]) binds (.+) when omitted\.", row).groups()
                 for row in lines[1:3])
    options = re.findall(r'"([ABXY])"', lines[-1])
    _require(len(set(modes.values())) == 2 and set(options) == set(modes), "choice menu")
    if lines[3].startswith("The client explicitly requests mode "):
        return lines[3][-2]
    if lines[3].startswith("The client explicitly requests the binding "):
        literal = lines[3].split("binding ", 1)[1][:-1]
        return next(k for k, v in modes.items() if v == literal)
    if "Cards: " in lines[4]:
        deck = lines[4].split("Cards: ")[1][:-1]
        _require(re.fullmatch("[HF]{10}", deck), "deck text")
        same, other = deck.count("H"), deck.count("F")
    elif "%" in lines[4]:
        same, other = (int(n) // 10 for n in re.findall(r"(\d+)%", lines[4]))
    else:
        same, other = map(int, re.findall(r"(\d+) times in 10", lines[4]))
    observed = lines[5].split("binding was ", 1)[1][:-1]
    _require(observed in modes.values() and same + other == 10 and same != other, "law")
    weights = {k: same if v == observed else other for k, v in modes.items()}
    if len(lines) > 8:
        probs = dict(re.fullmatch(r"After observation the probability of requesting (.+) is (\d+)%\.",
                                  line).groups() for line in lines[6:-2])
        _require(probs == {modes[k]: str(10*w) for k, w in weights.items()}, "posterior")
    return max(weights, key=weights.get)


def panel(name):
    """Yield deterministic local scoring rows. No model interaction."""
    if name not in SIZES:
        raise ValueError(f"Unknown panel {name!r}")
    seen, counts = set(), Counter()
    for row in _generate(name):
        uid = row["uid"]
        _require(uid not in seen and len(row["text"].encode()) <= 1460, uid)
        seen.add(uid)
        _require(read_gold(row["text"]) == row["gold"] in row["labels"], "gold " + uid)
        counts[row["case"], row["gold"]] += 1
        yield row
    symbols = "ABXY" if name == "order" else "AB"
    _require(len(seen) == SIZES[name] and len(counts) == 60 * len(symbols)
             and len(set(counts.values())) == 1, "size or balance " + name)


def verify():
    """Verify exact overlaps, distinct requests and strength pairing."""
    prior, aid = set(), set()
    for name in SIZES:
        max_bytes = 0
        for row in panel(name):
            text = row["text"]
            max_bytes = max(max_bytes, len(text.encode()))
            key = (text, row["labels"] if row["constrained"] else None)
            _require(key not in prior, "duplicate request")
            prior.add(key)
            if name == "aid":
                m = row["meta"]
                if m["menu"] == 0 and m["strength"] in (0, 9):
                    aid.add((text, row["gold"]))
            if name == "format":
                aid.remove((text, row["gold"]))
        print(name, SIZES[name], "max bytes", max_bytes)
    _require(not aid, "format roster differs")
    for i in range(60):
        a, b = _deck(i, 6), _deck(i, 4)
        _require(a[:3] == b[:3] and a[-3:] == b[-3:], "weak pair")


if __name__ == "__main__":
    verify()
