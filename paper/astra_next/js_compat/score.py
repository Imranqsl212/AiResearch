"""Replay a secondary nine-input audit. Only --execute-in evaluates submitted files."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from .. import js_grading
from ..interfaces import parse
from ..js_grading.verify import same
from ..js_transfer import grade, plan, score
from ..record import ROOT, check, create, digest, dump
from . import reference


def design():
    paths = [*("js_compat/" + name for name in ("__init__.py", "README.md", "reference.py",
                                                "reference.json", "score.py", "test_compat.py")),
             *("js_evidence/" + name for name in ("__init__.py", "audit.py", "rules.py", "measure.mjs",
                                                 "probes.json", "receipt.json", "extensions.json", "results.json"))]
    return {name: digest((ROOT / name).read_bytes()) for name in paths}


def check_design():
    pin = (reference.HERE / "design.json").read_bytes()
    check(pin == (dump(design()) + "\n").encode(), "compatibility design drift")
    return digest(pin)


def primary(root):
    """Read the two completed, graded profiles before permitting any evaluation."""
    for profile in plan.PROFILES_USED:
        check((root / "runs" / plan.wave(profile) / "seal.json").is_file() and
              (root / "js_transfer" / f"grades_{profile}.json.gz").is_file(),
              "both JS seals and primary grades required")
    bindings, assignments = {}, []
    for profile in plan.PROFILES_USED:
        # The original grader validates the complete roster and all eight-input records offline.
        base = grade.score_all(profile, root=root)
        binding, pairs = grade.records(profile, root)
        path = root / "js_transfer" / f"grades_{profile}.json.gz"
        raw = grade.unseal(gzip.decompress(path.read_bytes()))
        check(binding == raw["binding"] and digest(grade.encode(raw)) == base["receipt_sha256"],
              "primary source changed during replay")
        bindings[profile] = dict(binding, grades_sha256=base["receipt_sha256"], binary=raw["binary"])
        for (row, end), g in zip(pairs, base["grades"], strict=True):
            check(row["trial_id"] == g["trial_id"], "unpaired JS response")
            if g["mode"] == "one":
                continue
            source = None
            if g["kind"] in ("same", "change"):
                source = parse(end, "fence", language="javascript") or parse(end, "fence", language="js")
                check(source and digest(source) == g["source_sha256"], "changed JS file")
            else:
                check(g["kind"] in ("invalid", "keep"), "unexpected edit")
            assignments.append((dict(g, profile=profile), source))
    check(len(assignments) == len({g["trial_id"] for g, _ in assignments}) == 560, "edit denominator")
    check(len({b["binary"] for b in bindings.values()}) == 1, "different primary builds")
    return bindings, assignments


def collect(binary, assignments, probes, build_dir):
    """Keep secondary checks in memory, separate from the primary cache."""
    entries = {}
    runner = js_grading.runner_digest()
    for g, source in assignments:
        if source is None:
            continue
        uid = g["uid"]
        x = probes[uid]["input"]
        key = grade.key_for(runner, binary, uid, source, x)
        if key not in entries:
            result = js_grading.execute(source, uid, x, build_dir=build_dir)
            grade.validate(result)
            entries[key] = result
    return entries


def apply(assignments, probes, bank):
    """Intersect the accepted mode on the original suite with the new match, if any."""
    rows, links = [], {}
    for g, source in assignments:
        before = g["joint"]
        if source is None:
            rows.append(dict(g, original=before))
            continue
        uid = g["uid"]
        item = probes[uid]
        result = bank(uid, source, item["input"])
        hits = [i for i, label in enumerate(item["reference"])
                if result["status"] == "ok" and same(result["output"], label)]
        check(len(hits) <= 1, "ambiguous extra example")
        probe = hits[0] if hits else None
        files = plan.corpus()[uid]["files"]
        if source in files:
            check(probe == before == files.index(source), "reference replay disagrees")
        after = before if before == probe else None
        key = grade.key_for(bank.runner, bank.binary, uid, source, item["input"])
        links[g["trial_id"]] = dict(key=key, primary=before, probe=probe, extended=after)
        rows.append(dict(g, original=before, joint=after, probe=probe, probe_status=result["status"]))
    check(bank.used == set(bank.entries), "unused ninth-input execution")
    return rows, links


def cell(rows):
    """Report file transitions and expectations on all edit opportunities in the cell."""
    files = [g for g in rows if "probe_status" in g]
    passed = [g for g in files if g["original"] is not None]
    lost = [g for g in passed if g["joint"] is None]
    check(len(passed) - len(lost) == sum(g["joint"] is not None for g in files), "unexpected gain")
    counts = Counter(g["probe_status"] for g in files)
    reasons = Counter(("other_reference" if g["probe"] is not None else "other_value")
                      if g["probe_status"] == "ok" else g["probe_status"] for g in lost)
    original = [dict(g, joint=g["original"]) for g in rows]
    summary = {}
    for policy, guard in (("guarded", True), ("strict", False)):
        a, b = score.aggregate(original, guard), score.aggregate(rows, guard)
        # Use integer masses, including zero-weight errors in confirmed assignments.
        keep = b["kept_mass"] - a["kept_mass"]
        fix = b["repaired_mass"] - a["repaired_mass"]
        check(keep <= 0 and fix <= 0, "positive compatibility gain")
        delta = dict(preservation=keep / a["working_mass"], repair=fix / a["faulty_mass"],
                     success=(keep + fix) / (10 * len(rows)))
        summary[policy] = dict(primary={k: a[k] for k in score.ENDPOINTS},
                               extended={k: b[k] for k in score.ENDPOINTS}, delta=delta)
    check(summary["guarded"]["delta"] == summary["strict"]["delta"], "invalid response changed")
    check(a["invalid"] + a["formal_keep"] + len(files) == len(rows) and
          a["identical"] + a["changed"] == len(files), "wrong file denominator")
    return dict(rows=len(rows), working_mass=a["working_mass"], faulty_mass=a["faulty_mass"],
                invalid=a["invalid"], keep=a["formal_keep"], copies=a["identical"], changes=a["changed"],
                files=len(files),
                passed_8=len(passed), passed_9=len(passed) - len(lost), losses=len(lost),
                loss_fraction=len(lost) / len(passed) if passed else None,
                probe_status=dict(counts), loss_kind=dict(reasons), **summary)


def summarize(rows):
    def by_condition(group):
        return dict(overall=cell(group), by_condition={
            v: cell(score.select(group, view=v)) for v in score.CONDITIONS})

    def by_task(group):
        return dict(**by_condition(group), by_task={
            uid: by_condition(score.select(group, uid=uid)) for uid in plan.corpus()})

    return dict(**by_task(rows), by_profile={
        p: by_task(score.select(rows, profile=p)) for p in plan.PROFILES_USED})


def reconstruct(binding, assignments, probes, entries):
    binary = next(iter(binding["profiles"].values()))["binary"]
    rows, links = apply(assignments, probes, grade.Bank(binary, entries=entries))
    return dict(binding=binding, entries=entries, trials=links, summary=summarize(rows))


def run(build_dir=None, *, root=ROOT):
    path = root / "js_compat" / "secondary.json.gz"
    if build_dir is not None:
        check(not path.exists(), "refusing to overwrite compatibility record")
    pin = check_design()
    profiles, assignments = primary(root)
    binding = dict(design_sha256=pin, profiles=profiles)
    if build_dir is not None:
        binary = reference.build_binary(build_dir)
        check(all(b["binary"] == binary for b in profiles.values()), "wrong primary evaluator")
        # Repeat all 28 authored controls before the first candidate on this exact binary.
        probes = reference.verified(build_dir)
        entries = collect(binary, assignments, probes, build_dir)
        data = reconstruct(binding, assignments, probes, entries)
        create(path, gzip.compress(grade.seal(data), mtime=0))
    data = grade.unseal(gzip.decompress(path.read_bytes()))
    check(data["binding"] == binding, "wrong compatibility binding")
    expected = reconstruct(binding, assignments, reference.verified(), data["entries"])
    check(grade.encode(data) == grade.encode(expected), "changed compatibility results")
    return data["summary"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--execute-in", type=Path, help="Run the ninth check after both primary grades")
    action.add_argument("--check-design", action="store_true", help="No model responses or evaluation")
    args = parser.parse_args()
    if args.check_design:
        print(check_design(), len(reference.verified()), "supplementary examples")
    else:
        print(json.dumps(run(args.execute_in), indent=2, sort_keys=True))
