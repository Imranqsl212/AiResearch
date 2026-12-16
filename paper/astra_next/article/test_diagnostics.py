"""Check quantitative prose in the two public Markdown renders, separately from the tables."""
import re
import unittest

from ..supplement.schema import ROOT, read


def numeric(doc, opening, expected, phrases=()):
    rows = [s for s in doc.split("\n\n") if s.startswith(opening)]
    if len(rows) != 1:
        raise ValueError(f"{opening} must occur in one paragraph")
    # Keep decimal precision and thousands separators. Do not count the 3 in Qwen3.
    got = re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?", rows[0])
    if got != list(map(str, expected)) or not all(p in rows[0] for p in phrases):
        raise ValueError(f"{opening} prose {got}, records {expected}")


def words(x):
    return {0:"none", 1:"one", 2:"two", 6:"six", 9:"nine", 10:"ten"}[x]


def editions():
    # Only the anonymous packet intentionally omits named sources.
    if (ROOT.parents[1]/"SHA256SUMS").is_file() and not (ROOT/"article/authors.txt").exists():
        if (ROOT/"article/study.md").exists() or (ROOT.parents[1]/"CITATION.cff").exists():
            raise ValueError("inconsistent anonymous packet")
        return ("blind.md",)
    return ("study.md","blind.md")


