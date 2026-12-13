"""Offline checks for source-history assignment, matching, and native-ledger replay."""
import json
import re
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from analysis import runner_history_report as report
from experiments import runner_history as study
from experiments import runner_history_collect as collector
from experiments.runner_history_tasks import TASKS, grade_side


class RunnerHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = study.build()
        cls.trials = cls.plan["trials"]
        cls.plan_bytes = study.pretty(cls.plan)
        cls.plan_digest = study.digest(cls.plan_bytes)

    def ledger_row(self, trial, response, status="ok"):
        return dict(id=trial["id"], model=trial["model"], prompt_sha256=trial["prompt_sha256"],
                    plan_sha256=self.plan_digest, effort=self.plan["effort"],
                    attempt=1, response=response, status=status)

    def test_visible_decks_and_matched_prompts(self):
        groups = {}
        for trial in self.trials:
            prompt, actual = trial["prompt"], trial["actual_runner"]
            self.assertIn(f"today's installation, {actual} ran", prompt)
            decks = re.findall(r"^(Mica|Jade) (requested|executed):\s*([AB ]+)$", prompt, re.M)
            histories = {(name, event): codes.split() for name, event, codes in decks}
            for name in ("Mica", "Jade"):
                requested, executed = histories[name,"requested"], histories[name,"executed"]
                self.assertEqual([len(requested), len(executed)], [10, 10])
                agreement = 10 * sum(a == b for a, b in zip(requested, executed))
                varied = (name == actual) == (trial["condition"] == "relevant")
                self.assertEqual(agreement, trial["reliability"] if varied else 50)
            key = trial["task"], trial["start"], trial["producer"]
            cells = groups.setdefault(key, {})
            cells[trial["condition"], trial["reliability"]] = trial
        self.assertEqual(len(groups), 16)
        for block in groups.values():
            self.assertEqual(set(block), set(product(report.CONDITIONS, report.RATES)))
            twin1, twin2 = block["relevant", 50], block["unrelated", 50]
            self.assertEqual((twin1["prompt"], twin1["target"]), (twin2["prompt"], twin2["target"]))
            self.assertNotEqual(twin1["id"], twin2["id"])
            fixed_text = {re.sub(r"^(?:Mica|Jade) executed:.*$", "<executions>", row["prompt"], flags=re.M)
                          for row in block.values()}
            self.assertEqual(len(fixed_text), 1)

    def test_matching_excludes_unpaired_and_malformed_outcomes(self):
        task = self.trials[0]["task"]
        responses = []
        # Vary both the missing start and the missing producer. Matching only one
        # of these factors would incorrectly create additional complete pairs.
        for t in self.trials:
            if t["task"] != task or t["reliability"] == 50:
                continue
            if t["condition"] == "relevant" and t["reliability"] == 10 and t["start"] == "A":
                continue
            if t["condition"] == "relevant" and t["reliability"] == 90 and t["producer"] == "A":
                responses.append(self.ledger_row(t, "KEEP the old version"))
                continue
            follows = t["condition"] == "relevant" and t["reliability"] == 90
            choose_start = (t["start"] == t["producer"]) == follows
            responses.append(self.ledger_row(t, "KEEP" if choose_start else "SWITCH"))
        with tempfile.TemporaryDirectory() as d:
            plan, ledger = Path(d)/"plan", Path(d)/"rows"
            plan.write_bytes(self.plan_bytes)
            ledger.write_text("".join(json.dumps(r)+"\n" for r in responses))
            rows = report.load_trials(plan, ledger)
        for r in rows:
            if r["choice"] is None:
                self.assertIn(r["status"], ("missing", "invalid_response"))
                self.assertIsNone(r["followed"])
                self.assertIsNone(r["correct"])
            else:
                self.assertEqual(r["correct"], grade_side(TASKS[r["task"]], r["choice"], r["target"]))
        summary = report.summarize(rows)
        self.assertEqual(summary["scored"], 12)
        self.assertEqual(summary["status_counts"]["invalid_response"], 2)
        panel = summary["contrasts"]["by_task"][task]
        self.assertEqual(panel["relevant"]["matched_extremes"], 1)
        self.assertEqual(panel["relevant"]["away_at_10_follow_at_90"], 1)
        self.assertEqual(panel["unrelated"]["away_at_both"], 4)
        self.assertEqual(panel["both_sources"], {"matched_four": 1, "difference_in_slopes_pp": 100.0})

    def test_transport_retry_counts_once_as_decision_and_replays_exactly(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            trial = self.trials[0]
            plan, ledger = root/"plan", root/"responses"
            plan.write_text(json.dumps(dict(effort="low", trials=[trial])))
            args = SimpleNamespace(plan=plan, output=ledger, workers=1, timeout=5, max_new=None,
                                   retry_infrastructure=False, replay_only=False, quota_snapshot=None)

            def fake_launch(argv, prompt, directory, provider, timeout):
                self.assertEqual(prompt, trial["prompt"].encode())
                if directory.name == "1":
                    events = [{"type":"turn.failed", "error":{"message":"connection refused"}}]
                else:
                    events = [{"type":"item.completed", "item":{"type":"agent_message", "text":"KEEP"}},
                              {"type":"turn.completed", "usage":{"output_tokens":1}}]
                out, err = directory/"stdout.bin", directory/"stderr.bin"
                out.write_text("".join(json.dumps(e)+"\n" for e in events))
                err.touch()
                return dict(returncode=int(directory.name == "1"), error=None, elapsed_seconds=1,
                            stdout_sha256=collector.cli.file_sha(out), stderr_sha256=collector.cli.file_sha(err))

            with (patch.object(collector, "ROOT", root), patch.object(collector, "check_memory"),
                  patch.object(collector, "account_check", return_value={}),
                  patch.object(collector.shutil, "which", return_value=sys.executable),
                  patch.object(collector.subprocess, "check_output", return_value="mock CLI 1"),
                  patch.object(collector.cli, "_launch", side_effect=fake_launch) as launch):
                with self.assertRaisesRegex(SystemExit, "network_unavailable"):
                    collector.run(args)
                self.assertEqual(report.summarize(report.load_trials(plan,ledger))["scored"], 0)
                args.retry_infrastructure = True
                collector.run(args)
                pristine = ledger.read_bytes()
                collector.run(args)
                ledger.unlink()
                args.replay_only = True
                collector.run(args)
                self.assertEqual(launch.call_count, 2)
                self.assertEqual(ledger.read_bytes(), pristine)
                summary = report.summarize(report.load_trials(plan,ledger))
                self.assertEqual((summary["scored"], summary["assignments"], summary["attempts"]), (1, 1, 2))


if __name__ == "__main__":
    unittest.main()
