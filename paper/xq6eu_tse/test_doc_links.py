"""No network. Test packet references, stored transport and missing pages."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import doc_links as links
import link_followup as followup
from records import HERE, sha, wire


class PacketLinks(unittest.TestCase):
    def test_target_shape(self):
        a = "https://github.com/owner/repo/blob/rev/name"
        self.assertEqual(links.url(a+"#L7"), a)
        self.assertEqual(links.url(a+"?test=yes"),a+"?test=yes")
        for value in ("http://github.com/", "https://example.invalid/",
                      "https://github.com@elsewhere.test/", "https://github.com:321/"):
            with self.assertRaises(ValueError):
                links.url(value)

    def test_link_resolution(self):
        def read(mapping):
            with patch("doc_links.documents", return_value=[
                    (HERE/"CHRONOLOGY.md",mapping,"review")]):
                return links.inventory()
        qty, addresses = read("[a](results/coverage.csv)\n[a](https://doi.org/x#y)")
        self.assertEqual(qty[0][2], "paper/xq6eu_tse/results/coverage.csv")
        self.assertEqual(dict(addresses["https://doi.org/x"]), {"review":1})
        for link in ("../../../outside.md","../../../../../outside.md","/etc/test","test.md?query"):
            with self.assertRaises(ValueError):
                read("[x]("+link+")")
        paths, _ = read("[x](../../README.md)")
        with self.assertRaisesRegex(ValueError, "outside packet"):
            links.validate_files(paths)

    def test_coverage(self):
        local, web = links.inventory()
        self.assertGreater(len(local), 300)
        full = links.compare(web,links.RECEIPT)
        # Keep the original 150 outcomes under their byte-level historical pin.
        initial = links.RECEIPT.read_bytes().splitlines(keepends=True)[:150]
        self.assertEqual(sha(b"".join(initial)),
                         "14175a4286488613e517797f4d7a11f68f88d64e263bfc339be6fa84422387fb")
        old = {links.decode(x)["url"] for x in initial}
        observations = [r for r in full if r["url"] in old]
        self.assertEqual(len(observations),150)
        self.assertEqual(sum(x["http"]==200 for x in observations),124)
        self.assertEqual(sum(x["result"]=="2xx" for x in observations),127)
        self.assertEqual(sum(x["result"]=="inconclusive" for x in observations),23)
        self.assertTrue(all(x["earlier"]+x["review"]+x["tex"]+x["entry"] for x in full))
        first158 = links.RECEIPT.read_bytes().splitlines(keepends=True)[:158]
        self.assertEqual(sha(b"".join(first158)),
                         "0ed9b1c68ac7e5afb445bfa8d23485df08e5261dadecbd9bc864c202b66ee962")
        previous = {links.decode(x)["url"] for x in first158}
        before = [r for r in full if r["url"] in previous]
        more = [r for r in before if r["url"] not in old]
        self.assertEqual(sorted(x["http"] for x in more), [200]*5+[202,403,403])
        self.assertEqual(len(before),158)
        self.assertEqual(sum(x["result"]=="2xx" for x in before),133)
        self.assertEqual(sum(x["result"]=="inconclusive" for x in before),25)
        first162 = links.RECEIPT.read_bytes().splitlines(keepends=True)[:162]
        self.assertEqual(sha(b"".join(first162)),
                         "8c634e0174b2950587d9b3be761576748434ee9b3681873c1469f2e8042c5861")
        earlier = {links.decode(x)["url"] for x in first162}
        before = [r for r in full if r["url"] in earlier]
        self.assertEqual({r["url"]:r["http"] for r in before if r["url"] not in previous},{
            "https://jmlr.org/papers/v24/21-0048.html":200,
            "https://proceedings.mlr.press/v306/jeong26a.html":200,
            "https://arxiv.org/abs/2605.19369":200,
            "https://doi.org/10.1145/3786582.3786845":403})
        self.assertEqual(len(before),162)
        self.assertEqual(sum(x["result"]=="2xx" for x in before),136)
        self.assertEqual(sum(x["result"]=="inconclusive" for x in before),26)
        self.assertEqual({r["url"]:r["http"] for r in full if r["url"] not in earlier},{
            "https://aclanthology.org/2026.emnlp-main.157/":200,
            "https://doi.org/10.18653/2026.emnlp-main.157":200,
            "https://neurips.cc/virtual/2026/poster/139459":200})
        self.assertEqual(len(full),165)
        self.assertEqual(sum(x["result"]=="2xx" for x in full),139)
        self.assertEqual(sum(x["result"]=="inconclusive" for x in full),26)

    def test_bounded_followup(self):
        rows = followup.targets()
        self.assertEqual(sorted(r["status"] for r in rows), [0,0,405,503,503,503])
        with patch("link_followup.subprocess.run",side_effect=AssertionError):
            self.assertEqual(followup.check(followup.RESULT), 2)
            with self.assertRaisesRegex(ValueError,"unexpected link"):
                followup.get("https://www.computer.org/publications/author-resources")

    def test_missing_wrong_or_challenged(self):
        rows = list(map(links.decode,followup.RESULT.read_bytes().splitlines()))
        with TemporaryDirectory() as tmp:
            f=Path(tmp)/"evidence"
            def store(seq):
                f.write_bytes(b"".join(wire(r)+b"\n" for r in seq))
                return followup.check(f)
            for invalid in (rows[:-1],rows+rows[:1],list(reversed(rows))):
                with self.assertRaises(ValueError):
                    store(invalid)
            self.assertEqual(store([dict(r,prefix="interstitial") if r["status"]==200 else r
                                    for r in rows]),1)
            self.assertEqual(store([dict(r,exit=28) if r["status"]==206 else r for r in rows]),1)

    def test_no_silent_skip(self):
        with TemporaryDirectory() as d:
            file = Path(d)/"example"
            for record in ({"url":"https://doi.org/b"}, {"url":"https://doi.org/a",
                           "at":"2026-12-26T12:01:03Z","status":600,"exit":0,"redirects":0}):
                file.write_bytes(wire(record)+b"\n")
                with self.assertRaises(ValueError):
                    links.compare({"https://doi.org/a":{}}, file)


if __name__ == "__main__":
    unittest.main()