class Prose(unittest.TestCase):
    def compare(self, *args):
        for name in editions():
            with self.subTest(article=name, paragraph=args[0]):
                numeric((ROOT/"article"/name).read_text(encoding="utf-8"), *args)

    def test_two_runners(self):
        d = read("crossed/results.json")
        cue = read("log_cues/results.json")
        x,y = [d[k]["all"]["by_view"]["raw"]["name_conflict"] for k in "tg"]
        self.assertEqual(x["pairs"],y["pairs"])
        self.assertEqual(x["equal_tokens"]+y["equal_tokens"]+x["unknown"]+y["unknown"],0)
        self.assertEqual((x["gain"],x["loss"]),(6,5))
        self.compare("**Whose record matters?",[x["pairs"],y["gain"],y["loss"]],
                     ["correctly six times and incorrectly five","differed in token count"])
        c = cue["checked"]["t"]
        a,b,h = c["raw"],c["reordered"],c["pairs"]
        self.assertEqual(h["equal_tokens"],h["n"])
        self.assertEqual(len(c["aliases"]),8)
        self.assertEqual(c["aliases"][0],1)
        n = a["n"]+b["n"]
        hits = a["copy"][0]+b["copy"][0]
        self.assertEqual(hits,cue["details"]["t"]["rank"]["pooled"]["hits"])
        self.compare("**Reordering the same records.",[h["changed"],f'{h["n"]:,}',len(a["copy"]),
                     f'{hits:,}',f'{n:,}',f'{a["policy"][0]+b["policy"][0]:,}'],
                     ["After inspection","Seven other rules"])

    def test_call_exposure(self):
        stats = read("call_trace/results.json")["groups"]
        a,b = (stats[k+"_pytest"] for k in ("release","alternate"))
        for x in a,b:
            self.assertEqual(x.get("first_visible",0),0)
            self.assertEqual(x["opaque"],35)
            self.assertFalse(x.get("opaque_same_first_type",0))
        self.assertEqual(a["calling"],b["calling"])
        self.compare("Nine of the 97 calling tests",[a["calling"]+stats["release_doc"]["calling"],
                     a["calling"],a["events"],b["events"]],["first argument","in type and value"])

    def test_printed_examples(self):
        q = read("extra_checks/example_returns.json")["by_wave"]
        t,g = (q["transfer_"+k] for k in "tg")
        self.assertEqual(g["trials"],[])
        outcomes = read("extra_checks/impact.json")["transfer_t"]
        for rule, records in outcomes.items():
            for label in ("raw","masked"):
                a,b = [records[x][label] for x in ("original","both")]
                self.assertEqual(100*(a["kept_mass"]-b["kept_mass"]),15*a["working_mass"])
        self.compare("Both modes passed on each", [68,13,21,t["accepted"],g["accepted"],len(t["trials"]),
                                                 1,1,2,15],
                     ["no Granite reply","working examples","both Raw and Masked"])

    def test_extra_rules(self):
        r = read("extra_checks/bounds.json")
        n = len(r["files"])
        upper = []
        for rule in ("guarded","strict"):
            x = r["full"][rule]["t"]["raw_masked"]
            self.assertEqual(x["repair_difference"],0)
            upper.append(f'{100*x["bounds"]["free"]["max"]["value"]/x["denominator"]:.1f}')
        self.compare("**Could stricter tests favor Raw?",[n,f"{1<<n:,}",*upper],
                     ["all other scores fixed","guarded","strict","No rule changed repair"])

    def test_options(self):
        data = read("optin/results.json")
        x,p = data["inputs"],data["policies"]
        self.assertEqual(len(data["cases"]),8)
        self.assertEqual(p["optin"]["joint_projects"],8)
        self.assertEqual(p["optin"]["outer_errors"],2)
        self.assertEqual(p["optin"]["forward_errors"],0)
        for z in read("optin/controls.json")["totals"].values():
            self.assertEqual(z["calls"]["new_errors"],0)
            self.assertEqual(z["calls"]["legacy_errors"],x["distinguishing"])
            self.assertEqual(z["projects"]["passed"],x["selected_tests"])
        self.compare("**Who needs the new default?",[x["calls"],x["distinguishing"],
                     f'{2*x["calls"]:,}',x["selected_tests"],p["global"]["test_losses"],x["called_tests"]],
                     ["eight option projects","migrating client","two constructed callbacks","fitted after inspection"])

    def test_histogram(self):
        summaries = read("balanced_history/results.json")
        paired = read("balanced_history/pairing.json")
        positions = [summaries[k] for k in "qgt"]
        totals = [t["all"]["optimal"] for t in positions]
        highest = max(c["optimal"] for t in positions for c in t["contexts"].values())
        names = {4:"four",5:"five",8:"eight"}
        for z in positions:
            self.assertEqual(z["different_day"],128)
            self.assertTrue(all(t["identical"] for t in z["repeats"]))
        a = summaries["g"]["task"]
        plus = a["C35"]["optimal"]-a["C35"]["n"]//2
        minus = a["C50"]["n"]//2-a["C50"]["optimal"]
        lo,hi = paired["profiles"]["g"]["gain"][:2]
        self.compare("**Fixing both histograms.", [*totals, 640, 320, highest, 40,
                     f'{paired["matchings"]:,}', paired["profiles"]["g"]["n"],128],
                     [f"gained {names[plus]} on Go and lost {names[minus]} on Java",
                      f"{names[lo]} to {names[hi]} gains and always one fewer loss"])
        self.assertEqual(paired["profiles"]["g"]["net"][:2],[1,1])

    def test_client(self):
        x = read("mailbox_control/results.json")
        outcomes = read("transfer/results.json")["by_profile"]
        equal, limit, tools, sensitive = [], [], [], []
        for k in "tg":
            a = x[k]["confirmed"]["sensitivity"]["all"]
            c = x[k]["views"]["confirmed"]
            b = outcomes[k]["interfaces"]["edit"]["guarded"]["confirmed"]
            n, r = a["pairs"], c["replies"]["edit"]
            self.assertEqual(b["faulty_mass"], 10*n)
            self.assertEqual(b["rows"], 2*n)
            self.assertEqual(b["repaired_mass"], 0)
            self.assertEqual(r["ceiling"], 10*(2*n-r["constant"]))
            equal.append(r["constant"])
            limit.append(r["ceiling"]//10)
            sensitive.append(words(a["counts"]["same_only_when_told"]))
            m = c["policies"]["one"]["unique"]
            tools.append((m["kept"]+m["repaired"])//10)
            for v in ("preservation", "repair"):
                full = outcomes[k]["interfaces"]["edit"]["guarded"]
                self.assertLessEqual(full["raw"][v],full["masked"][v])
        js = [read("js_transfer/results_"+k+".json")["interfaces"]["edit"]["guarded"]["confirmed"]
              for k in "tg"]
        self.compare("A truthful execution log",
                     [n, *equal, n, *limit, 2*n, *tools,
                      js[0]["repaired_mass"]//10,js[0]["faulty_mass"]//10,"3,072"],
                     ["repaired none","improved neither preservation nor repair",
                      "rejected edits on one project", "All gains came from constructed defaults",
                      "and "+words(js[1]["repaired_mass"]//10)+" of"])
        self.compare("After observing zero repairs", [n, *equal],
                     ["changed "+" and ".join(sensitive)+" of those replies"])
        self.assertEqual(equal[1], n)

    def test_forecast(self):
        x = read("forecast_value/orientation.json")
        brier = []
        for k in "tg":
            for name in ("raw","count"):
                cell = x[k]["tables"][name]["all"]
                n = cell["n"]
                self.assertEqual(n, cell["valid"])
                brier.append(f'{cell["Brier100"]/(100*n):.5f}')
        self.assertEqual(len(x["g"]["projects"]),10)
        for project in x["g"]["projects"].values():
            self.assertGreater(sum(r["hundredths"] for r in project.values()), 0)
        a = x["g"]["tables"]
        b = a["count"]["producers"]["B"]
        tie = a["count"]["by_producer_rate"]["B"]["5"]
        self.compare("**What did a match count mean?", [
            n, *brier, a["count"]["all"]["exact"], a["raw"]["all"]["exact"],
            a["count"]["all"]["copied"], b["n"]-tie["n"]],
            ["every project", "Only "+words(b["exact"]-tie["exact"])+" of"])

    def test_decisions(self):
        d = read("priors/results.json")
        a = read("authority/results.json")
        cap = read("pivots/old.json")["total"]
        hits = []
        for k in "tg":
            t = d[k]["pooled"]
            hits.append(words(t["pairs"]["both_optimal"]))
            self.assertEqual(t["physical"],dict(n=cap["contexts"],all_four_optimal=0))
            self.assertEqual(t["choices"]["n"],cap["rows"])
            self.assertEqual(2*t["pairs"]["n"],cap["rows"])
            p = a[k]["python"]
            self.assertEqual(p["code_four"],dict(n=40,correct=0))
            counts = [sum(p[v][field] for v in ("code_decides", "code_advises"))
                      for field in ("correct","n")]
            self.compare("Authority was difficult", [p["code_four"]["n"], *counts], ["Neither solved"])
        self.compare("**Changing one character.", [cap["contexts"], cap["rows"]//2,
                     cap["correct"], cap["rows"]],
                     [f"of {hits[0]} pairs, Granite on {hits[1]}", "Neither profile succeeded"])

    def test_paid(self):
        a = read("ticket_audit/results.json")["profiles"]
        hits, asks, repairs, cost, oracle = [], [], [], [], []
        for k in "tg":
            choices = a[k]["arms"]
            z = choices["standard"]
            hits.append(z["optimal"])
            asks.extend(choices[v]["actions"]["ASK"] for v in ("standard", "unavailable"))
            ticket = a[k]["controls"]["switch"]
            repairs.append(words(ticket["guarded"]))
            best = z["selection"]["threshold"]
            # Standard costs 20 points per ASK, no other fee under the threshold policy.
            self.assertEqual(best["price"], 20*120)
            self.assertEqual(best["mean_loss"], 22)
            self.assertEqual(z["selection"]["keep"]["mean_loss"],50)
            cost.extend(f'{z[v]["observed"]["mean_loss"]:.2f}' for v in ("selection", "implementation"))
            oracle.append(f'{z["implementation"]["threshold"]["mean_loss"]:.2f}')
        self.compare("In Standard, Qwen3 chose", [
            hits[0], z["rows"], hits[1], best["price"]//20, *asks, ticket["rows"],
            *cost, int(best["mean_loss"]), *oracle, 50],
            ["on "+repairs[0]+" of", "Granite on "+repairs[1]])

    def test_adapter_transfer(self):
        js = [read("js_transfer/results_"+k+".json") for k in "tg"]
        p,r,counts = [],[],[]
        for row in js:
            called = row["interfaces"]["edit"]["guarded"]["confirmed"]
            self.assertEqual(called["faulty_mass"],called["working_mass"])
            self.assertEqual(called["rows"],56)
            p.append(called["kept_mass"]//10)
            r.append(called["repaired_mass"]//10)
            by = row["sensitivity"]
            self.assertEqual(len(by),7)
            for mode in ("one","edit"):
                counts.append(sum(x["project"]["posterior_minus_raw"][mode]["success"]>0
                                  for x in by.values()))
            gap = row["guarded"]["one_minus_edit"]
            self.assertLess(gap["raw"]["success"],gap["confirmed"]["success"])
        self.assertEqual(counts,[6,0,5,0])
        self.compare("With explicit orders, Qwen3",[r[0],28,*p,28],
                     ["Granite "+words(r[1]),"six and five of seven packages","Neither gained",
                      "smaller on Raw"])
        q,g = (read("js_handoff/results.json")["profiles"][k] for k in "tg")
        a,b = [x["posterior"]["all"] for x in (q,g)]
        self.assertTrue(all(d["raw"]["all"]["bound"]["gap"]<=0 for d in (q,g)))
        self.assertEqual({k for k,d in g["posterior"]["leave_out"].items() if d["bound"]["gap"]==0},
                         {"papaparse","prettier"})
        short = read("js_handoff/dispatch.json")["choices"]
        self.compare("During collection, before reading adapter replies",
                     [0.8,a["bound"]["same"],a["bound"]["pairs"],b["bound"]["same"],
                      sum(a["tool"])/10,a["bound"]["text_cap"]//10,a["calls"],sum(b["tool"])//10,
                      b["bound"]["text_cap"]/10,short["optimal"]],["Neither beat","Papa Parse or Prettier"])
        self.assertEqual(short["calls"],short["optimal"])
        paired = read("joint_pairs/counts.json")["javascript"]
        good = [paired[k]["posterior_1_9"] for k in "tg"]
        self.assertEqual(sum(a["edit_good"] for a in good),1)
        self.assertEqual(sum(a["both_good"] for a in good),0)
        for k in "tg":
            self.assertEqual(read("coupled_modes/results.json")["js_"+k]["posterior_1"]["tasks"]["both"],[0,0,0])
        self.compare("**Which decisions transferred?",
                     [good[0]["one_good"],good[0]["pairs"],good[0]["one_same"]],
                     ["and "+words(good[1]["one_good"])+" Granite pairs",
                      "and "+words(good[1]["one_same"])+" of those pairs","just once","force zero overlap"])
        import gzip,json
        h = json.loads(gzip.decompress((ROOT/"js_compat/secondary.json.gz").read_bytes()))
        checks = h["data"]["summary"]["overall"]
        z = read("js_import/results.json")["profiles"]["t"]["all"]
        self.assertEqual(checks["losses"],0)
        self.assertEqual(z["exceptions_before"],checks["files"]-checks["passed_8"])
        delta = [v-w for v,w in zip(z["restored"],z["fallback"])]
        self.assertEqual(delta[1],70)
        self.compare("A ninth input removed",[checks["passed_8"],z["exceptions_before"],
                     z["equals_reference"],z["transitions"]["neither_neither"],-delta[0]//10],
                     ["removed none","added seven expected repairs"])

    def test_transcription_error(self):
        for wrong in ("Qwen3 got 102 of 200", "Qwen3 got 101 of 199", "Qwen3 got 101 of 200.0"):
            with self.assertRaisesRegex(ValueError,"prose"):
                numeric(wrong, "Qwen3", [101,200])
