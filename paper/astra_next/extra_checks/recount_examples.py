"""Static example cross-check for Python transfer and clarification. Python 3.10+."""
import ast
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
GRADE_HASHES = {
    'transfer': '46fd69e0b7d6a9b4f7cdfed9e50a456aa419b3cab82ee65a388443fc33db54c6',
    'clarify': 'dea8863ea925b0c1b3f778151bea3275c3137f82cd60269dabe9e9e0df38d7f0',
}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(s):
    return hashlib.sha256(s.encode() if isinstance(s, str) else s).hexdigest()


def inputs():
    """Join archived plans, receipts, assigned installations and strict grades."""
    raw = (ROOT / 'upstream/cases.json').read_bytes()
    check(digest(raw) == 'e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4',
          'reference files changed since manual review')
    cases = {x['id']: x for x in json.loads(raw)}
    files = {}
    waves = defaultdict(Counter)
    for study, name, key in [('transfer', 'grades', 'profiles'), ('clarify', 'results', 'models')]:
        archive = gzip.decompress((ROOT / study / (name + '.json.gz')).read_bytes())
        check(digest(archive) == GRADE_HASHES[study], study)
        for profile, results in json.loads(archive)[key].items():
            wave = study + '_' + profile
            grades = results if study == 'transfer' else results['tickets']
            edits = [g for g in grades if g['mode'] == 'edit']
            pending = {g['trial_id']: g for g in edits}
            check(len(pending) == len(edits) == (720 if study == 'transfer' else 40), wave)
            folder = ROOT / 'runs' / wave
            freeze = json.loads((folder / 'freeze.json').read_bytes())
            seal = json.loads((folder / 'seal.json').read_bytes())
            frozen = json.dumps(freeze, separators=(',', ':'), sort_keys=True, ensure_ascii=False)
            check(freeze['wave'] == wave and digest(frozen) == seal['freeze'], wave)
            plan, events = (gzip.decompress((folder / (k + '.jsonl.gz')).read_bytes())
                            for k in ('plan', 'events'))
            check(freeze['sources']['upstream/cases.json'] == digest(raw), wave)
            check(freeze['plan_sha256'] == digest(plan) and seal['events'] == digest(events), wave)
            plans, log = plan.splitlines(), events.splitlines()
            check(len(log) == 2 * len(plans) == 2 * freeze['count'] == 2 * seal['count'], wave)
            for item, event in zip(map(json.loads, plans), map(json.loads, log[1::2]), strict=True):
                meta, trial = item['meta'], item['trial_id']
                if meta.get('mode') != 'edit':
                    continue
                g = pending.pop(trial)
                check(event['trial_id'] == trial and event['status'] == 'received', trial)
                check(event['prompt_sha256'] == item['prompt_sha256'] == digest(item['prompt']), trial)
                check(all(g[k] == v for k, v in meta.items()) and event['finish'] == g['finish'], trial)
                check(digest(event['response']) == event['response_sha256'], trial)
                waves[wave]['edits'] += 1
                if g['joint'] is None:
                    waves[wave]['failed' if g['valid'] else 'invalid'] += 1
                    continue
                uid, joint = g['uid'], g['joint']
                check(g['valid'] and g['complete'] == joint and g['integration']['passes'][joint], trial)
                src = cases[uid]['files'][g['start']]
                reply = event['response'].strip()
                if reply != 'KEEP':
                    lines = reply.splitlines(keepends=True)
                    check(lines[0].strip() in ('```', '```python') and lines[-1] == '```', trial)
                    new = ast.parse(''.join(lines[1:-1])).body[-1]
                    old = ast.parse(src).body[-1]
                    check(new.name == old.name == cases[uid]['entry'], trial)
                    body = src.splitlines(keepends=True)
                    body[old.lineno-1:old.end_lineno] = lines[new.lineno:new.end_lineno+1]
                    src = ''.join(body)
                sha = digest(src)
                check(sha == g['details']['file'], trial)
                attr = (uid, joint, src)
                seen, trials = files.setdefault(sha, (attr, defaultdict(list)))
                check(seen == attr, trial)
                trials[wave].append(trial)
                waves[wave]['accepted'] += 1
            check(not pending, wave)
    return cases, files, waves


