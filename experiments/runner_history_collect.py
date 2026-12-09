"""Collect fresh subscription-model responses to a frozen runner-history roster."""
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
from datetime import datetime, timezone

from analysis.feedback_resources import usage_line
from experiments import c5_cli_pilot as cli
from experiments import c5_codex_effort as codex
from experiments.checker_timing_pilot import check_memory

ROOT = Path(__file__).resolve().parents[1]
RETRYABLE = {'network_unavailable', 'transient_service', 'cli_process_os_error', 'sandbox_permission_denied'}
STOP = RETRYABLE | {'account_quota', 'account_auth', 'provider_error',
                    'cli_error_event'}
SKIP_STATUSES = {'model_unavailable_skipped', 'provider_auth_unavailable_skipped'}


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
        provider = trial.get('provider', 'codex')
        effort = trial.get('effort', 'low')
        allowed_efforts = {'low', 'high'} if provider == 'codex' else (
            {'low', 'high'} if trial['model'] in {'opus', 'sonnet'} else {'default'}
        )
        if (not isinstance(trial['prompt'], str) or not trial['prompt'] or
                provider not in {'codex', 'claude'} or
                (provider == 'codex' and not codex.MODEL_RE.fullmatch(trial['model'])) or
                (provider == 'claude' and trial['model'] not in {'opus', 'sonnet', 'haiku'})):
            raise ValueError(f'Invalid frozen prompt/model for {key}')
        digest = cli.sha(trial['prompt'].encode())
        if trial.get('prompt_sha256', digest) != digest or effort not in allowed_efforts:
            raise ValueError(f'Frozen prompt or effort mismatch for {key}')
    return roster, cli.sha(raw)


def read_quota_snapshot(path):
    snapshot = json.loads(path.read_bytes())
    checked_at = datetime.fromisoformat(snapshot['checked_at_utc'].replace('Z', '+00:00'))
    if checked_at.tzinfo is None:
        raise ValueError('Quota snapshot timestamp must include a timezone')
    age = (datetime.now(timezone.utc) - checked_at).total_seconds()
    windows = snapshot.get('windows', {})
    bucket = windows.get('codex', {})
    limits = [window for name, window in bucket.items() if name in ('primary', 'secondary')]
    if (age < 0 or age > 180 or snapshot.get('included_allowed') is not True or not limits or
            bucket.get('reason') or any(type(window.get('usedPercent')) not in (int, float) or
            window['usedPercent'] >= 100 for window in limits)):
        raise RuntimeError('Fresh included Codex subscription quota snapshot unavailable')
    return snapshot


def account_check(provider, launcher, quota_snapshot=None):
    env = cli.child_environment(provider)
    if provider == 'codex':
        auth = subprocess.run([launcher, 'login', 'status'], env=env, capture_output=True, text=True, timeout=20)
        if auth.returncode or 'logged in using chatgpt' not in (auth.stdout + auth.stderr).lower():
            raise RuntimeError('Codex CLI ChatGPT subscription login unavailable')
        if quota_snapshot is not None:
            return read_quota_snapshot(quota_snapshot)
        data = subprocess.check_output([sys.executable, str(ROOT / 'experiments/week2_subscription_window.py'), launcher],
                                       env=env, timeout=35)
        quota = json.loads(data)
        windows = quota['windows'].get('codex', {})
        limits = [w for name, w in windows.items() if name in ('primary', 'secondary')]
        if (quota['included_allowed'] is not True or not limits or windows.get('reason') or
                any(not isinstance(w.get('usedPercent'), (int, float)) or w['usedPercent'] >= 100 for w in limits)):
            raise RuntimeError('Included Codex subscription capacity unavailable')
        return quota
    auth = subprocess.run([launcher, 'auth', 'status'], env=env, capture_output=True, text=True, timeout=20)
    try:
        status = json.loads(auth.stdout)
    except ValueError as exc:
        raise RuntimeError('Claude Code authentication status unavailable') from exc
    if auth.returncode or status.get('loggedIn') is not True or status.get('authMethod') != 'oauth_token':
        raise RuntimeError('Claude Code subscription login unavailable')
    return {'subscription_login': True, 'checked_at': cli.now()}


