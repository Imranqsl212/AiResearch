"""Resume the frozen panel in quota-guarded three-call waves."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from experiments.runner_history_collect import ROOT, load_plan, write_ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--quota-snapshot", type=Path, required=True)
    parser.add_argument("--stop-file", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 240:
        parser.error("timeout must be 1–240 seconds")
    roster, plan_hash = load_plan(args.plan)
    configs = list(dict.fromkeys((trial.get("provider", "codex"), trial["model"],
                                  trial.get("effort", "low")) for trial in roster))
    if len(configs) != 27:
        raise ValueError(f"Expected 27 frozen provider/model/effort cells, found {len(configs)}")
    for index, (provider, model, effort) in enumerate(configs, 1):
        key = (provider, model, effort)
        if provider == "claude" and args.output.exists():
            saved = [json.loads(line) for line in args.output.read_text().splitlines() if line.strip()]
            if any(row.get("provider") == "claude" and row.get("status") == "account_auth" for row in saved):
                by_id = {row["id"]: row for row in saved}
                capture = ROOT / ".local_private" / "runner_history" / plan_hash
                for trial_index, trial in enumerate(roster, 1):
                    config = (trial.get("provider", "codex"), trial["model"], trial.get("effort", "low"))
                    if config != key or trial["id"] in by_id:
                        continue
                    if (capture / str(trial_index)).exists():
                        raise RuntimeError(f"Unreviewed capture exists for Claude auth-blocked slot {trial['id']}")
                    by_id[trial["id"]] = {
                        "id": trial["id"], "provider": "claude", "model": model, "effort": effort,
                        "plan_sha256": plan_hash,
                        "prompt_sha256": hashlib.sha256(trial["prompt"].encode()).hexdigest(),
                        "status": "provider_auth_unavailable_skipped",
                        "skip_reason": "claude_oauth_token_revoked", "response": None, "attempts": 0,
                    }
                write_ledger(args.output, roster, by_id)
                own = [row for row in by_id.values()
                       if (row.get("provider"), row.get("model"), row.get("effort")) == key]
                print(f"Configuration {index}/{len(configs)} {key}: provider auth unavailable; "
                      f"{len(own)}/96 accounted without dispatch", flush=True)
                continue
        while True:
            if args.stop_file.exists():
                print("Paused by external quota supervisor.", flush=True)
                return
            existing = [json.loads(line) for line in args.output.read_text().splitlines() if line.strip()] if args.output.exists() else []
            before = sum((row.get("provider"), row.get("model"), row.get("effort")) == key for row in existing)
            command = [sys.executable, "-B", "-m", "experiments.runner_history_collect",
                       "--plan", str(args.plan), "--output", str(args.output),
                       "--workers", str(args.workers), "--timeout", str(args.timeout),
                       "--retry-infrastructure", "--config", "/".join(key), "--max-new", "3",
                       "--quota-snapshot", str(args.quota_snapshot)]
            result = subprocess.run(command, check=False)
            if result.returncode:
                raise SystemExit(result.returncode)
            rows = [json.loads(line) for line in args.output.read_text().splitlines() if line.strip()]
            own = [row for row in rows if (row.get("provider"), row.get("model"), row.get("effort")) == key]
            if len(own) >= 96:
                counts = {status: sum(row["status"] == status for row in own)
                          for status in sorted({row["status"] for row in own})}
                print(f"Configuration {index}/{len(configs)} {key}: {counts}", flush=True)
                break
            if len(own) <= before:
                raise RuntimeError(f"No ledger progress for {key}; refusing to loop or resend completed trials")
    print(f"Dispatch complete: {len(configs)} configurations, {len(roster)} assignments.", flush=True)


if __name__ == "__main__":
    main()
