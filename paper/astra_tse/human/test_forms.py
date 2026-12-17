"""Synthetic checks of blank forms and scoring. No human responses are used."""
from collections import Counter
from pathlib import Path
import re
import unittest

from . import forms


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = forms.source()
        cls.left,cls.right = [forms.layout(cls.panel,n) for n in forms.READERS]

    def test_reversed_assignments(self):
        self.assertEqual(len(self.left),60)
        self.assertFalse(set(self.left)&set(self.right))
        a,b = (dict(keys.values()) for keys in (self.left,self.right))
        self.assertEqual(set(a),set(b))
        self.assertNotEqual(list(a),list(b))
        self.assertEqual(Counter(x for x,y in a.values()),{"keep":30,"switch":30})
        self.assertTrue(all(a[c]==b[c][::-1] for c in a))

    def test_blank_packages_disclose_no_study_outcomes(self):
        for reader in forms.READERS:
            packet = forms.unpack((Path(forms.HERE)/f"reader-{reader}.zip").read_bytes())
            self.assertEqual(set(packet),{"booklet.md","answers.csv","instructions.md"})
            booklet = packet["booklet.md"].decode()
            self.assertEqual(booklet.count("## P"),60)
            for value in ("Qwen","Ministral","trial_id","expected score","Cards: ","Ticket: ","R027",
                          "Table 1","50/60","astra_tse","/Users/"):
                self.assertNotIn(value.lower(),booklet.lower())
            self.assertNotRegex(booklet,r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}")
            self.assertIn("'@metric@'",booklet)
            keys = forms.layout(self.panel,reader)
            answers = forms.read_answers(packet["answers.csv"],keys)
            self.assertEqual(len(answers),120)
            self.assertEqual(set(answers.values()),{""})
            out = forms.compare(answers,answers)
            self.assertEqual((out["sites"],out["usable_pairs"],out["all_four_judgments"]),(60,0,0))
            for r in (out["keep"],out["switch"]):
                self.assertEqual((r["paired"],r["excluded"]),(0,60))
                self.assertIsNone(r["agreement"])
                self.assertIsNone(r["kappa"])

    def test_folding_preserves_all_tokens_and_spaces(self):
        for row in self.panel.values():
            source = row["fn"]+row["signature"]
            lines = forms.readable(source)
            self.assertEqual(lines.replace("\n    "," "),source)
            self.assertLessEqual(max(map(len,lines.splitlines())),76)
            self.assertEqual(re.findall(r"'[^']*'",lines),re.findall(r"'[^']*'",source))
        tricky = "method(first, label='do, not, split', other=False)"
        self.assertIn("'do, not, split'",forms.readable(tricky,30))

    def test_display_reversal_and_private_comment(self):
        records = []
        for side in (self.left,self.right):
            data = []
            for token,(uid,roles) in reversed(list(side.items())):
                desired = {"keep":"credible","switch":"unclear"}
                data.append([token,desired[roles[0]],desired[roles[1]],"test private, remark"])
            records.append(forms.read_answers(forms.sheet(forms.FIELDS,data),side))
        self.assertEqual(*records)
        report = forms.compare(*records)
        self.assertNotIn("private",str(report))
        self.assertEqual((report["sites"],report["usable_pairs"],report["all_four_judgments"]),(60,120,60))
        self.assertEqual(report["keep"]["agreement"],1)
        self.assertIsNone(report["keep"]["kappa"])
        self.assertEqual(report["switch"]["reader_a_by_reader_b"][1][1],60)

    def test_missing_skips_and_opposite_judgments(self):
        def marks(items):
            return {(i,role):j for i,j in enumerate(items) for role in ("keep","switch")}
        l = marks(["credible","implausible","skip","","unclear"])
        r = marks(["implausible","credible","unclear","credible",""])
        result = forms.compare(l,r)["keep"]
        self.assertEqual(result["paired"],2)
        self.assertEqual(result["skipped_by_reader"],[1,0])
        self.assertEqual(result["missing_by_reader"],[1,1])
        self.assertEqual(result["kappa"],-1)
        self.assertEqual(result["agreement"],0)

    def test_partial_agreement(self):
        a = {(i,role):("credible" if i<3 else "unclear")
             for i in range(4) for role in ("keep","switch")}
        b = {**a,(2,"keep"):"unclear"}
        counts = forms.compare(a,b)
        self.assertEqual(counts["keep"]["kappa"],0.5)
        self.assertEqual(counts["keep"]["agreement"],0.75)
        self.assertEqual(counts["switch"]["kappa"],1.0)

    def test_wrong_form_repeat_or_modified_header(self):
        rows = [[token,"","unclear",""] for token in self.left]
        for bad in (rows[:59],rows+[rows[0]],[[rows[0][0],"yes","",""]]+rows[1:],
                    [[next(iter(self.right)),"skip","skip",""]]+rows[1:],[[*rows[0],""]]+rows[1:]):
            with self.assertRaises(ValueError):
                forms.read_answers(forms.sheet(forms.FIELDS,bad),self.left)
        with self.assertRaisesRegex(ValueError,"columns"):
            forms.read_answers(forms.sheet(("first","second","item","reason"),rows),self.left)


if __name__=="__main__":
    unittest.main()
