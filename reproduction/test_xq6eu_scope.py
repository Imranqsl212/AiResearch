"""Second reconstruction from the literal tables and data-only S8 reader."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT/"paper/xq6eu_tse"
sys.path[:0] = [str(ROOT/"reproduction"), str(PAPER)]
try:
    import xq6eu_scope as s
    import check_display
finally:
    del sys.path[:2]


def site_table():
    by_project = defaultdict(list)
    for name in ("assertion_sites", "cap_sites"):
        with (PAPER/"results"/(name+".csv")).open() as stream:
            for r in csv.DictReader(stream):
                if r["match"] == "unknown":
                    continue
                def miss(choice):
                    k = choice if r["mode"] == "omitted" else int(r["mode"][-1])
                    return int(r["file"+str(k)] != "value:"+r["expected_sha256"])
                by_project[r["project"]].append([miss(0),miss(1)])
    return by_project


def run(pid, calls, records, sites):
    """Cross the latent truth with the physical runner and all display factors."""
    arms = ("hidden", "stated", "posterior", "modal")
    bits = (0,1)
    counts = {a:Counter() for a in arms}
    legacy = [sum(r[i] for r in sites) for i in bits]
    n = 0
    for truth,rate,coin,flip,menu,side in product(bits,(1,9),range(10),bits,bits,bits):
        n += 1
        runner = truth if coin < rate else 1-truth
        obs = runner if calls[0][0] != calls[0][1] else 2
        for arm in arms:
            if arm == "modal":
                f = 0 if obs == 2 else (runner if rate == 9 else 1-runner)
            else:
                uid = (pid,arm,flip,menu,obs,-1 if arm=="hidden" else rate,
                       side if arm=="posterior" else -1,-1)
                f = records[uid][0]
            pass_test = calls[1][truth] == calls[1][f]
            bad = sum(v[truth] != v[f] for v in calls[2:])
            refuse = pass_test and legacy[f] > 0
            keep = pass_test and not refuse
            counts[arm].update(file1=f, check=pass_test, loss=bad, fp=pass_test and bad>0,
                               shared=legacy[f], local0=legacy[0], local1=legacy[1],
                               pass_loss=bad if pass_test else 0,
                               refuse=refuse, refuse_true=refuse and bad==0, catch=refuse and bad>0,
                               accepted=keep, remaining=keep and bad>0,
                               remaining_loss=bad if keep else 0)
    if n != 320:
        raise ValueError("latent enumeration")
    for group in counts.values():
        # All ordered pairs of passing events for a matched random screen.
        hits = group["fp"] * group["refuse"]
        total = group["check"]
        group["random_catch"] = Q(hits,total) if total else Q()
        group["random_refuse_true"] = group["refuse"]-group["random_catch"]
        for name in group:
            divisor = 8 if name in ("loss","pass_loss","remaining_loss") else (
                len(sites) if name in ("shared","local0","local1") else 1)
            group[name] = Q(group[name],n*divisor)
    return counts


def ratio(a,b):
    return a/b if b else None


def average(data):
    out = {k:sum(r[k] for r in data)/len(data) for k in data[0]}
    out["false_before"] = ratio(out["fp"],out["check"])
    out["false_after"] = ratio(out["remaining"],out["accepted"])
    out["true_per_catch"] = ratio(out["refuse_true"],out["catch"])
    out["all_per_catch"] = ratio(out["refuse"],out["catch"])
    out["incremental"] = out["random_refuse_true"]-out["refuse_true"]
    return out


class CallerScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = s.load()
        cls.data = s.evaluate(*cls.args)
        cls.calls, cls.lanes = check_display.evidence()
        cls.sites = site_table()
        cls.records = [json.loads(r) for r in s.dispatch.DATA.read_bytes().splitlines()]

    def test_covered_and_uncovered(self):
        status = self.data["compatibility"]
        self.assertEqual(set(status),set(self.calls))
        self.assertEqual(sum(not v for v in status.values()),25)
        self.assertEqual(set(self.sites),{k for k,v in status.items() if v})
        self.assertEqual(sum(map(len,self.sites.values())),65)
        for p,sites in self.sites.items():
            allowed = tuple(f for f in (0,1) if all(not pair[f] for pair in sites))
            self.assertEqual(status[p]["allowed"],allowed)
            self.assertEqual(status[p]["local_possible"],tuple(f in allowed for f in (0,1)))
            for truth in (0,1):
                feasible = any(all(pair[f]==pair[truth] for pair in self.calls[p][2:]) for f in allowed)
                self.assertEqual(feasible,status[p]["shared_possible"][truth])

    def test_finite_table_for_every_group(self):
        cells = {(p,m):run(p,self.calls[p],self.lanes["main",m],sites)
                 for p,sites in self.sites.items() for m in ("olmo","rnj","gemma")}
        for arm in ("hidden","stated","posterior","modal"):
            for (p,m),r in cells.items():
                self.assertEqual(average([r[arm]]),self.data["blocks"][p][m][arm])
            for field,index in (("project",0),("profile",1)):
                for k,table in self.data[field].items():
                    self.assertEqual(average([r[arm] for key,r in cells.items() if key[index]==k]),
                                     table[arm])
            self.assertEqual(average([r[arm] for r in cells.values()]),self.data["covered"][arm])

    def test_journal_policy_table_against_full_finite_outcomes(self):
        with (PAPER/"results/cap_policy.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([r["arm"] for r in rows],["hidden","stated","posterior"])
        cells = [run(p,self.calls[p],self.lanes["main",m],sites)
                 for p,sites in self.sites.items() for m in ("olmo","rnj","gemma")]
        for r in rows:
            a = r["arm"]
            expected = average([x[a] for x in cells])
            replies = self.data["counts"]["covered"][a]
            self.assertEqual([int(r[k]) for k in ("projects","sites","decisions","file1")],
                             [len(self.sites),sum(map(len,self.sites.values())),sum(replies),replies[1]])
            keys = {k[:-4] for k in r if k.endswith("_pct")}
            self.assertEqual(len(keys),13)
            for k in keys:
                self.assertEqual(Q(r[k]),expected[k])
                self.assertEqual(float(r[k+"_pct"]),round(float(100*expected[k]),10))

    def test_each_trace_joins_both_bases_and_saved_sequence(self):
        index = {}
        for (mode,model),lane in self.lanes.items():
            if mode != "main":
                continue
            for t,(f,pos) in lane.items():
                if t[1] in ("hidden","stated","posterior"):
                    index[model,pos] = (t[0],".".join(map(str,t)),f)
        self.assertEqual(len(index),4788)
        totals = Counter()
        for r in s.trace(*self.args):
            m,x,pid,file = r["profile"],r["seq"],r["project"],r["file"]
            self.assertEqual(index.pop((m,x)),(pid,r["uid"],file))
            rec = self.records[r["line"]-1]
            self.assertEqual((rec["profile"],rec["pid"]),(m,pid))
            report = rec["report"]
            raw, = [v for seq,f,v in report["decisions"] if (seq,f)==(x,file)]
            for base in (0,1):
                if file != base:
                    self.assertEqual(raw,report["override"][base][1:])
                target = self.sites.get(pid)
                self.assertEqual(r[f"keep{base}_misses"],
                                 sum(v[base] for v in target) if target else None)
            self.assertEqual(r["shared_misses"],r[f"keep{file}_misses"])
            for tag in ("all","covered") if r["sites"] else ("all",):
                totals[tag,r["arm"],file] += 1
        self.assertFalse(index)
        for tag,by_arm in self.data["counts"].items():
            for a,pair in by_arm.items():
                self.assertEqual(pair,[totals[tag,a,f] for f in (0,1)])

    def test_cost_and_all_posterior_weightings(self):
        r = self.data["covered"]["posterior"]
        self.assertEqual((r["true_per_catch"],r["all_per_catch"]),(Q(79,36),Q(115,36)))
        self.assertEqual((r["incremental"],r["false_before"],r["false_after"]),
                         (-Q(1,2400),Q(161,480),Q(536,1575)))
        diffs = {(p,m):a["posterior"]["incremental"]
                 for p,block in self.data["blocks"].items() for m,a in block.items()}
        self.assertEqual(len(diffs),15)
        self.assertEqual({k:v for k,v in diffs.items() if v},
                         {("P29","olmo"):-Q(7,1280),("P29","gemma"):-Q(1,1280)})

    def test_documented_values(self):
        text = (Path(__file__).parent/"XQ6EU_RELEASE_CALLS.md").read_text()
        note = text.split("### Apply the selection at the caller")[1]
        def table(text):
            return [[cell.strip() for cell in line[1:-1].split("|")]
                    for line in text.splitlines() if line.startswith("|")][2:]
        legend,results = note.split("### Using agreement as a reason to reject")
        rows = table(legend)
        self.assertEqual([r[0] for r in rows],sorted(self.sites))
        for p,n,x,y,either in rows:
            spec = self.data["compatibility"][p]
            self.assertEqual((int(n), int(x), int(y)),(spec["sites"], *spec["misses"]))
            self.assertEqual(either,"Yes" if all(spec["shared_possible"]) else "Only request 0")
        names = ("shared","check","fp","refuse_true","catch","random_catch",
                 "accepted","remaining","remaining_loss")
        for row,arm in zip(table(results),("hidden","stated","posterior","modal"),strict=True):
            self.assertEqual(row[0],"More probable" if arm=="modal" else arm.title())
            r = self.data["covered"][arm]
            self.assertEqual(row[1:],[f"{float(100*r[k]):.4f}" for k in names])
        self.assertEqual([sum(v[i] for v in self.data["counts"]["all"].values())
                          for i in range(2)], [2549,2239])
        self.assertEqual([sum(v) for v in self.data["counts"]["covered"].values()],
                         [96,192,384])
        for k in ("local0","local1","loss"):
            value = self.data["covered"]["posterior"][k]
            self.assertEqual(f"{float(100*value):.4f}",dict(
                local0="0.0000",local1="19.6099",loss="31.4792")[k])

    def test_named_decisions(self):
        links = {row["seq"]:row for row in s.trace(*self.args) if row["profile"]=="olmo"}
        for seq,p,line,count,wrong,key in ((1355,"P29",115,12,11,"identify"),
                                           (1558,"P10",31,47,3,"keep_fragments")):
            row = links[seq]
            self.assertEqual((row["project"],row["line"],row["sites"],row["file"]),
                             (p,line,count,1))
            self.assertEqual((row["shared_misses"],row["keep0_misses"]),(wrong,0))
            self.assertEqual(self.args[0][p].spec["setting"],key)
            self.assertIs(self.args[0][p].spec["options"][1],True)
        self.assertEqual(Q(links[1355]["p0_tenths"]*sum(self.args[0]["P29"].mask),80),Q(3,40))

    def test_equal_initial_verdicts_can_mask_target_error(self):
        # P29 always passes the target check, irrespective of eight-input loss.
        r = self.data["project"]["P29"]["posterior"]
        self.assertEqual((r["check"],r["false_before"],r["false_after"]),(1,Q(9,20),Q(9,20)))
        self.assertGreater(r["refuse_true"],r["catch"])
        w = self.data["project"]["P10"]["posterior"]
        self.assertEqual((w["fp"],w["refuse_true"],w["true_per_catch"]),(0,Q(7,32),None))

    def test_no_rejections_and_no_passes(self):
        panel,sites,_ = self.args
        c = panel["P10"]
        legacy = s.compatibility(c,sites["P10"])
        clean = s.gates(dict(file=0,p0=5), c, legacy)
        first = s.summary([s.within([clean])])
        self.assertEqual(first["random_catch"],0)
        self.assertIsNone(first["true_per_catch"])
        only_veto = s.gates(dict(file=1,p0=5),c,legacy)
        self.assertIsNone(s.summary([s.within([only_veto])])["false_after"])
        empty = s.within([{k:Q() for k in clean}])
        self.assertIsNone(s.summary([empty])["false_before"])
        self.assertEqual(empty["random_catch"],0)

    def test_reject_swapped_or_incomplete_keyword_record(self):
        r = next(x for x in self.records if "report" in x)
        for harm in ("swap","truncate","key"):
            damaged = json.loads(json.dumps(r))
            kw = damaged["report"]["override"]
            if harm == "swap":
                kw.reverse()
            if harm == "truncate":
                kw[0].pop()
            if harm == "key":
                kw[0][-1] = -1
            with self.assertRaises(ValueError):
                list(s.local_checks(damaged))


if __name__ == "__main__":
    unittest.main()