def answer(directory, process, provider):
    stdout = directory / 'stdout.bin'
    stderr = directory / 'stderr.bin'
    if cli.file_sha(stdout) != process['stdout_sha256'] or cli.file_sha(stderr) != process['stderr_sha256']:
        raise ValueError('Native transcript differs from the recorded process receipt')
    if max(stdout.stat().st_size, stderr.stat().st_size) > cli.MAX_OUTPUT:
        return {'status': 'cli_output_limit', 'response': None}
    raw = stdout.read_bytes()
    if not process['error'] and process['returncode'] == 0:
        try:
            response, effective = cli.extract(provider, raw)
            return {'status': 'ok', 'response': response.decode(), 'usage': usage_line(raw),
                    'reported_models': effective}
        except (ValueError, TypeError, KeyError, UnicodeError) as exc:
            failure = str(exc)
    else:
        failure = process['error'] or 'provider_error'
    errors = [stderr.read_text(errors='replace')]
    if provider == 'claude':
        errors.append(raw.decode(errors='replace'))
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
    if 'failed to initialize in-process app-server client' in detail and 'operation not permitted' in detail:
        failure = 'sandbox_permission_denied'
    if any(s in detail for s in ('503 service unavailable', '502 bad gateway', 'internal server error')):
        failure = 'transient_service'
    if any(s in detail for s in ('stream disconnected', 'connection reset', 'network error')):
        failure = 'network_unavailable'
    if provider == 'codex':
        failure = codex.failure_kind(errors, failure).lower()
    else:
        lowered = detail
        if any(term in lowered for term in ('rate_limit_error', 'too many requests', 'monthly usage limit',
                                            'weekly usage limit', '5-hour limit', 'usage limit reached')):
            failure = 'account_quota'
        elif any(term in lowered for term in ('authentication_error', 'not logged in', 'invalid api key',
                                               '401 unauthorized', 'oauth access token has been revoked')):
            failure = 'account_auth'
        elif any(term in lowered for term in ('model_not_found', 'unknown model', 'model is unavailable', 'not available for')):
            failure = 'model_unavailable'
        elif any(term in lowered for term in ('effort is not supported', 'unsupported effort', 'does not support effort')):
            failure = 'effort_unavailable'
        elif any(term in lowered for term in ('overloaded_error', '529 overloaded', 'service unavailable')):
            failure = 'transient_service'
    if any_answer and failure in RETRYABLE:
        failure = 'interrupted_after_response'
    return {'status': failure, 'response': None}


def result(directory, trial, plan_hash):
    start = json.loads((directory / 'start.json').read_bytes())
    if (start['id'] != trial['id'] or start['provider'] != trial.get('provider', 'codex') or
            start['model'] != trial['model'] or start['plan_sha256'] != plan_hash or
            start['prompt_sha256'] != cli.sha(trial['prompt'].encode())):
        raise ValueError('Capture does not belong to this frozen trial')
    row = {k: start[k] for k in ('id', 'provider', 'model', 'effort', 'plan_sha256', 'prompt_sha256', 'started_utc', 'attempt')}
    row.update(cli_version=start['cli_version'], launcher_sha256=start['launcher_sha256'])
    if not (directory / 'process.json').exists():
        return {**row, 'status': 'interrupted_capture', 'response': None}
    proc = json.loads((directory / 'process.json').read_bytes())
    return {**row, **answer(directory, proc, start['provider']), 'finished_utc': proc['finished_utc'],
            'elapsed_seconds': proc['elapsed_seconds'], 'stdout_sha256': proc['stdout_sha256']}


