"""Synthetic controls and a second reconstruction from the public tables."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import file_digest
from itertools import combinations, product
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_votes as v

PAIR = (0, 1)


def rows(name):
    folder = Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
    path = folder/"results"/(name+".csv")
    pins = {key: digest for digest, key in
            (line.split("  ") for line in (folder/"SHA256SUMS").read_text().splitlines())}
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != pins["paper/xq6eu_tse/results/"+path.name]:
            raise ValueError("digest "+name)
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(None)
def subset(votes, k, tie):
    """Enumerate each subset once and each tie resolution explicitly."""
    choices = []
    ties = 0
    for sample in combinations(votes, k):
        margin = sample.count(1) - sample.count(0)
        if margin:
            choices.extend([int(margin > 0)]*2)
        else:
            ties += 1
            choices.extend({"fair": PAIR, "zero": (0, 0), "one": (1, 1)}[tie])
    return Q(sum(choices), len(choices)), Q(2*ties, len(choices))


def stopping():
    """Uniform over positions of ones given their number, no hypergeometric routine."""
    totals = defaultdict(list)
    for n in (4, 8):
        for sequence in product(PAIR, repeat=n):
            for k in range(1, n+1):
                scores = [0, 0]
                for position, value in enumerate(sequence[:k], 1):
                    scores[value] += 1
                    if scores[value]*2 > k:
                        break
                totals[n, sum(sequence), k].append(position)
    return {key: Q(sum(values), len(values)) for key, values in totals.items()}


def table_blocks():
    """Use the preserved physical decision join. Hidden IDs span both rate rows."""
    roster = {r["project"]: (int(r["different"]), int(r["check_both"])) for r in rows("roster")}
    pools = defaultdict(dict)
    copies = Counter()
    probabilities = defaultdict(dict)
    for r in rows("sort_links"):
        mode, model, pid = (r[name] for name in ("mode", "profile", "project"))
        for field, arm in (("h", "hidden"), ("s", "stated"),
                           ("first0", "posterior"), ("first1", "posterior")):
            uid = int(r[("p_" if arm == "posterior" else "")+field])
            key = mode, model, pid, arm, r["obs"], "*" if arm == "hidden" else r["rate"]
            chosen = int(r["choice_"+field])
            if chosen not in PAIR or pools[key].setdefault(uid, chosen) != chosen:
                raise ValueError("invalid physical file or conflicting ID")
            copies[mode, model, uid] += 1
            rate, p0 = int(r["rate"]), int(r["p0"])
            if probabilities[key].setdefault(rate, p0) != p0:
                raise ValueError("inconsistent conditional weights")
    for key, group in pools.items():
        mode, model, pid, arm, _, _ = key
        if len(group) != (8 if arm == "posterior" else 4):
            raise ValueError("incomplete group")
        if any(copies[mode, model, uid] != (2 if arm == "hidden" else 1) for uid in group):
            raise ValueError("unexpected duplicate")
        ps = probabilities[key]
        if len(ps) != (2 if arm == "hidden" else 1):
            raise ValueError("missing hidden rate")
        yield key[:4], tuple(group.values()), Q(sum(ps.values()), 10*len(ps)), *roster[pid]


def table_scores():
    """Directly count selection of a file with each possible request and tie result."""
    cost = stopping()
    grouped = defaultdict(list)
    for block, votes, p0, distance, both in table_blocks():
        n = len(votes)
        for k in range(1, n+1):
            for tie in (("fair", "zero", "one") if k == n else ("fair",)):
                w, tied = subset(votes, k, tie)
                bad = Q()
                fp = Q()
                passed = Q()
                for goal, p in enumerate((p0, 1-p0)):
                    for chosen, weight in enumerate((1-w, w)):
                        if goal == chosen or both:
                            passed += weight*p
                            if distance and chosen != goal:
                                fp += weight*p
                        if goal != chosen:
                            bad += p*weight*distance/8
                if k == 1:
                    base = bad
                delta = base-bad
                grouped[*block, k, tie].append((bad, passed, fp, tied,
                    cost[n, sum(votes), k], w, max(delta, 0), max(-delta, 0)))
    return {key: tuple(sum(col, Q())/len(blocks) for col in zip(*blocks, strict=True))
            for key, blocks in grouped.items()}


class Voting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = []
        cls.raw = v.replay(counts=cls.cells)
        cls.panel = dict(v.summaries(cls.raw))

    def test_public_projection(self):
        wanted = table_scores()
        actual = {(*key, arm, rule.k, rule.tie): tuple(s) for key, part in self.raw.items()
                  for (arm, rule), s in part.items()}
        self.assertEqual(len(wanted), (30+6+30)*3*22)
        self.assertEqual(actual.keys(), wanted.keys())
        for key in wanted:
            self.assertEqual(actual[key], wanted[key], key)

    def test_every_bitstring(self):
        lookups = stopping()
        for n in (4, 8):
            for votes in product(PAIR, repeat=n):
                for k, tie in product(range(1, n+1), ("zero", "one", "fair")):
                    expected = subset(votes, k, tie) + (lookups[n, sum(votes), k],)
                    self.assertEqual(v.vote(n, sum(votes), k, tie), expected)

    def test_invalid_parameters(self):
        for args in ((3, 1, 3), (4, 3, 5), (4, True, 1), (8, 9, 1), (8, 0, 0),
                     (8, 1, 2, "score"), (4, 0, 1.0), (4, -1, 2)):
            with self.assertRaises(ValueError):
                v.vote(*args)

    def test_baseline_risks_and_joint_pass(self):
        # Public results have ten printed decimals in percent.
        checked = 0
        for r in rows("risks"):
            if r["profile"] in ("panel", "olmo", "rnj", "gemma"):
                s = self.panel["main", r["profile"], "all", r["arm"], 1, "fair"]
                for field, expected in (("risk_pct", s.risk), ("check_pass_pct", s.passed),
                                        ("false_pass_pct", s.false_pass)):
                    self.assertLess(abs(Q(r[field]) - 100*expected), Q(1, 10**10))
                checked += 1
        self.assertEqual(checked, 12)
        h, s = [self.panel["main", "panel", "all", a, 1, "fair"] for a in ("hidden","stated")]
        self.assertEqual(h.risk - s.risk, Q(-3, 400))

    def test_project_profile_weights(self):
        self.assertEqual(len(self.panel), 4*4*22)
        for (sample, profile, pid, arm, k, tie), s in self.panel.items():
            if profile == "panel":
                profiles = [self.panel[sample, p, pid, arm, k, tie] for p in ("rnj","gemma","olmo")]
                self.assertEqual(s, tuple(sum(col)/3 for col in zip(*profiles, strict=True)))
            if arm == "hidden":
                self.assertEqual((s.risk, s.saved, s.added), (self.panel[sample, profile, pid,
                                 arm, 1, "fair"].risk, 0, 0))

    def test_vote_tallies_and_directions(self):
        groups = {(r["profile"], r["project"], r["arm"], r["observation"], r["rate"]): r
                  for r in self.cells}
        self.assertEqual(len(groups), len(self.cells))
        self.assertEqual(len(groups), 171 + 342 + 342)
        sums = Counter()
        seen = set()
        for (mode, profile, pid, arm), votes, p0, different, _ in table_blocks():
            if mode == "main":
                sums[arm, "n"] += 1
                sums[arm, "tie"] += 2*votes.count(0) == len(votes)
                if p0 != Q(1, 2):
                    category = votes.count(int(p0 < Q(1, 2)))
                    sums[arm, category] += 1
                    sums[arm, category, "d"] += different
                seen.add((profile, pid, arm))
        self.assertEqual(len(seen), 270)
        self.assertEqual([sums[arm, "tie"] for arm in v.ARMS], [77,169,105])
        self.assertEqual([sums["stated", i] for i in range(5)], [53,33,160,33,45])
        self.assertEqual([sums["stated", i, "d"] for i in range(5)], [297,172,904,172,243])
        for arm in v.ARMS:
            arm_rows = [r for r in self.cells if r["arm"] == arm]
            self.assertEqual(len(arm_rows), sums[arm, "n"])
            self.assertEqual(sum(2*r["votes_one"] == r["layouts"] for r in arm_rows),
                             sums[arm, "tie"])
            for i in range(v.ARMS[arm]+1):
                subset = [r for r in arm_rows if r["modal_votes"] == i]
                self.assertEqual(len(subset), sums[arm, i])
                self.assertEqual(sum(r["differing_calls"] for r in subset), sums[arm, i, "d"])

    def test_sign_and_order_dependence(self):
        def score(arm, k, tie="fair", profile="panel"):
            return self.panel["main", profile, "all", arm, k, tie]
        self.assertEqual([score("hidden",4,t).risk-score("stated",4,t).risk
                          for t in ("zero","fair","one")], [Q(3,400),Q(-3,400),Q(-9,400)])
        s = score("stated",4)
        self.assertEqual((s.saved,s.added), (Q(43,3600),)*2)
        self.assertEqual(score("posterior",1).risk-score("posterior",3).risk, Q(39,3200))
        no_olmo = sum(score("posterior",1,profile=p).risk-score("posterior",8,profile=p).risk
                      for p in ("rnj","gemma"))/2
        self.assertEqual(no_olmo, -Q(1,960))

    def test_published_tables(self):
        text = Path(__file__).with_name("XQ6EU_VOTES.md").read_text(encoding="utf8")
        printed = [line.strip("|").split(" | ") for line in text.splitlines()
                   if re.match(r"^\| (hidden|stated|posterior|main|subset|repeat|table) \|", line)]
        expected = []
        for arm, sizes in (("hidden",(1,3,4)), ("stated",(1,3,4)), ("posterior",(1,3,5,7,8))):
            for k in sizes:
                score = self.panel["main","panel","all",arm,k,"fair"]
                nums = (*[100*x for x in score[:4]], score.lookups)
                expected.append([arm, str(k), *(f"{float(n):.3f}" for n in nums)])
        for sample in ("main","subset","repeat","table"):
            out = [sample]
            for arm, n in (("stated",4), ("posterior",8)):
                key = (sample,"panel","all",arm)
                delta = self.panel[*key,1,"fair"].risk-self.panel[*key,n,"fair"].risk
                out.append(f"{float(100*delta):.5f}")
            expected.append(out)
        self.assertEqual([[s.strip() for s in row] for row in printed], expected)
        for link in re.findall(r"\]\(([^)]+)\)",text):
            if not link.startswith("https://"):
                self.assertTrue((Path(__file__).parent/link).exists(),link)

    def test_tie_preference_endpoints(self):
        for (sample, model, pid, arm, k, rule), s in self.panel.items():
            if rule != "zero":
                continue
            fair, one = (self.panel[sample, model, pid, arm, k, tie] for tie in ("fair","one"))
            self.assertEqual(fair[:6], tuple((a+b)/2 for a,b in zip(s[:6], one[:6], strict=True)))
            self.assertEqual(one.file_one-s.file_one, fair.tie)

    def test_perfect_agreement_can_be_wrong(self):
        result = v.group(4, 4, Q(9,10), Q(1), True, v.Rule(3))
        self.assertEqual((result.risk, result.lookups, result.passed, result.false_pass),
                         (Q(9,10), 2, 1, Q(9,10)))

    def test_shared_or_equal_outputs(self):
        for rule in v.rules(8):
            for count in range(9):
                s = v.group(8, count, Q(1,2), Q(5,8), False, rule)
                self.assertEqual((s.risk,s.false_pass,s.passed), (Q(5,16), 0, Q(1,2)))
                z = v.group(8, count, Q(1,10), Q(), True, rule)
                self.assertEqual((z.risk, z.false_pass), (0, 0))

    def test_no_silent_repairs(self):
        pid = "synthetic"
        lane = {}
        for a, m in product(PAIR, repeat=2):
            for arm, levels in (("hidden", (-1,)), ("stated", (1,9)), ("posterior", (1,9))):
                for rate, first in product(levels, PAIR if arm == "posterior" else (-1,)):
                    lane[pid,arm,a,m,2,rate,first,-1] = (a, len(lane)+1)
        trace = [(1,1)]*10
        ref = v.blocks(pid, trace, lane)
        self.assertEqual(ref["stated", v.Rule(4)].tie, 1)
        first, second = list(lane)[:2]
        for change in ("invalid", "duplicate", "missing"):
            edited = lane.copy()
            if change == "missing":
                del edited[first]
            else:
                edited[first] = (None,1) if change == "invalid" else edited[second]
            with self.assertRaises(ValueError):
                v.blocks(pid, trace, edited)


if __name__ == "__main__":
    unittest.main()
