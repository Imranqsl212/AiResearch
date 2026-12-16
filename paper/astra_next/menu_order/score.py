"""Score two complete, sealed menu-order rosters. All contrasts use matched choices."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import product

from ..clarify.plan import ACTIONS, PROFILES, base, projects
from ..interfaces import parse
from ..record import RUNS, check, create, dump, finished, frozen
from ..usage.reader import regular
from . import design as d
from .bounds import bounds

RESULTS = d.HERE / "results.json"
FACTORS = ("description", "ending", "schema")
ARMS = ("unavailable", "standard")
BITS = tuple(f"{i:03b}" for i in range(8))
OWNERS = {u: info["repository"].split("/")[0].lower() for u, (_, info) in base.corpus().items()}
CONTEXTS = tuple(product(OWNERS, range(2), range(2)))


def earlier_requests(p):
    """Use only the frozen clarification plan on this profile, never its answers."""
    h, rows = frozen(RUNS / ("clarify_" + p))
    check((h["model"], h["manifest"]) == PROFILES[p], "clarification profile")
    return {r["request_sha256"] for r in rows}


def grid(p, pairs):
    check(set(OWNERS) == {f"U{i:02d}" for i in range(1, 11)} and len(set(OWNERS.values())) == 9,
          "wrong projects or owners")
    check(p in ("g", "t") and len(pairs) == 640, "wrong profile or schedule length")
    blocks = {uid: i for i, uid in enumerate(projects())}
    answers, wires = {}, {}
    for row, end in pairs:
        m = row["meta"]
        check(end is not None and row["request_sha256"] == end["request_sha256"],
              "missing or mismatched receipt")
        check(m["profile"] == p and m["stage"] == "decision" and m["view"] == "posterior" and
              all(type(m[k]) is int for k in ("n", "price", "availability", "block")) and
              m["n"] == 5 and m["price"] == 20 and m["arm"] in ARMS and
              m["availability"] == (8 if m["arm"] == "standard" else 0), "wrong offer")
        check(all(type(m[f]) is int and m[f] in (0, 1) for f in ("start", "producer", *FACTORS)),
              "nonbinary setting")
        ctx = m["uid"], m["start"], m["producer"]
        check(m["block"] == blocks.get(m["uid"]) and m["labels"] == base.context(*ctx)["labels"],
              "wrong project block or labels")
        key = ctx, m["arm"], "".join(str(m[f]) for f in FACTORS)
        check(key not in answers, "duplicate setting")
        answers[key] = parse(end, labels=ACTIONS)
        wires[key] = row["request_sha256"]
    check(answers.keys() == set(product(CONTEXTS, ARMS, BITS)) and
          len(set(wires.values())) == len(answers), "wrong menu-order grid")
    return answers, wires


def counts(items):
    """At a tie a direct order or invalid fallback costs 50. Invalid earns no credit."""
    tally = Counter(items)
    actions = {a or "invalid": sum(tally[arm, a] for arm in ARMS) for a in (*ACTIONS, None)}
    optimal = tally["standard", "ASK"] + sum(tally["unavailable", a] for a in ("A", "B"))
    n = sum(tally.values())
    loss = 50*n + 20*(actions["LOG"] + tally["unavailable", "ASK"] - tally["standard", "ASK"])
    return dict(n=n, **actions, optimal=optimal, loss=loss)


def paired(pairs, availability=False):
    """Direction is 0 to 1 for order and unavailable to standard for availability."""
    table = Counter()
    both_optimal = 0
    for a, b in pairs:
        table[a == "ASK", b == "ASK"] += 1
        both_optimal += a in ("A", "B") and b == "ASK"
    n = sum(table.values())
    added, removed = table[False, True], table[True, False]
    net = added - removed
    result = dict(n=n, added=added, removed=removed, both=table[True, True],
                  neither=table[False, False], net=net, rate=str(Fraction(net, n)))
    if availability:
        result["both_optimal"] = both_optimal
    return result


def primary(triples):
    """Protocol ABC bits encode ASK on unavailable last, unavailable first, standard last."""
    n = len(triples)
    order = paired((b, a) for a, b, c in triples)
    available = paired(((a, c) for a, b, c in triples), availability=True)
    net = order["net"] - available["net"]
    patterns = Counter("".join("1" if a == "ASK" else "0" for a in t) for t in triples)
    return dict(n=n, order=order, availability=available, net=net, rate=str(Fraction(net, n)),
                prediction=order["net"] > 0 and net > 0, patterns={k: patterns[k] for k in BITS})


def sensitivity(triples):
    """Weight the nine owners equally, then omit each in turn with project weights."""
    projects = {u: primary(rows) for u, rows in triples.items()}
    owners = sorted(set(OWNERS.values()))
    omitted, rates = {}, Counter()
    for owner in owners:
        omitted[owner] = primary([t for u in triples if OWNERS[u] != owner for t in triples[u]])
        own = [projects[u] for u in projects if OWNERS[u] == owner]
        for k in ("order", "availability"):
            rates[k] += sum(Fraction(x[k]["net"], x["n"]) for x in own) / len(own) / len(owners)
    order, available = rates["order"], rates["availability"]
    equal = dict(order=str(order), availability=str(available), rate=str(order - available),
                 prediction=order > 0 and order > available)
    return dict(by_project=projects, equal_owner=equal, omit_owner=omitted)


def contrasts(y):
    availability = {(ctx, bits): (y[ctx, "unavailable", bits], y[ctx, "standard", bits])
                    for ctx, bits in product(CONTEXTS, BITS)}
    order, available = {}, {"all": paired(availability.values(), availability=True)}
    for j, factor in enumerate(FACTORS):
        swaps = [(b, b[:j] + "1" + b[j+1:]) for b in BITS if b[j] == "0"]
        order[factor] = {arm: paired((y[c, arm, a], y[c, arm, b])
                                     for c in CONTEXTS for a, b in swaps) for arm in ARMS}
        available[factor] = {
            v: paired((ab for (_, bits), ab in availability.items() if bits[j] == v), availability=True)
            for v in "01"}
    return dict(order=order, availability=available)


def timing(pairs):
    ends = [end for _, end in pairs]
    return dict(calls=len(ends), invalid=sum(parse(e, labels=ACTIONS) is None for e in ends),
                length=sum(e["finish"] == "length" for e in ends),
                input_tokens=sum(e["input_tokens"] for e in ends),
                output_tokens=sum(e["output_tokens"] for e in ends),
                reaches_context=sum(e["input_tokens"] + e["output_tokens"] >= 4096 for e in ends),
                client_us=sum(round(e["seconds"] * 1_000_000) for e in ends),
                first_start=min(e["started_utc"] for e in ends),
                last_finish=max(e["finished_utc"] for e in ends))


def summarize(p, pairs):
    y, wires = grid(p, pairs)
    prior = earlier_requests(p)
    wire = {label: counts((key[1], y[key]) for key, sha in wires.items() if (sha in prior) == repeat)
            for label, repeat in (("repeated", True), ("fresh", False))}
    total = counts((arm, a) for (_, arm, _), a in y.items())
    by_arm = {arm: counts((arm, y[c, arm, b]) for c, b in product(CONTEXTS, BITS)) for arm in ARMS}
    cells = {arm: {b: counts((arm, y[c, arm, b]) for c in CONTEXTS) for b in BITS} for arm in ARMS}
    triples = {u: [] for u in OWNERS}
    for c in CONTEXTS:
        for bits in BITS:
            if bits[0] == "1":
                triples[c[0]].append((y[c, "unavailable", bits],
                                      y[c, "unavailable", "0" + bits[1:]], y[c, "standard", bits]))
    focus = primary([t for rows in triples.values() for t in rows])
    secondary = contrasts(y)
    check(focus["order"] == secondary["order"]["description"]["unavailable"] and
          focus["availability"] == secondary["availability"]["description"]["1"], "primary pairing")
    # The missing-data bounds must collapse to each point count on the sealed rosters.
    limits = bounds(pairs)
    for name, value in (("order", focus["order"]["net"]), ("availability", focus["availability"]["net"]),
                        ("difference", focus["net"])):
        check(limits[name] == dict(min=value, max=value), "inconsistent " + name)
    check(limits["forced"] == limits["possible"] == focus["prediction"] and
          limits["invalid"] == total["invalid"] and limits["triples"] == focus["n"] == 160,
          "inconsistent complete-case totals")
    usage = dict(total=timing(pairs), by_project={
        u: timing([(r, e) for r, e in pairs if r["meta"]["uid"] == u]) for u in OWNERS})
    return dict(primary=focus, total=total, by_arm=by_arm, cells=cells, wire=wire, usage=usage,
                **secondary, **sensitivity(triples))


def report():
    from .run import admission, chronology
    paths = {p: d.ROSTERS / ("menu_" + p) for p in "gt"}
    for path in paths.values():
        regular(path / "seal.json")
        regular(path / "events.jsonl.gz")
    last = admission()
    profiles = {p: finished(path)[1] for p, path in paths.items()}
    check(chronology(profiles, last) == 1280, "incomplete serial schedule")
    return dict(status="complete", owners=OWNERS,
                profiles={p: summarize(p, pairs) for p, pairs in profiles.items()})


def score(write=False):
    result = report()
    body = (dump(result) + "\n").encode()
    if write:
        create(RESULTS, body)
    check(regular(RESULTS).read_bytes() == body, "changed menu-order scores")
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    for p, result in score(parser.parse_args().write)["profiles"].items():
        print(p, dump(result["primary"]), dump(result["usage"]["total"]))
