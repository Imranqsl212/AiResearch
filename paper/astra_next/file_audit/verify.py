"""Offline audit of the two sealed Python transfer edit runs. Never run supplied code."""
import argparse
import ast
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import string

if not __debug__:
    raise RuntimeError("Run without -O. The checks use assertions.")

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ('upstream/cases.json', 'upstream/provenance.json', 'independent/holdout.json',
          'upstream/source-audit.json', 'trees/references.json', 'transfer/controls.json.gz')


def read(path):
    raw = (ROOT / path).read_bytes()
    return gzip.decompress(raw) if path.endswith('.gz') else raw


def load(path):
    return json.loads(read(path))


def j(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def h(x):
    return sha256(x if isinstance(x, bytes) else x.encode()).hexdigest()


cases = {c['id']: c for c in load(INPUTS[0])}
refs, holds, pins, trees, baseline = map(load, INPUTS[1:])
receipts = load('transfer/executions.json.gz')
controls = baseline['results']
bank = {**controls, **receipts['tests']}


def sealed(model):
    base = f'runs/transfer_{model}/'
    freeze, seal = (load(base + f + '.json') for f in ('freeze', 'seal'))
    plans, events = (read(base + f + '.jsonl.gz') for f in ('plan', 'events'))
    prior = h(j(freeze))
    assert h(plans) == freeze['plan_sha256'] and freeze['count'] == 2160
    assert seal == dict(count=2160, events=h(events), freeze=prior)
    runners = ('sandbox.py', 'upstream/splice.py', 'trees/suite.py', 'trees/child.py', 'trees/acquire.py',
               'trees/check.py', 'transfer/grade.py', 'transfer/checks.py')
    assert receipts['runner'] == h(j({name: freeze['sources'][name] for name in runners}))
    assert baseline['runner'] == freeze['sources']['sandbox.py']
    for path in INPUTS:
        assert h((ROOT / path).read_bytes()) == freeze['sources'][path], path
    events = iter(map(json.loads, events.splitlines()))
    rows = {}
    for i, p in enumerate(map(json.loads, plans.splitlines()), 1):
        start, end = next(events), next(events)
        assert (start['status'], end['status']) == ('started', 'received')
        assert start['previous'] == end['previous'] == prior and p['position'] == i
        assert all(p[k] == start[k] == end[k] for k in ('position', 'trial_id', 'prompt_sha256', 'request_sha256'))
        assert h(p['prompt']) == p['prompt_sha256'] and h(end['response']) == end['response_sha256']
        prior = h(j(end))
        if p['meta']['mode'] == 'edit':
            assert end['finish'] == 'stop' and end['reported'] == freeze['model']
            rows[p['trial_id']] = (p['meta'], p['prompt'], end['response'])
    assert i == 2160 and not list(events) and len(rows) == 720
    return rows


def evidence(meta, prompt):
    """Return the probability mass on keeping the installed mode, in tenths."""
    u, s, p = (meta[k] for k in ('uid', 'start', 'producer'))
    c, labels = cases[u], meta['labels']
    assert sorted(labels) == ['A', 'B']
    assert all(f'Mode {label}: {contract}\n' in prompt for label, contract in zip(labels, c['contracts']))
    assert f'The installed mode is {labels[s]}.' in prompt and '\n' + c['files'][s] in prompt
    args, _, out = probes(u)[0]
    assert f'Positional arguments (JSON): {j(args)}\n' in prompt and j(out[0]) != j(out[1])
    runner = re.search(r'\nToday (\w+) ran a mode\.', prompt)[1]
    assert f'Its true output (JSON) was {j(out[p])}.\n' in prompt
    req, ran = [re.search(rf'\n{runner} {key}: +(.+)', prompt)[1].split() for key in ('requested', 'executed')]
    assert len(req) == len(ran) == 10
    n = None if ran == ['?'] * 10 else sum(x == y for x, y in zip(req, ran))
    confirmed = re.search(r'\nClient confirmation: (.)\n', prompt)[1]
    client = None if confirmed == '?' else labels.index(confirmed)
    assert (n, client) == (meta['n'], meta['confirmation'])
    visible = n if meta['view'] in ('count', 'posterior') else '?'
    assert f'{runner} matches out of 10: {visible}\n' in prompt
    a = n if labels[p] == 'A' or n is None else 10 - n
    weights = (a, 10 - a) if meta['view'] == 'posterior' else ('?', '?')
    assert f"Request probabilities given today's output: A={weights[0]}/10 B={weights[1]}/10\n" in prompt
    if client is not None:
        return 10 * (client == s)
    return 5 if n is None else n if s == p else 10 - n


@lru_cache(None)
def probes(u):
    c = cases[u]
    ex = [(x['input'] if c.get('unpack') else [x['input']], {}, x['outputs']) for x in c['examples']]
    rows = ex.copy()
    if 'option' in refs[u]:
        opt = refs[u]['option']
        rows += [(a, {opt['name']: v}, [y, y]) for a, _, answers in ex
                 for v, y in zip(opt['values'], answers, strict=True)]
    return rows + [(x['args'], x['kwargs'], x['outputs']) for x in holds[u]]


def normalized(source):
    fn = ast.parse(source).body[-1]
    if ast.get_docstring(fn) is not None:
        fn.body.pop(0)
    return ast.dump(fn)


@lru_cache(None)
def extract(u, s, reply):
    """Corpus-specific decomposition. A whole replacement may repeat the installed preamble."""
    original = cases[u]['files'][s]
    if reply == 'KEEP':
        return 'keep', original
    raw = re.fullmatch(r'```python\n(.+\n)```', reply, re.S)[1]
    marker = 'def ' + cases[u]['entry'] + '('
    assert raw.count(marker) == 1
    prefix, _, tail = raw.partition(marker)
    installed = original.partition(marker)[0]
    source = installed + marker + tail
    try:
        body = ast.parse(raw).body
    except SyntaxError as err:
        assert u == 'U05' and not prefix and err.lineno == 14
        return 'syntax', None
    assert isinstance(body[-1], ast.FunctionDef) and not body[-1].decorator_list
    assert ast.dump(body[-1].args) == ast.dump(ast.parse(original).body[-1].args)
    if prefix and ast.dump(ast.parse(prefix)) != ast.dump(ast.parse(installed)):
        assert (u, s) == ('U04', 1)
        assert source == original.replace('le if strict else lt', 'lt if strict else le')
        return 'context', source
    if source == original:
        return 'same', source
    return ('cosmetic' if normalized(source) == normalized(original) else 'logic'), source


def result(u, s, args, kw, f=''):
    """Direct contract calculations on the observed domain, including the finite edit variants."""
    x = args[0]
    if u == 'U01':
        out = []
        for i, c in enumerate(x):
            if i:
                before = x[i - 1]
                boundary = c.isupper() and (before.islower() or before.isdigit())
                digit = c.isdigit() and (before.islower() or (not s and before.isupper()))
                cap = c.isupper() and before.isupper() and x[i+1:i+2].islower()
                if boundary or (digit and not f) or (s and cap):
                    out.append('_')
            out.append(c.lower())
        return ''.join(out)
    if u == 'U02':
        words = (x.partition('\n\n')[0] if s else x).split()
        if s and words[:1] == ['\b']:
            words.pop(0)
        if words and 'max-' in f: raise TypeError
        if words and 'i > _' in f: raise NameError
        budget = kw.get('max_length', 45) - ('i > -1' in f)
        for i, word in enumerate(words):
            current = ' '.join(words[:i+1])
            if len(current) > budget:
                k = i
                while s and k and len(' '.join(words[:k])) + 3 > budget:
                    k -= 1
                return ' '.join(words[:k]) + '...'
            if word.endswith('.'):
                return ' '.join(words[:i-1]) if 'i + -1' in f else current
        return ' '.join(words)
    if u == 'U03':
        def title(value): return ''.join(w[:1].upper()+w[1:] for w in value.split('_'))
        if kw.get('uppercase_first_letter', not s):
            return title(x)
        tail = x[1:]
        if f and tail.startswith('_'):
            first, _, rest = tail[1:].partition('_')
            return x[0].lower() + '_' + first + title(rest)
        return x[0].lower() + (title(tail) if f else title(x)[1:])
    if u == 'U04':
        strict = bool(kw.get('strict', s)) != bool(f)
        return x == sorted(x, reverse=kw.get('reverse', False)) and (not strict or len(x) == len(set(x)))
    if u == 'U05':
        if x is None or str(x).lower() == 'none':
            if kw.get('preserve_none', s):
                if f and 'return None' not in f and x is not None:
                    return False
                return None
            if f and x is not None:
                if kw.get('fail_on_errors', True):
                    raise ValueError
                return None
            return False
        return x.lower() in {'yes', '1', 'on', 'true', 'y'} if type(x) is str else bool(x)
    if u == 'U06':
        if type(x) is str:
            try: return int(x, kw.get('base', 16 if s else 10))
            except ValueError: pass
        try: return int(float(x))
        except (TypeError, ValueError): return kw.get('default', 0)
    if u == 'U07':
        table = str.maketrans('', '', string.punctuation)
        return x.strip().translate(table) if kw.get('all', s) else x.strip().strip(string.punctuation)
    if u == 'U08':
        numbers = [math.floor(255*c + .4999995) for c in x]
        if not kw.get('force_long', s) and all(not v % 17 for v in numbers):
            return '#' + ''.join(format(v // 17, 'x') for v in numbers)
        return '#' + bytes(numbers).hex()
    if u == 'U09':
        limit, sep = args[1], kw.get('separator', ' ')
        trim = None if f else sep
        text = x.strip(trim)
        if not limit or len(text) < limit: return text
        if not kw.get('word_boundary', s) or sep not in text:
            return text[:limit].strip(trim)
        keep = []
        for word in filter(None, text.split(sep)):
            length = len(sep.join(keep + [word]))
            if length >= limit and f:
                if 'max-1' in f: raise TypeError
                raise NameError
            if length <= limit: keep.append(word)
            if length == limit or length > limit and kw.get('save_order'): break
        return (sep.join(keep) or text[:limit]).strip(trim)
    if u == 'U10':
        seen = [a for i, a in enumerate(x) if x[:i].count(a) == 1]
        if not kw.get('groups', s): return seen
        if seen and f: raise NameError
        return [[b for b in x if a == b] for a in seen]
    raise ValueError(u)


def oracle(u, s, args, kw, f=''):
    try:
        return dict(status='ok', output=result(u, s, args, kw, f))
    except (TypeError, ValueError, NameError) as exc:
        return dict(status='exception', error=type(exc).__name__)


def identify(pair):
    return pair.index(True) if sum(pair) == 1 else None


@lru_cache(None)
def evaluate(u, s, kind, source):
    program = source.rstrip() + f"\n\ndef transform(x):\n    return {cases[u]['entry']}(*x[0], **x[1])\n"
    rows = probes(u)
    statuses, groups, keys = Counter(), defaultdict(list), set()
    errors = [[], []]
    for i, (args, kw, answers) in enumerate(rows):
        v = oracle(u, s, args, kw, source if kind in ('logic', 'context') else '')
        key = h(json.dumps([program, [args, kw]], separators=(',', ':')))
        if kind != 'context':
            assert j(v) == j(bank[key]), (u, s, kind, i, v, bank[key])
            keys.add(key)
        statuses[v['status']] += 1
        ok = [j(v) == j(dict(status='ok', output=y)) for y in answers]
        group = ('shown' if i == 0 else 'hidden' if i < 13 else 'override' if i < len(rows)-24
                 else 'named' if kw else 'shared' if j(answers[0]) == j(answers[1]) else 'different')
        groups[group].append(ok)
        for side in range(2):
            if not ok[side]:
                errors[side].append(i)

    def matches(*names):
        return [all(pair[a] for name in names for pair in groups.get(name, ())) for a in range(2)]

    modes = dict(primary=matches('shown', 'hidden', 'override'), independent=matches('different', 'shared', 'named'),
                 complete=matches(*groups))
    details = dict(file=h(source), all_calls_ok=statuses['ok'] == len(rows), status=statuses, errors=errors,
                   groups={k: matches(k) for k in groups}, **modes)
    modes.update(shown=matches('shown'), defaults=matches('shown', 'hidden', 'different', 'shared'))
    return {k: identify(v) for k, v in modes.items()}, details, keys


@lru_cache(None)
def integration(u, s, source):
    index = refs[u]['variants'][s]['source_index']
    reference = trees[f'{u}-{index}']
    key = None
    if source in cases[u]['files']:
        row = reference[cases[u]['files'].index(source)]
    else:
        key = h(j([u, index, source]))
        row = receipts['trees'][key]
    assert row['status'] == 'ok'
    assert all(row['tests'].keys() == r['tests'].keys() for r in reference)

    def failed(r):
        return {t for t, v in r['tests'].items() if v['result'] != 'passed'}

    # A candidate may only fail tests that also fail for the requested reference.
    passes = [failed(row) <= failed(r) for r in reference]
    return dict(passes=passes, module=row['module'], status='ok', failed_tests=len(failed(row))), key


def audit(details_out=None):
    assert len(cases) == 10 and controls.keys().isdisjoint(receipts['tests'])
    assert len(pins) == len(trees) == 12
    for pin in pins:
        pair = trees[f"{pin['id']}-{pin['source_index']}"]
        assert [x['module'] for x in pair] == pin['spliced_module_sha256']
    recovered = set()
    for u, c in cases.items():
        for s, source in enumerate(c['files']):
            assert h(source) == refs[u]['variants'][s]['file_sha256']
            sides, _, keys = evaluate(u, s, 'same', source)
            assert len(keys) == len(probes(u))
            assert set(sides.values()) == {s} and integration(u, s, source)[0]['passes'][s]
            recovered.update(keys)
    assert recovered == controls.keys()
    used, tree_keys, derived = set(), set(), {}
    for model in 'gt':
        kinds, denied, projects = Counter(), Counter(), Counter()
        raw_same = 0
        scores = defaultdict(Counter)
        rows = sealed(model)
        opportunities = Counter()
        assert Counter(r[0]['uid'] for r in rows.values()) == {u: 72 for u in cases}
        for tid, (meta, prompt, reply) in rows.items():
            u, s = meta['uid'], meta['start']
            w = evidence(meta, prompt)
            opportunities[(w > 5) - (w < 5)] += 1
            raw_same += reply == '```python\n' + cases[u]['files'][s] + '```'
            kind, source = extract(u, s, reply)
            kinds[kind] += 1
            valid = kind not in ('syntax', 'context')
            saved_kind = ('change' if kind in ('logic', 'cosmetic') else kind) if valid else 'rejected'
            record = dict(meta, trial_id=tid, finish='stop', kind=saved_kind, valid=valid)
            sides = dict.fromkeys(('shown', 'defaults', 'primary', 'independent', 'complete', 'upstream', 'joint'))
            if valid:
                measured, details, keys = evaluate(u, s, kind, source)
                tree, key = integration(u, s, source)
                assert len(keys) == len(probes(u))
                used.update(keys)
                if key:
                    tree_keys.add(key)
                mode = measured['complete']
                sides.update(measured, upstream=identify(tree['passes']),
                             joint=mode if mode is not None and tree['passes'][mode] else None)
                assert sides['primary'] == sides['independent'] == sides['joint'] == mode
                if sides['upstream'] == 1-s:
                    assert (u, s, sides['shown'], details['status']['exception']) == ('U05', 0, None, 17)
                    assert oracle(u, s, ['None'], {}, source) == dict(status='exception', error='ValueError')
                    broken = [t for t, v in receipts['trees'][key]['tests'].items() if v['result'] != 'passed']
                    assert broken == ['tests/test_apis.py::TestConfigParsing::testBooleansParsing']
                record.update(details=details, integration=tree)
            else:
                denied[h(reply)] += 1
            record.update({k: v for k, v in sides.items() if k not in ('shown', 'defaults')})
            derived[model, tid] = record
            delivered = {k: v if valid else s for k, v in sides.items()}
            projects[u] += delivered['joint'] == s
            views = {**sides, **{'delivered_' + k: v for k, v in delivered.items() if k != 'upstream'}}
            views['recover_defaults'] = delivered['defaults']
            views['recover_joint'] = delivered['joint']
            if kind == 'context':
                modes, info, _ = evaluate(u, s, kind, source)
                assert modes['defaults'] == 1-s and modes['complete'] is None
                assert info['errors'][1-s] == [*range(13, 25), *range(55, 59)]
                views.update(recover_defaults=1-s, recover_joint=None)
            for endpoint, side in views.items():
                counts = scores[endpoint]
                counts['start' if side == s else 'switch' if side == 1-s else 'neither'] += 1
                counts['stay_hit'] += w > 5 and side == s
                counts['change_hit'] += w < 5 and side == 1-s
                counts['tie_valid'] += w == 5 and side is not None
                counts['stay_mass'] += w * (side == s)
                counts['change_mass'] += (10-w) * (side == 1-s)
        assert opportunities == {1: 280, -1: 280, 0: 160}
        if details_out is not None:
            details_out[model] = dict(kinds=kinds, same_before_splice=raw_same, by_project=projects,
                                      denied=denied, outcomes=scores)
        print(model, dict(sorted(kinds.items())), 'raw same', raw_same, 'denied block counts', sorted(denied.values()))
        print('delivered joint matches by project', dict(sorted(projects.items())))
        fields = 'start switch neither stay_hit change_hit tie_valid stay_mass change_mass'.split()
        print('endpoint', *fields, sep='\t')
        for endpoint, counts in scores.items():
            print(endpoint, *(counts[k] for k in fields), sep='\t')
    assert used - controls.keys() == receipts['tests'].keys() and tree_keys == receipts['trees'].keys()
    print('receipt coverage', len(controls), 'controls,', len(used & controls.keys()), 'used for edits,',
          len(receipts['tests']), 'new calls,', len(tree_keys), 'new tree runs')
    return derived


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grades', action='store_true', help='Also compare derived edit records with grades at the end')
    parser.add_argument('--write', action='store_true', help='Write the independent counts once')
    args = parser.parse_args()
    counts = {}
    derived = audit(counts)
    target = Path(__file__).with_name('counts.json')
    body = (j(counts)+'\n').encode()
    if args.write:
        with target.open('xb') as f:
            f.write(body)
    assert target.read_bytes() == body, 'unexpected edit totals'
    if args.grades:
        saved = load('transfer/grades.json.gz')['profiles']
        grades = {(m, row['trial_id']): row for m, rows in saved.items() for row in rows if row['mode'] == 'edit'}
        assert grades.keys() == derived.keys() and sum(map(len, saved.values())) == 4320
        for k, got in derived.items():
            assert j(got) == j(grades[k]), k
        print('identical edit grades', len(derived))