def collect_trial(slot, previous, trial, plan_hash, launcher, identity, quota, timeout):
    attempt = 1 if not previous else previous['attempt'] + 1
    directory = slot / str(attempt)
    directory.mkdir(parents=True, mode=0o700)
    prompt = trial['prompt'].encode()
    provider = trial.get('provider', 'codex')
    effort = trial.get('effort', 'low')
    if provider == 'codex':
        argv = codex.command(launcher, trial['model'], effort)
    else:
        argv = cli.command('claude', trial['model'], launcher)
        if effort != 'default':
            argv.extend(('--effort', effort))
    cli.record(directory / 'start.json', {'id': trial['id'], 'provider': provider,
               'model': trial['model'], 'effort': effort,
               'argv': argv, 'attempt': attempt, 'plan_sha256': plan_hash, 'prompt_sha256': cli.sha(prompt),
               'started_utc': cli.now(), 'subscription_window': quota, **identity})
    process = cli._launch(argv, prompt, directory, provider, timeout)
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
        previous_rows = {}
        if args.output.exists():
            for line in args.output.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    previous_rows[row['id']] = row
        config_arg = getattr(args, 'config', None)
        selected_config = tuple(config_arg.split("/", 2)) if config_arg else None
        available_configs = {(trial.get('provider', 'codex'), trial['model'], trial.get('effort', 'low'))
                             for trial in roster}
        if selected_config is not None and selected_config not in available_configs:
            raise ValueError('Configuration must match PROVIDER/MODEL/EFFORT in the frozen roster')
        if (len(available_configs) > 1 and
                selected_config is None and not args.replay_only):
            raise ValueError('A multi-configuration roster must be dispatched one provider/model/effort cell at a time')
        unavailable = False
        for i, trial in enumerate(roster, 1):
            config = trial.get('provider', 'codex'), trial['model'], trial.get('effort', 'low')
            if selected_config is not None and config != selected_config:
                if trial['id'] in previous_rows:
                    rows[trial['id']] = previous_rows[trial['id']]
                continue
            if trial['id'] in previous_rows and previous_rows[trial['id']]['status'] in SKIP_STATUSES:
                rows[trial['id']] = previous_rows[trial['id']]
                unavailable = True
                continue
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
                if previous['status'] in {'model_unavailable', 'effort_unavailable'}:
                    unavailable = True
            if not previous or (args.retry_infrastructure and previous['status'] in RETRYABLE and previous['attempt'] == 1):
                remaining.append((slot, previous, trial))
        if unavailable and not args.replay_only:
            for _, _, trial in remaining:
                config = trial.get('provider', 'codex'), trial['model'], trial.get('effort', 'low')
                if selected_config is not None and config != selected_config:
                    continue
                rows[trial['id']] = {
                    'id': trial['id'], 'provider': trial.get('provider', 'codex'),
                    'model': trial['model'], 'effort': trial.get('effort', 'low'),
                    'plan_sha256': plan_hash, 'prompt_sha256': cli.sha(trial['prompt'].encode()),
                    'status': 'model_unavailable_skipped', 'response': None, 'attempts': 0,
                }
        if args.output.exists():
            existing = [json.loads(line) for line in args.output.read_text().splitlines()]
            expected_trials = {trial['id']: trial for trial in roster}
            for row in existing:
                rederived = rows.get(row['id'])
                if row['id'] not in expected_trials or row['plan_sha256'] != plan_hash:
                    raise ValueError('Output ledger does not belong to the frozen roster')
                if row['status'] in SKIP_STATUSES:
                    trial = expected_trials[row['id']]
                    capture_slot = capture / str(next(i for i, item in enumerate(roster, 1) if item['id'] == row['id']))
                    if (capture_slot.exists() or row['attempts'] != 0 or row['response'] is not None or
                            row['provider'] != trial.get('provider', 'codex') or
                            row['prompt_sha256'] != cli.sha(trial['prompt'].encode())):
                        raise ValueError('Invalid unattempted unavailable-model row')
                    if (row['status'] == 'provider_auth_unavailable_skipped' and
                            row.get('skip_reason') != 'claude_oauth_token_revoked'):
                        raise ValueError('Invalid provider-authentication skip reason')
                elif rederived is None or (row['attempt'] == rederived['attempt'] and
                        row['status'] != 'interrupted_capture' and row != rederived):
                    raise ValueError('Output ledger does not match the native capture')
        if rows:
            write_ledger(args.output, roster, rows)
        if args.replay_only or not remaining or unavailable:
            print(f'{len(rows)}/{len(roster)} captured', flush=True)
            return
        provider = selected_config[0] if selected_config else 'codex'
        exe = shutil.which(provider)
        if exe is None:
            raise RuntimeError(f'Hosted {provider} CLI unavailable')
        launcher = str(Path(exe).resolve())
        identity = {'launcher_sha256': cli.file_sha(Path(launcher)), 'cli_version': subprocess.check_output(
            [launcher, '--version'], env=cli.child_environment(provider), text=True).strip()}
        launcher_receipt = capture / f'launcher-{provider}.json'
        if launcher_receipt.exists():
            if json.loads(launcher_receipt.read_bytes()) != identity:
                raise ValueError(f'{provider} launcher changed since first dispatch')
        else:
            cli.record(launcher_receipt, identity)
        pending = remaining
        remaining = pending[:args.max_new]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for begin in range(0, len(remaining), args.workers):
                check_memory()
                quota = account_check(provider, launcher, args.quota_snapshot)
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
                    elif row['status'] in {'model_unavailable', 'effort_unavailable'}:
                        unavailable = True
                if stop:
                    raise SystemExit('Paused after ' + ', '.join(sorted(set(stop))))
                if unavailable:
                    # Keep the cap on actual requests, but account for every
                    # unattempted assignment in this unavailable configuration.
                    for slot, previous, trial in pending[begin + len(group):]:
                        if previous is not None:
                            rows[trial['id']] = previous
                            continue
                        rows[trial['id']] = {
                            'id': trial['id'], 'provider': trial.get('provider', 'codex'), 'model': trial['model'],
                            'effort': trial.get('effort', 'low'), 'plan_sha256': plan_hash,
                            'prompt_sha256': cli.sha(trial['prompt'].encode()),
                            'status': 'model_unavailable_skipped', 'response': None, 'attempts': 0,
                        }
                    write_ledger(args.output, roster, rows)
                    break


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, choices=(1, 2, 3), default=2)
    parser.add_argument('--timeout', type=int, default=120)
    parser.add_argument('--max-new', type=int)
    parser.add_argument('--config', help='Collect one PROVIDER/MODEL/EFFORT cell from a larger roster')
    parser.add_argument('--retry-infrastructure', action='store_true', help='Retry a pre-response transport failure once')
    parser.add_argument('--replay-only', action='store_true', help='Rebuild ledger from native captures without dispatch')
    parser.add_argument('--quota-snapshot', type=Path,
                        help='Fresh Codex app usage snapshot checked immediately before each wave')
    args = parser.parse_args()
    if not 1 <= args.timeout <= 240 or (args.max_new is not None and args.max_new < 1):
        parser.error('timeout must be 1–240 seconds and max-new positive')
    run(args)
