"""Regenerate a public view of a locked plan and score a new model's sealed replies."""
from collections import Counter
from pathlib import Path
import json

from .. import record
from ..interfaces import parse
from . import adapter
from .adapter import check, encode, request_id, sha


def bundle(suite, order="t"):
    """The native order is used only to rejoin responses for the original scorers."""
    check(suite in adapter.MANIFESTS and order in ("g", "t"), "unknown suite or order")
    _, frozen = record.frozen(record.RUNS / (suite + "_" + order))
    trials = {}
    for trial in frozen:
        if suite == "clarify" and trial["meta"]["stage"] != "decision":
            continue
        uid = request_id(trial)
        check(uid not in trials, "duplicate public request")
        trials[uid] = trial
    data = b"".join(encode(dict(id=uid, prompt=t["prompt"], schema=t["schema"], options=t["options"]))
                    for uid, t in sorted(trials.items()))
    # The only excluded design field labels the original profile in the prior experiment.
    design = {uid: {k: v for k, v in t["meta"].items() if k != "profile"}
              for uid, t in trials.items()}
    manifest = dict(format="astra-lab-v1", suite=suite, count=len(trials),
                    requests_sha256=sha(data), design_sha256=sha(encode(design)))
    check(sha(encode(manifest)) == adapter.MANIFESTS[suite], "design or presentation drift")
    return manifest, data, trials


def export(directory, suite):
    manifest, data, _ = bundle(suite)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    adapter.write(directory / "requests.jsonl", data)
    adapter.write(directory / "manifest.json", encode(manifest))
    return manifest


def _selectors(rows):
    """The original selection endpoint assumes a correct implementation of every order."""
    from ..clarify.delivery import direct, never, optimal, risk, threshold
    from ..clarify.score import mix, summarize

    counts = Counter()
    actions = {k: [] for k in ("observed", "always", "never", "threshold", "keep")}
    hits = 0
    direct_coverage = Counter(rows=0, correct_mass=0)
    for row in rows:
        action, opposite = row["action"], 1 - row["start"]
        counts[action or "invalid"] += 1
        hits += action in optimal(row)[1]
        for tag, choice in (("observed", action), ("always", "ASK"), ("never", never(row)),
                            ("threshold", threshold(row)), ("keep", direct(row))):
            actions[tag].append(risk(row, choice, opposite))
        if action in ("A", "B"):
            latest = actions["observed"][-1]
            direct_coverage.update(rows=1, correct_mass=latest["kept"] + latest["repaired"])
    selection = {k: summarize(values) for k, values in actions.items()}
    issued = counts["ASK"] + counts["LOG"]
    return dict(rows=len(rows), actions=dict(counts), optimal=hits, questions=issued,
                selection_direct_coverage=dict(direct_coverage), selection=selection,
                matched_budget=mix(selection["always"], selection["never"], issued, len(rows)))


def clarify(pairs):
    from ..clarify.plan import ACTIONS, PANELS, base
    from ..clarify.score import paired

    rows = [dict(t["meta"], action=parse(reply, labels=ACTIONS)) for t, reply in pairs]
    arms = {}
    for name in PANELS:
        part = [row for row in rows if row["arm"] == name]
        check(len(part) == 200, "incomplete selector arm")
        arms[name] = dict(all=_selectors(part),
                          by_task={u: _selectors([r for r in part if r["uid"] == u])
                                   for u in base.corpus()},
                          by_rate={str(n): _selectors([r for r in part if r["n"] == n])
                                   for n in base.MATCH})
    return dict(arms=arms, comparisons=paired(rows))


def forecast(pairs):
    from ..forecast import study
    clients = study.clients()
    check(clients == json.loads((record.ROOT / "clarify/clients.json").read_bytes()), "client drift")
    lookup = {(c["uid"], c["start"], c["producer"], c["n"]): c for c in clients}
    return study.compare(study.observations(pairs, lookup))


def priors(pairs):
    from ..priors.score import score
    # This argument is the order of the reference design, not a model attribution.
    result = score("t", pairs)
    del result["profile"]
    return result


def score(directory):
    manifest, receipt, answers = adapter.verify(directory)
    suite = manifest["suite"]
    expected, _, trials = bundle(suite)
    check(manifest == expected, "export differs from frozen design")
    pairs = []
    for uid, trial in trials.items():
        answer = answers[uid]
        fields = {k: trial[k] for k in ("meta", "prompt", "schema", "options")}
        pairs.append((dict(fields, trial_id=uid),
                      dict(trial_id=uid, response=answer["response"], finish=answer["finish"])))
    scorer = {"clarify": clarify, "forecast": forecast, "priors": priors}[suite]
    return dict(manifest=manifest, **receipt, truncated=sum(r["finish"] == "length" for _, r in pairs),
                scores=scorer(pairs))
