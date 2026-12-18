"""Selected archives are verified locally, even when download is authorized."""
from hashlib import sha256
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import Mock, patch

from ..distribution import sources


class SourceTests(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.raw = b"small example"
        self.row = dict(case="R099",base="new",sha256=sha256(self.raw).hexdigest(),bytes=len(self.raw))
        self.path = self.root/(self.row["sha256"]+".tar.gz")

    def test_absent_file_offline(self):
        with patch("http.client.HTTPSConnection",side_effect=AssertionError("network")):
            with self.assertRaises(FileNotFoundError):
                sources.locate(self.row,[self.root])
            self.assertEqual(list(self.root.iterdir()),[])

    def test_fetch_only_once(self):
        fetch = Mock(return_value=self.raw)
        self.assertEqual(sources.locate(self.row,[self.root],fetch=fetch),"new")
        self.assertEqual(self.path.read_bytes(),self.raw)
        self.assertEqual(sources.locate(self.row,[self.root],fetch=fetch),"cached")
        fetch.assert_called_once_with(self.row)

    def test_existing_bad_digest(self):
        bad = self.raw[::-1]
        self.path.write_bytes(bad)
        fetch = Mock(return_value=self.raw)
        with self.assertRaisesRegex(ValueError,"mismatch"):
            sources.locate(self.row,[self.root],fetch=fetch)
        fetch.assert_not_called()
        self.assertEqual(self.path.read_bytes(),bad)

    def test_failed_check_leaves_no_partial_file(self):
        with self.assertRaisesRegex(ValueError,"mismatch"):
            sources.locate(self.row,[self.root],fetch=lambda row: self.raw[:-1])
        self.assertEqual(list(self.root.iterdir()),[])

    def test_redirect_and_content_size(self):
        item = sources.manifest()[0]
        with patch("http.client.HTTPSConnection") as connection:
            response = connection.return_value.getresponse.return_value.__enter__.return_value
            response.status = 302
            with self.assertRaisesRegex(OSError,"302"):
                sources.download(item)
            response.read.assert_not_called()
            response.status = 200
            response.read.return_value = self.raw
            self.assertEqual(sources.download(item),self.raw)
            response.read.assert_called_once_with(item["bytes"]+1)

    def test_wrong_location_never_sent(self):
        item = sources.manifest()[0]
        item["url"] = item["url"].replace(sources.HOST,"example.com")
        with patch("http.client.HTTPSConnection",side_effect=AssertionError("network")):
            with self.assertRaisesRegex(ValueError,"location"):
                sources.download(item)
