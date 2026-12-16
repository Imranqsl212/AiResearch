"""Render one primary context, collect public choices and score the private weights."""
from itertools import product
from pathlib import Path

from .. import panel
from ..interfaces import parse
from ..lab import adapter
from ..lab.adapter import check, encode, sha
from . import design


def _bundle(depth, balanced, equal, task, start, producer, once=False, fixed=False):
    check(task in panel.TASKS and all(type(v) is int and v in (0, 1) for v in (start, producer)),
          "unknown panel context")
    info = design.describe(depth, balanced, equal, once, fixed)
    ctx = panel.context(panel.TASKS.index(task), start, producer)
    key, lines = {}, {}
    for bits, weight in design.histories(info["schedule"]):
        trial = panel.render(ctx, "both", "raw", bits, 5, None)
        uid = adapter.request_id(trial)
        check(uid not in key, "duplicate request")
        lines[uid] = encode(dict(id=uid, prompt=trial["prompt"], schema=trial["schema"],
                                 options=trial["options"]))
        q = trial["meta"]["matches"]
        check(q == bits.count("1"), "changed agreement count")
        # The producer has posterior probability q/10 of being requested.
        key[uid] = (weight, q if ctx["labels"][producer] == "A" else 10 - q)
    data = b"".join(lines[uid] for uid in sorted(lines))
    selection = (depth, balanced, equal, task, start, producer)
    if fixed:
        selection += (True,True)
        info.update(objective='one fixed projection error under uniform weights')
    elif once:
        selection += (True,)
        info.update(objective='one adaptive error under uniform weights')
    manifest = dict(format="astra-depth-v1", count=len(key), selection_sha256=sha(encode(selection)),
                    requests_sha256=sha(data), design_sha256=sha(encode(key)))
    return manifest, data, key, info, dict(task=task, start=start, producer=producer)


def export(directory, depth, *, balanced=False, equal=False, task="totals", start=0, producer=0,
           once=False, fixed=False):
    manifest, data, *_ = _bundle(depth, balanced, equal, task, start, producer, once, fixed)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    adapter.write(directory / "requests.jsonl", data)
    adapter.write(directory / "manifest.json", encode(manifest))
    return manifest


def _verified(directory):
    # The original lab pins three fixed manifests. Regenerate a selected block
    # here without changing that allowlist or exporting the answer key.
    raw = (directory / "manifest.json").read_bytes()
    token = adapter.read_object(raw).get("selection_sha256")
    for *base, flags in product(range(1, 9), (False, True), (False, True), panel.TASKS, (0, 1), (0, 1),
                                ((),(True,),(True,True))):
        selection = tuple(base)+flags
        if sha(encode(selection)) == token:
            bundle = _bundle(*selection)
            check(raw == encode(bundle[0]), "changed manifest")
            check((directory / "requests.jsonl").read_bytes() == bundle[1], "changed requests")
            return bundle
    raise ValueError("unknown selection")


def collect(directory, model, predict):
    """Pass only native public inputs to a trusted, fresh-turn local predictor."""
    directory = Path(directory)
    check(type(model) is str and model.strip(), "supply a model name and revision")
    _, data, *_ = _verified(directory)
    check(not (directory / "receipt.json").exists(), "already sealed")
    with (directory / "responses.jsonl").open("xb") as stream:
        for line in data.splitlines():
            row = adapter.read_object(line)
            text, finish = predict(row["prompt"], row["schema"], row["options"])
            check(type(text) is str and finish in ("stop", "length"), "invalid model return")
            stream.write(encode(dict(id=row["id"], response=text, finish=finish)))
            stream.flush()
    return seal(directory, model)


def _responses(directory, manifest, key, model, allow_missing):
    expected = [{"id": uid} for uid in key]
    if allow_missing:
        # Restrict the adapter's required ID set to the submitted subset.
        # It still checks every envelope, duplicate and response byte.
        lines = (directory / "responses.jsonl").read_bytes().splitlines()
        expected = [adapter.read_object(line) for line in lines]
        check(all(type(r.get("id")) is str and r["id"] in key for r in expected),
              "unknown response ID")
    return adapter.responses(directory, manifest, expected, model)


def seal(directory, model, *, allow_missing=False):
    directory = Path(directory)
    manifest, _, key, *_ = _verified(directory)
    receipt, _ = _responses(directory, manifest, key, model, allow_missing)
    adapter.write(directory / "receipt.json", encode(receipt))
    return receipt


def _tally(key, answers, info):
    rows = dict(assigned=0, valid=0, invalid=0, missing=0, policy_matches=0)
    weighted = rows.copy()
    expected = 0
    for uid, (weight, p_a) in key.items():
        status, p = "missing", 0
        if uid in answers:
            answer = parse(answers[uid])
            status = "invalid" if answer is None else "valid"
            if answer is not None:
                p = p_a if answer == "A" else 10 - p_a
        for counts, value in ((rows, 1), (weighted, weight)):
            counts["assigned"] += value
            counts[status] += value
            if p > 5:
                counts["policy_matches"] += value
        expected += p * weight
    limit=info.get("fixed_ceiling_mass",info["adaptive_ceiling_mass"])
    weighted.update(expected_correct_tenths=expected, total_tenths=10 * weighted["assigned"],
                    excess_matches=weighted["policy_matches"] - limit)
    if "fixed_ceiling_mass" in info:
        weighted["excess_vs_adaptive"]=weighted["policy_matches"] - info["adaptive_ceiling_mass"]
    return dict(rows=rows, weighted=weighted)


def score(directory):
    directory = Path(directory)
    manifest, _, key, info, context = _verified(directory)
    raw = (directory / "receipt.json").read_bytes()
    saved = adapter.read_object(raw).get("receipt")
    check(type(saved) is dict, "missing receipt")
    receipt, answers = _responses(directory, manifest, key, saved.get("model"),
                                  allow_missing=saved.get("count") != len(key))
    check(raw == encode(receipt), "changed responses or receipt")
    scope=("The fixed ceiling assumes a common projection across all rows. "
           "The adaptive ceiling permits a new position after each answer. "
           if "fixed_ceiling_mass" in info else
           "The ceiling applies to deterministic trees with a per-row read limit. ")
    return dict(manifest=manifest, **receipt, context=context, design=info,
                scores=_tally(key, answers, info),
                scope=scope+"Scores cannot identify how many bits a neural model reads.")
