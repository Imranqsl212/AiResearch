"""Local regressions using synthetic cells and pinned, read-only inputs."""
from pathlib import Path
import sys
import unittest

if __package__:
    from . import verify as audit
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import verify as audit


def cell(one=(1, 0), edit=(1, 0), texts=(b"KEEP", b"KEEP\n")):
    data = {}
    for i, w in enumerate((1, 9)):
        data[w, "one"] = one[i], b"", str(w)
        data[w, "edit"] = edit[i], texts[i], str(w)
    return data


class Tests(unittest.TestCase):
    def test_guard(self):
        bad = dict(valid=False, start=1, kind="rejected", joint=None, mode="edit", finish="stop")
        self.assertEqual(audit.guarded(bad, b"rejected file"), 1)
        failed = dict(bad, valid=True, kind="change", complete=0, tree_goals=[1])
        self.assertIsNone(audit.guarded(failed, b"accepted file"))
        with self.assertRaisesRegex(ValueError, "Python joint"):
            audit.guarded(dict(failed, joint=1), b"accepted file")
        with self.assertRaisesRegex(ValueError, "JS joint"):
            audit.guarded(dict(bad, valid=True, kind="same", joint=1, matches=[8, 3]), b"file")

    def test_orders_and_weights(self):
        m = dict(producer=1, labels="BA", n=5, confirmation=0, view="confirmed")
        prompt = ("Today Iris ran\nIris requested: A B B A A A B B B A\n"
                  "Iris executed:  A B B A A B A A A B\nClient confirmation: B\n")
        self.assertEqual(audit.weight(m, prompt), 0)
        self.assertEqual(audit.weight(dict(m, producer=0), prompt), 10)
        with self.assertRaisesRegex(ValueError, "binding order"):
            audit.weight(dict(m, confirmation=1), prompt)
        with self.assertRaisesRegex(ValueError, "active match"):
            audit.weight(dict(m, n=1), prompt)

    def test_overlap_and_exact_text(self):
        # Only the first and third contexts get both One decisions right.
        cases = {("a", 1, 0): cell(),
                 ("b", 1, 0): cell(one=(0, 1)),
                 ("c", 1, 0): cell(edit=(1, 1), texts=(b"bad", b"bad"))}
        controls = {k: ("digest", 0) for k in cases}
        self.assertEqual(audit.tally(cases, controls, 1),
                         dict(pairs=3, one_good=2, edit_good=2, both_good=1, one_same=1,
                              one_tool=2, one_decoder=1, different=2))
        # Identical output bytes prevent recovery even with an available tool.
        for switch in (None, 1):
            controls["a", 1, 0] = "digest", switch
            self.assertEqual(audit.tally(cases, controls, 1)["one_decoder"], 0)

    def test_incomplete_or_crossed_cells(self):
        key = "a", 0, 1
        group = {key: cell()}
        with self.assertRaisesRegex(ValueError, "context grid"):
            audit.tally(group, {}, 1)
        group[key][1, "one"] = 0, b"", "wrong evidence"
        with self.assertRaisesRegex(ValueError, "different evidence"):
            audit.tally(group, {key: ("digest", 1)}, 1)
        del group[key][9, "edit"]
        with self.assertRaisesRegex(ValueError, "missing or extra arm"):
            audit.tally(group, {key: ("digest", 1)}, 1)

    def test_pin_and_replay(self):
        with self.assertRaisesRegex(ValueError, "changed input"):
            audit.read("runs/transfer_t/seal.json", "0" * 64)
        self.assertEqual(audit.render(), (audit.HERE / "counts.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