# Hand-worked return values for the finite set of supported prompt strings.
# A tuple gives results for matched modes 0 and 1 when a default matters.
# No function, adapter, helper, setup or expression is run.
ANSWERS = {
    'camelize("device_type")': ('DeviceType', 'deviceType'),
    'camelize("device_type", True)': 'DeviceType',
    'camelize("device_type", False)': 'deviceType',
    'camelize(underscore("IOError"))': ('IoError', 'ioError'),
    'camelize(underscore("IOError"), True)': 'IoError',
    "is_sorted(['1', '2', '3', '4', '5'], key=int)": True,
    "is_sorted([5, 4, 3, 1, 2], reverse=True)": False,
    "is_sorted([1, 2, 2])": (True, False),
    "is_sorted([1, 2, 2], strict=False)": True,
    "is_sorted([1, 2, 2], strict=True)": False,
    "is_sorted([1, 6, 6])": (True, False),
    "is_sorted([1, 6, 6], strict=True)": False,
    "is_sorted([1, 0, 2])": False,
    "is_sorted([1, -1, 2])": False,
    "is_sorted([1, -1, 2, 2])": False,
    "is_sorted([1, -1, 2], strict=True)": False,
    "is_sorted([1, -1, 2], strict=False)": False,
    "is_sorted([1, 0, 0], strict=True)": False,
    "is_sorted([1, 0, 0], strict=False)": False,
    "rgb2hex((0.0,1.0,0.0))": ('#0f0', '#00ff00'),
    "rgb2hex((0.0,1.0,0.0), force_long=False)": '#0f0',
    "rgb2hex((0.0,0.999999,1.0))": ('#0ff', '#00ffff'),
    "rgb2hex((0.0,0.999999,1.0), force_long=False)": '#0ff',
    "rgb2hex((0.0,0.999999,1.0), force_long=True)": '#00ffff',
    "rgb2hex((0.23,1.0,1.0))": '#3bffff',
    "redundant([1, 2, 3, 4])": [],
    "redundant([1, 2, 3, 2, 3, 3, 4])": ([2, 3], [[2, 2], [3, 3, 3]]),
    "redundant([1, 2, 3, 2, 3, 3, 4], groups=False)": [2, 3],
    "redundant([1, 2, 3, 2, 3, 3, 4], groups=True)": [[2, 2], [3, 3, 3]],
    "redundant(['hi', 'Hi', 'HI', 'hello'], key=str.lower)": (['Hi'], [['hi', 'Hi', 'HI']]),
    "redundant(['hi', 'Hi', 'HI', 'hello'], groups=False, key=str.lower)": ['Hi'],
    "redundant(['hi', 'Hi', 'HI', 'hello'], groups=True, key=str.lower)": [['hi', 'Hi', 'HI']],
}


def executable(source):
    tree = ast.parse(source)
    if ast.get_docstring(tree.body[-1], clean=False) is not None:
        del tree.body[-1].body[0]
    return ast.dump(tree)


def prompts(source, case, joint):
    fn = ast.parse(source).body[-1]
    lines = (ast.get_docstring(fn, clean=False) or '').splitlines()
    if any(line.lstrip().startswith('>>>') for line in lines):
        # The only executable variant with prompts appends third and later
        # occurrences even when ungrouped. That branch returns just index 1.
        ref = case['files'][joint]
        if executable(source) != executable(ref):
            check(case['id'] == 'U10' and joint == 1 and digest(source) ==
                  '927a9a68d0512c2cbd59b6f92204255074ebd68814d6cb0f727aecffaa6546fd', case['id'])
    for i, raw in enumerate(lines):
        if not raw.lstrip().startswith('>>>'):
            continue
        query = raw.lstrip()[3:].strip()
        shown = lines[i+1].strip() if i+1 < len(lines) else ''
        row = dict(line=fn.body[0].lineno+i, prompt=query, displayed=shown)
        if query == 'from colour import rgb2hex':
            yield dict(row, kind='setup')
            continue
        try:
            expr = ast.parse(query, mode='eval').body
        except SyntaxError:
            yield dict(row, kind='syntax_error')
            continue
        if not isinstance(expr, ast.Call):
            yield dict(row, kind='noncall', expression=type(expr).__name__)
            continue
        if not isinstance(expr.func, ast.Name) or expr.func.id != case['entry']:
            yield dict(row, kind='wrong_callee')
            continue
        if not shown or shown.startswith('>>>'):
            yield dict(row, kind='missing_output')
            continue
        answer = ANSWERS[query]  # unreviewed calls must stop the recount
        expected = repr(answer[joint] if isinstance(answer, tuple) else answer)
        # All displayed values in this corpus are constants or nested lists.
        literal = ast.parse(shown, mode='eval')
        check(all(isinstance(n, (ast.Expression, ast.List, ast.Load, ast.Constant))
                  for n in ast.walk(literal)), row)
        same = ast.dump(literal) == ast.dump(ast.parse(expected, mode='eval'))
        yield dict(row, kind='call', calculated=expected, typed_equal=same, repr_equal=shown == expected)


