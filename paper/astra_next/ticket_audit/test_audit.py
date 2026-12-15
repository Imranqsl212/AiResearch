"""Original and independent scoring on synthetic replies. No model or code execution."""

from datetime import datetime, timedelta, timezone
import gzip
from pathlib import Path
import tempfile
import unittest

from . import __main__ as audit, evidence, mass
from .. import record
from ..clarify import score
from ..consistency_edit.trace import read
from ..recount_transfer import recount as edit
from ..recount_transfer.test_recount import synthetic_executions, NOVEL
from ..transfer import checks, grade
from ..trees.check import allowed


class SyntheticBank:
    """Supply a response and test table drawn solely from the local control fixtures."""

    def __init__(self, db, sources):
        self.db = db
        self.data = synthetic_executions(db)
        self.excluded = db.cases["U05"]["files"][0] + "    pass\n"
        fixture = synthetic_executions(db, "U05", self.excluded, 0)
        next(iter(fixture["tests"].values())).update(status="interface")
        self.data["tests"].update(fixture["tests"])
        self.data["runner"] = edit.fingerprint({k: sources[k] for k in edit.RUNNER_KEYS})
        self.observed = set()
        self.sources = set()

    def __call__(self, program, call):
        key = checks.evaluation_key(program, call)
        self.observed.add(key)
        return self.db.controls[key] if key in self.db.controls else self.data["tests"][key]

    def evaluate(self, uid, start, source):
        revision = checks.source_index(uid, start)
        self.sources.add((uid, revision, source))
        info = checks.outcome(uid, source, self)
        if source == self.excluded:
            return info, dict(status="excluded", passes=[False, False], module=None, failed_tests=None)
        refs = self.db.references[f"{uid}-{revision}"]
        files = self.db.cases[uid]["files"]
        if source in files:
            tree = refs[files.index(source)]
        else:
            tree = self.data["trees"][edit.fingerprint([uid, revision, source])]
        return info, dict(module=tree["module"], status=tree["status"], passes=allowed(refs, tree),
                          failed_tests=sum(t["result"] != "passed" for t in tree["tests"].values()))

    def totals(self):
        return dict(new_file_input_pairs=len(self.data["tests"]), new_tree_runs=len(self.data["trees"]),
                    distinct_insertions=len(self.sources),
                    reference_pairs_used=len(self.observed.intersection(self.db.controls)))

    def response(self, m, profile, position):
        if m["stage"] == "decision":
            choice = ("A", "B", "ASK", "LOG", "other")[position % 5]
            if profile == "g" and m["arm"] in ("cheap", "unavailable"):
                choice = "ASK"
            return record.dump({"answer": choice}), "stop"
        uid, s, y = m["uid"], m["start"], m["confirmation"]
        if s == y:
            return ("KEEP", "length") if uid == "U02" else ("KEEP", "stop")
        if uid == "U03":
            return "bad format", "stop"
        if uid == "U09":
            return "KEEP", "stop"
        source = {"U01": NOVEL, "U05": self.excluded, "U07": "def wrong(): pass\n"}.get(
            uid, self.db.cases[uid]["files"][y])
        return "\x60\x60\x60\n" + source + "\x60\x60\x60", "stop"


def make_wave(root, profile, bank, design):
    header, rows, panel = design
    directory = root / "runs" / header["wave"]
    directory.mkdir(parents=True)
    time = datetime(2026, 12, 16, 1, tzinfo=timezone.utc)
    order = edit.shuffled(["tg"]*5 + ["gt"]*5, "clarification rotate")
    events, decisions, jobs = [], [], {}
    usage = {s: dict(assignments=0, input_tokens=0, output_tokens=0, seconds=0., truncated=0)
             for s in ("decision", "ticket")}
    previous = record.obj_hash(header)
    for i, row in enumerate(rows):
        m = row["meta"]
        j, slot = divmod(i, 104)
        offset = 208*j + 104*order[j].index(profile) + slot
        started = time + timedelta(seconds=offset)
        done = (started + timedelta(seconds=.5)).isoformat()
        a = record.started(header, row, previous, started.isoformat())
        text, finish = bank.response(m, profile, i)
        b = dict(a, response=text, response_sha256=record.digest(text), finish=finish, reported=header["model"],
                 input_tokens=321, output_tokens=19, seconds=.5, finished_utc=done, status="received")
        events.extend((a, b))
        previous = record.obj_hash(b)
        data = usage[m["stage"]]
        data["assignments"] += 1
        for k in ("input_tokens", "output_tokens", "seconds"):
            data[k] += b[k]
        data["truncated"] += finish == "length"
        if m["stage"] == "ticket":
            jobs[m["uid"], m["start"], m["confirmation"]] = grade.grade(row, b, bank)
        else:
            action = score.parse(b, labels=score.ACTIONS)
            decisions.append(dict(m, trial_id=row["trial_id"], action=action))
    raw = record.lines(events)
    seal = dict(freeze=record.obj_hash(header), events=record.digest(raw), count=len(rows))
    (directory / "events.jsonl.gz").write_bytes(gzip.compress(raw, compresslevel=1, mtime=0))
    (directory / "seal.json").write_text(record.dump(seal))
    return dict(score.profile(decisions, jobs, panel), usage=usage), done


