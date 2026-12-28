"""Independent checks of published CSV positions, value collisions and rounding."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trace_value as t


class TraceValue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = t.ledger()
        cls.before_endpoint = [r for r in cls.data if r["file"] != "results/loader_endpoint.json"]
        cls.before_scope = [r for r in cls.before_endpoint if r["claim"] != "caller_scope"]
        cls.original = [r for r in cls.before_scope if r["claim"] != "release_probe"]
        cls.previous = [r for r in cls.original if r["claim"] != "operation_stress"]

    def test_announced_coverage(self):
        self.assertEqual(len(self.data), 2150)
        self.assertEqual(len(t.select(self.data, pdf="manuscript")), 376)
        self.assertEqual(len(t.select(self.data, pdf="appendix")), 1774)
        self.assertEqual(len({r["file"] for r in self.data}), 94)
        self.assertEqual(len({r["key"] for r in self.data}), 1919)

    def test_before_endpoint_and_new_sources(self):
        prior=self.before_endpoint
        self.assertEqual(len(prior), 2145)
        self.assertEqual(len(t.select(prior, pdf="manuscript")), 375)
        self.assertEqual(len(t.select(prior, pdf="appendix")), 1770)
        self.assertEqual(len({r["file"] for r in prior}), 93)
        self.assertEqual(len({r["key"] for r in prior}), 1914)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in prior],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "9a37a8db2d3ad5496d75dc05fd9cdbf090436e1693c58c4552513f6683ae9def")
        new=[r for r in self.data if r["file"]=="results/loader_endpoint.json"]
        self.assertEqual({(r["claim"],r["script"]) for r in new},
                         {("conditional_loader","loader_endpoint.py")})
        self.assertEqual([r["printed"] for r in t.select(new,pdf="manuscript",page=6)],["3"])
        self.assertEqual([r["printed"] for r in t.select(new,pdf="appendix",page=5)],
                         ["21,012","53,101,884","27,296","1"])

    def test_0369277c_and_caller_scope(self):
        self.assertEqual(len(self.before_scope), 2136)
        self.assertEqual(len(t.select(self.before_scope, pdf="manuscript")), 370)
        self.assertEqual(len(t.select(self.before_scope, pdf="appendix")), 1766)
        self.assertEqual(len({r["file"] for r in self.before_scope}), 92)
        self.assertEqual(len({r["key"] for r in self.before_scope}), 1905)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in self.before_scope],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "6358d0f0b5c292096f0abbb09e8c266c7e6de3d887ff888e919e16dda97aea0b")
        scope=t.select(self.data,claim="caller_scope")
        self.assertEqual({r["file"] for r in scope},{"results/cap_policy.csv"})
        self.assertEqual([r["printed"] for r in t.select(scope,pdf="manuscript",page=10)],
                         ["5","9.73","0","19.61","31.48"])
        self.assertEqual([r["printed"] for r in t.select(scope,pdf="appendix",page=9)],
                         ["65","9.875","4.50","4.54"])

    def test_original_78e195b7_and_release_questions(self):
        self.assertEqual(len(self.original), 2129)
        self.assertEqual(len(t.select(self.original, pdf="manuscript")), 367)
        self.assertEqual(len(t.select(self.original, pdf="appendix")), 1762)
        self.assertEqual(len({r["file"] for r in self.original}), 91)
        self.assertEqual(len({r["key"] for r in self.original}), 1898)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in self.original],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "bd071bee122bbe364373bd8c66a0cda029ccaa40306a96715ad8fb6cfb149740")
        added=t.select(self.data,claim="release_probe")
        self.assertEqual([r["printed"] for r in t.select(added,pdf="manuscript",page=10)],
                         ["4","21","19.68"])
        self.assertEqual([r["printed"] for r in t.select(added,pdf="appendix",page=9)],
                         ["11","6","3","15.00"])
        self.assertEqual({r["file"] for r in added},{"results/cap_probes.csv"})

    def test_operation_resampling_and_2db4a0e7_anchors(self):
        added=t.select(self.data,claim="operation_stress")
        self.assertEqual(len(added),8)
        self.assertEqual(len({r["key"] for r in added}),7)
        self.assertEqual({r["file"] for r in added},
                         {"results/operation_stress.csv","results/sensitivity_results.csv"})
        self.assertEqual([r["printed"] for r in t.select(added,pdf="manuscript",page=11)],
                         ["5","-1.71","0.21"])
        self.assertEqual([r["printed"] for r in t.select(added,pdf="appendix",page=14)],
                         ["-0.435","5","3,125","483","1"])
        self.assertEqual(len(self.previous), 2121)
        self.assertEqual(len(t.select(self.previous, pdf="manuscript")), 364)
        self.assertEqual(len(t.select(self.previous, pdf="appendix")), 1757)
        self.assertEqual(len({r["file"] for r in self.previous}), 90)
        self.assertEqual(len({r["key"] for r in self.previous}), 1891)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in self.previous],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "464f6140989adea747c5c84879af0f5547654a6de58ac3a696e3622cfe009eb0")

    def test_release_targets_and_all_cf5d49f8_values(self):
        added=t.select(self.data,claim="caller_target")
        self.assertEqual(len(added),14)
        self.assertEqual(len({r["key"] for r in added}),13)
        self.assertEqual({r["file"] for r in added},{"results/cap_targets.csv"})
        self.assertEqual({(r["pdf"],r["page"]) for r in added},
                         {("manuscript.pdf","9"),("appendix.pdf","9")})
        self.assertEqual([r["printed"] for r in added],
                         ["7.50","12","-1.91","28","96","11","4","12","11","48","20","8","13","15"])
        old=[r for r in self.previous if r["claim"]!="caller_target"]
        self.assertEqual(len(old),2107)
        self.assertEqual(len(t.select(old,pdf="manuscript")),357)
        self.assertEqual(len(t.select(old,pdf="appendix")),1750)
        self.assertEqual(len({r["file"] for r in old}),89)
        self.assertEqual(len({r["key"] for r in old}),1878)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in old],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "2bb56572187312414dc7b62eba588f38f6d0a100f0ba9660400f3188bae663a4")

    def test_response_map_extension_and_unchanged_5d061e3c_sources(self):
        added=t.select(self.data,claim="response")
        self.assertEqual(len(added),13)
        self.assertEqual(len({r["key"] for r in added}),12)
        self.assertEqual({r["file"] for r in added},{"results/response_maps.csv"})
        self.assertEqual({r["printed"] for r in added if r["key"]==
                          "response_maps/main/panel/stated/four_correct/contribution_pp:2"},{"-0.66"})
        self.assertEqual(t.select(added,value="−0.66"),t.select(added,value="-0.66"))
        old=[r for r in self.previous if r["claim"] not in ("response","caller_target")]
        self.assertEqual(len(old),2094)
        self.assertEqual(len(t.select(old,pdf="manuscript")),353)
        self.assertEqual(len(t.select(old,pdf="appendix")),1741)
        self.assertEqual(len({r["file"] for r in old}),88)
        self.assertEqual(len({r["key"] for r in old}),1866)
        fields=("source","line","key","file","location","value","sha256")
        encoded=json.dumps([[r[k] for k in fields] for r in old],
                           separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "edc57719e0daf14655a69a2b2d3d2c99da0149c31cb748649b906ffcd9a6d2e0")

    def test_equal_referral_extension_and_unchanged_dafdd033_anchors(self):
        new = t.select(self.data,claim="referral")
        self.assertEqual(len(new),46)
        self.assertEqual(len({r["key"] for r in new}),43)
        self.assertEqual({r["file"] for r in new},{"results/review_budget.csv"})
        self.assertEqual({r["printed"] for r in new if r["key"]==
                          "review_budget/panel/matched/probability/mismatch_given_accept_pct:2"},{"17.96"})
        old = [r for r in self.previous if r["claim"] not in ("referral","response","caller_target")]
        self.assertEqual(len(old),2048)
        self.assertEqual(len(t.select(old,pdf="appendix")),1695)
        self.assertEqual(len({r["file"] for r in old}),87)
        self.assertEqual(len({r["key"] for r in old}),1823)
        fields = ("source","line","key","file","location","value","sha256")
        encoded = json.dumps([[r[k] for k in fields] for r in old],
                             separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "070490aa06137d94482e9a9bf20bf8e06efab2d1e22b41ba36a56db9eacd584d")

    def test_preceding_edition_sources_are_preserved(self):
        # The 6ca4c697 selector list, ordered by source rather than shipping
        # page. Page positions and line columns can change with new prose.
        old = [r for r in self.previous if r["claim"] not in ("sorting","reader_bound","historical_link","referral","response","caller_target")]
        self.assertEqual(len(old), 1970)
        self.assertEqual(len(t.select(old, pdf="manuscript")), 345)
        self.assertEqual(len(t.select(old, pdf="appendix")), 1625)
        self.assertEqual(len({r["file"] for r in old}), 77)
        self.assertEqual(len({r["key"] for r in old}), 1750)
        fields = ("source","line","key","file","location","value","sha256")
        encoded = json.dumps([[r[k] for k in fields] for r in old],
                             separators=(",",":"),ensure_ascii=False).encode()
        self.assertEqual(sha256(encoded).hexdigest(),
                         "38a7249565db95cc291b62a92c79601ddea1b5025dfe92a513f25caa22b4856f")

    def test_new_public_evidence_lookup(self):
        for name,n in (("sorting",46),("reader_bound",17),("historical_link",15)):
            self.assertEqual(len(t.select(self.data,claim=name)),n)
        row, = t.select(self.data,pdf="manuscript",claim="sorting",value="5.19")
        self.assertEqual((row["key"],row["script"]),("sort_intervals/low/high/delta_pp:2","display_order.py"))
        self.assertEqual({r["value"] for r in t.select(self.data, claim="reader_bound",
                         key="observer_bounds/hidden/stated/panel/output/common/0/reach_or_pass_zero")},{"46"})
        self.assertEqual({r["value"] for r in t.select(self.data, claim="historical_link",
                         key="body_funnel/all/full/literal/sites")},{"7"})

    def test_duplicate_display_uses_context(self):
        matches = t.select(self.data,value="−0.75")
        self.assertEqual([r["occurrence"] for r in matches],["5","79","617","779","1396"])
        # Recover the earlier occurrence numbers by removing only the new slots.
        indexes=[int(r["occurrence"]) for r in matches]
        endpoint=[int(r["occurrence"]) for r in self.data if r["file"]=="results/loader_endpoint.json"]
        self.assertEqual([x-sum(y<x for y in endpoint) for x in indexes],[5,79,616,778,1391])
        scope=endpoint+[int(r["occurrence"]) for r in t.select(self.data,claim="caller_scope")]
        self.assertEqual([x-sum(y<x for y in scope) for x in indexes],[5,79,611,773,1382])
        probes=scope+[int(r["occurrence"]) for r in t.select(self.data,claim="release_probe")]
        self.assertEqual([x-sum(y<x for y in probes) for x in indexes],[5,79,608,770,1375])
        stress=probes+[int(r["occurrence"]) for r in t.select(self.data,claim="operation_stress")]
        self.assertEqual([x-sum(y<x for y in stress) for x in indexes],[5,79,605,767,1372])
        new=stress+[int(r["occurrence"]) for r in t.select(self.data,claim="caller_target")]
        self.assertEqual([x-sum(y<x for y in new) for x in indexes],[5,79,598,760,1358])
        a, = t.select(matches,pdf="manuscript",page=1)
        b, = t.select(matches,pdf="appendix",page=10)
        self.assertEqual(a["value"],"-0.75")
        self.assertEqual(b["value"],"-0.74546485")
        self.assertIn("Rnj",t.describe(a))
        self.assertIn("373",t.describe(b))
        self.assertFalse(t.select(self.data,pdf="manuscript",page=1,value="-0.74546485"))

    def test_scope_and_key(self):
        a, = t.select(self.data,occurrence=3,claim="scope",key="risks/panel/hidden")
        self.assertEqual((a["printed"],a["location"]),("34.17","row 2 / risk_pct"))
        self.assertEqual(t.select(self.data, occurrence=3, key="risks/panel/stated"),[])
        self.assertEqual(len(t.select(self.data, key="projects/P03/")),4)
        self.assertEqual(t.select(self.data, occurrence=0),[])
        self.assertEqual(t.select(self.data, value="6,228", occurrence=2)[0]["value"],"6228")

    def test_order_sensitivity(self):
        row, = t.select(self.data, claim="sequence", pdf="manuscript", value="73")
        self.assertEqual(row["key"],"sequence_summary/rows/panel/all/uncovered_1")
        self.assertEqual(row["page"], "8")
        self.assertEqual(t.select(self.data, claim="sequence", pdf="appendix",value="9")[0]["key"],
                         "sequence_summary/rate_distinct/panel/all/uncovered_1")

    def test_decimal_ties(self):
        for raw, shown in (("0.0","0"),("-0.49999","0"),("0.5","1"),("-7.5","-8")):
            self.assertEqual(t.display(raw,"0"),shown)
        for raw, shown in (("-0.0049999999999999999","0.00"),("0.005","0.01"),
                           ("-0.005","-0.01"),("1.245","1.25"),("99.999","100.00")):
            self.assertEqual(t.display(raw,"2"),shown)
        self.assertEqual(t.display("-150000","g"),"-150,000")
        for value,rule in (("2026-12-22T14:24:45+06:00","utc"),("01ab","h"),("1","d")):
            with self.assertRaises(ValueError):
                t.display(value,rule)

    def test_malformed_rows(self):
        for raw in (b"a,a\n0,1\n", b"a,b\n1\n", b"a\nx,y\n"):
            with self.assertRaises(ValueError):
                t.rows(raw)
        for pos in ("row 1 / display","row 3 / display","row 0 / display"):
            with self.assertRaises(ValueError):
                t.read_value([{"display":"10"}],pos)
        with self.assertRaises(ValueError):
            t.fields([("a",1),("a",1)])

    def test_tamper_probes(self):
        saved = Path.read_bytes
        def run(name, before, after, error):
            def alter(f):
                raw=saved(f)
                if f.name == name:
                    self.assertIn(before, raw)
                    return raw.replace(before,after,1)
                return raw
            with patch.object(Path,"read_bytes",alter), self.assertRaisesRegex(ValueError,error):
                t.ledger()
        run("printed.csv",b",34.17,",b",34.92,","occurrence 3")
        run("claims.csv",b"row 2 / risk_pct",b"row 3 / risk_pct","occurrence 3")
        run("summary.json",b"{", b"{ ","source digest")
        run("response_maps.csv",b"-95/144", b"-94/144","source digest")
        run("operation_stress.csv",b"3125,483", b"3125,482","source digest")
        run("cap_probes.csv",b"73/1200", b"74/1200","source digest")
        run("printed.csv",b"manuscript.tex,10,87",b"manuscript.tex,10,88","index mismatch")


if __name__ == "__main__":
    unittest.main()
