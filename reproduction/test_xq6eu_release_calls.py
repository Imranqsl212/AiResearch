"""Alternative joins. Use the published site tables and the data-only S8 ledger."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile
import csv
import io
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_release_calls as study


def rows(name):
    with (study.PAPER / "results" / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def matches(row, file, policy):
    selected = file
    if policy == "preserve" and row["mode"] != "omitted":
        selected = int(row["mode"] == "explicit1")
    return row["match"] in ("both", "only" + str(selected))


def sign(v):
    return "tie" if v == 0 else ("loss" if v < 0 else "gain")


class AlternateCalculation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = study.audit()
        cls.table = {r["project"]:r for r in rows("projects")}
        cls.sites = defaultdict(list)
        known = [r for r in rows("assertion_sites") if r["match"] != "unknown"] + rows("cap_sites")
        for r in known:
            cls.sites[r["project"]].append(r)
        cls.arms = defaultdict(list)
        cls.replies = {}
        with ZipFile(study.PAPER.parent / "caller_study/output/Intent/S8_File.zip") as z:
            text = z.read("Statistics/Prospective/main_ledger.csv").decode()
            for r in csv.DictReader(io.StringIO(text)):
                cls.replies[r["profile"], int(r["sequence"])] = r
                if r["pid"] in cls.sites and r["target"] == "-1":
                    cls.arms[r["pid"], r["arm"]].append(r)

    def test_frontier(self):
        for scope, result in self.data.items():
            groups = {k:[s for s in entries if scope == "all" or not s["origin"].startswith("hidden")]
                      for k, entries in self.sites.items()}
            summary = result["panel"]
            self.assertEqual(set(summary["uncovered"]), set(self.table) - set(groups))
            self.assertEqual(len(groups), 5)
            self.assertEqual(summary["sites"], sum(map(len, groups.values())))
            for reading in ("preserve", "force"):
                all_losses = []
                for pattern in product((0,1), repeat=5):
                    all_losses.append(sum(not matches(s, file, reading)
                                          for file, entries in zip(pattern, groups.values(), strict=True)
                                          for s in entries))
                out = summary["frontier"][reading]
                self.assertEqual(out["fixed"], [all_losses[0], all_losses[-1]])
                self.assertEqual(out["project"], min(all_losses))
                feasible = defaultdict(lambda:{0,1})
                for pid, entries in groups.items():
                    for s in entries:
                        feasible[pid, s["input_sha256"]] &= {k for k in (0,1) if matches(s,k,reading)}
                self.assertEqual(len(feasible), summary["distinct"])
                impossible = [k for k, v in feasible.items() if not v]
                self.assertEqual(len(impossible), out["input"])
                self.assertEqual(len(impossible), 3 if reading == "force" else 0)
                self.assertTrue(all(k[0]=="P10" for k in impossible))

    def test_unpaired_arms_and_weights(self):
        for scope, groups in self.data.items():
            for profile, result in groups.items():
                for who in ("preserve","force"):
                    for left,right in (("hidden","stated"),("stated","posterior")):
                        for arm,field in ((left,"left"),(right,"right")):
                            total = equal = 0
                            for pid,g in result["projects"].items():
                                selected = [r for r in self.arms[pid,arm]
                                            if profile == "panel" or r["profile"] == profile]
                                p1 = Q(sum(int(r["physical"]) for r in selected), len(selected))
                                sites = [s for s in self.sites[pid]
                                         if scope=="all" or not s["origin"].startswith("hidden")]
                                m = sum((1-p1)*(not matches(s,0,who))+p1*(not matches(s,1,who))
                                        for s in sites)
                                rates = g["agreements"][who]["contrasts"][left]["rates"]
                                self.assertEqual(m/len(sites), rates[field])
                                model = self.table[pid][profile+"_"+arm+"_pct"]
                                self.assertAlmostEqual(float(rates["request_"+field]*100),float(model),delta=1e-9)
                                total += m
                                equal += m/len(sites)
                            expected = result["summary"][who][left]
                            self.assertEqual(equal/5, expected["equal"][field])
                            self.assertEqual(total/result["sites"], expected["pooled"][field])

    def test_each_pair(self):
        # Build the matching independently by collapsing each right-side record.
        expected = set()
        attr = ("profile","pid","flip","menu","obs")
        for pid in self.sites:
            for a,b in (("hidden","stated"),("stated","posterior")):
                def identity(r):
                    return tuple(r[k] for k in attr) + ((r["rate"],) if a=="stated" else ())
                index = {identity(r):int(r["sequence"]) for r in self.arms[pid,a]}
                self.assertEqual(len(index), len(self.arms[pid,a]))
                for r in self.arms[pid,b]:
                    expected.add((r["profile"],index[identity(r)],int(r["sequence"])))
        changes = defaultdict(Counter)
        for t in study.traces():
            m, pid = t["profile"], t["project"]
            expected.remove((m,t["left_seq"],t["right_seq"]))
            x,y = (self.replies[m,t[k+"_seq"]] for k in ("left","right"))
            a,b = int(x["physical"]),int(y["physical"])
            self.assertEqual((pid,x["arm"],y["arm"],a,b),
                             (x["pid"],t["left"],t["right"],t["left_file"],t["right_file"]))
            self.assertEqual(y["pid"], pid)
            modal = int(y["obs"]) ^ (y["rate"] == "1")
            d = 0 if y["obs"] == "2" or t["changed"] == 0 else int(modal==b) - int(modal==a)
            for reading in ("preserve","force"):
                outcomes = [(matches(s,a,reading), matches(s,b,reading)) for s in self.sites[pid]]
                delta = sum(j-i for i,j in outcomes)
                self.assertEqual(t[reading], sign(d)+"/"+sign(delta))
                changes[pid,reading,t["left"]].update(outcomes)
        self.assertFalse(expected)
        for (pid,reading,key), counts in changes.items():
            row = self.data["all"]["panel"]["projects"][pid]["agreements"][reading]["contrasts"][key]
            self.assertEqual(row["applications"], counts.total())
            self.assertEqual(row["counts"], dict(both=counts[True,True],neither=counts[False,False],
                                                 gained=counts[False,True],lost=counts[True,False]))

    def test_sql_case(self):
        r = self.data["all"]["panel"]["projects"]["P29"]["agreements"]["preserve"]["contrasts"]["stated"]
        self.assertEqual(r["switch_directions"], {"gain/gain":9, "gain/loss":11, "loss/gain":4, "loss/loss":4})
        self.assertEqual(r["rates"]["request_delta"], Q(3,40))
        self.assertEqual(r["rates"]["delta"], -Q(11,576))
        self.assertEqual((r["pairs"], r["switches"], r["sites"]), (96,28,12))
        self.assertEqual((r["counts"]["gained"],r["counts"]["lost"]), (143,165))
        a,b = (self.replies["olmo",i] for i in (1317,1355))
        self.assertEqual([a["letter"],b["letter"],a["physical"],b["physical"]], ["A","B","0","1"])
        for reply in (a,b):
            self.assertEqual((reply["pid"],reply["obs"],reply["rate"]), ("P29","0","1"))
        with ZipFile(study.PAPER.parent / "caller_study/output/Intent/S8_File.zip") as z:
            import json
            calls = json.loads(z.read("Inputs/Executions/P29-0.json"))["calls"]
            self.assertEqual([c[1] for c in calls[1]["selected"]], ["SELECT 1"]*2)
            self.assertEqual([c[1] for c in calls[2]["selected"]],
                             ["SELECT x FROM t",'SELECT "x" FROM "t"'])
            self.assertEqual(sum(a != b for a,b in (c["selected"] for c in calls[2:])),6)

    def test_public_target_table(self):
        rows_by_key = rows("cap_targets")
        self.assertEqual(len(rows_by_key), 10)
        projects = self.data["all"]["panel"]["projects"]
        self.assertCountEqual([(r["project"],r["left"]) for r in rows_by_key],
                              list(product(projects, ("hidden","stated"))))
        for row in rows_by_key:
            project = projects[row["project"]]
            keep = project["agreements"]["preserve"]
            self.assertEqual(keep["frontier"]["fixed"], [int(row["miss0"]),int(row["miss1"])])
            t = keep["contrasts"][row["left"]]
            self.assertEqual(t["pairs"], int(row["pairs"]))
            self.assertEqual(t["switches"], int(row["switches"]))
            self.assertEqual(t["rates"]["delta"], Q(row["site_delta"]))
            self.assertEqual(t["rates"]["request_delta"], Q(row["request_delta"]))
            counts = t["switch_directions"]
            self.assertEqual((counts["gain/loss"], counts["loss/gain"]),
                             (int(row["gain_loss"]), int(row["loss_gain"])))
            for i, prefix in enumerate(("request","site")):
                for tag,column in (("gain","gains"),("loss","losses")):
                    self.assertEqual(sum(n for k,n in counts.items() if k.split("/")[i]==tag),
                                     int(row[prefix+"_"+column]))

    def test_printed_tables(self):
        doc = (Path(__file__).parent / "XQ6EU_RELEASE_CALLS.md").read_text(encoding="utf8")
        report = self.data["all"]["panel"]
        for pid,g in report["projects"].items():
            parts = [pid+" "+g["package"], str(g["modes"]["omitted"]),
                     str(g["sites"]-g["modes"]["omitted"])]
            for reading in ("preserve","force"):
                parts.append(" / ".join(map(str,g["agreements"][reading]["frontier"]["fixed"])))
            self.assertIn("| "+" | ".join(parts)+" |", doc)
        def pp(q):
            return format(float(100*q),"+.3f").replace("-","−")
        for mode,title in (("equal","Equal project"),("pooled","Pooled sites")):
            for step,pair in (("hidden","H−S"),("stated","S−P")):
                keep = report["summary"]["preserve"][step][mode]
                drop = report["summary"]["force"][step][mode]
                row = [title, pair, pp(keep["delta"]),pp(drop["delta"]),pp(keep["request_delta"])]
                self.assertIn("| "+" | ".join(row)+" |", doc)

    def test_synthetic_explicit_and_failure(self):
        s = study.Site("example", "m", 4, 0, "a", False, "explicit0", "value:abc",
                       ("value:abc","raises:Error"))
        self.assertEqual(s.misses("force"), (0,1))
        self.assertEqual(s.misses("preserve"), (0,0))
        with self.assertRaises(ValueError):
            s.misses("unspecified")
        r = study.summarize([(1,0,9),(0,1,1)],[s],"force",8)
        self.assertEqual(r["rates"]["delta"], 0)
        self.assertEqual(r["rates"]["request_delta"], Q(4,5))
        self.assertEqual(r["switch_directions"], {"gain/gain":1,"gain/loss":1})

    def test_bad_reference_or_repeat(self):
        item = ["value","int","a"]
        bad = ["value","int","b"]
        def batch(x,y):
            return dict(status="measured", clients={}, choices=["a"], runs=[
                dict(pid="x", order=[0,1], rows=[["a",[item,x],[item,item]]]),
                dict(pid="x", order=[1,0], rows=[["a",[item,y],[item,item]]])])
        c = SimpleNamespace(pid="x", source_hashes={})
        for args,reason in (((bad,bad),"explicit"),((item,bad),"repeated")):
            with self.assertRaisesRegex(ValueError, reason):
                study.add_batch({}, batch(*args), c)
        index = {}
        study.add_batch(index, batch(item,item), c)
        with self.assertRaisesRegex(ValueError, "overlap"):
            study.add_batch(index, batch(item,item), c)


if __name__ == "__main__":
    unittest.main()
