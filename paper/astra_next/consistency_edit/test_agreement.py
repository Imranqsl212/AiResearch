"""Run both scoring implementations on synthetic choices and files. No model calls."""

from collections import Counter
from copy import deepcopy
import gzip
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from . import __main__ as audit, modules
from .tables import outcomes, select
from .trace import connect, digest, fingerprint, goal, index, project, read, same
from ..module_scope import score as module_scores
from ..recount_edges import routing
from ..recount_transfer import recount
from ..transfer import grade, score


def synthetic(m, wave):
    """Source-free grades, with intentional partial passes and unidentifiable files."""
    key = fingerprint([wave, m])[:24]
    start = m["start"]
    edit = m["mode"] == "edit"
    i = int(key[:6], 16) % 13
    if wave.endswith("_g") and m["view"] == "masked":
        i = 0
    if i == 0:
        kind = "invalid"
    elif not edit:
        kind = "choice"
    elif i < 4:
        kind = ("rejected", "keep", "same")[i-1]
    else:
        kind = "change"
    valid = kind not in ("invalid", "rejected")
    primary = start if kind in ("keep", "same") else i % 2
    joint = primary if valid else None
    g = dict(m, trial_id=key, finish="length" if i == 0 else "stop", valid=valid,
             kind=kind, primary=joint, independent=joint, complete=joint, upstream=joint, joint=joint)
    if wave.startswith("modules"):
        g["destination"] = {"keep": "keep", "invalid": "malformed", "rejected": "neighbor"}.get(kind, "target")
    if edit and valid:
        if i == 4:
            g.update(independent=1-primary, complete=None, joint=None)
        if i == 5:
            g.update(upstream=1-primary, joint=None)
        if i == 6:
            g.update(primary=None, complete=None, joint=None)
        passes = [g["upstream"] == s for s in (0, 1)]
        if i == 7:
            g["upstream"] = None
            passes = [True, True]
        if i == 8:
            g.update(upstream=None, joint=None)
            passes = [False, False]
        g["details"] = {layer: [g[layer] == s for s in (0, 1)]
                        for layer in ("primary", "independent", "complete")}
        g["details"]["file"] = fingerprint(key)
        g["integration"] = dict(passes=passes, status="excluded" if i == 8 else "ok",
                                module=None if i == 8 else fingerprint([key]))
    return g


