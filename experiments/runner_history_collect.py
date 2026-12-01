"""Collect fresh subscription Codex responses to a frozen runner-history roster."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from analysis.feedback_resources import usage_line
from experiments import c5_cli_pilot as cli
from experiments import c5_codex_effort as codex
from experiments.checker_timing_pilot import check_memory

ROOT = Path(__file__).resolve().parents[1]
RETRYABLE = {'network_unavailable', 'transient_service', 'cli_process_os_error'}
STOP = RETRYABLE | {'account_quota', 'account_auth', 'model_unavailable', 'effort_unavailable', 'provider_error',
                    'cli_error_event'}


def load_plan(path):
    raw = path.read_bytes()
    plan = json.loads(raw)
    roster = plan['trials']
    if not isinstance(roster, list) or not roster:
        raise ValueError('Expected a nonempty frozen trials list')
    seen = set()
    for trial in roster:
        key = trial['id']
        if not isinstance(key, str) or not key or key in seen:
            raise ValueError('Duplicate or missing trial ID')
        seen.add(key)
        if not isinstance(trial['prompt'], str) or not trial['prompt'] or not codex.MODEL_RE.fullmatch(trial['model']):
            raise ValueError(f'Invalid frozen prompt/model for {key}')
        digest = cli.sha(trial['prompt'].encode())
        if trial.get('prompt_sha256', digest) != digest or trial.get('effort', 'low') != 'low':
            raise ValueError(f'Frozen prompt or effort mismatch for {key}')
    return roster, cli.sha(raw)


def account_check(launcher):
    env = cli.child_environment('codex')
    auth = subprocess.run([launcher, 'login', 'status'], env=env, capture_output=True, text=True, timeout=20)
    if auth.returncode or 'logged in using chatgpt' not in (auth.stdout + auth.stderr).lower():
        raise RuntimeError('Codex CLI ChatGPT subscription login unavailable')
    data = subprocess.check_output([sys.executable, str(ROOT / 'experiments/week2_subscription_window.py'), launcher],
                                   env=env, timeout=35)
    quota = json.loads(data)
    windows = quota['windows'].get('codex', {})
    limits = [w for name, w in windows.items() if name in ('primary', 'secondary')]
    if (quota['included_allowed'] is not True or not limits or windows.get('reason') or
            any(not isinstance(w.get('usedPercent'), (int, float)) or w['usedPercent'] >= 100 for w in limits)):
        raise RuntimeError('Included Codex subscription capacity unavailable')
    return quota


def answer(directory, process):
    stdout = directory / 'stdout.bin'
    stderr = directory / 'stderr.bin'
    if cli.file_sha(stdout) != process['stdout_sha256'] or cli.file_sha(stderr) != process['stderr_sha256']:
        raise ValueError('Native transcript differs from the recorded process receipt')
    if max(stdout.stat().st_size, stderr.stat().st_size) > cli.MAX_OUTPUT:
        return {'status': 'cli_output_limit', 'response': None}
    raw = stdout.read_bytes()
    if not process['error'] and process['returncode'] == 0:
        try:
            response, effective = cli.extract('codex', raw)
            return {'status': 'ok', 'response': response.decode(), 'usage': usage_line(raw),
                    'reported_models': effective}
        except (ValueError, TypeError, KeyError, UnicodeError) as exc:
            failure = str(exc)
    else:
        failure = process['error'] or 'provider_error'
    errors = [stderr.read_text(errors='replace')]
    any_answer = False
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(event, dict):
            continue
        if event.get('type') in ('turn.failed', 'error'):
            errors.append(json.dumps(event))
        item = event.get('item') or {}
        if isinstance(item, dict) and item.get('type') == 'agent_message':
            any_answer = True
    detail = ' '.join(errors).lower()
    if any(s in detail for s in ('503 service unavailable', '502 bad gateway', 'internal server error')):
        failure = 'transient_service'
    if any(s in detail for s in ('stream disconnected', 'connection reset', 'network error')):
        failure = 'network_unavailable'
    failure = codex.failure_kind(errors, failure).lower()
    if any_answer and failure in RETRYABLE:
        failure = 'interrupted_after_response'
    return {'status': failure, 'response': None}


def result(directory, trial, plan_hash):
    start = json.loads((directory / 'start.json').read_bytes())
    if (start['id'] != trial['id'] or start['model'] != trial['model'] or start['plan_sha256'] != plan_hash or
            start['prompt_sha256'] != cli.sha(trial['prompt'].encode())):
        raise ValueError('Capture does not belong to this frozen trial')
    row = {k: start[k] for k in ('id', 'model', 'effort', 'plan_sha256', 'prompt_sha256', 'started_utc', 'attempt')}
    row.update(cli_version=start['cli_version'], launcher_sha256=start['launcher_sha256'])
    if not (directory / 'process.json').exists():
        return {**row, 'status': 'interrupted_capture', 'response': None}
    proc = json.loads((directory / 'process.json').read_bytes())
    return {**row, **answer(directory, proc), 'finished_utc': proc['finished_utc'],
            'elapsed_seconds': proc['elapsed_seconds'], 'stdout_sha256': proc['stdout_sha256']}


def collect_trial(slot, previous, trial, plan_hash, launcher, identity, quota, timeout):
    attempt = 1 if not previous else previous['attempt'] + 1
    directory = slot / str(attempt)
    directory.mkdir(parents=True, mode=0o700)
    prompt = trial['prompt'].encode()
    argv = codex.command(launcher, trial['model'], 'low')
    cli.record(directory / 'start.json', {'id': trial['id'], 'model': trial['model'], 'effort': 'low',
               'argv': argv, 'attempt': attempt, 'plan_sha256': plan_hash, 'prompt_sha256': cli.sha(prompt),
               'started_utc': cli.now(), 'subscription_window': quota, **identity})
    process = cli._launch(argv, prompt, directory, 'codex', timeout)
    cli.record(directory / 'process.json', {**process, 'finished_utc': cli.now()})
    return result(directory, trial, plan_hash)


def write_ledger(path, roster, rows):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as stream:
        for trial in roster:
            if trial['id'] in rows:
                stream.write(json.dumps(rows[trial['id']], ensure_ascii=False, sort_keys=True) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(stream.name, path)


def run(args):
    roster, plan_hash = load_plan(args.plan)
    capture = ROOT / '.local_private' / 'runner_history' / plan_hash
    capture.mkdir(mode=0o700, parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with (capture / '.lock').open('a+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rows, remaining = {}, []
        for i, trial in enumerate(roster, 1):
            slot = capture / str(i)
            attempts = sorted(slot.iterdir(), key=lambda p: int(p.name)) if slot.is_dir() else []
            if [p.name for p in attempts] != [str(n + 1) for n in range(len(attempts))]:
                raise ValueError('Noncontiguous capture attempts')
            previous = None
            for path in attempts:
                if previous and previous['status'] not in RETRYABLE:
                    raise ValueError('A completed or ineligible slot was retried')
                if not (path / 'start.json').exists() and not any(path.iterdir()):
                    # The process cannot launch until its start receipt exists.
                    path.rmdir()
                    continue
                previous = result(path, trial, plan_hash)
            if previous:
                rows[trial['id']] = previous
            if not previous or (args.retry_infrastructure and previous['status'] in RETRYABLE and previous['attempt'] == 1):
                remaining.append((slot, previous, trial))
        if args.output.exists():
            existing = [json.loads(line) for line in args.output.read_text().splitlines()]
            for row in existing:
                rederived = rows.get(row['id'])
                if rederived is None or row['plan_sha256'] != plan_hash or (row['attempt'] == rederived['attempt'] and
                        row['status'] != 'interrupted_capture' and row != rederived):
                    raise ValueError('Output ledger does not match the native capture')
        if rows:
            write_ledger(args.output, roster, rows)
        if args.replay_only or not remaining:
            print(f'{len(rows)}/{len(roster)} captured', flush=True)
            return
        exe = shutil.which('codex')
        if exe is None:
            raise RuntimeError('Hosted Codex CLI unavailable')
        launcher = str(Path(exe).resolve())
        identity = {'launcher_sha256': cli.file_sha(Path(launcher)), 'cli_version': subprocess.check_output(
            [launcher, '--version'], env=cli.child_environment('codex'), text=True).strip()}
        if (capture / 'launcher.json').exists():
            if json.loads((capture / 'launcher.json').read_bytes()) != identity:
                raise ValueError('Codex launcher changed since first dispatch')
        else:
            cli.record(capture / 'launcher.json', identity)
        remaining = remaining[:args.max_new]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for begin in range(0, len(remaining), args.workers):
                check_memory()
                quota = account_check(launcher)
                group = remaining[begin:begin + args.workers]
                jobs = [pool.submit(collect_trial, slot, previous, trial, plan_hash, launcher, identity, quota,
                                    args.timeout) for slot, previous, trial in group]
                stop = []
                for job in as_completed(jobs):
                    row = job.result()
                    rows[row['id']] = row
                    write_ledger(args.output, roster, rows)
                    print(f"{len(rows)}/{len(roster)} {row['id']} {row['status']}", flush=True)
                    if row['status'] in STOP:
                        stop.append(row['status'])
                if stop:
                    raise SystemExit('Paused after ' + ', '.join(sorted(set(stop))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=(1, 2, 3), default=2)
    parser.add_argument('--timeout', type=int, default=120)
    parser.add_argument('--max-new', type=int)
    parser.add_argument('--retry-infrastructure', action='store_true', help='Retry a pre-response transport failure once')
    parser.add_argument('--replay-only', action='store_true', help='Rebuild ledger from native captures without dispatch')
    args = parser.parse_args()
    if not 1 <= args.timeout <= 240 or (args.max_new is not None and args.max_new < 1):
        parser.error('timeout must be 1–240 seconds and max-new positive')
    run(args)
