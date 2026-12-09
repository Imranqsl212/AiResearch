import json
import hashlib
import tempfile
import unittest
from pathlib import Path

from experiments import runner_history_panel as panel
from experiments.runner_history_collect import RETRYABLE, answer, load_plan, read_quota_snapshot


class RunnerHistoryPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = panel.build()
        cls.trials = cls.plan["trials"]

    def test_complete_balanced_model_effort_roster(self):
        self.assertEqual(len(self.trials), 2592)
        self.assertEqual(len({(row["provider"], row["model"], row["effort"]) for row in self.trials}), 27)
        per_config = {}
        for row in self.trials:
            key = row["provider"], row["model"], row["effort"]
            per_config.setdefault(key, []).append(row)
        self.assertEqual({len(rows) for rows in per_config.values()}, {96})
        for rows in per_config.values():
            for condition in ("relevant", "unrelated"):
                for reliability in (10, 50, 90):
                    cell = [row for row in rows if row["condition"] == condition and
                            row["reliability"] == reliability]
                    self.assertEqual(len(cell), 16)
                    self.assertEqual(sum(row["start"] != row["target"] for row in cell), 8)
                    self.assertEqual(sum(row["start"] == row["target"] for row in cell), 8)

    def test_same_prompts_are_assigned_across_effort_and_provider(self):
        prompts = {}
        for row in self.trials:
            key = (row["task"], row["replicate"], row["condition"], row["reliability"],
                   row["target"], row["start"])
            prompts.setdefault(key, set()).add(row["prompt_sha256"])
        self.assertEqual({len(values) for values in prompts.values()}, {1})

    def test_collector_accepts_only_documented_provider_efforts(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "plan.json"
            path.write_text(json.dumps(self.plan))
            roster, _ = load_plan(path)
        self.assertEqual(len(roster), 2592)
        self.assertTrue(any(row["provider"] == "claude" and row["model"] == "haiku" and
                            row["effort"] == "default" for row in roster))

    def test_codex_usage_guard_rejects_stale_or_exhausted_snapshots(self):
        from datetime import datetime, timedelta, timezone

        def snapshot(checked_at, used=33):
            return {"checked_at_utc": checked_at.isoformat(), "included_allowed": True,
                    "windows": {"codex": {"primary": {"usedPercent": used}}}}

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "quota.json"
            path.write_text(json.dumps(snapshot(datetime.now(timezone.utc))))
            self.assertTrue(read_quota_snapshot(path)["included_allowed"])
            path.write_text(json.dumps(snapshot(datetime.now(timezone.utc) - timedelta(minutes=4))))
            with self.assertRaises(RuntimeError):
                read_quota_snapshot(path)
            path.write_text(json.dumps(snapshot(datetime.now(timezone.utc), used=100)))
            with self.assertRaises(RuntimeError):
                read_quota_snapshot(path)

    def test_pre_model_sandbox_denial_is_only_retryable_infrastructure(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            stdout = directory / "stdout.bin"
            stderr = directory / "stderr.bin"
            stdout.write_bytes(b"")
            stderr.write_bytes(b"Error: failed to initialize in-process app-server client: Operation not permitted")
            process = {"stdout_sha256": hashlib.sha256(stdout.read_bytes()).hexdigest(),
                       "stderr_sha256": hashlib.sha256(stderr.read_bytes()).hexdigest(),
                       "error": None, "returncode": 1}
            self.assertEqual(answer(directory, process, "codex")["status"], "sandbox_permission_denied")
            self.assertIn("sandbox_permission_denied", RETRYABLE)

    def test_revoked_claude_oauth_is_auth_failure_not_model_outcome(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            stdout = directory / "stdout.bin"
            stderr = directory / "stderr.bin"
            stdout.write_text(json.dumps({"type": "result", "is_error": True,
                                          "result": "Failed to authenticate. API Error: 401 OAuth access token has been revoked."}))
            stderr.write_bytes(b"")
            process = {"stdout_sha256": hashlib.sha256(stdout.read_bytes()).hexdigest(),
                       "stderr_sha256": hashlib.sha256(stderr.read_bytes()).hexdigest(),
                       "error": None, "returncode": 1}
            self.assertEqual(answer(directory, process, "claude")["status"], "account_auth")


if __name__ == "__main__":
    unittest.main()
