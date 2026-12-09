"""Collect the targeted v2 panel in guarded three-call waves."""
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
    configs = list(dict.fromkeys((row["provider"], row["model"], row["effort"]) for row in roster))
    if len(roster) != 3072 or len(configs) != 4:
        raise ValueError("Unexpected v2 panel size")
    for index, key in enumerate(configs, 1):
        while True:
            if args.stop_file.exists():
                print("Paused by external quota supervisor.", flush=True)
                return
            old = [json.loads(line) for line in args.output.read_text().splitlines() if line.strip()] if args.output.exists() else []
            before_state = {row["id"]: (row.get("status"), row.get("attempt", 0)) for row in old
                            if (row.get("provider"), row.get("model"), row.get("effort")) == key}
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
            if len(own) >= 768:
                counts = {status: sum(row["status"] == status for row in own)
                          for status in sorted({row["status"] for row in own})}
                print(f"Configuration {index}/{len(configs)} {key}: {counts}", flush=True)
                break
            after_state = {row["id"]: (row.get("status"), row.get("attempt", 0)) for row in own}
            if after_state == before_state:
                raise RuntimeError(f"No ledger progress for {key}; refusing to loop or resend completed trials")
    print(f"Dispatch complete: {len(configs)} configurations, {len(roster)} assignments.", flush=True)


if __name__ == "__main__":
    main()
