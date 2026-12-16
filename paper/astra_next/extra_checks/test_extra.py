"""Frozen-reference and synthetic checks. No candidate execution."""
import unittest
from .study import controls,extra,tighten,profile_patch,profile_ask,clarify,probes,sandbox,HERE,digest
from ..transfer.plan import plan


def trials(items):
    rows,pairs = [],[]
    for i,item in enumerate(items):
        m = item['meta']
        s = m['start']
        y = m['confirmation'] if m['view']=='order' else s
        file = probes.corpus()[m['uid']][0]['files'][y]
        text = chr(96)*3+"python\n"+file.rstrip()+"\n"+chr(96)*3
        source = probes.excerpt(m['uid'],s,file)
        g = dict(m,trial_id=str(i),kind="change" if s!=y else "same",valid=True,joint=y,
                 details={"file":digest(source)})
        rows.append(g)
        pairs.append((g,dict(response=text,finish="stop")))
    return rows,pairs


class ExtraTests(unittest.TestCase):
    def test_references(self):
        self.assertEqual(controls(False)["unique_file_input_pairs"],136)
        self.assertEqual(sum(map(len,extra().values())),68)

    def test_retention(self):
        rows,pairs = trials(r for r in plan("g") if r["meta"]["mode"]=="edit")
        bank = sandbox.ReceiptBank(HERE/"controls.json.gz")
        result = profile_patch(*tighten(rows,pairs,bank))
        self.assertEqual(len(result["reclassified"]),0)
        self.assertEqual(result["eligible"],720)
        self.assertEqual(result["unique_eligible"],20)
        self.assertEqual(result["levels"]["all_extra"]["views"]["raw"]["preservation"],1)
        self.assertEqual(result["levels"]["all_extra"]["views"]["raw"]["repair"],0)
        bank.close()

    def test_binding(self):
        rows,pairs = trials([r for r in plan("t") if r["meta"]["mode"]=="edit"][:1])
        rows[0]["details"]["file"] = "0"*64
        with self.assertRaises(ValueError):
            tighten(rows,pairs,None)
        rows[0].update(joint=None)
        extended,summary = tighten(rows,pairs,lambda *_:self.fail("failed file retested"))
        self.assertEqual(summary["eligible"],0)
        self.assertIsNone(extended[0]["all_extra"])

    def test_failure(self):
        rows,pairs = trials(r for r in clarify.plan("g") if r["meta"]["stage"]=="ticket")
        idx = [i for i,g in enumerate(rows) if g['uid']=='U01' and g['kind']=='change']
        e,res = tighten([rows[i] for i in idx],[pairs[i] for i in idx],lambda src,x:{"status":"exception"})
        self.assertEqual(res["reclassified_files"],2)
        self.assertEqual(len(res["reclassified"]),2)
        self.assertTrue(all(g["all_extra"] is None and g["tight"] is None for g in e))

    def test_tickets(self):
        requests = clarify.plan("g")
        rows,pairs = trials(r for r in requests if r["meta"]["stage"]=="ticket")
        orders = {(g["uid"],g["start"],g["confirmation"]):g for g in rows}
        arms,base = {},{}
        for arm in clarify.PANELS:
            items = [(r,"ASK") for r in requests if r["meta"].get("arm")==arm]
            self.assertEqual(len(items),200)
            arms[arm] = items
            base[arm] = clarify.summary([dict(r["meta"],action=a) for r,a in items],orders)["implementation"]
        bank = sandbox.ReceiptBank(HERE/"controls.json.gz")
        d = profile_ask(dict(arms=arms,baseline=base),*tighten(rows,pairs,bank))
        self.assertEqual(d["levels"]["all_extra"],base)
        bank.close()


if __name__=="__main__":
    unittest.main()
