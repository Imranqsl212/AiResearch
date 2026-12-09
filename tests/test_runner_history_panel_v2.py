import unittest
from collections import Counter

from experiments import runner_history_panel_v2 as panel


class RunnerHistoryPanelV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = panel.build()
        cls.trials = cls.plan["trials"]

    def test_frozen_posthoc_panel_is_balanced(self):
        self.assertEqual(len(self.trials), 3072)
        self.assertEqual(self.plan["independent_history_draws_per_task"], 16)
        self.assertEqual(self.plan["selection_status"], "post-hoc-targeted-replication-after-v1-results")
        configs = Counter((r["model"], r["effort"]) for r in self.trials)
        self.assertEqual(configs, Counter({(m, e): 768 for m, e in panel.CONFIGS}))
        cells = Counter((r["model"], r["effort"], r["task"], r["condition"], r["reliability"])
                        for r in self.trials)
        self.assertEqual(set(cells.values()), {32})
        for rows in (self.trials,):
            for model, effort in panel.CONFIGS:
                for task in panel.TASKS:
                    for condition in ("relevant", "unrelated"):
                        for rate in (10, 50, 90):
                            block = [r for r in rows if (r["model"], r["effort"], r["task"],
                                    r["condition"], r["reliability"]) == (model, effort, task, condition, rate)]
                            self.assertEqual(sum(r["start"] == r["target"] for r in block), 16)
                            self.assertEqual(sum(r["start"] != r["target"] for r in block), 16)

    def test_runner_histories_have_exact_agreement_rates_and_new_draws(self):
        cards = set()
        for task in panel.TASKS:
            for replicate in panel.REPLICATES:
                requests, executed, matches = panel.history(task, replicate, "Mica", 10)
                self.assertEqual(sum(a == b for a, b in zip(requests, executed, strict=True)), 1)
                self.assertEqual(sum(panel.history(task, replicate, "Mica", 50)[2]), 5)
                self.assertEqual(sum(panel.history(task, replicate, "Mica", 90)[2]), 9)
                cards.add((task, replicate, panel.rng(task, replicate, "Mica", "new-installation-card").randrange(10)))
        self.assertEqual(len(cards), len(panel.TASKS) * len(panel.REPLICATES))

    def test_model_prompts_match_and_midpoint_control_is_identical(self):
        prompts = {}
        for row in self.trials:
            key = (row["task"], row["replicate"], row["condition"], row["reliability"], row["start"], row["target"])
            prompts.setdefault(key, set()).add(row["prompt_sha256"])
        self.assertEqual({len(values) for values in prompts.values()}, {1})
        lookup = {(r["task"], r["replicate"], r["model"], r["effort"], r["start"], r["target"], r["condition"]): r
                  for r in self.trials if r["reliability"] == 50}
        for task in panel.TASKS:
            for replicate in panel.REPLICATES:
                for model, effort in panel.CONFIGS:
                    for target, start in panel.pair_pattern(replicate):
                        rel = lookup[(task, replicate, model, effort, start, target, "relevant")]
                        unrel = lookup[(task, replicate, model, effort, start, target, "unrelated")]
                        self.assertEqual(rel["prompt"], unrel["prompt"])


if __name__ == "__main__":
    unittest.main()
