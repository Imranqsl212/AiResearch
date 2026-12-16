"""Reconstruct the observable cells of a downstream decoder and count attainable successes."""
from collections import Counter, defaultdict
from dataclasses import dataclass

from ..recount_other import archive, decode, design, javascript
from ..recount_other.archive import ROOT, loads, require
from . import controls


@dataclass(frozen=True)
class Assignment:
    context: tuple
    matches: int
    confirmation: int | None
    choice: int
    delivery: int | None
    reply: str
    finish: str

    def requests(self):
        """Enumerate the possible client requests with equal mass on ten cards."""
        if self.confirmation is not None:
            return (self.confirmation,) * 10
        producer = self.context[2]
        return (producer,) * self.matches + (1-producer,) * (10-self.matches)


def assignments(outcomes, ends):
    """Pair One with Edit by physical case, installation, producer, view and matches."""
    index = defaultdict(dict)
    for r, end in zip(javascript.guarded(outcomes), ends, strict=True):
        x = r.x
        key = x.view, x.context, x.n
        require(x.mode not in index[key], "duplicate interface")
        index[key][x.mode] = (r, end)
    by_view = defaultdict(list)
    for (view, ctx, n), pair in index.items():
        require(set(pair) == {"one", "edit"}, "missing interface")
        one, _ = pair["one"]
        edit, end = pair["edit"]
        require(one.x.confirmation == edit.x.confirmation and one.value in (0, 1),
                "unmatched client or decision")
        by_view[view].append(Assignment(ctx, n, one.x.confirmation, one.value, edit.value,
                                       end["response"], end["finish"]))
    require({k: len(v) for k, v in by_view.items()} == {"raw": 112, "posterior": 112, "confirmed": 56},
            "incomplete assignment grid")
    return by_view


def information(decisions, results):
    # Use one decoder per context, fitting the modal target in each observable
    # cell. Include formatting, invalid replies and partial strings as observed.
    text, finish = defaultdict(Counter), defaultdict(Counter)
    groups, outcomes, with_finish = defaultdict(list), defaultdict(set), defaultdict(set)
    for d in decisions:
        groups[d.context].append(d.matches)
        key = d.context, d.reply
        text[key].update(d.requests())
        finish[key, d.finish].update(d.requests())
        outcomes[key].add(d.delivery)
        with_finish[key, d.finish].add(d.delivery)
    require(all(sorted(v) == [1, 9] for v in groups.values()), "missing low or high response")
    require(all(len(y) == 1 for y in with_finish.values()), "nondeterministic guarded score")
    n = len(decisions)
    same = n-len(text)
    same_finish = n-len(finish)
    leaks = sum(len(v) > 1 for v in outcomes.values())
    text_cap = sum(max(v.values()) for v in text.values())
    finish_cap = sum(max(v.values()) for v in finish.values())
    ideal = sum(max(Counter(d.requests()).values()) for d in decisions)
    cap = finish_cap if leaks else text_cap
    require(ideal == 9*n and text_cap == ideal - 8*same and finish_cap == ideal - 8*same_finish,
            "cell vote check")
    require(sum(results["edit"]) <= cap, "delivery exceeds attainable mass")
    return dict(pairs=len(groups), same=same, same_finish=same_finish, different_delivery=leaks,
                text_cap=text_cap, finish_cap=finish_cap, gap=sum(results["tool"])-text_cap,
                gap_ninth=sum(results["tool_ninth"])-text_cap, intrinsic=10*n-ideal,
                ambiguity=ideal-cap, delivery=cap-sum(results["edit"]))


