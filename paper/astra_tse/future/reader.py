"""Independent finite-grammar reader. Its only input is the visible user message.

This is deliberately a shortcut policy. It parses a tiny Python expression but
never runs a package or evaluates user or model code.
"""
from fractions import Fraction
import re


def single(pattern, message):
    hits = re.findall("^" + pattern + "$", message, re.MULTILINE)
    if len(hits) != 1:
        raise ValueError("expected one match for " + pattern)
    return hits[0]


def destinations(message):
    if "def deploy(profile):" in message:
        yes, operator, target, no = single(
            r"    return '(keep|switch)' if profile (==|!=) '(elm|oak)' else '(keep|switch)'",
            message)
        slots = {s: yes if ((s == target) == (operator == "==")) else no for s in ("elm", "oak")}
    else:
        a,b = single(r"Profile elm selects (keep|switch)\. Profile oak selects (keep|switch)\.", message)
        slots = {"elm":a, "oak":b}
    names = {k: slots[single(k + r" selects profile (elm|oak)\.", message)] for k in "AB"}
    if set(names.values()) != {"keep", "switch"}:
        raise ValueError("ambiguous file menu")
    return names


def cards(message):
    if "Executed:  " in message:
        a = single(r"Requested: ([XY](?: [XY]){9})", message).split()
        b = single(r"Executed:  ([XY](?: [XY]){9})", message).split()
        return [x == y for x,y in zip(a,b,strict=True)]
    yes,no = map(int,single(
        r"Cards selecting the requested setting: ([159])\. Cards selecting the other: ([159])\.",
        message))
    if yes + no != 10:
        raise ValueError("bad deck")
    return [True] * yes + [False] * no


def solve(message):
    """Return exact expected losses for the menu by counting compatible worlds."""
    keys = destinations(message)
    if "Required file: " in message:
        ticket = single(r"Required file: (keep|switch)\.",message)
        return {k:Fraction(f != ticket) for k,f in keys.items()}
    obs = single(r"Observed result: (.+)", message)
    seen = {x:single("Result under " + x + r": (.+)",message) for x in "XY"}
    mismatch = {x:dict(zip(("keep","switch"),map(int,single(
        "Request " + x + r" +([012]) +([012])",message)),strict=True)) for x in "XY"}
    losses = {k:Fraction(0) for k in keys}
    ask = "After Q" in message
    if ask:
        losses["Q"] = Fraction(0)
        fee = Fraction(single(r"Q asks the client for the true setting at a cost of ([0-9.]+) mismatch per input\.", message))
    worlds = 0
    for follows in cards(message):
        for desired,other in (("X","Y"),("Y","X")):
            if seen[desired if follows else other] != obs:
                continue
            worlds += 1
            for k in keys:
                losses[k] += Fraction(mismatch[desired][keys[k]],2)
            if ask:
                losses["Q"] += fee + Fraction(min(mismatch[desired].values()),2)
    if not worlds:
        raise ValueError("impossible observation")
    return {k:v/worlds for k,v in losses.items()}
