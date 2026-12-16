"""Offline tests of packet structure, scoring arithmetic and rejection paths."""
import json
from io import BytesIO
from pathlib import Path
import runpy
import tarfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest


HERE = Path(__file__).resolve().parent
review = SimpleNamespace(**runpy.run_path(str(HERE / "review.py")))
from astra_next.release_expansion import verify


def payload(html):
    return json.loads(html.split(b'<script id="packet" type="application/json">')[1].split(b"</script>")[0])


class Packets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.cases, cls.receipts = review.build()
        cls.key = review.read(cls.files["key.json"])

    def test_pending_and_counterbalanced(self):
        review.verify(review.ARCHIVE, self.files)
        self.assertEqual(review.build()[0], self.files)
        manifest = review.read(self.files["manifest.json"])
        self.assertEqual(manifest["status"], "pending")
        self.assertEqual(manifest["projects"], len(self.cases))
        self.assertEqual(list(self.cases), [r["id"] for r in review.read(review.SOURCE.read_bytes())[:60]])
        order, flips, codes = [], [], set()
        for reader in review.READERS:
            key = self.key[reader]
            order.append([uid for uid, _, _ in key])
            flips.append({uid: x for uid, _, x in key})
            codes.update(code for _, code, _ in key)
            self.assertEqual(set(order[-1]), set(self.cases))
            self.assertLessEqual(abs(len(self.cases) - 2*sum(flips[-1].values())), 1)
        self.assertNotEqual(*order)
        self.assertEqual(len(codes), 2*len(self.cases))
        self.assertTrue(all(flips[0][uid] != flips[1][uid] for uid in self.cases))

    def test_scope_and_audit_restoration(self):
        template = review.TEMPLATE.read_bytes()
        for reader in review.READERS:
            key = self.key[reader]
            page = payload(self.files[reader + ".html"])
            self.assertEqual(page["receipt"], self.receipts[reader])
            # A real default can itself be a URL. Only literal data may contain one.
            metadata = {k: v for k, v in page.items() if k != "items"}
            metadata["items"] = [{k: v for k, v in item.items() if k not in ("X", "Y")}
                                 for item in page["items"]]
            self.assertNotIn("://", json.dumps(metadata))
            self.assertNotIn("files.pythonhosted.org", json.dumps(page))
            self.assertIsNone(page["receipt"]["previous"])
            sentinel = "test-marker"
            receipt, html = review.packet(self.cases, reader, "audit", page["receipt"]["study"],
                                          template, sentinel)
            self.assertEqual(receipt["previous"], sentinel)
            audit = payload(html)
            self.assertEqual(audit["receipt"], receipt)
            for (uid, code, x), blind, evidence in zip(key, page["items"], audit["items"], strict=True):
                case = self.cases[uid]
                self.assertEqual(set(blind), {"code", "signature", "request", "X", "Y"})
                self.assertEqual(blind["code"], code)
                self.assertEqual(evidence["code"], code)
                self.assertTrue(blind["signature"].startswith(case["function"] + "("))
                self.assertEqual(evidence["signature"], blind["signature"])
                self.assertIn(case["parameter"] + "=…", blind["signature"])
                rows = [line.split() for line in evidence["tests"].splitlines()
                        if line.startswith(("X ", "Y "))]
                self.assertEqual([row[:2] for row in rows],
                                 [[s, mode] for s in "XY" for mode in ("original", "swapped")])
                pins = [dict(record, name="package-" + record["version"] + ".tar.gz")
                        for record in [case[k] for k in review.SOURCES]]
                original = verify.verify_case(case, pins)
                by_letter = {"X": x, "Y": 1-x}
                for letter, mode, *expected in rows:
                    values = original[by_letter[letter]][int(mode == "swapped")]
                    interpreted = [case[review.SOURCES[by_letter[v]]]["default"] for v in expected]
                    self.assertEqual(interpreted, [values[0], values[1+x], values[2-x]])
                for side, i in (("X", x), ("Y", 1-x)):
                    record = case[review.SOURCES[i]]
                    self.assertEqual(blind[side], case["parameter"] + " = " + record["default"])
                    self.assertIn(blind[side], evidence[side])
                    for k in ("signature", "sha256", "member", "version", "url"):
                        self.assertIn(record[k], evidence[side])
                    self.assertIn("line " + str(record["line"]), evidence[side])
            markers = [dict(X=code + "X", Y=code + "Y", flag=code) for _, code, _ in key]
            restored = review.restore(markers, key, "flag")
            for uid, code, x in key:
                self.assertEqual(restored[uid]["old"], code + "XY"[x])
                self.assertEqual(restored[uid]["new"], code + "YX"[x])

    def test_reject_pending_and_altered_files(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            review.run("build", root / "forms")
            (root / "forms/r1.html").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Packet mismatch"):
                review.verify(root / "forms", self.files)
            with self.assertRaises(FileNotFoundError):
                review.run("seal", root)
            self.assertFalse((root / "blind.lock.json").exists())
            for r in review.READERS:
                blank = dict(status="draft", independent=False, receipt=self.receipts[r], rows=[])
                review.write(root / f"blind-{r}-return.json", review.encode(blank))
            with self.assertRaisesRegex(ValueError, "Missing independent"):
                review.run("seal", root)
            self.assertFalse(list(root.glob("*.html")))
            with self.assertRaises(FileExistsError):
                review.write(root / "blind-r1-return.json", b"")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                review.read(b'{"key":0,"key":1}')

    def test_escaped_literals(self):
        case = dict(id="test", function="sample", parameter="mode", installed=0,
                    old=dict(default="'</script><script>'", signature="(mode='</script><script>')"),
                    new=dict(default="1", signature="(mode=1)"))
        _, html = review.packet({case["id"]: case}, "r1", "blind", "marker",
                                review.TEMPLATE.read_bytes(), None)
        self.assertEqual(html.count(b"</script>"), 2)
        self.assertIn(case["old"]["default"], payload(html)["items"][0]["X"])


class Checks(unittest.TestCase):
    def test_source_excerpt_and_digest(self):
        raw = b"def sample(mode=False):\n    pass\n"
        buf = BytesIO()
        with tarfile.open(mode="w:gz", fileobj=buf) as out:
            member = tarfile.TarInfo("sample.py")
            member.size = len(raw)
            out.addfile(member, BytesIO(raw))
        data = buf.getvalue()
        record = dict(member="sample.py", def_line=1, line=1, source_sha256=review.digest(raw),
                      sha256=review.digest(data))
        with TemporaryDirectory() as name:
            cache = Path(name)
            path = cache / (record["sha256"] + ".tar.gz")
            path.write_bytes(data)
            self.assertIn("1  def sample(mode=False)", review.excerpt(record, [cache]))
            with self.assertRaisesRegex(ValueError, "source"):
                review.excerpt(dict(record, source_sha256=""), [cache])
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "archive"):
                review.excerpt(record, [cache])

    def test_normalization_without_value_leaks(self):
        self.assertEqual(review.shape("(a=12, /, b=2, *items, c, k=None, **kw)", "k"),
                         "(a=…, /, b=…, *items, c, k=…, **kw)")
        self.assertEqual(review.shape("(a, *, k='x')", "k"), "(a, *, k=…)")
        with self.assertRaisesRegex(ValueError, "default"):
            review.shape("(a, b)", "a")
        with self.assertRaisesRegex(ValueError, "differs"):
            review.shape("(a, *, b=False)", "b", "0")
        with self.assertRaisesRegex(ValueError, "Invalid scalar"):
            review.scalar("1e999")

    def test_invalid_fields(self):
        specs = review.fields("blind")
        blank = {k: "" for k in specs}
        for row in (dict(code="wrong", **blank), dict(code="item", **blank),
                    {**blank, "X": "invalid", "code": "item"}, dict(code="item")):
            with self.assertRaises(ValueError):
                review.validate_row(row, "item", specs)

    def test_ordinal_distances_and_abstention(self):
        # Mathematical test vectors only. They cannot serve as individual returns.
        pairs = [("1", "1"), ("3", "3"), ("2", "3"), ("4", "4"), ("U", "2")]
        stats = review.agreement(pairs, review.SCALE, {"3", "4"})
        self.assertEqual([stats[k] for k in ("n", "exact", "threshold_agree", "both_pass")], [5, 3, 4, 2])
        self.assertEqual(stats["matrix"][4][1], 1)
        self.assertEqual(review.ordinal(pairs)["scored_by_both"], 4)
        self.assertAlmostEqual(review.ordinal(pairs)["linear_weighted_kappa"], 0.8)
        self.assertIsNone(review.ordinal([("U", "2")])["linear_weighted_kappa"])
        self.assertIsNone(review.ordinal([("2", "2")])["linear_weighted_kappa"])
        self.assertEqual(review.ordinal([("1","4"), ("4","1")])["linear_weighted_kappa"], -1)

    def test_shared_failure_and_adjudication(self):
        # Invalid structural markers exercise only the comparison and dispute logic.
        blind = {r: {"item": dict(old="0", new="0", recognition=r)} for r in review.READERS}
        audit = {r: {"item": dict(old="!", new="!", tests=r)} for r in review.READERS}
        disputes, stats = review.compare(["item"], blind, audit)
        self.assertEqual(len(disputes["item"]["issues"]), 5)
        self.assertEqual(stats["projects_flagged"], 1)
        action = dict(disputes["item"], method="third", decision="retain", rationale="!")
        with self.assertRaisesRegex(ValueError, "Failed criterion"):
            review.resolve(["item"], disputes, review.encode({"item": action}))
        with self.assertRaisesRegex(ValueError, "Dispute set"):
            review.resolve(["item"], disputes, b"{}")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            review.resolve(["item"], disputes, review.encode(disputes))


if __name__ == "__main__":
    unittest.main()
