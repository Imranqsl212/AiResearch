"""Check rounding, missing columns, table order and display drift."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from records import HERE, sha
from supplement_tables import checked, data, num, rows


class SupplementTables(unittest.TestCase):
    def test_fraction_rounding(self):
        self.assertEqual(num(Fraction(-29,32),4),"−0.9063")
        self.assertEqual(num(Fraction(21,8),2,True),"+2.63")
        self.assertEqual(num(0,3,True),"0.000")

    def test_two_tables(self):
        one, two = rows("# A\n| Case | Mean |\n|---|---:|\n| T | 5 |\n\n| Count |\n|---|\n| 3 |\n")
        self.assertEqual(one,[(4,["T","5"])])
        self.assertEqual(two,[(8,["3"])])
        self.assertEqual(checked("first",one[0][1],[None,5]),"2")
        for incorrect in ([5,None],[None,4],[None],[None,None]):
            with self.assertRaises(ValueError):
                checked("first",one[0][1],incorrect)

    def test_column_index(self):
        items = data("supplement_tables")
        locations = {(r["document"], int(r["line"])) for r in items}
        self.assertEqual(len(items), len(locations))
        docs = {}
        for r in items:
            name = r["document"]
            if name not in docs:
                docs[name] = rows((HERE/name).read_text(encoding="utf8"))
            line, values = docs[name][int(r["table"])-1][int(r["row"])-1]
            self.assertEqual(int(r["line"]),line)
            columns = [int(c) for c in r["columns"].split()]
            self.assertEqual(sorted(set(columns)),columns)
            self.assertTrue(1 <= min(columns) <= max(columns) <= len(values))
        added={"DISPLAY_ORDER.md":24,"CONVENTIONS.md":24,"OBSERVERS.md":51,"BODY_CONTRACTS.md":90,
               "REVIEW_BUDGET.md":77,"RESPONSE_MAPS.md":168}
        targets=[r for r in items if r["document"]=="CAP.md" and r["table"]=="4"]
        self.assertEqual(len(targets),5)
        self.assertTrue(all(r["columns"]=="1 2 3 4 5 6 7 8" for r in targets))
        probes=[r for r in items if r["document"]=="CAP.md" and r["table"]=="5"]
        self.assertEqual(len(probes),2)
        self.assertTrue(all(r["columns"]=="1 2 3 4 5 6 7 8" for r in probes))
        scope=[r for r in items if r["document"]=="CAP.md" and r["table"]=="6"]
        self.assertEqual(len(scope),3)
        self.assertTrue(all(r["columns"]=="1 2 3 4 5 6 7 8 9 10 11" for r in scope))
        extra=[r for r in items if r["document"]=="LOADER.md" and r["table"]=="3"]
        self.assertEqual(len(extra),3)
        self.assertTrue(all(r["columns"]=="1 2 3 4 5 6" and
                            r["data"]=="results/loader_endpoint.json" for r in extra))
        before=[r for r in items if r not in extra]
        self.assertEqual((len(items),len(before)),(195,192))
        self.assertEqual(sum(len(r["columns"].split()) for r in before),1150)
        rows_before=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:193]
        self.assertEqual(sha(b"".join(rows_before)),"60e9223394742c8d0d4bbad4d2d1efeb6fdec335d8d6af9d9e1b7a1a11f11ccf")
        earlier=[r for r in before if r not in probes and r not in scope]
        prior=[r for r in earlier if r["document"] not in added and r not in targets]
        self.assertEqual(len(set(docs)-set(added)),17)
        self.assertEqual(len(prior),118)
        self.assertEqual(sum(len(r["columns"].split()) for r in prior),627)
        for doc,count in added.items():
            self.assertEqual(sum(len(r["columns"].split()) for r in items
                                 if r["document"]==doc),count)
        # Pin all 149 earlier rows and their header, then check the extension.
        old=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:150]
        self.assertEqual(sha(b"".join(old)),"7c58b24b354386e5930c23a93f6010eb40f424f7041dd1340d47f635a687aea6")
        previous=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:163]
        self.assertEqual(sha(b"".join(previous)),"5b5d3e48bc56f55e1d8ccd4365b704afdef49a5c230aecd3e661ec019f71c8a4")
        self.assertEqual(len(set(docs)-{"REVIEW_BUDGET.md","RESPONSE_MAPS.md"}),21)
        self.assertEqual(sum(r["document"] not in {"REVIEW_BUDGET.md","RESPONSE_MAPS.md"}
                             for r in earlier if r not in targets),149)
        self.assertEqual(len(docs),23)
        self.assertEqual(len(earlier),187)
        self.assertEqual(len(before)-len(scope),189)
        retained=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:190]
        self.assertEqual(sha(b"".join(retained)),"ab351a8b57f25eb8e5d0ae5e5c879e8876aa15f210cbdcda775d8cf21198d46c")
        original=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:188]
        self.assertEqual(sha(b"".join(original)),"9b93d203d28a42a63184b3ebb3435a016b86cd82d96aae83a8dad992c2f1bdfb")
        old=(HERE/"results/supplement_tables.csv").read_bytes().splitlines(keepends=True)[:183]
        self.assertEqual(sha(b"".join(old)),"f47a5619b5923c51e805c597729be3c8bf244859a75ac0c30e1e0a3047c713ad")
        self.assertEqual([len(t) for t in docs["RESPONSE_MAPS.md"]],[8,4,8])
        self.assertEqual([len(t) for t in docs["REVIEW_BUDGET.md"]],[4,4,5])
        self.assertEqual(len(docs["SEQUENCE.md"]),2)
        self.assertEqual(sum(len(r["columns"].split()) for r in items if r["document"]=="SEQUENCE.md"),69)
        self.assertIn('CAP.md',docs)
        self.assertEqual(len(docs["TRANSPARENT_CHANGES.md"][2]),4)
        self.assertEqual(sum(len(r["columns"].split()) for r in items
                             if r["document"]=="TRANSPARENT_CHANGES.md"),20)


if __name__ == "__main__":
    unittest.main()