class Fixture:
    """Assemble comparison inputs in a private temporary directory."""

    def __init__(self, root):
        self.root = root
        self.origin = read((audit.ROOT / "upstream/provenance.json").read_bytes())
        self.source = read((audit.ROOT / "module_scope/source.json").read_bytes())
        self.save("upstream/provenance.json", self.origin)
        self.save("module_scope/source.json", self.source)
        self.archive = dict(new_file_input_pairs=0, new_tree_runs=0, reference_pairs_used=0,
                            distinct_insertions=0)

    def save(self, name, value):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        if ".jsonl." in name:
            raw = b"".join(recount.encode(row) + b"\n" for row in value)
        else:
            raw = recount.encode(value)
        path.write_bytes(gzip.compress(raw, mtime=0, compresslevel=1) if name.endswith(".gz") else raw)
        return digest(raw)

    def metadata(self, wave, data, module=False):
        plan = [dict(trial_id=fingerprint([wave, x])[:24], meta=x) for x in data]
        prefix = "runs/" + wave + "/"
        code = self.save(prefix + "plan.jsonl.gz", plan)
        h = dict(model="synthetic", count=len(plan), manifest=fingerprint(wave), wave=wave, plan_sha256=code)
        pin = self.save(prefix + "freeze.json", h)
        seal = dict(events="1"*64, count=len(plan), freeze=fingerprint(h))
        self.save(prefix + "seal.json", seal)
        base = dict(assignments=len(plan), model=h["model"], manifest=h["manifest"], seal=seal)
        if module:
            return dict(base, freeze_file_sha256=pin, plan_sha256=code)
        return dict(base, plan=code)

    def transfer(self):
        self.grades, self.ledger, self.primary, self.summaries = {}, {}, {}, {}
        for profile in "tg":
            wave = "transfer_" + profile
            meta = list(recount.roster(profile))
            rows = self.grades[profile] = [synthetic(x, wave) for x in meta]
            ledger = self.ledger[profile] = [project(r, wave) for r in reversed(rows)]
            self.summaries[profile] = dict(self.metadata(wave, meta), **recount.summarize(ledger))
            usage = {m: dict(rows=720, lengths=sum(r["finish"] == "length" for r in select(rows, mode=m)))
                     for m in ("pair", "edit", "one")}
            self.primary[profile] = dict(score.score(rows), usage=usage)
        self.execution_digest = self.save("transfer/executions.json.gz", {"fixture": True})
        self.save("transfer/results.json", dict(by_profile=self.primary, blocks=20, executions=self.archive))
        self.save("transfer/grades.json.gz", dict(profiles=self.grades, executions=self.archive))
        self.save("recount_transfer/counts.json", dict(profiles=self.summaries, executions=self.archive,
                                                        executions_sha256=self.execution_digest))
        self.save("recount_transfer/ledger.jsonl.gz", self.ledger["g"] + self.ledger["t"])

    def revision(self, uid, start):
        return self.origin[uid]["variants"][start]["source_index"]

    def modules(self):
        trials, reports, grades, waves = [], {}, {}, {}
        self.mod_original = {}
        for profile in "tg":
            wave = "modules_" + profile
            paths, assignment = [], []
            for uid, info in self.source.items():
                for i, rev in enumerate(info["revisions"]):
                    for order in (("asc", "desc") if len(rev["paths"]) > 1 else ("asc",)):
                        m = dict(uid=uid, revision=i, order=order, mode="locate")
                        assignment.append(m)
                        files = rev["paths"][::1 if order == "asc" else -1]
                        required = f"{files.index(rev['target'])+1:02}"
                        label = None if uid == "U07" else required if order == "asc" else "01"
                        record = dict(m, trial_id=fingerprint([wave, m])[:24], expected=required,
                                      choices=len(files), chosen=label, correct=label == required,
                                      selected=files[int(label)-1] if label else None)
                        paths.append(record)
                        trials.append(dict(record, finish="stop", wave=wave, valid=label is not None))
            meta = [m for m in recount.roster(profile) if m["mode"] == "edit" and m["uid"] in modules.PROJECTS
                    and (m["view"] in ("masked", "confirmed") or
                         (m["view"] in ("raw", "posterior") and m["n"] in (1, 9)))]
            changes = grades[profile] = [synthetic(m, wave) for m in meta]
            self.mod_original[profile] = module_scores.summarize(paths, changes, self.grades[profile])
            edits = [project(g, wave) for g in changes]
            trials.extend(edits)
            keys = {tuple(m[k] for k in modules.KEY) for m in meta}
            matched = [r for r in self.ledger[profile] if r["mode"] == "edit" and
                       tuple(r[k] for k in modules.KEY) in keys]
            report = dict(location=module_scores.path_summary(paths),
                          targeting=Counter(r["destination"] for r in edits))
            routing.outcomes(self, report, edits, matched)
            reports[profile] = report
            waves[wave] = dict(self.metadata(wave, assignment + meta, True), edits=84, locations=22,
                               length=sum(r["finish"] == "length" for r in changes),
                               edit_delivery=Counter(r["kind"] for r in changes),
                               valid_edits=sum(r["valid"] for r in changes),
                               valid_locations=sum(r["chosen"] is not None for r in paths))
        token = self.save("module_scope/executions.json.gz", {"fixture": "modules"})
        self.save("module_scope/summary.json", dict(last="fixture", executions=self.archive,
                                                   profiles=self.mod_original))
        self.save("module_scope/grades.json.gz", grades)
        self.save("recount_edges/modules.json", dict(mode="modules", grading="joint", assignments=212,
                 last="fixture", executions=self.archive, profiles=reports, waves=waves,
                 executions_sha256=token, excerpt_executions_sha256=self.execution_digest))
        self.save("recount_edges/modules.jsonl.gz", trials[::-1])


class Agreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.f = Fixture(Path(temp.name))
        cls.f.transfer()
        cls.f.modules()

    def test_two_profiles_and_conditional_module_recount(self):
        out = audit.verify("modules", self.f.root)
        self.assertEqual(out["checked"]["transfer"]["assignments"], 4320)
        self.assertEqual(out["checked"]["modules"]["assignments"], 212)
        self.assertEqual(out["discrepancies"], 0)

    def test_joint_stages_and_ambiguous_upstream(self):
        g = next(r for r in self.f.grades["t"] if r["kind"] == "change" and r["joint"] is not None
                 and r["upstream"] is None)
        self.assertEqual(project(g, "transfer_t")["tree_goals"], [0, 1])
        changed = dict(g, joint=1-g["joint"])
        with self.assertRaisesRegex(ValueError, "/joint"):
            project(changed, "transfer_t")

    def test_missing_duplicate_and_swapped_identifiers(self):
        left, right = self.f.grades["t"], self.f.ledger["t"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            index(left + left[:1], "test")
        with self.assertRaisesRegex(ValueError, "unmatched"):
            connect(left, right[:-1], "transfer_t")
        swapped = [dict(right[0], trial_id=right[1]["trial_id"]),
                   dict(right[1], trial_id=right[0]["trial_id"]), *right[2:]]
        with self.assertRaisesRegex(ValueError, "transfer_t/" + right[1]["trial_id"]):
            connect(left, swapped, "transfer_t")

    def test_no_identified_rows_and_fallback(self):
        masked = select(self.f.ledger["g"], mode="edit", view="masked")
        strict, guarded = outcomes(masked, False), outcomes(masked)
        self.assertNotIn("information_mass", strict)
        self.assertEqual(guarded["information_mass"], 0)
        self.assertEqual((strict["identified"], guarded["retained"]), (0, 40))
        self.assertEqual((strict["success"], guarded["success"]), (0, 0.5))

    def test_physical_weights_and_confirmation(self):
        self.assertEqual(goal(dict(view="raw", producer=1, n=4)), [6, 4])
        self.assertEqual(goal(dict(view="posterior", producer=0, n=6)), [6, 4])
        self.assertEqual(goal(dict(view="confirmed", confirmation=1)), [0, 10])
        self.assertEqual(goal(dict(view="masked")), [5, 5])

    def test_mutated_primary_and_independent_counts(self):
        f = self.f
        original = deepcopy(f.primary["t"])
        counts = deepcopy(f.summaries["t"])
        counts["projects"]["U07"]["one"]["confirmed/1"]["faulty"] += 1
        with self.assertRaisesRegex(ValueError, "confirmed/1/faulty"):
            audit.compare_transfer("transfer_t", original, f.grades["t"], f.ledger["t"], counts, f.origin)
        original["interfaces"]["edit"]["paired"]["count"]["4_6"]["net_follow"] += 1
        with self.assertRaisesRegex(ValueError, "net_follow"):
            audit.compare_transfer("transfer_t", original, f.grades["t"], f.ledger["t"],
                                   f.summaries["t"], f.origin)

    def test_type_and_key_changes(self):
        for bad in ('{"a":1,"a":1}', '[NaN]', '[-Infinity]', '[1e500]'):
            with self.assertRaises(ValueError):
                read(bad)
        with self.assertRaisesRegex(ValueError, "choice"):
            same({"choice": 1}, {"choice": True}, "row")
        with self.assertRaisesRegex(ValueError, "different fields"):
            same({"choice": 1}, {"choice": 1, "extra": 0}, "row")

    def test_path_change_invalidates_choice(self):
        data = audit.Inputs(self.f.root)
        ledger = data.load("recount_edges/modules.jsonl.gz")
        paths = select(ledger, wave="modules_t", mode="locate")
        paths[0]["selected"] = "fixture"
        with self.assertRaisesRegex(ValueError, "/selected"):
            modules.locations(paths, self.f.mod_original["t"]["location"]["units"], self.f.source)

    def test_changed_stage_file_and_mass(self):
        g = next(r for r in self.f.grades["g"] if r["kind"] == "change")
        r = project(g, "transfer_g")
        for key, wrong in (("file", "f"*64), ("goal_tenths", [0, 0]), ("tree_goals", [1, 1])):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                connect([g], [dict(r, **{key: wrong})], "transfer_g")

    def test_operational_and_independent_delivery_boundaries(self):
        """Call both parsers on artificial envelopes with known reference strings."""
        case = score.corpus()["U01"][0]

        class References:
            db = SimpleNamespace(cases={"U01": case})

            @staticmethod
            def evaluate(uid, start, src):
                y = case["files"].index(src)
                probes = {name: [i == y for i in (0, 1)] for name in ("primary", "independent", "complete")}
                return dict(probes, file=digest(src.encode())), dict(passes=[True, True])

            @staticmethod
            def assess(uid, start, src):
                y = case["files"].index(src)
                return dict(file=digest(src.encode()), primary=y, independent=y, complete=y,
                            upstream=None, tree_goals=[0, 1], joint=y)

        db = References()
        meta = dict(uid="U01", mode="edit", labels="AB", start=0, producer=1, view="raw", n=4, confirmation=None)
        key = fingerprint(["transfer_t", meta])[:24]
        replies = ["KEEP", "KEEP!", "```\n \n```", "```python\ndef wrong(): pass\n```"]
        for src in case["files"]:
            for prefix in ("", "python", "Python"):
                replies.append("```" + prefix + "\n" + src + "```")
            replies.append("```\n" + src.replace("import re", "import  re # same") + "```")
        for text in replies:
            end = dict(response=text, finish="stop")
            original = grade.grade(dict(meta=meta, trial_id=key), end, db)
            found = recount.decision(meta, end, db)
            goal_mass = list(recount.worlds([True]*4 + [False]*6, 1))
            independent = dict(meta, **found, profile="t", finish="stop", trial_id=key,
                               goal_tenths=goal_mass, guarded_joint=found["joint"] if found["valid"] else 0)
            connect([original], [independent], "transfer_t")


if __name__ == "__main__":
    unittest.main()
