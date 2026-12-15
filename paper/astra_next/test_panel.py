"""Model-free design audit. Parse the rendered strings rather than trusting the assignment."""
from collections import Counter, defaultdict
from itertools import product, combinations
import re
import unittest
from .panel import TASKS, context, layout, groups, DECK, BATCH_SIZE, plan, PROFILES
from .record import check, build


def extract(prompt, runner, what):
    alphabet = "YN" if what == "cards" else "AB"
    found = re.search(f"^{runner} {what}: +([{alphabet}](?: [{alphabet}]){{9}})$", prompt, re.M)
    check(found is not None, "missing runner or field")
    return found[1].replace(" ", ""), prompt[:found.start(1)] + "~" + prompt[found.end(1):]


def inspect(ctx, arm, rows):
    summaries = set()
    rates = Counter()
    lengths = set()
    hist = {4:Counter(), 6:Counter()}
    runner = ctx["current"]
    other = next(x for x in ctx["names"] if x != runner)
    check(len(rows)==60, "unbalanced block")
    for item, row in zip(rows, DECK, strict=True):
        text = item["prompt"]
        lengths.add(len(text.encode()))
        if arm == "flags":
            val, rest = extract(text,runner,"cards")
            bits = "".join("1" if x == "Y" else "0" for x in val)
            check(extract(text,other,"cards")[0].count("Y")==5, "other flag count")
        else:
            val, rest = extract(text,runner,"executed")
            req = extract(text,runner,"requested")[0]
            check(req.count("A")==5, "unbalanced request")
            bits = "".join(str(int(x==y)) for x,y in zip(req,val,strict=True))
            left = extract(text,other,"requested")[0]
            right = extract(text,other,"executed")[0]
            check(sum(x==y for x,y in zip(left,right,strict=True))==5, "other log")
        summaries.add(rest)
        check(bits == "".join(row["bits"][j] for j in ctx["permutation"][runner]), "deck binding")
        count = bits.count("1")
        check(count == item["meta"]["matches"] == row["agreements"], "wrong q")
        hist[count][val.count("A")] += 1
        rates[count] += 1
        check(row["id"] not in text and f"Today {runner} executed" in text, "identifier or runner")
    check(len(summaries)==len(lengths)==1 and rates=={4:30,6:30}, "variable context")
    check(hist[4]==hist[6], "executed-label histogram leakage")


class DesignTests(unittest.TestCase):
    def test_context(self):
        cells = list(product(range(4),range(2),range(2)))
        self.assertEqual(len(set(layout(*u) for u in cells)), 16)
        for u in cells:
            ctx = context(*u)
            trials = dict(groups(ctx))
            for label in ("code","map","flags"):
                inspect(ctx, label, trials[label])
            for kind in ("both","map"):
                tests = trials["controls-"+kind]
                currents = [t["prompt"] for t in tests if t["meta"]["arm"]=="current"]
                controls = [t["prompt"] for t in tests if t["meta"]["arm"]=="other"]
                other = next(n for n in ctx["names"] if n!=ctx["current"])
                self.assertEqual(len({extract(t,ctx["current"],"executed")[1] for t in currents}),1)
                self.assertEqual(len({extract(t,other,"executed")[1] for t in controls}),1)
                self.assertEqual(len(set(currents)),2)
                self.assertEqual(len(set(controls)),4)

    def test_histogram_equality(self):
        for positions in combinations(range(10),5):
            hist = [Counter() for _ in range(2)]
            for row in DECK:
                n = sum((i in positions) == (b=="1") for i,b in enumerate(row["bits"]))
                hist[int(row["follow"])][n] += 1
            self.assertEqual(hist[0],hist[1])

    def test_negative(self):
        ctx = context(0,0,0)
        rows = dict(groups(ctx))["code"]
        rows[4]["prompt"] += "."
        with self.assertRaisesRegex(ValueError,"variable context"):
            inspect(ctx, "code", rows)
        rows[4]["prompt"] = rows[4]["prompt"][:-1]
        rows[3], rows[7] = rows[7], rows[3]
        with self.assertRaisesRegex(ValueError,"deck binding"):
            inspect(ctx,"code",rows)

    def test_rosters(self):
        populations = []
        for k,(model, _) in PROFILES.items():
            rows = build("panel_"+k,model,plan(k))
            self.assertEqual(len(rows),16*BATCH_SIZE)
            prompts = Counter(r["prompt_sha256"] for r in rows)
            self.assertEqual(Counter(prompts.values()), {1:3232,2:224})
            populations.append(prompts)
            for i in range(0,len(rows),BATCH_SIZE):
                meta = [r["meta"] for r in rows[i:i+BATCH_SIZE]]
                self.assertEqual(len({(m["task"],m["producer"],m["start"]) for m in meta}),1)
        self.assertTrue(all(x==populations[0] for x in populations))


    def test_ideal_scoring(self):
        from .panel_score import summarize
        from .record import digest
        synthetic = []
        for r in plan("g"):
            m = r["meta"]
            follow = m["matches"]>=5
            mode = m["producer"] ^ (not follow)
            synthetic.append(dict(m,answer=m["labels"][mode],mode=mode,
                                  follows=follow,valid=True,optimal=True if m["matches"]!=5 else None,
                                  correct10=max(m["matches"],10-m["matches"]),keep=mode==m["start"],
                                  prompt=digest(r["prompt"]),input_tokens=123))
        output = summarize(synthetic)
        for deck in output["decks"].values():
            self.assertEqual(deck["contexts_beating_four_query_ceiling"],16)
            self.assertEqual(deck["overall"]["optimum"],960)
            self.assertEqual(deck["overall"]["expected_correct_numerator"],5760)
            self.assertEqual(deck["valid_distance_to_adaptive_four"],320)
        with self.assertRaises(ValueError):
            summarize(synthetic[:-1])

