"""Negative controls for the dependent PDF checks. Use the rendering environment."""
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

from pypdf import PdfReader
from .vector import inspect,signature
from .values import DIR


class FigureChecks(unittest.TestCase):
    def setUp(self):
        self.doc = PdfReader(DIR.parent/"output/pdf/blind.pdf")
        sig = {signature(PdfReader(DIR/"figures"/(k+".pdf")).pages[0])[0]:k
               for k in json.loads((DIR/"index.json").read_bytes())["order"]["figure"]}
        from ..record import digest
        from .vector import placements
        self.index = {sig[digest(item.get_data())]:idx
                      for idx,page in enumerate(self.doc.pages,1) for item,*_ in placements(page)}

    def test_missing_art(self):
        names = self.index.copy()
        del names["effects"]
        with self.assertRaisesRegex(ValueError,"program differs"):
            inspect(self.doc,names)

    def test_swapped_art(self):
        with TemporaryDirectory() as folder:
            for key in self.index:
                fname = "effects" if key=="decision" else key
                copyfile(DIR/"figures"/(fname+".pdf"),Path(folder)/(key+".pdf"))
            with self.assertRaisesRegex(ValueError,"repeated figure source"):
                inspect(self.doc,self.index,Path(folder))

    def test_wrong_page(self):
        names = self.index.copy()
        names["effects"] += 1
        with self.assertRaisesRegex(ValueError,"misplaced chart"):
            inspect(self.doc,names)

    def test_cropped(self):
        inspect(self.doc,self.index)
        page = self.doc.pages[self.index["decision"]-1]
        page.cropbox.upper_right = (340,782)
        with self.assertRaisesRegex(ValueError,"outside type area"):
            inspect(self.doc,self.index)


if __name__=="__main__":
    unittest.main()
