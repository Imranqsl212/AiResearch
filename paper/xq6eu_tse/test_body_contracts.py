"""Synthetic examples for the historical HTTPX checks. No source execution."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import body_contracts as b
import check_bodies as independent


def h(text):
    return b.sha(text.encode())


def item(target,group,compact,legacy,file="x"):
    return b.Expected(b.uid(1,h(target)),h(group),h(compact),h(legacy),frozenset([h(file)]))


DUMMY = item("z","z","z","z")


def literal_pair():
    # Two target strings and one request on an assigned call. The target
    # used for the link is the *earlier* encoding, not the compact argument.
    a = b.Site(1,"R",h("one"),h("blob1"),54,2,"content",h("l"),h("g"),0,1,
               "assigned","post",53,6,h("c"),h("g"))
    u = b.Site(1,"R",h("two"),h("blob2"),55,2,"content",h("z"),h("z"),0,0)
    name = b.uid(1,h("c"),"B")
    index = {a.name:dict(payload=h("g"),frame="R",earlier_C=1,earlier_L=0,input_sha256=h("c")),
             u.name:dict(payload=h("z"),frame="R",earlier_C=0,earlier_L=0,input_sha256=h("z")),
             name:dict(payload=h("g"),input_sha256=h("c"),legacy_sha256=h("l"))}
    runs = {("0.27.2",name):(8,h("l"),h("c")),("0.28.0",name):(6,h("c"),h("c"))}
    return [a,u],index,{(a.name,a.path,a.blob),(u.name,u.path,u.blob)},runs


class ContractCost(unittest.TestCase):
    def test_two_encoders_cannot_implement_two_targets_on_one_argument(self):
        a,c = item("l","g","c","l"),item("c","g","c","l")
        counts = b.project_counts([a,c,DUMMY])
        self.assertEqual((counts["ordered_any"],counts["ordered_two"],counts["per_string"]),(1,1,0))
        self.assertEqual((counts["ordered_opposing"],counts["same_path"],counts["inside_groups"]),(1,1,1))
        self.assertEqual(next(b.repeats([a,c]))["opposed"],1)

    def test_opposite_targets_can_be_from_different_files(self):
        p = b.project_counts([item("l","g","c","l"),item("c","g","c","l","y"),DUMMY])
        self.assertEqual((p["opposing"],p["same_path"]),(1,0))

    def test_no_opposing_pair_does_not_imply_one_encoder_fits(self):
        w = item("other","g","c","l")
        p = b.project_counts([w,DUMMY])
        self.assertEqual((p["opposing"],p["neither"],p["one"],p["ordered_any"]),(0,1,1,0))
        self.assertEqual((p["both"],p["adaptive"]),(1,1))

    def test_a_shared_sorted_payload_can_hide_order(self):
        a = item("l","g","c","l")
        v = item("j","g","j","k")
        p = b.project_counts([a,v,DUMMY])
        self.assertEqual((p["sorted_two"],p["ordered_two"],p["order_gain"]),(1,0,1))
        self.assertEqual((p["sorted_any"],p["ordered_any"]),(1,0))
        self.assertEqual(next(b.repeats([a,v]))["same_compact"],0)

    def test_both_and_neither_are_distinct_in_collision_rows(self):
        x = item("outside","z","z","z")
        pair = next(b.repeats([DUMMY,x]))
        self.assertEqual((pair["label_a"],pair["label_b"],pair["opposed"]),("CL","neither",0))

    def test_rejects_impossible_and_partial_groupings(self):
        x = item("l","g","c","l")
        for case in ([DUMMY],[x,x,DUMMY],[x,item("w","g","c","w"),DUMMY],
                     [x,item("c","h","c","l"),DUMMY]):
            with self.assertRaises(ValueError):
                b.project_counts(case)

    def test_leave_group_out_can_hurt_both_sides(self):
        p = b.project_counts([item("l","g","c","l"),item("r","h","r","s")])
        self.assertEqual((p["adaptive"],p["one"],p["sorted_two"],p["refit_gap"]),(2,1,0,1))

    def test_leave_group_out_uses_compact_in_a_tie(self):
        p = b.project_counts([DUMMY,item("l","g","c","l")])
        self.assertEqual((p["adaptive"],p["one"],p["across_groups"]),(1,0,0))

    def test_exhaustive_small_partitions_and_direct_verifier(self):
        groups = [("c","l","x"),("c","l"),("j","k","y"),("j","k")]
        for mask in product([0,1],repeat=4):
            # Vary inclusion of compact, legacy and outside targets independently.
            obs = []
            for i,(pool,include) in enumerate(zip(groups,mask)):
                if include:
                    obs.append(item(pool[0 if i%2==0 else 1],str(i//2),*pool[:2]))
            for flags in product([0,1],repeat=2):
                trial = obs+[item(pool[2],str(i),*pool[:2]) for i,pool in enumerate(groups[::2]) if flags[i]]
                if len({v.sorted_key for v in trial})!=2:
                    continue
                p = b.project_counts(trial)
                runs = {v.name:(v.legacy,v.ordered_key,v.sorted_key) for v in trial}
                for domain,prefix in [(1,"ordered"),(2,"sorted")]:
                    self.assertEqual(independent.grouped_floor(domain,list(runs),runs),
                                     tuple(p[k] for k in ("groups_"+prefix,prefix+"_two",prefix+"_any",
                                                          prefix+"_opposing",prefix+"_repeat")))
                self.assertGreaterEqual(p["adaptive"],p["one"])
                self.assertEqual(p["adaptive"],p["refit_gap"]+p["across_groups"]+
                                 p["inside_groups"]+p["neither"])


class SiteProjection(unittest.TestCase):
    def test_exact_request_bytes_not_confused_with_reconstructed_input(self):
        sites,index,paths,runs = literal_pair()
        rows = list(b.make_ledger(sites,set(),index,paths,runs))
        a = next(r for r in rows if r["linked"])
        self.assertEqual((a["same_sorted"],a["same_compact"],a["older_matches"],a["newer_matches"]),(1,1,1,0))
        self.assertEqual((a["body_changed"],a["read_changed"]),(1,0))
        self.assertIsNone(next(r for r in rows if not r["linked"])["newer_matches"])

    def test_unshared_eligibility_is_recomputed_for_all_sites(self):
        sites,index,paths,runs = literal_pair()
        rows = list(b.make_ledger(sites,{sites[0].blob},index,paths,runs))
        self.assertEqual(sum(r["full"] for r in rows),2)
        self.assertEqual(sum(r["unshared"] for r in rows),0)

    def test_unavailable_body_is_missing_even_with_syntactic_link(self):
        sites,index,paths,runs = literal_pair()
        rows = list(b.make_ledger(sites[:1],set(),{},set(),{}))
        self.assertEqual((rows[0]["request"],rows[0]["same_sorted"]),(1,1))
        self.assertIsNone(rows[0]["older_matches"])
        self.assertIsNone(rows[0]["same_compact"])
        counts = {r["stage"]:r["sites"] for r in b.funnels(rows,{1:"R"}) if
                  (r["frame"],r["scope"])==("all","scanned")}
        self.assertEqual((counts["literal"],counts["order_observed"]),(1,0))

    def test_damaged_echo_or_dropped_path_fails(self):
        sites,index,paths,runs = literal_pair()
        with self.assertRaises(ValueError):
            list(b.make_ledger(sites,set(),index,set(),runs))
        key = next(iter(runs))
        runs[key] = (8,h("l"),h("damage"))
        with self.assertRaises(ValueError):
            list(b.make_ledger(sites,set(),index,paths,runs))

    def test_repeated_target_sites_do_not_inflate_distinct_counts(self):
        sites,index,paths,runs = literal_pair()
        rows = list(b.make_ledger(sites+[replace(sites[0],line=56)],set(),index,paths,runs))
        r = next(r for r in b.funnels(rows,{1:"R"}) if
                 (r["frame"],r["scope"],r["stage"])==("all","full","literal"))
        self.assertEqual((r["sites"],r["strings"],r["literal_inputs"],r["repositories"]),(2,1,1,1))

    def test_disallow_unpaired_or_duplicate_link(self):
        link = (1,2,h("target"),"assigned","post",0,1,None)
        for records in ([link],[link,link],[link[:-1]+(h("request"),)]):
            with self.assertRaises(ValueError):
                list(b.sites_for(1,"R",{"files":[{"links":records,"sites":[]}],"B":{}}))

    def test_frame_split_and_safe_paths(self):
        self.assertTrue(b.belongs(373,"E","E_early"))
        self.assertTrue(b.belongs(374,"E","E_late"))
        self.assertFalse(b.belongs(374,"T","E_late"))
        self.assertEqual(b.public_path("-a"),h("./-a"))
        self.assertEqual(b.public_path("a"),h("a"))

    def test_same_bytes_on_another_call_do_not_certify_an_assignment(self):
        link = (12,4,h("l"),"assigned","post",6,8,h("c"))
        target = ("A",12,4,"text",h("l"))
        def project(line,method):
            return {"files":[dict(path="example",sha256=h("file"),subset="tests",links=[link],
                                  sites=[target,("B",line,12,method,h("c"))])],
                    "A":{h("l"):dict(payload=h("g"),L=0,C=1)},"B":{h("c"):dict(payload=h("g"))}}
        for line,method in [(3,"post"),(15,"post"),(8,"delete")]:
            with self.assertRaises(ValueError):
                list(b.sites_for(1,"E",project(line,method)))
        self.assertEqual(next(b.sites_for(1,"E",project(8,"post"))).request,h("c"))


if __name__=="__main__":
    unittest.main()
