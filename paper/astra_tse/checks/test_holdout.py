"""Check the prospective policy against enumeration before new calls are issued."""
from copy import deepcopy
from itertools import product
import json
from unittest import TestCase

from paper.astra_next.record import dump,obj_hash
from ..holdout import decision, score
from ..holdout.audit import validate
from ..replay.collect import request
from ..replay.plan import CASES
from ..holdout.plan import prepare


def synthetic(identifies=True):
    table = {}
    for b,a,y,c in product(range(2),range(2),range(4),(None,0,1)):
        table[b,a,y,c] = dump(["ok",(a if c is None else c) if identifies else None])
    return table


class Choice(TestCase):
    def test_each_binary_loss_and_posterior(self):
        for counts in product(range(3),repeat=4):
            matrix = (counts[:2],counts[2:])
            for q in range(11):
                d = decision.decision(matrix,2,0,1,q)
                def loss(a,b):
                    return (10-q)*matrix[0][a]+q*matrix[1][b]
                fixed = min(loss(0,0),loss(1,1))
                known = min(loss(a,b) for a,b in product(range(2),repeat=2))
                self.assertEqual(d["signal"],int(loss(1,1)<loss(0,0)))
                self.assertEqual(loss(*d["ask_all"]),known)
                value,ask = decision.respond(d["ask_signal"],0)
                other,also = decision.respond(d["ask_signal"],1)
                self.assertEqual(ask,also)
                self.assertEqual(ask,fixed-known>4)
                self.assertEqual(loss(value,other)+4*ask,min(fixed,known+4))

    def test_information_changes_action_only_when_useful(self):
        table = synthetic()
        plan = decision.rulebook(table,1,0)
        rows = score.unit(plan,table,range(4))
        report = score.summary(rows)
        self.assertEqual(report["gain"],"2/5")
        self.assertEqual(report["rates"]["wrong_law"],"9/10")
        self.assertEqual(report["rates"]["signal"],"1/10")
        self.assertEqual(report["rates"]["follow"],"1/2")
        self.assertEqual(report["rates"]["ask_signal"],"1/10")
        self.assertEqual(report["questions"]["ask_signal"]["rate"],"0")
        self.assertEqual(report["questions"]["ask_fixed"]["rate"],"1")
        same = decision.rulebook(synthetic(False),1,0)
        self.assertEqual(score.summary(score.unit(same,table,range(4)))["gain"],"0")
        # Revealing the mode cannot fix a destination that ignores the setting.
        for key in table:
            if key[0]==0:
                table[key] = dump(["ok",None])
        d = score.summary(score.unit(plan,table,range(4)))
        self.assertEqual(d["rates"]["known_mode"],"1")
        self.assertEqual(d["neither"],8)
        self.assertEqual(d["gain"],"0")

    def test_loss_reversal_and_bounds(self):
        table = synthetic()
        plan = decision.rulebook(table,1,0)
        for key in table:
            b,a,y,c = key
            if b==0:
                table[key] = dump(["ok",1-(a if c is None else c)])
        rows = score.unit(plan,table,[0,1,2])
        self.assertNotIn("best_signal",rows[0])
        self.assertEqual(score.summary(rows,4)["bounds"],["-11/20","-1/20"])
        self.assertEqual(score.summary([],4)["bounds"],["-1","1"])

    def test_exception_type_and_scalar_identity(self):
        table = synthetic(False)
        table[0,0,0,0] = dump(["ok",False])
        table[0,0,0,1] = dump(["ok",0])
        table[1,0,0,None] = dump(["error","ValueError"])
        table[1,1,0,None] = dump(["ok",False])
        self.assertEqual(decision.losses(table,0,1,0),[[0,1],[1,1]])

    def test_calibration_predicts_only_the_declared_sites(self):
        plan = decision.calibrate()
        changes = []
        for package,rows in plan.items():
            for r in rows:
                if r["base"]==r["source"]:
                    continue
                acts = {p["signal"] for q in (1,9) for z,w,m,p in decision.events(r,q)}
                if len(acts)>1:
                    changes.append(package)
        self.assertEqual(sorted(changes),sorted(["falcon","msgpack","simplejson"]*2))

    def test_independent_deck_enumeration(self):
        from .holdout import block
        for informative in (True,False):
            raw = synthetic(informative)
            plain = {}
            for (b,a,y,c),value in raw.items():
                file = ("old","new")[b]+("_patch" if b!=a else "")
                plain[file,y,c] = value
            for source,dest in product(range(2),repeat=2):
                plan = decision.rulebook(raw,source,dest)
                primary = score.unit(plan,raw,range(4))
                serial = json.loads(dump(plan))
                rows = block(plain,plain,("old","new")[source],("old","new")[dest],serial)
                self.assertEqual(list(rows),[{k:v for k,v in r.items() if k not in ("kind","source","base")}
                                             for r in primary])

    def test_chain_and_missing_observations(self):
        info,book,records = prepare()
        self.assertEqual(len(records),336)
        self.assertEqual(len(set(t["tree"] for t in records)),28)
        self.assertEqual(len({(t["tree"],t["probe"],t["choice"]) for t in records}),336)
        summary,rows,events = validate(info,records,[])
        self.assertEqual(summary["unstarted"],336)
        self.assertEqual(score.analyze(events,book)[0]["migration"]["bounds"],["-1","1"])
        case, = [r for r in json.loads(CASES.read_bytes()) if r["id"]==records[0]["case"]]
        start = dict(task=records[0],request=obj_hash(request(case,records[0])),
                     utc="2000-01-01T00:00:00+00:00",previous=obj_hash(info))
        self.assertEqual(validate(info,records,[(start,None)])[0]["unresolved"],1)
        wrong = deepcopy(start)
        wrong["task"]["choice"] = 1
        for example in ([(start,None),(start,None)],[(wrong,None)]):
            with self.assertRaises(ValueError):
                validate(info,records,example)
