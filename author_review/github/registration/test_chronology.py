"""Invented clocks and opaque IDs only. No live records or external services."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chronology import validate


T = datetime(2027, 2, 2, tzinfo=timezone.utc)
H = timedelta(hours=1)
STEP = timedelta(microseconds=1)


def check(**changes):
    inputs = dict(approved=T-STEP, issue=T, pr=T+5*H, merge=T+8*H, closure=T+8*H,
                  authority=T-H, statement=T+H, paragraph=T+H, api=T,
                  revisions={"x": (T+3*H, T+4*H, (T+6*H,))},
                  unique_closing=True, no_reopening=True, full_history=True)
    return validate(**(inputs | changes))


class Chronology(unittest.TestCase):
    def test_original_issue_and_endorsement(self):
        # An original issue may state its own requirement. Work can precede the PR.
        self.assertEqual(check(statement=T, paragraph=T), (T+3*H, ()))
        self.assertEqual(check(paragraph=T-3*H, api=T+3*H-STEP), (T+3*H, ()))
        # A public document does not backdate a later endorsement or a later issue.
        for changes in (dict(statement=T+3*H, paragraph=T-3*H),
                        dict(issue=T+4*H, statement=T+4*H, paragraph=T-H),
                        dict(statement=T-STEP, paragraph=T-H),
                        dict(paragraph=T+H+STEP), dict(authority=T+H),
                        dict(api=T+3*H), dict(api=T+4*H)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

    def test_utc_and_exclusive_end(self):
        end = T + timedelta(days=180)
        west = timezone(-7*H)
        east = timezone(6*H)
        # The civil dates at both endpoints differ from their UTC dates.
        self.assertEqual(check(approved=(T-STEP).astimezone(east),
                               issue=T.astimezone(west), closure=(end-STEP).astimezone(east)),
                         (T+3*H, ()))
        for changes in (dict(issue=(T-STEP).astimezone(east)), dict(approved=T),
                        dict(closure=end.astimezone(west)), dict(merge=end, closure=end),
                        dict(approved=datetime(2027, 3, 1, tzinfo=timezone.utc)),
                        dict(pr=T), dict(pr=T+8*H), dict(closure=T+8*H-STEP)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

    def test_explicit_certifications_and_aware_clocks(self):
        for field in ("full_history", "unique_closing", "no_reopening"):
            for value in (None, False, 1, "true"):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    check(**{field: value})
        for field in ("approved", "issue", "pr", "merge", "closure",
                      "authority", "statement", "paragraph", "api"):
            for value in (None, T.replace(tzinfo=None)):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    check(**{field: value})

    def test_earliest_clock_from_any_revision_including_pushes(self):
        a, b = T+3*H, T+4*H
        first = (T+2*H).astimezone(timezone(5*H))
        records = {"z": (b, a, []), "q": (a, b, [b, first]), "a": (a, b, ())}
        earliest, missing = check(revisions=records)
        self.assertEqual((earliest, missing), (T+2*H, ("a", "z")))
        self.assertIs(earliest.tzinfo, timezone.utc)
        self.assertEqual(check(revisions={"x": (b, a, ())}), (a, ("x",)))
        for earlier in (T+H-STEP, (T+H).astimezone(timezone(-3*H))):
            for row in ((earlier, b, ()), (a, earlier, ()), (a, b, [b, earlier])):
                with self.subTest(row=row), self.assertRaises(ValueError):
                    check(revisions=records | {"last": row})

    def test_malformed_or_missing_revision_clocks(self):
        a, b = T+3*H, T+4*H
        for history in ({}, [], None, {"": (a, b, ())}, {"x": (a, b)},
                        {"x": (None, b, ())}, {"x": (a, None, ())},
                        {"x": (a, b, None)}, {"x": (a, b, [a, None])},
                        {"x": (a, b, [b.replace(tzinfo=None)])},
                        {"x": (T+9*H, b, ())}, {"x": (a, T+9*H, ())}):
            with self.subTest(history=history), self.assertRaises(ValueError):
                check(revisions=history)


if __name__ == "__main__":
    unittest.main()
