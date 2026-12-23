"""Offline design checks. Everything here is synthetic."""
import json
from pathlib import Path
import tempfile
import unittest
from . import select_projects as s, discover as d


class DiscoveryTest(unittest.TestCase):
    def test_balance(self):
        self.assertEqual((len(s.TOPICS),len(s.E),len(s.T)), (8,18,10))
        self.assertEqual(sum(q[-1] for q in s.queries()),128)

    def test_flag(self):
        lines = ("assert response.text == '{\"a\":1}'", "assert response.text == '{\"a\": 1}'",
                 "self.assertEqual(response.data, b'[1]')", "assert result.get_data()==b'[]'",
                 "assert '{\"a\": 1}' == response.content")
        for line in lines:
            self.assertEqual(d.flags("assert response.text",line)[:2],(True,True))
        self.assertFalse(d.flags("assert response.text","assert response.text == value")[0])
        for line in ("json.dumps( [1])", "json.dumps('x')", "json.dumps(9, ensure_ascii=True)"):
            self.assertTrue(d.flags("json.dumps",line)[2])
        self.assertTrue(d.flags("unicodedata.normalize","unicodedata.normalize('NFD', 'é')")[2])
        self.assertFalse(d.flags("json.dumps","json.dumps(data)")[2])

    def test_assignment(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)
            for key,term,q,limit in s.queries():
                rows=[]
                if key=="R01":
                    rows=[dict(id=7,repo="foo/router"),dict(id=8,repo="Kludex/starlette")]
                if key in ("E03","T01"):
                    for i in (7,9,10,11):
                        rows.append(dict(repo="foo/r"+str(i),id=i,blob=str(i)*20 if i>=10 else str(i)*40,
                                         test=i!=10,strong=i==11,weak=True,literal=True,excerpt=True))
                doc=dict(key=key,page=1,query=q,rows=rows,failed=False,last=True)
                (path/(key+"-1.json")).write_text(json.dumps(doc))
            records, counts=s.roster(path)
            self.assertEqual([(x["frame"],x["repo_id"]) for x in records],
                             [("R",7),("E",11),("E",9),("T",10)])
            self.assertEqual(len(counts),19)

if __name__=="__main__":
    unittest.main()
