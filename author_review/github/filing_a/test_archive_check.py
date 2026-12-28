"""Invented bytes, dates and reference tokens only. No signatures or Git objects."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive_check as a

APPROVED = datetime(2027, 1, 5, tzinfo=timezone.utc)
WHEN = datetime(2027, 2, 4, tzinfo=timezone.utc)
SOURCE = (1, 7, 9, "a"*64)
SNAPSHOT = "b"*64


def stamp(month, day):
    return f"2026-{month:02}-{day:02}T00:00:00Z"


def leaf(path, data, mode="100644"):
    return path, mode, sha256(data).hexdigest(), data


def reviews(packet):
    # Placeholders exercise linkage only.
    return [dict(curator=f"{i:032x}", packet=a.digest(packet),
                 **{key: f"{i*10+j:064x}" for j, key in enumerate(a.REFS)}) for i in (1, 2)]


class Archive(unittest.TestCase):
    def setUp(self):
        old = leaf("mod.py", b"old\r\n")
        new = leaf("mod.py", b"new\n")
        extra = leaf("note.md", b"text")
        untouched = leaf("tool", b"data", "100755")
        self.trees = dict(base=[old], head=[new, extra], target=[old, untouched],
                          integration=[new, extra, untouched])
        self.packet = dict(
            source=SOURCE, snapshot=SNAPSHOT, sealed=stamp(12, 15),
            commits=dict(zip(a.TREES, [s*40 for s in "1234"])), inventories={},
            parents=["3"*40, "2"*40], strategy="merge",
            roles={"mod.py":"implementation", "note.md":"documentation"},
            clocks=dict(issue=stamp(2, 1), pr=stamp(3, 1), merge=stamp(4, 2), closure=stamp(4, 2),
                        authority=stamp(1, 1), statement=stamp(2, 2), paragraph=stamp(2, 1),
                        api=stamp(1, 2)),
            revisions={"2"*40: [stamp(2, 4), stamp(2, 5), []]},
            findings=dict.fromkeys(a.FINDINGS, True))
        self.pin()

    def pin(self):
        self.packet["inventories"] = {k:a.inventory(v)[0] for k, v in self.trees.items()}

    def run_check(self, **replace):
        settings = dict(approved=APPROVED, when=WHEN, authorized=True, expected=SOURCE,
                        snapshot=SNAPSHOT, packet=self.packet, trees=self.trees, checks=reviews(self.packet))
        return a.validate(**(settings | replace))

    def test_exact_change_and_missing_push(self):
        out = self.run_check()
        self.assertEqual(out["status"], "continue")
        self.assertEqual(out["changes"], ("mod.py", "note.md"))
        self.assertEqual(out["previous"], sha256(b"old\r\n").hexdigest())
        self.assertEqual(out["merged"], sha256(b"new\n").hexdigest())
        self.assertEqual(out["missing_pushes"], ("2"*40,))
        self.packet.update(strategy="squash", parents=["3"*40])
        self.assertEqual(self.run_check()["status"], "continue")

    def test_identical_base_and_target_allowed_only_for_identical_tree(self):
        self.packet["commits"]["base"] = "3"*40
        self.assertEqual(self.run_check()["status"], "gap")
        self.trees["base"] = self.trees["target"]
        self.pin()
        self.assertEqual(self.run_check()["status"], "gap")  # unclassified deletion
        self.packet["roles"]["tool"] = "documentation"
        self.assertEqual(self.run_check()["status"], "exclude")
        self.trees["head"] = self.trees["integration"]
        del self.packet["roles"]["tool"]
        self.pin()
        self.assertEqual(self.run_check()["status"], "continue")

    def test_unverified_inputs_are_gaps(self):
        for edits in (dict(packet=None), dict(trees={}), dict(snapshot="e"*64),
                      dict(expected=(1, 7, 10, SOURCE[3])), dict(checks=[])):
            self.assertEqual(self.run_check(**edits)["status"], "gap")
        for key in ("version", "role", "branch", "ancestry", "curator"):
            rows = reviews(self.packet)
            rows[1][key] = rows[0][key]
            self.assertEqual(self.run_check(checks=rows)["status"], "gap")
        initial = reviews(self.packet)
        self.packet["clocks"]["statement"] = stamp(2, 3)
        self.assertEqual(self.run_check(checks=initial)["status"], "gap")
        self.packet["clocks"]["api"] = None
        self.assertEqual(self.run_check()["status"], "gap")

    def test_omission_vs_attested_difference(self):
        self.trees["integration"].pop(1)
        self.assertEqual(self.run_check()["status"], "gap")
        self.pin()
        self.assertEqual(self.run_check()["status"], "exclude")

    def test_corrupted_leaf_and_unsafe_inventory(self):
        for rows in ([leaf("mod.py", b"a")[:-1]+(b"b",)], [leaf("a", b"x", "100600")],
                     [leaf("../x", b"")], [leaf("z", b""), leaf("a", b"")],
                     [leaf("a", b""), leaf("a/b", b"")], [leaf("a", b"")]*2):
            self.assertEqual(self.run_check(trees=self.trees | {"head":rows})["status"], "gap")

    def test_verified_content_or_mode_violation(self):
        for item in (leaf("mod.py", b"new", "100755"), leaf("mod.py", b"\xff"),
                     leaf("mod.py", b"x\0"), leaf("mod.py", b"old\r\n")):
            self.trees["head"][0] = self.trees["integration"][0] = item
            self.pin()
            expected = "gap" if item[3] == b"old\r\n" else "exclude"
            self.assertEqual(self.run_check()["status"], expected)

    def test_confirmed_chronology_and_provenance_failures(self):
        for field in a.FINDINGS:
            self.packet["findings"][field] = False
            self.assertEqual(self.run_check()["status"], "exclude")
            self.packet["findings"][field] = True
        self.packet["revisions"]["2"*40][2].append(stamp(2, 2))
        self.assertEqual(self.run_check()["status"], "exclude")
        self.packet["revisions"]["2"*40][2].clear()
        self.packet["parents"].reverse()
        self.assertEqual(self.run_check()["status"], "exclude")

    def test_global_stops_do_not_become_exclusions(self):
        with self.assertRaises(PermissionError):
            self.run_check(authorized=1)
        for day in (datetime(2027, 1, 31, tzinfo=timezone.utc),
                    datetime(2027, 2, 15, tzinfo=timezone.utc)):
            with self.assertRaises(ValueError):
                self.run_check(when=day)
        with self.assertRaises(ValueError):
            self.run_check(approved=WHEN)


if __name__ == "__main__":
    unittest.main()
