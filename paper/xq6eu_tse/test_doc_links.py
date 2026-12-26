"""No network. Test packet references, stored transport and missing pages."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import doc_links as links
from records import HERE, wire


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
        observations = links.compare(web,links.RECEIPT)
        self.assertEqual(len(observations),126)
        self.assertEqual(sum(x["http"]==200 for x in observations),104)
        self.assertEqual(sum(x["result"]=="2xx" for x in observations),107)
        self.assertEqual(sum(x["result"]=="inconclusive" for x in observations),19)
        self.assertTrue(all(x["earlier"]+x["review"]+x["tex"]+x["entry"] for x in observations))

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