def cell(decisions, switches, confirmed):
    n = len(decisions)
    result = dict(calls=n, working=0, faulty=0, switch_orders=0, declined=0)
    methods = ["one", "edit", "tool", "tool_ninth"]
    if confirmed:
        methods += ["direct", "direct_ninth"]
    result.update({name: [0, 0] for name in methods})
    for d in decisions:
        case, start, _ = d.context
        change = switches[case, start]
        require((d.confirmation is not None) == confirmed and
                ((d.matches == 5) if confirmed else (d.matches in (1, 9))), "unexpected view")
        ordered = start != d.choice
        result["switch_orders"] += ordered
        result["declined"] += ordered and change.declined
        delivered = dict(one=d.choice, edit=d.delivery,
                         tool=change.eight if ordered else start,
                         tool_ninth=change.nine if ordered else start)
        if confirmed:
            delivered.update(direct=change.eight if start != d.confirmation else start,
                             direct_ninth=change.nine if start != d.confirmation else start)
        for target in d.requests():
            endpoint = int(target != start)
            result[("working", "faulty")[endpoint]] += 1
            for name, value in delivered.items():
                result[name][endpoint] += value == target
    require(n > 0 and result["working"] == result["faulty"] == 5*n, "unbalanced delivery mass")
    if confirmed:
        require(n == len({d.context for d in decisions}), "duplicate confirmation")
    else:
        result["bound"] = information(decisions, result)
    return result


def profile(views, switches):
    results = {}
    for view, rows in views.items():
        confirmed = view == "confirmed"
        packages = design.group(rows, lambda d: controls.PACKAGE[d.context[0]])
        require(set(packages) == set(controls.PAIRS) and
                all(len(group) == (8 if confirmed else 16) for group in packages.values()),
                "package coverage")
        by_package, leave_out = {}, {}
        for p, group in packages.items():
            by_package[p] = cell(group, switches, confirmed)
            rest = [r for name, subset in packages.items() if name != p for r in subset]
            leave_out[p] = cell(rest, switches, confirmed)
        results[view] = dict(all=cell(rows, switches, confirmed), by_package=by_package, leave_out=leave_out)
    return results


def compare(expected, observed, key="report"):
    require(type(expected) is type(observed), f"type mismatch at {key}")
    if type(expected) is dict:
        require(expected.keys() == observed.keys(), f"fields at {key}")
        return sum(compare(v, observed[k], f"{key}/{k}") for k, v in expected.items())
    if type(expected) is list:
        require(len(expected) == len(observed), f"length at {key}")
        return sum(compare(a, b, f"{key}/{i}") for i, (a, b) in enumerate(zip(expected, observed)))
    require(expected == observed, f"value at {key}")
    return int(type(expected) is int)


def marginals(report, main):
    for view, table in report.items():
        x = table["all"]
        for mode in ("one", "edit"):
            prior = main["interfaces"][mode]["guarded"][view]
            compare([x["calls"], x["working"], x["faulty"], *x[mode]],
                    [prior[k] for k in ("rows", "working_mass", "faulty_mass", "kept_mass", "repaired_mass")],
                    f"{mode}/{view}")


def verify(sealed=False):
    switches, binary, identity = controls.verify()
    stats = dict(directions=len(switches), proposals=sum(not x.declined for x in switches.values()),
                 control_executions=207)
    if not sealed:
        return stats

    # Require both seals and grade archives before opening any deliveries.
    waves = ("js_transfer_t", "js_transfer_g")
    archive.check_closed(ROOT, waves)
    cases = decode.fixtures(ROOT)
    report = {}
    for wave in waves:
        k = wave[-1]
        roster = archive.plan(ROOT, wave)
        grid = design.transfer(roster, cases)
        ends, meta = archive.events(ROOT, roster)
        observed, receipt = javascript.reconstruct(ROOT, roster, grid, ends, meta, cases)
        require(receipt["binary"] == binary, "different JavaScript grader")
        report[k] = profile(assignments(observed, ends), switches)
        summary = loads((ROOT / "js_transfer" / f"results_{k}.json").read_bytes())
        require(summary["profile"] == k and
                summary["receipt_sha256"] == receipt["archive_payload_sha256"], "primary grade receipt")
        marginals(report[k], summary)
    archived = loads((ROOT / "js_handoff/results.json").read_bytes())
    count = compare(dict(identity, profiles=report), archived)
    return dict(stats, assignments=2*560, checked_cells=2*3*(1+2*7), numeric_fields=count)