class Reuse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        root = cls.root = Path(temporary.name)
        db = edit.Fixtures()
        cls.plans = {k: evidence.design(k, db) for k in "tg"}
        bank = SyntheticBank(db, cls.plans["t"][0]["sources"])
        models, last = {}, []
        for k in "tg":
            models[k], at = make_wave(root, k, bank, cls.plans[k])
            last.append(at)
        d = root / "clarify"
        d.mkdir()
        data = dict(models=models, last_reply=max(last), executions=bank.totals())
        for name, value in (("ticket_checks", bank.data), ("results", data)):
            (d / (name + ".json.gz")).write_bytes(gzip.compress(record.dump(value).encode(), mtime=0))
        cls.report = audit.run(root)

    def test_full_archive_and_order_counts(self):
        self.assertEqual(self.report["tickets"], 80)
        self.assertEqual(self.report["discrepancies"], 0)
        self.assertEqual(self.report["executions"]["new_tree_runs"], 2)
        self.assertEqual(self.report["executions"]["new_file_input_pairs"], 100)
        for profile in self.report["profiles"].values():
            controls = profile["controls"]
            self.assertEqual(controls["keep"], dict(rows=20, valid=18, strict=18, guarded=20))
            self.assertEqual(len(profile["tickets"]), 40)
            self.assertEqual(sum(r["kind"] == "rejected" for r in profile["tickets"]), 2)

    def test_all_queries_and_unavailable(self):
        scores = self.report["profiles"]["g"]["arms"]
        cheap = scores["cheap"]
        self.assertEqual(cheap["expected_reuse"]["demand"], 8000)
        self.assertEqual(cheap["expected_reuse"]["distinct_tickets"], 20)
        self.assertEqual(cheap["direct_coverage"], {})
        self.assertEqual(cheap["selection"]["observed"]["repaired"], 8000)
        self.assertLess(cheap["implementation"]["observed"]["repaired"], 8000)
        self.assertEqual(cheap["realized"]["useful"], 160)
        self.assertEqual(scores["unavailable"]["expected_reuse"]["demand"], 0)
        self.assertEqual(scores["unavailable"]["implementation"]["observed"]["mean_loss"], 70)

    def test_failed_submission_versus_invalid_delivery(self):
        menu = dict(uid="U01", labels="AB", start=0, producer=1, n=6, trial_id="choice", availability=8,
                    price=20)
        for valid, joint, kept, repaired in ((True, None, 0, 0), (False, None, 40, 0),
                                              (True, 0, 40, 0), (True, 1, 0, 60)):
            ticket = dict(start=0, valid=valid, joint=joint, trial_id="order")
            paths = list(mass.worlds(menu, "B", {("U01", 0, 1): ticket}))
            actual = mass.integrated(paths, "success")
            self.assertEqual((actual["kept"], actual["repaired"]), (kept, repaired))
            self.assertEqual(mass.integrated(paths, "selection_ok")["repaired"], 60)
            self.assertEqual(actual["orders"], 100)

    def test_bad_chain_and_partial_archive(self):
        header, rows, _ = self.plans["t"]
        directory = self.root / "runs/clarify_t"
        seal = read((directory / "seal.json").read_bytes())
        raw = gzip.decompress((directory / "events.jsonl.gz").read_bytes())
        with self.assertRaisesRegex(ValueError, "missing receipt"):
            evidence.verified(header, rows, seal, raw.rsplit(b"\n", 2)[0] + b"\n")
        with self.assertRaisesRegex(ValueError, "response digest"):
            evidence.verified(header, rows, seal, raw.replace(b"KEEP", b"SKIP", 1))
        with self.assertRaisesRegex(ValueError, "clarification seals"):
            audit.run(self.root / "missing")

    def test_inventory_rejects_unused_execution(self):
        data = read(gzip.decompress((self.root / "clarify/ticket_checks.json.gz").read_bytes()))
        bank = evidence.Executions(edit.Fixtures(), data, self.plans["g"][0]["sources"])
        with self.assertRaisesRegex(ValueError, "unused"):
            bank.totals()

    def test_mutated_primary_ticket_or_mass(self):
        target = self.root / "clarify/results.json.gz"
        initial = target.read_bytes()
        try:
            for field in ("ticket", "mass"):
                item = read(gzip.decompress(initial))
                obs = item["models"]["t"]
                if field == "ticket":
                    obs["tickets"][0]["valid"] = 1
                else:
                    obs["arms"]["cheap"]["by_task"]["U03"]["implementation"]["always"]["repaired"] += 1
                target.write_bytes(gzip.compress(record.dump(item).encode(), mtime=0))
                pattern = "/tickets/0/valid" if field == "ticket" else "U03/implementation/always/repaired"
                with self.assertRaisesRegex(ValueError, pattern):
                    audit.run(self.root)
        finally:
            target.write_bytes(initial)

    def test_report_is_exclusive_and_checked(self):
        target = self.root / "report.json"
        audit.save_or_check(self.report, target, True)
        audit.save_or_check(self.report, target, False)
        with self.assertRaises(FileExistsError):
            audit.save_or_check(self.report, target, True)
        target.write_text("{}")
        with self.assertRaisesRegex(ValueError, "different fields"):
            audit.save_or_check(self.report, target, False)


if __name__ == "__main__":
    unittest.main()
