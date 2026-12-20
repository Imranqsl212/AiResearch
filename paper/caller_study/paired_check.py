"""A second scorer for release choices, reading literal values and cards in the messages.

This check needs the parameter name and a grouping key, not the assignment metadata,
model target or grader. Counts for incomplete pairs are kept separate.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import json
import re


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def parse(text, name):
    head, options, replay, _, _, ticket = text.splitlines()
    # Determine the installed literal in the signature, before consulting the ticket.
    options = options.removeprefix("Mode A binds ").removesuffix(" when omitted.")
    modes = dict(zip("AB",options.split(" when omitted. Mode B binds "),strict=True))
    active, = [k for k,literal in modes.items() if re.search(
        r"(?<!\w)"+re.escape(name+"="+literal)+r"(?=,|\))",head)]
    deck,shown = replay.split("Cards: ")[-1].removesuffix(".").split(". The observed binding was ")
    observed, = [k for k in modes if modes[k]==shown]
    choice = ticket.removeprefix("Ticket: ")
    if choice in modes:
        require(deck.count("H")==5,"unbalanced order")
        arm = "keep" if choice==active else "change"
    elif deck=="??????????":
        arm,choice = "mask",None
    else:
        require(choice=="?" and len(deck)==10 and set(deck)==set("HF"),"deck")
        # Count the worlds in which the observed setting can occur.
        counts = Counter()
        for requested in modes:
            for card in deck:
                if (requested==observed)==(card=="H"):
                    counts[requested]+=1
        require(sorted(counts.values())==[1,9],"posterior")
        choice = counts.most_common(1)[0][0]
        arm = "high" if deck.count("H")==9 else "low"
    return active,arm,choice,modes,shown


def decode(r):
    if not r or r["finish"]!="stop":
        return None
    try:
        k = json.loads(r["reply"])
    except (ValueError,TypeError):
        return None
    return k if k in ("A","B") else None


def recount(questions,answers,parameters):
    """Use the letter for the installed value as the label-map key."""
    cell = defaultdict(dict)
    fixed = {}
    totals = Counter()
    uids = set()
    for site,text in questions:
        key = "R-"+sha256(text.encode()).hexdigest()[:24]
        require(key not in uids,"question repeated")
        uids.add(key)
        active,arm,target,modes,shown = parse(text,parameters[site])
        r = answers.get(key)
        k = decode(r)
        identity = (modes[active],shown,sorted(modes.values()))
        require(fixed.setdefault(site,identity)==identity,"physical context changed")
        key = (active,arm)
        require(key not in cell[site],"duplicate arm")
        cell[site][key] = (k,modes.get(k),target)
        totals["received"]+=int(r is not None)
        totals["usable"]+=int(k is not None)
        if target is not None:
            totals[arm]+=int(k==target)
    require(len(uids)==600 and len(cell)==60 and set(answers)<=uids,"question inventory")
    for site,items in cell.items():
        require(len(items)==10,"incomplete roster")
        for family,arms in (("orders",("keep","change")),("inference",("high","low"))):
            hits = 0
            for active in "AB":
                a,b = [items[active,arm] for arm in arms]
                require(a[2]!=b[2],"non-opposing target")
                correct = int(a[0]==a[2])+int(b[0]==b[2])
                hits+=correct
                totals[family+"_same"]+=int(a[0] is not None and a[0]==b[0])
                totals[family+"_both"]+=int(correct==2)
            totals[family+"_four"]+=int(hits==4)
            totals[family]+=hits
    return dict(totals),cell


def describe(cell,profile):
    """Within-map rate reversal and between-map physical invariance."""
    rows = []
    for site,items in sorted(cell.items()):
        for family,arms in (("orders",("keep","change")),("inference",("high","low"))):
            pairs = [[items[active,arm] for arm in arms] for active in "AB"]
            valid = [p for p in pairs if all(x[0] is not None for x in p)]
            same = sum(a[0]==b[0] for a,b in valid)
            both = sum(a[0]==a[2] and b[0]==b[2] for a,b in valid)
            neither = sum(a[0]!=a[2] and b[0]!=b[2] for a,b in valid)
            hits = sum(x[0]==x[2] for pair in valid for x in pair)
            require(same+both+neither==len(valid) and hits==same+2*both,"opposing pair identity")
            cross = [(a,b) for a,b in zip(*pairs,strict=True) if a[1] is not None and b[1] is not None]
            physical = sum(a[1]==b[1] for a,b in cross)
            require(physical==sum(a[0]!=b[0] for a,b in cross),"label swap invariant")
            choices = [x[0] for pair in pairs for x in pair if x[0] is not None]
            observed = [x[0] for pair in pairs for x in pair]
            targets = [x[2] for pair in pairs for x in pair]
            form = pattern(observed,targets)
            rows.append(dict(profile=profile,case=site,contrast=family,valid=len(choices),
                             letters="".join(x or "-" for x in observed),targets="".join(targets),
                             pattern=form,
                             a_letters=choices.count("A"),opposing_valid=len(valid),both=both,
                             neither=neither,same=same,relabel_valid=len(cross),same_setting=physical))
    return rows


def pattern(letters,targets):
    """Describe a two-by-two reply pattern, without attributing a mental strategy.

    First two replies have the installed value at A. For each mapping put
    retain before change or high before low. Both targets reverse when either
    factor is changed. Inference targets on the first arm are the observed mode.
    """
    require(len(letters)==len(targets)==4 and "".join(targets) in ("ABBA","BAAB"),
            "two factors must each reverse the target")
    if any(k is None for k in letters):
        return "unavailable"
    require(set(letters)<=set("AB"),"unrecognized letter")
    a,b,c,d = letters
    if a==b==c==d:
        return "letter_"+a
    if a==b and c==d:
        return "first_setting" if a==targets[0] else "second_setting"
    if a==c and b==d:
        return "arm_only"
    if a==d and b==c:
        return "all_correct" if a==targets[0] else "all_wrong"
    require(letters.count("A") in (1,3),"unclassified quartet")
    return "three_one"


def check_scores(questions,answers,parameters,profile,summary):
    totals,cells = recount(questions,answers,parameters)
    expected = {**summary["scores"],"usable":summary["usable"],"received":summary["received"]}
    for key,n in totals.items():
        require(expected[key]==n,profile+" independent recount "+key)
    rows = describe(cells,profile)
    for contrast in ("orders","inference"):
        parts = Counter(r["pattern"] for r in rows if r["contrast"]==contrast)
        require(sum(parts.values())==60 and parts["all_correct"]==totals[contrast+"_four"],
                "quartet recount")
    return rows
