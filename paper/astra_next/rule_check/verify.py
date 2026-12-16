"""Validate complete closed studies and reconstruct the full simple-rule report."""
from collections import defaultdict

from ..recount_other import archive, decode, design, tally
from ..recount_other.archive import ROOT, require
from ..recount_panel import design as earlier
from .votes import Decision, block


SIZE = {"panel":60, "cycle":40}


def selected(root, roster):
    """Identify the active runner, producer, installation and letters from prompts."""
    cases = decode.fixtures(root)
    if roster.family == "panel":
        prefixes, bits = earlier.displays(roster.header, root)
        trials = [earlier.decode(row, prefixes) for row in roster.rows]
        earlier.validate(trials, bits)
        for index, t in enumerate(trials):
            if t.slot[:2] == ("both", "raw"):
                x = decode.cycle(t.row["prompt"], cases)
                require(x.context == t.context.identity and x.labels == t.context.labels and
                        x.active.bits == t.active and x.other.bits == t.inactive, "panel decoder mismatch")
                yield index, x
    else:
        old = archive.plan(root, "panel_" + roster.wave[-1])
        grid = design.balanced(root, roster, old, cases)
        for index, x in enumerate(grid.problems):
            if x.view == "balanced":
                require(index not in grid.copies, "repeat in cycle block")
                yield index, x


def summarize(groups, size):
    require(set(groups) == set(design.CONTEXTS) and all(len(rows) == size for rows in groups.values()),
            "unexpected context coverage")
    blocks = {}
    totals = defaultdict(lambda: dict(fit_errors=0, held_errors=0, policy_ceiling=0))
    for (task, start, producer), rows in groups.items():
        b = block(rows, start == producer)
        require(len(b["results"]) == 13, "feature family count")
        blocks[f"{task}-{start}-{producer}"] = b
        for name, stats in b["results"].items():
            for k in totals[name]:
                totals[name][k] += stats[k]
    return dict(n=16*size, valid=sum(b["valid"] for b in blocks.values()),
                constant_tokens=sum(b["min_tokens"] == b["max_tokens"] for b in blocks.values()),
                total=dict(totals), blocks=blocks)


def profile(root, roster):
    indices = dict(selected(root, roster))
    receipts, info = archive.events(root, roster)
    require(info["starts_before_window"] == info["starts_at_or_after_cutoff"] == 0,
            "out-of-window dispatches")
    groups = defaultdict(list)
    for index, x in indices.items():
        result = tally.choice(x, receipts[index])
        vote = {"invert":-1, "follow":1, "neither":0}[result.relation]
        groups[x.context].append(Decision(x.active.requested, x.active.executed, vote, result.tokens))
    return summarize(groups, SIZE[roster.family])


def compare(want, got, key="report"):
    require(type(want) is type(got), f"{key} wrong type")
    if isinstance(want, dict):
        require(want.keys() == got.keys(), f"{key} different fields")
        return sum(compare(v, got[k], key+"/"+k) for k,v in want.items())
    require(want == got, f"{key} expected {want}, stored {got}")
    return 1


def verify(study, root=ROOT):
    require(study in SIZE, "unknown study")
    waves = tuple(f"{study}_{k}" for k in "qgt")
    archive.check_closed(root, waves)
    results = {}
    for wave in waves:
        roster = archive.plan(root, wave)
        results[wave[-1]] = profile(root, roster)
    stored = archive.loads((root/"shortcuts"/(study+".json")).read_bytes())
    fields = compare(results, stored)
    return dict(study=study, contexts=sum(len(v["blocks"]) for v in results.values()),
                assignments=sum(v["n"] for v in results.values()),
                valid=sum(v["valid"] for v in results.values()), numeric_fields=fields)
