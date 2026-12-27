"""SYNTHETIC DATA. Offline checks of all planned slices, pair bounds and graph scenarios."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import synthetic as x
import ledger
import strata as s
sys.path.pop(0)


def fixture(name="positive", without_old=False, shown_previous=False):
    n = 0 if name=="empty" else 1 if name=="one" else 2
    locks, cases, bind, tests = x.catalog(n)
    rows = x.fixture(name)
    flags = {}
    for i,(code,case) in enumerate(cases.items()):
        raw = x.s.validate(x.source(i))
        pair = x.o.view(raw.path,raw.before,raw.after)
        flags[code] = dict(text_proof=raw.history_flags[0],nonempty_body=raw.history_flags[1],
            default_status=raw.history_flags[3],stratum=case["primary"]["stratum"],
            missing_push=bool(raw.missing_push),owner="test-"+str(i),view_sizes=case["view_sizes"],
            definition_hashes=tuple(sha256(v.encode()).hexdigest() for v in pair),
            **{k:case["signals"][k] for k in ("call_overlap","literal_overlap","symbol_named")})
    if shown_previous:
        for event in rows:
            if event["kind"]=="answer" and ".shown." in event["uid"]:
                event["content"]='"A"' if event["uid"][-2]=="0" else '"B"'
    if without_old:
        first = next(iter(cases))
        cases[first]["secondary"] = None
        prefix = first+".unchanged."
        tests = [uid for uid in tests if not uid.startswith(prefix)]
        rows = [r for r in rows if not r["uid"].startswith(prefix)]
    report = ledger.project(locks,cases,bind,tests,rows)
    return report,flags,[(a,b,"absent") for a,b in permutations(locks,2)]


class Slices(unittest.TestCase):
    def test_scope_and_empty_slices(self):
        report,flags,links = fixture("mixed",True)
        a,b = flags
        flags[a].update(default_status="verified_default", text_proof="archived_original",
                        nonempty_body=False,stratum="parameter",missing_push=True,literal_overlap=True)
        result = s.reduce_panel(report,flags,links)
        groups = result["slices"]
        for name,rows in groups.items():
            self.assertEqual(sum(v["planned_pairs"] for v in rows.values()),8,name)
            self.assertCountEqual((k for v in rows.values() for k in v["codes"]),flags,name)
        for key,level in (("default_status","verified_default"),("verified_default",True),
                          ("text_proof","archived_original"),("nonempty_body",False),
                          ("stratum","parameter"),("missing_push",True),("call_or_literal",True),
                          ("old_available",False)):
            self.assertEqual(groups[key][level]["codes"],(a,))
            self.assertEqual(groups[key][level]["panel"][s.c.PRIMARY],(1,1))
        self.assertIsNone(groups["stratum"]["revised"]["panel"])
        self.assertEqual(result["omit_repo"],{a:(-1,-1),b:(1,1)})

    def test_empty_and_singleton(self):
        for name in ("empty","one"):
            result = s.reduce_panel(*fixture(name))
            self.assertTrue(all(x is None for x in result["omit_repo"].values()))
            group = result["components"]["confirmed"]
            self.assertTrue(all(x is None for x in group["omit_component"].values()))
            if name=="empty":
                self.assertIsNone(group["equal_components"])
                self.assertIsNone(result["shorter"]["minus_shown"])
                self.assertIsNone(result["first_file_arm"]["previous"]["shown"]["gain"])

    def test_length_rule_joint_bounds(self):
        report,flags,links = fixture("flaky")
        a,b = flags
        flags[a].update(view_sizes=(10,12),definition_hashes=("a"*64,"b"*64))
        flags[b].update(view_sizes=(12,10),definition_hashes=("c"*64,"d"*64))
        rule = s.reduce_panel(report,flags,links)["shorter"]
        self.assertEqual(rule["minus_shown"],(0,F(1,2)))
        self.assertEqual(rule["choices"]["shown"]["shorter"],4)
        self.assertEqual(rule["choices"]["shown"]["longer"],4)
        report,flags,links = fixture("positive")
        ties = s.reduce_panel(report,flags,links)["shorter"]
        self.assertEqual(ties["choices"]["shown"]["equal"],8)
        self.assertEqual(ties["minus_shown"],(F(1,2),)*2)
        # The comparator and shown use the same unobserved file. Their contrast is exactly zero.
        report,flags,links = fixture("flaky",shown_previous=True)
        for i,row in enumerate(flags.values()):
            row.update(view_sizes=(8,9),definition_hashes=(str(i)*64,str(i+2)*64))
        joint = s.reduce_panel(report,flags,links)["shorter"]
        self.assertEqual(joint["loss"],(0,1))
        self.assertEqual(joint["minus_shown"],(0,0))

    def test_matched_alias_and_direct_enumeration(self):
        for name in ("one","missing","interrupted","short","flaky","zero_churn","invalid"):
            report,flags,links = fixture(name)
            groups = s.reduce_panel(report,flags,links)["first_file_arm"]
            expected_order = x.p.order(flags)
            n = 0
            for file,arm in product(("previous","merged"),("withheld","shown")):
                cell = groups[file][arm]
                n += cell["planned_pairs"]
                self.assertEqual(cell["counts"]["planned"],cell["planned_pairs"])
                self.assertEqual(cell["polarity"],int(file=="merged")^int(arm=="shown"))
                for k in cell["codes"]:
                    rows = report["primary"]["tasks"][k]
                    indices = [i for i,b in enumerate(x.p.LAYOUTS)
                               if x.p.positions(b)[0][1]==file and
                               expected_order.index(f"{k}.{arm}.{b}")%2==0]
                    self.assertEqual(len(indices),2)
                    values = []
                    slots = [rows["choices"][a][i] for i in indices for a in x.p.ARMS]
                    for p,m in product(*(range(2) if v is None else [v] for v in rows["outcomes"])):
                        costs = dict(previous=p,merged=m,invalid=1)
                        for w,s1,y,s2 in product(*(costs if v is None else [v] for v in slots)):
                            values.append(F(costs[w]-costs[s1]+costs[y]-costs[s2],2))
                    # With one or two cases, the cell contains exactly one polarity member.
                    self.assertEqual(cell["gain"],(min(values),max(values)))
            self.assertEqual(n,4*len(flags))

    def test_group_sensitivity(self):
        report,flags,links = fixture()
        a,b = flags
        for source,target in ((a,b),(b,a)):
            links=[(source,target,"unresolved"),(target,source,"absent")]
            groups=s.reduce_panel(report,flags,links)["components"]
            self.assertEqual(len(groups["confirmed"]["members"]),2)
            self.assertEqual(len(groups["with_unresolved"]["members"]),1)
            self.assertEqual(list(groups["with_unresolved"]["omit_component"].values()),[None])
            links[0]=(source,target,"present")
            self.assertEqual(len(s.reduce_panel(report,flags,links)["components"]["confirmed"]["members"]),1)
        flags[a]["owner"]="ORG"
        flags[b]["owner"]="org"
        absent = [(a,b,"absent"),(b,a,"absent")]
        self.assertEqual(len(s.reduce_panel(report,flags,absent)["components"]["confirmed"]["members"]),1)
        flags[b].update(owner="other",definition_hashes=flags[a]["definition_hashes"][::-1],
                        view_sizes=flags[a]["view_sizes"][::-1])
        groups=s.reduce_panel(report,flags,absent)["components"]
        self.assertEqual(len(groups["confirmed"]["members"]),2)
        self.assertEqual(len(groups["confirmed_plus_definitions"]["members"]),1)

    def test_preoutcome_components_are_preserved(self):
        for scenario in ("empty","one","mixed","missing"):
            report,flags,relations=fixture(scenario)
            if relations:
                a,b,state=relations[0]
                relations[0]=(a,b,"unresolved")
            locked=s.precommit(flags,relations)
            post=s.reduce_panel(report,flags,relations)["components"]
            self.assertEqual(locked,{k:v["members"] for k,v in post.items()})
            self.assertEqual(len(locked),4)

    def test_transitive_components_and_weights(self):
        # Distinct fabricated tasks sharing two successive, differently sourced edges.
        keys=("a","b","c","d")
        flags={k:dict(owner="team" if k in "ab" else k,definition_hashes=(k,k.upper())) for k in keys}
        tasks={k:{"bounds":{s.c.PRIMARY:(int(k=="d"),)*2}} for k in keys}
        edges={z:"absent" for z in permutations(keys,2)}
        edges["c","b"]="present"
        group=s._components(tasks,keys,flags,edges,unresolved=False,definitions=False)
        self.assertEqual(group["members"],{"a":("a","b","c"),"d":("d",)})
        self.assertEqual(group["equal_components"],(F(1,2),)*2)
        self.assertEqual(group["omit_component"],{"a":(1,1),"d":(0,0)})

    def test_reject_partial_or_inconsistent_metadata(self):
        report,flags,links = fixture()
        a,b = flags
        for invalid in (links[:1],links+links,[(a,a,"absent"),links[1]],
                        [(a,b,"unclear"),links[1]],[(a,b,"absent"),("z",a,"absent")]):
            with self.assertRaises(ValueError):
                s.reduce_panel(report,flags,invalid)
        for bad in (dict(symbol_named=1),dict(owner="foo/bar"),dict(definition_hashes=["x","y"]),
                    dict(stratum="other"),dict(view_sizes=(False,10)),dict(garbage=0),
                    dict(view_sizes=(1,2), definition_hashes=flags[b]["definition_hashes"])):
            changed=deepcopy(flags)
            changed[a].update(bad)
            with self.assertRaises(ValueError):
                s.reduce_panel(report,changed,links)
        with self.assertRaises(ValueError):
            s.reduce_panel(report,{a:flags[a]},links)


if __name__=="__main__":
    unittest.main()
