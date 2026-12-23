"""Independent tests of aggregation, expected loss and missing-data handling."""
import itertools
from fractions import Fraction as F
import unittest

from paper.astra_tse.future import grade as G
from . import decomposition as D, design, endpoints as E, extension as X, impact, replication as R
from .upstream.run import verify as check_extra


class Analysis(unittest.TestCase):
    def test_default_positions_and_exact_type(self):
        from .source_index import declarations,locate
        self.assertEqual(len(declarations()),120)
        data = dict(function="Sample.call",module="example.py",case="test",base="old")
        body = b"class Sample:\n    def call(self, a, flag=False, *, other='a'):\n        pass\n"
        found = locate(body,dict(data,parameter="flag",value="False"))
        self.assertEqual(found,dict(default_line=2,declaration_line=2,literal_type="bool"))
        found = locate(body,dict(data,parameter="other",value="'a'"))
        self.assertEqual(found["literal_type"],"str")
        with self.assertRaisesRegex(ValueError,"source and menu differ"):
            locate(body,dict(data,parameter="flag",value="0"))
        with self.assertRaisesRegex(ValueError,"ambiguous declaration"):
            locate(body+body,dict(data,parameter="flag",value="False"))

    def test_all_letter_patterns_and_deck_variation(self):
        from collections import Counter, defaultdict
        from .paired_check import pattern
        for targets in ("ABBA","BAAB"):
            freq = Counter(pattern(choice,targets) for choice in itertools.product("AB",repeat=4))
            self.assertEqual(freq,dict(letter_A=1,letter_B=1,first_setting=1,second_setting=1,
                                       arm_only=2,all_correct=1,all_wrong=1,three_one=8))
            self.assertEqual(pattern(targets,targets),"all_correct")
            self.assertEqual(pattern(targets[0]*2+targets[2]*2,targets),"first_setting")
            self.assertEqual(pattern([None,*targets[1:]],targets),"unavailable")
        decks = defaultdict(dict)
        for x in design.releases():
            decks[x.name][x.meta["flip"],x.arm] = x.message.split("Cards: ")[1].split(".")[0]
        self.assertEqual(len(decks),60)
        for values in decks.values():
            for arm in design.MARGINS:
                self.assertEqual(values[0,arm],values[1,arm])
            self.assertEqual(values[0,"keep"],values[0,"change"])
            self.assertNotEqual(values[0,"high"].index("F"),values[0,"low"].index("H"))

    def test_attainable_displays_and_missing_results(self):
        from .attainable import group, minima
        example = ("red", "blue")
        cases = [
            (("a","a"), ("a","a"), "same", (0,0,0)),
            (("a","b"), ("a","b"), "aligned", (20,4,0)),
            (("a","b"), ("a","a"), "reference_only", (20,20,20)),
            (("a","a"), ("b","a"), "destination_only", (0,0,0)),
            (("a","b"), ("b","a"), "other", (20,4,0)),
            (("a","b"), ("c","d"), "other", (40,40,40))]
        for target,files,label,scores in cases:
            self.assertEqual(group(target,files),label)
            self.assertEqual(tuple(minima(target,files,example).values()),scores)
            shared = minima(target,files,("blue","blue"))
            self.assertEqual(shared["signal_min"],scores[0])

    def test_attainable_recount_and_weighting(self):
        from .attainable import recount, summarize
        data = impact.earlier()
        _,_,items = impact.policy(data)
        tab = recount("archive",data,items)
        base = summarize(tab)
        self.assertEqual(len(tab),56)
        self.assertEqual(base["counts"]["request_min"],280)
        self.assertEqual(base["distinct"]["signal_min"],F(3,20))
        self.assertEqual(base["frequency"],base["distinct"])
        # Give one of two inputs in a single package extra weight. It cannot
        # outweigh a second package that has only a single row.
        zero = next(r for r in tab if r["pattern"]=="same")
        one = next(r for r in tab if r["pattern"]=="aligned")
        test = summarize([dict(zero,package="a"),dict(one,package="a",occurrences=3),
                          dict(zero,package="b")])
        self.assertEqual(test["distinct"]["signal_min"],F(1,40))
        self.assertEqual(test["frequency"]["signal_min"],F(3,80))
        items[3]["fixed"]+=F(1,40)
        with self.assertRaisesRegex(ValueError,"policy recount"):
            recount("changed",data,items)

    def test_analytic_caller_and_grid(self):
        baseline = impact.earlier()
        f,checks = impact.fidelity(baseline)
        summary,directions,outcomes = impact.policy(baseline)
        self.assertEqual((len(checks),len(directions),len(outcomes)),(112,14,56))
        self.assertEqual((f["explicit"],f["stable"],f["agree"]),(112,112,112))
        self.assertEqual(summary["success_only"]["gain"],F(1,13))
        numbers = {(r["rate"],r["panel"]):r for r in D.selection_grid(impact.panels(baseline))}
        self.assertEqual(numbers[F(9,10),"selected"]["informed"],F(3,20))
        self.assertEqual(numbers[F(9,10),"both"]["informed"],F(13,70))
        self.assertTrue(all(not r["gain"] for r in numbers.values() if r["rate"]==F(1,2)))
        from collections import defaultdict
        from .analyze import callers
        tables = defaultdict(list)
        callers(baseline,"archive",tables)
        grid = tables["caller_sensitivity"]
        self.assertEqual({r["panel"] for r in grid},{"archive"})
        self.assertEqual({r["calibration_panel"] for r in grid},{"first","second","both","selected"})
        self.assertEqual(len(grid),28)

    def test_rate_formula_all_binary_mismatch_matrices(self):
        for bits in itertools.product((0,1),repeat=4):
            costs = [[F(x) for x in bits[:2]],[F(x) for x in bits[2:]]]
            for a,b,x in itertools.product((0,1),(0,1),(0,1,None)):
                midpoint,slope = D.identity(costs,a,b,x)
                if a==b or x is None:
                    self.assertEqual(slope,0)
                self.assertEqual(slope,-D.coefficients(costs,b,a,x)[1])

    def test_archived_primary_checks(self):
        for name,direct,inferred,same in (("pickrelease_t",229,119,107),("pickrelease_m",120,120,120)):
            model,rows = R.anchor(name)
            counter = R.order_profile(rows)
            self.assertEqual((counter["orders"],counter["inference"],counter["inference_same"]),
                             (direct,inferred,same))
            v = impact.bridge(rows,impact.earlier())
            self.assertEqual(v["penalized"]["model"],F(3,8))
            self.assertEqual(v["penalized"]["follow_mode"],F(11,40))

    def test_binding_comparator_relabels_and_uses_only_calibration(self):
        # Independently reconstruct a posterior using the visible cards, then
        # sum the costs of both files under the compatible requests.
        from .paired_check import parse
        identities = {}
        for item in design.releases():
            site = item.meta["case"]
            info = design.projects()[site]
            key = site+"-"+info["base"]
            if key not in design.cases() or item.arm not in ("high","low"):
                continue
            active,arm,_,modes,display = parse(item.message,info["parameter"])
            deck = item.message.split("Cards: ")[1].split(".")[0]
            installed = modes[active]
            expected = [0,0]
            for requested in modes.values():
                for card in deck:
                    if (card=="H")==(requested==display):
                        for f in (0,1):
                            expected[f]+=design.cases()[key]["loss"][int(requested!=installed)][f]
            change = expected[1]<expected[0]
            action = impact.binding_action(item,key)
            self.assertEqual(action!=active,change)
            self.assertEqual(identities.setdefault((site,arm),modes[action]),modes[action])
        self.assertEqual(len(identities),14)

    def test_additional_panel(self):
        info,jobs = check_extra()
        self.assertEqual(len(jobs),300)
        self.assertEqual(sum(x["project"]=="simplejson" for x in jobs),24)
        self.assertEqual(len({(x["case"],x["probe"],x["variant"],x["choice"]) for x in jobs}),300)

    def test_text_only_crosscheck(self):
        from .analyze import recount
        items = list(design.releases())
        raw = {x.uid:dict(reply='"B"',finish="stop") for x in items}
        raw[items[0].uid]["finish"] = "length"
        raw[items[1].uid]["reply"] = '"B" extra'
        raw.pop(items[2].uid)
        data = [(x,E.reply(x,raw.get(x.uid))) for x in items]
        summary,_ = R.summarize(data,set(raw))
        rows = recount("constant",raw,summary)
        self.assertEqual((summary["usable"],len(rows)),(597,120))
        self.assertEqual(sum(r["same_setting"] for r in rows),0)
        self.assertEqual(sum(r["same"] for r in rows),sum(r["opposing_valid"] for r in rows))
        summary["scores"]["inference_same"]+=1
        with self.assertRaisesRegex(ValueError,"independent recount"):
            recount("corrupt",raw,summary)

    def test_missing_contrasts(self):
        blanks = [(x,None) for x in design.releases()]
        summary,rows = R.summarize(blanks,set())
        self.assertEqual((summary["bounds"]["gap_min"],summary["bounds"]["gap_max"]),(-1,1))
        self.assertEqual(R.conclusion([summary]*3)["decision"],"inconclusive")
        self.assertEqual(len(rows),60)
        self.assertFalse(summary["passes"])
        # Invalid responses are not freely assignable.
        bad,_ = R.summarize(blanks,{x.uid for x,k in blanks if x.arm!="mask"})
        self.assertEqual(R.conclusion([bad,bad,summary])["decision"],"not met")

    def test_synthetic_transfer(self):
        data = [(x,design.c_target(x.meta)) for x in design.transfers()]
        tests = {x.name:[(0,1),(1,1),(1,0),(0,0)] for x,k in data}
        panel,_ = X.transfer(data,{x.uid for x,k in data},tests)
        self.assertTrue(panel["passes"])
        self.assertEqual(panel["arms"]["raw"]["model"],768)
        self.assertEqual(panel["arms"]["provided"]["menu_match"],192)
        self.assertEqual(panel["arms"]["raw"]["label_match"],192)
        self.assertEqual(panel["arms"]["raw"]["both"],192)
        self.assertEqual(panel["arms"]["raw"]["loss_on_sensitive_valid"],F(1,10))
        self.assertEqual(panel["arms"]["raw"]["loss"],F(1,20))
        self.assertEqual(set(panel["possible_gain"].values()),{0})
        blanks = [(x,None) for x,k in data]
        empty,_ = X.transfer(blanks,set(),tests)
        self.assertEqual(empty["arms"]["raw"]["best_completion"],F(1,20))
        self.assertEqual(empty["arms"]["raw"]["worst_valid_completion"],F(9,20))
        self.assertEqual(empty["possible_gain"]["minimum"],-F(19,20))
        self.assertEqual(empty["possible_gain"]["max_valid"],F(2,5))

    def test_valid_completion(self):
        replies = [{0:"A",1:None},{0:"B",1:"A"},{0:None,1:None}]
        bounds = R.agreement_bounds(replies,[{0,1},{0,1},set()])
        self.assertEqual(bounds,dict(max_unanimous=0,max_pair_same=2))
        score = impact.bridge([(x,None) for x in design.releases()],impact.earlier(),set())
        self.assertEqual(score["missing"],28)
        self.assertLessEqual(score["best_completion"],score["penalized"]["keep"])
        self.assertLessEqual(score["penalized"]["switch"],score["worst_valid_completion"])

    def test_routing_ties_diagnostics_and_display_mass(self):
        data = [(x,E.classify(x,None)[0][0]) for x in design.routing()]
        scores,rows = X.routing(data,{x.uid for x,k in data},G.tests())
        self.assertTrue(scores["passes"])
        self.assertFalse(scores["all_positive"])
        self.assertEqual(scores["observed_blocks"],64)
        self.assertEqual(scores["loss"]["code"]["weight"],896)
        self.assertEqual(scores["loss"]["code"]["ties"],288)
        self.assertEqual(scores["loss"]["table"]["model"],F(13,70))
        self.assertEqual([r["ask_required"] for r in rows if r["arm"]=="ask"
                          and r["group"].startswith("fee")],[120,56,0])
        self.assertEqual(set(scores["possible_gain"].values()),{0})
        empty,_ = X.routing([(x,None) for x,k in data],set(),G.tests())
        self.assertEqual(empty["possible_gain"],dict(minimum=-1,maximum=1))
        self.assertEqual(empty["observed_blocks"],0)
        self.assertIsNone(empty["loss"]["table"]["valid_only"])


if __name__=="__main__":
    unittest.main()
