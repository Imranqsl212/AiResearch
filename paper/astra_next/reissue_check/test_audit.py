"""Read fixed source records and reissue plans. All new responses below are synthetic."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import gzip
from pathlib import Path
import unittest

if __package__:
    from . import audit
else:
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import audit


class Bytes:
    """A self-contained directory of test bytes. Never touches a live journal."""
    def __init__(self, raw):
        self.raw = raw

    def __truediv__(self, key):
        return Bytes(self.raw[key])

    def read_bytes(self):
        return self.raw

    def is_file(self):
        return isinstance(self.raw,bytes)


def dates(first):
    base = datetime(2026,12,16,4,19,59,tzinfo=timezone.utc)
    fmt = lambda x:(base+timedelta(seconds=x)).isoformat()
    data = {"g":[],"t":[]}
    for i,(k,_,_) in enumerate(audit.schedule(first)):
        data[k].append({"started_utc":fmt(2*i),"finished_utc":fmt(2*i+1)})
    return data, {k:{"frozen_utc":fmt(-100)} for k in "gt"}


class LiteralTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old,cls.proofs = audit.derive()
        cls.plans,cls.draw = audit.plans(cls.old,cls.proofs)

    def test_direct_splits(self):
        g,t = self.proofs["g"], self.proofs["t"]
        self.assertEqual([g["rare_rows"],t["rare_rows"]],[[47,59],[15,57]])
        self.assertEqual([g["pure_projections"],t["pure_projections"]],[[7,7],[0,0]])
        self.assertEqual(g["separators"],[[6,8],[7,9]])
        self.assertEqual([g["minimum_rate"],t["minimum_rate"]],["1/21","1/15"])
        self.assertLess(g["bound_decimal"]+t["bound_decimal"],.05)

    def test_support(self):
        cert = audit.read((audit.ROOT/"noise_floor/certificates.json").read_bytes())["g"]["C35/00"]
        self.assertEqual(len(self.proofs["g"]["support"]),21)
        bad = deepcopy(cert)
        bad["rows"][46],bad["rows"][1] = 0,1
        with self.assertRaisesRegex(ValueError,"rare label"):
            audit.eligibility("g",self.old["g"][1],bad)
        bad = deepcopy(cert)
        bad["trees"][0][1] = []
        with self.assertRaisesRegex(ValueError,"unrealizable"):
            audit.eligibility("g",self.old["g"][1],bad)

    def test_visible(self):
        r = self.old["g"][1][47]
        message = audit.read(r.wire)["messages"][0]["content"]
        self.assertEqual(audit.visible(message,"g")[0],r.bits)
        for msg in (message.replace("Today Iris","Today Opal"),
                    message.replace("Iris requested","Opal requested"),
                    message.replace("installed mode B","installed mode A"),
                    message.replace("UseCRLF = false","UseCRLF = true")):
            with self.assertRaises(ValueError):
                audit.visible(msg,"g")

    def test_random_tape(self):
        g, t = self.proofs["g"]["support"], self.proofs["t"]["support"]
        for i,order in enumerate(("ggtt","gtgt","gttg","tggt","tgtg","ttgg")):
            blob = bytes([252,246+i]+[252,251,0,255,253,1,22]*19+[240,239,255,1]*27)
            draw = {"bytes_hex":blob.hex(), "order":order, "rows":{"g":[g[-1],g[0],g[1],g[1]]*19,
                                                                   "t":[t[-1],t[1]]*27}}
            audit.check_draw(draw,self.proofs)
            perturbed = deepcopy(draw)
            perturbed["rows"]["t"][0] = t[0]
            for bad in (dict(draw,order="tttt"),dict(draw,bytes_hex=blob[:-1].hex()),
                        dict(draw,bytes_hex=blob.hex()+"ff"),perturbed):
                with self.assertRaises(ValueError):
                    audit.check_draw(bad,self.proofs)

    def test_wires(self):
        self.assertEqual([len(self.plans[k][2]) for k in "gt"],[76,54])
        _,h,items = self.plans["g"]
        row = items[0]
        index = self.draw["rows"]["g"][0]
        old = self.old["g"][1][index]
        audit.compare(row,old,h,1,index,1)
        for key,value in (("prompt","different"), ("schema",None), ("options",dict(row["options"],seed=33)),
                          ("meta",dict(row["meta"],source="other"))):
            with self.assertRaises(ValueError):
                audit.compare(dict(row,**{key:value}),old,h,1,index,1)
        with self.assertRaises(ValueError):
            audit.verify_trial(dict(row,extra=True),h,1)


    def test_chronology(self):
        order = "gttg"
        draw = {"order":order}
        events,headers = dates(order)
        audit.chronology(draw,headers,events)
        with self.assertRaises(ValueError):
            audit.chronology({"order":"gtgt"},headers,events)
        for letter, i, value in (("g",0,audit.START),("t",-1,audit.STOP)):
            bad = deepcopy(events)
            bad[letter][i]["started_utc"] = bad[letter][i]["finished_utc"] = value
            with self.assertRaisesRegex(ValueError,"deadline"):
                audit.chronology(draw,headers,bad)
        early = deepcopy(headers)
        early["t"]["frozen_utc"] = audit.START
        with self.assertRaisesRegex(ValueError,"overlap"):
            audit.chronology(draw,early,events)

    def test_parser(self):
        for text in ('{"answer":"A","answer":"A"}','{"answer":"A", "other":0}','A',
                     '{"answer":"B "}','{}','{"answer":["A"]}'):
            self.assertIsNone(audit.choice({"finish":"stop","response":text}))
        self.assertIsNone(audit.choice({"finish":"length","response":'{"answer":"A"}'}))
        self.assertEqual(audit.choice({"finish":"stop","response":' {"answer":"A"} '}),"A")

    def test_accounting(self):
        row = audit.Reference(7,"A",'{"answer":"A"}',"abc",b"x")
        events, _ = dates("tggt")
        data = [dict(events["g"][i],input_tokens=80,output_tokens=8,finish="stop",seconds=1,response=s)
                for i,s in enumerate([row.text,'{"answer": "A"}','{"answer":"B"}', ''])]
        result = audit.summary({23:row},[23]*4,data)
        self.assertEqual([result[z] for z in ("received","distinct_histories","matches",
                                               "exact_text","valid")],[4,1,2,1,3])
        self.assertEqual(result["disagreements"],[{"draw":3,"row":23,"old":"A","new":"B"},
                                                   {"draw":4,"row":23,"old":"A","new":None}])

    def test_seal(self):
        events,_ = dates("gttg")
        _,h,rows = self.plans["g"]
        h = dict(h,count=1)
        row = rows[0]
        head = audit.sha(audit.packed(h))
        start = audit.start_for(h,row,head,events["g"][0]["started_utc"])
        end = dict(start, status="received",finished_utc=events["g"][0]["finished_utc"],
                   response='{}',response_sha256=audit.sha(b"{}"),reported=h["model"],
                   finish="stop",input_tokens=20,output_tokens=1,seconds=1)
        def folder(rows):
            data = b"".join(audit.packed(r)+b"\n" for r in rows)
            seal = audit.packed({"freeze":head, "events":audit.sha(data), "count":1})
            return Bytes({"seal.json":seal, "events.jsonl.gz":gzip.compress(data)})
        self.assertEqual(audit.receipts(folder([start,end]),h,[row]),[end])
        for altered in ([start], [start,end,start,end], [start,dict(end,resent=True)],
                        [start,dict(end,response="different")], [dict(start,previous="bad"),end]):
            with self.assertRaises(ValueError):
                audit.receipts(folder(altered),h,[row])

    def test_closed_fixture(self):
        schedule, _ = dates(self.draw["order"])
        fictitious = {}
        for k, (_,h,rows) in self.plans.items():
            data = []
            previous = root = audit.sha(audit.packed(h))
            for j,row in enumerate(rows):
                when = schedule[k][j]
                before = audit.start_for(h,row,previous,when["started_utc"])
                value = self.old[k][1][row["meta"]["row"]].text
                if k=="t" and j==1:
                    value = "{}"
                after = dict(before, status="received",finished_utc=when["finished_utc"],
                             response=value,response_sha256=audit.sha(value.encode()),reported=h["model"],
                             finish="stop",input_tokens=20,output_tokens=2,seconds=1)
                data.extend([audit.packed(before),audit.packed(after)])
                previous = audit.sha(data[-1])
            raw = b"\n".join(data)+b"\n"
            seal = audit.packed(dict(freeze=root, events=audit.sha(raw), count=len(rows)))
            folder = Bytes({"seal.json":seal,"events.jsonl.gz":gzip.compress(raw)})
            fictitious[k] = folder,h,rows
        results = audit.sealed(self.old,fictitious,self.draw)
        self.assertEqual(results["g"]["matches"],76)
        self.assertEqual(results["t"]["matches"],53)
        self.assertEqual(results["t"]["disagreements"][0]["draw"],2)
        fictitious["t"][0].raw["seal.json"] = None
        with self.assertRaisesRegex(ValueError,"both seals required"):
            audit.sealed(self.old,fictitious,self.draw)


if __name__=="__main__":
    unittest.main()