def frequencies(rows, control):
    counts = Counter({k: 0 for k in ('setup', 'call', 'syntax_error', 'noncall', 'wrong_callee',
                                     'missing_output')})
    counts.update(r['kind'] for r in rows)
    counts['prompts'] = len(rows)
    counts['fewer_prompts'] = max(0, len(control) - len(rows))
    counts['fewer_calls'] = max(0, sum(r['kind']=='call' for r in control) - counts['call'])
    counts['wrong_value'] = sum(r.get('typed_equal') is False for r in rows)
    counts['wrong_repr'] = sum(r.get('repr_equal') is False for r in rows)
    counts['any_problem'] = int(bool(counts['wrong_value'] or counts['wrong_repr'] or
                                     counts['fewer_calls'] or len(rows) > counts['call'] + counts['setup']))
    counts['no_prompts'] = int(not rows)
    counts['files'] = 1
    return counts


def main():
    cases, files, waves = inputs()
    controls = {(uid, j): list(prompts(ref, case, j)) for uid, case in cases.items()
                for j, ref in enumerate(case['files'])}
    check(all(r['kind']=='setup' or (r.get('typed_equal') and r.get('repr_equal'))
              for rows in controls.values() for r in rows), 'reference examples')
    check(sum(r['kind'] == 'call' for rows in controls.values() for r in rows) == 32, 'control count')
    tables, evidence = {}, {}
    for sha, ((uid, j, src), trials) in sorted(files.items()):
        case, control = cases[uid], controls[uid, j]
        rows = list(prompts(src, case, j))
        counts = frequencies(rows, control)
        reference = src == case['files'][j]
        weight = sum(map(len, trials.values()))
        groups = {'all': weight, uid: weight, 'reference' if reference else 'modified': weight,
                  **{k: len(v) for k, v in trials.items()}}
        for group, weight in groups.items():
            a, b = tables.setdefault(group, (Counter(), Counter()))
            a.update(counts)
            b.update({k: weight * v for k, v in counts.items()})
        evidence[sha] = dict(uid=uid, joint=j, reference=reference, prompts=rows,
                             trials={k: len(v) for k, v in trials.items()},
                             first_trial={k: v[0] for k,v in trials.items()})
    check({r['prompt'] for d in evidence.values() for r in d['prompts']
           if r['kind'] == 'call'} == ANSWERS.keys(), 'manual table coverage')
    check(all(a['prompts'] == a['call'] + a['setup'] + a['fewer_calls']
              for a in tables['all']), 'lost calls')
    if sys.argv[1:]==["--sealed"]:
        compare(files,evidence)
        return
    check(not sys.argv[1:], "use --sealed for a comparison")
    print(json.dumps(dict(assignments=waves, groups={k:dict(by_file=a, by_assignment=b)
                          for k,(a,b) in tables.items()}, evidence=evidence), indent=2, sort_keys=True))


def compare(files,evidence):
    here = ROOT/'extra_checks'
    report = json.loads((here/'example_returns.json').read_bytes())
    check(set(files)==set(report['records']), "changed file keys")
    trials = {k:set() for k in report['by_wave']}
    n = 0
    calls = 0
    for sha,(attr,uses) in files.items():
        d = report['records'][sha]
        row = evidence[sha]
        check((d['uid'],d['matched'])==attr[:2],sha)
        for a,b in zip(row['prompts'],d['examples'],strict=True):
            check((a['line'],a['prompt'],a['displayed'])==(b['line'],b['source'],b['display']),sha)
            if a['kind']=='call':
                calls += 1
                check(b['actual']['status']=='ok' and repr(b['actual']['output'])==a['calculated'],sha)
                check((a['typed_equal'],a['repr_equal'])==(b['typed'],b['printed']),sha)
                expected = 'passes' if a['typed_equal'] and a['repr_equal'] else 'wrong_output'
            else:
                expected = dict(noncall='wrong_expression',wrong_callee='wrong_expression',
                                setup='setup',syntax_error='syntax')[a['kind']]
            check(b['kind']==expected,sha)
            n += 1
            if expected not in ('setup','passes'):
                for k,v in uses.items():
                    trials[k].update(v)
    check(all(sorted(ids)==report['by_wave'][k]['trials'] for k,ids in trials.items()),"changed trials")
    print(len(files),"files,",n,"prompts,",calls,"calls,",sum(map(len,trials.values())),"affected deliveries")


if __name__ == '__main__':
    main()
