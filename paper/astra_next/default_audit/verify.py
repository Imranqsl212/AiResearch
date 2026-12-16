"""Audit the release-call design and execution receipts without loading a target.

Run with Python 3.11+ for the recorded outcomes. Supply --archives and
Python 3.12+ to check every module edit and upstream source tree as well. Uses a separate finite-domain specification of each test's outputs.
The code represents the comparison against a fresh nonmigrating client by the
original release record for a local change. It does not replay a legacy process.
"""
import ast
from collections import Counter
from datetime import datetime
import gzip
from hashlib import sha1, sha256
import json
import math
from pathlib import Path
import re
import tarfile
import unicodedata

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / 'release_calls'
STORE = None
EVENTS = [('jsons',), ('one_str', 'merge_str_mappings'), ('qratio',), ('fix_text',), ('dump_all',)]
SIDES = ['old', 'new']
MODES = ['omitted', 'explicit_old', 'explicit_new']


def check(test, detail):
    if not test:
        raise ValueError(detail)


def digest(data):
    return sha256(data).hexdigest()


def unique(pairs):
    mapping = dict(pairs)
    check(len(pairs) == len(mapping), 'Duplicate JSON key')
    return mapping


def canon(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def encode(value, numeric=False):
    if isinstance(value, dict):
        return ('object', tuple(sorted((k, encode(x, numeric)) for k, x in value.items())))
    if isinstance(value, list):
        return ('array', tuple(encode(x, numeric) for x in value))
    if numeric and type(value) in (int, float):
        check(math.isfinite(value), 'Nonfinite number')
        return ('score', value)
    return (type(value), value)


def equal(name, a, b):
    return encode(a, name == 'qratio') == encode(b, name == 'qratio')


def read_raw():
    names = ['DESIGN.md', 'oracle.json', 'sources.json', 'tags.json', 'observations.json.gz']
    raw = {name: (STUDY / name).read_bytes() for name in names}
    hashes = {k: digest(v) for k, v in raw.items()}
    log = json.loads(gzip.decompress(raw['observations.json.gz']), object_pairs_hook=unique)
    check(log['sha256'] == digest(canon(log['receipts'])), 'Receipt checksum')
    for k in names[1:4]:
        check(log['inputs'][k] == hashes[k], k)
    oracle, sources, tags = [json.loads(raw[n], object_pairs_hook=unique) for n in names[1:4]]
    check(list(oracle['tasks']) == [t for event in EVENTS for t in event], 'Oracle order')
    check(len(tags) == len(sources['versions']) == len(EVENTS), 'Roster size')
    check(oracle['matrix'] == {s: dict(zip(MODES, [s, 'old', 'new'])) for s in SIDES}, 'Oracle modes')
    return hashes, log, oracle, sources, tags


def defnode(src, name):
    return next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name)


def defaults(fn):
    args = fn.args
    positional = args.posonlyargs + args.args
    regular = dict(zip([p.arg for p in reversed(positional)], reversed(args.defaults)))
    keyword = {p.arg: n for p, n in zip(args.kwonlyargs, args.kw_defaults) if n is not None}
    return regular, keyword


def read_tree(info, v, event, side, tasks):
    base = info['repo'].split('/')[1] + '-' + v['revision']
    with tarfile.open(STORE / (v['revision'] + '.tar.gz'), 'r:gz') as tar:
        check(tar.pax_headers.get('comment') == v['revision'], ('archive comment', base))
        files = {}
        for member in tar:
            if member.isfile():
                root, name = member.name.split('/', 1)
                check(root == base and name not in files, member.name)
                files[name] = tar.extractfile(member).read()
    check(digest(canon({path: digest(val) for path, val in files.items()})) == v['tree_sha256'], base)
    check(digest(files[v['license_path']]) == v['license_sha256'], ('license', base))
    data = files[v['path']]
    check(digest(data) == v['module_sha256'], ('module', base))
    oid = sha1(b'blob %d\0' % len(data) + data).hexdigest()
    src = data.decode('utf-8')
    roster = []
    for task in EVENTS[event]:
        spec = tasks[task]
        check(spec['blobs'][side] == oid, ('blob', base))
        check(spec['repository'] == info['repo'] and spec['source'] == info['path'] == v['path'], task)
        check(spec['refs'][side] == v['tag'], ('version', task))
        fn = defnode(src, spec['callable'].split('.')[-1])
        regular, keyword = defaults(fn)
        val = (regular | keyword)[spec['keyword']]
        target = spec['defaults'][side]
        if isinstance(target, dict):
            check(target == {'symbol': 'rapidfuzz.utils_py.default_process'}, 'processor name')
            check(isinstance(val, ast.Name) and val.id == 'default_process', 'processor default')
            check('from rapidfuzz.utils_py import default_process' in src, 'processing import')
        else:
            check(encode(ast.literal_eval(val)) == encode(target), ('default', task, side))
        for key, node in regular.items():
            if isinstance(node, ast.Constant) and type(node.value) is bool:
                roster.append('tool-' + task + '-' + key)
    companion = None
    if event == 0:
        check(any(isinstance(n, ast.ClassDef) and n.name == 'StateHolder'
                  for n in ast.parse(files['jsons/_common_impl.py']).body), 'StateHolder')
        check(tasks['jsons']['kwargs'] == {'fork_inst': {'symbol': 'jsons._common_impl.StateHolder'}}, 'kwargs')
        companion = digest(files['jsons/_datetime_impl.py'])
    if event == 1:
        helper = defnode(src, '_merge_str_mappings_one')
        calls = [n for n in ast.walk(helper) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name) and n.func.id == 'one_str']
        check(len(calls) == 1 and len(calls[0].args) == 2, 'D2 helper calls')
        check({k.arg: ast.literal_eval(k.value) for k in calls[0].keywords} ==
              ({'case_sensitive': False} if side == 'old' else {}), 'D2 dependency')
    if event == 2:
        companion = digest(files['src/rapidfuzz/utils_py.py'])
        defnode(files['src/rapidfuzz/utils_py.py'].decode(), 'default_process')
    return src, roster, dict(revision=v['revision'], tag=v['tag'], files=len(files), git_blob=oid,
                             companion_sha256=companion, positional_boolean_candidates=roster)


def edited(src, trial, tasks):
    if trial['client'] or not trial['affected']:
        return src
    for name in trial['affected']:
        spec = tasks[name]
        fn = defnode(src, spec['callable'].split('.')[-1])
        regular, keyword = defaults(fn)
        if trial['key'].startswith('tool-'):
            param = trial['key'].removeprefix('tool-' + name + '-')
            node = regular[param]
            new = repr(not ast.literal_eval(node))
            add_import = False
        else:
            node = (regular | keyword)[spec['keyword']]
            value = spec['defaults'][SIDES[1 - trial['side']]]
            add_import = isinstance(value, dict)
            new = 'default_process' if add_import else repr(value)
        check(node.lineno == node.end_lineno, 'Multiline default')
        lines = src.encode().splitlines(keepends=True)
        j = node.lineno - 1
        lines[j] = lines[j][:node.col_offset] + new.encode() + lines[j][node.end_col_offset:]
        if add_import:
            lines.insert(fn.lineno - 1, b'from rapidfuzz.utils_py import default_process\n')
        src = b''.join(lines).decode()
    return src


# Clean-room finite-domain predictions. No target code is evaluated.
def score_strings(a, b, processor):
    if a is None or b is None:
        return 0
    if processor is not None:
        a, b = [re.sub(r'\W', ' ', x).strip().lower() for x in (a, b)]
    if not a or not b:
        return 0
    previous = [0] * (len(b) + 1)
    for x in a:
        current = [0]
        for j, y in enumerate(b):
            current.append(previous[j] + 1 if x == y else max(current[-1], previous[j + 1]))
        previous = current
    return 200 * previous[-1] / (len(a) + len(b))


def yaml_subset(docs, flow):
    def block(items):
        if not items or (flow is None and all(type(x) is int for x in items)):
            return [str(items)]
        if flow is True:
            return [str(items)]
        lines = []
        for x in items:
            this_item = [str(x)] if type(x) is int else block(x)
            lines.extend(('- ' if j == 0 else '  ') + line for j, line in enumerate(this_item))
        return lines

    result = []
    for j, doc in enumerate(docs):
        lines = block(doc)
        if j:
            if lines[0].startswith('['):
                lines[0] = '--- ' + lines[0]
            else:
                result.append('---')
        result.extend(lines)
    return ''.join(x + '\n' for x in result)


def predict(name, args, option, inner_sensitive):
    if name == 'jsons':
        dt = datetime.fromisoformat(args[0])
        when = 'seconds' if option or not dt.microsecond else 'microseconds'
        value = dt.isoformat(timespec=when).replace('+00:00', 'Z')
    elif name == 'one_str':
        strings, query = args
        matches = [s for s in strings if (s == query if option else s.lower() == query.lower())]
        if len(matches) != 1:
            return {'raises': '_OneStrNonUniqueError' if matches else '_OneStrEmptyError'}
        value = matches[0]
    elif name == 'merge_str_mappings':
        value = {}
        for incoming in args:
            if not option and len({k.lower() for k in incoming}) != len(incoming):
                return {'raises': 'MergeStrMappingsError'}
            for key, val in incoming.items():
                if not option and not inner_sensitive:
                    value = {k: v for k, v in value.items() if k.lower() != key.lower()}
                value[key] = val
    elif name == 'qratio':
        value = score_strings(*args, option)
    elif name == 'fix_text':
        value = unicodedata.normalize(option, args[0])
    elif name == 'dump_all':
        value = yaml_subset(args[0], option)
    else:
        raise ValueError(name)
    return {'return': value}


def inspect(hashes, log, oracle, sources, tags, *, trees):
    tasks = oracle['tasks']
    data, validation = {}, []
    variants = {}
    for e, (info, tag) in enumerate(zip(sources['versions'], tags)):
        check(info['repo'] == tag['repo'] and info['path'] == tag['path'], e)
        check(len(info['versions']) == len(tag['versions']) == 2, e)
        for i, (v, tv) in enumerate(zip(info['versions'], tag['versions'])):
            check(tv == {'tag': v['tag'], 'revision': v['revision']}, 'Tag mismatch')
            if STORE:
                src, proposals, summary = read_tree(info, v, e, SIDES[i], tasks)
            else:
                src = None
                summary = trees[2*e+i]
                check(summary["revision"]==v["revision"], "recorded revision")
                proposals = summary["positional_boolean_candidates"]
            validation.append(summary)
            variants[e, i, 'original'] = (src, [], '')
            for t in EVENTS[e]:
                variants[e, i, 'global-' + t] = (src, [t], '')
                variants[e, i, 'local-' + t] = (src, [t], t)
            if len(EVENTS[e]) == 2:
                variants[e, i, 'both'] = (src, list(EVENTS[e]), '')
            for key in proposals:
                variants[e, i, key] = (src, list(EVENTS[e]), '')
        check(validation[-1]['companion_sha256'] == validation[-2]['companion_sha256'], e)
    n, references, local_comparisons = 0, 0, 0
    batches = {}
    model_disagreement, oracle_disagreement, type_only = [], [], []
    for rec in log['receipts']:
        tr = rec['trial']
        e, i, key = tr['event'], tr['side'], tr['key']
        pair = (e, i, key)
        src, affected, client = variants.pop(pair)
        v = sources['versions'][e]['versions'][i]
        check((tr['module'], tr['revision']) == (v['path'].removeprefix('src/').removeprefix('lib3/'), v['revision']), pair)
        check((tr['affected'], tr['client']) == (affected, client), pair)
        if STORE:
            check(digest(edited(src, tr, tasks).encode()) == tr['source'], ('Edit', pair))
        label = (e, i, client) if client else (e, None, None)
        check(batches.setdefault(label, tr['batch']) == tr['batch'], 'Batch inconsistency')
        outcomes = rec['outcomes']
        check(tr['count'] == len(outcomes) == 3 * sum(len(tasks[x]['cases']) for x in EVENTS[e]), pair)
        pos = 0
        for t in EVENTS[e]:
            rows = {}
            spec = tasks[t]
            for case in spec['cases']:
                check(case['id'] not in rows, (t, case['id']))
                rows[case['id']] = {}
                for mode in MODES:
                    y = outcomes[pos]
                    n += 1
                    pos += 1
                    where = [*pair, t, case['id'], mode]
                    check(set(y) in ({'return'}, {'raises'}), where)
                    if 'raises' in y:
                        check(isinstance(y['raises'], str), where)
                    rows[case['id']][mode] = y
                    if key == 'original':
                        references += 1
                        expected = case[oracle['matrix'][SIDES[i]][mode]]
                        if not equal(t, y, expected):
                            oracle_disagreement.append([where, expected, y])
                        elif encode(y) != encode(expected):
                            type_only.append(where)
                    if mode == 'omitted':
                        which = 1 - i if t in affected and not key.startswith('tool-') else i
                        option = spec['defaults'][SIDES[which]]
                        if key == 'tool-dump_all-default_flow_style':
                            option = not option
                    else:
                        option = spec['defaults'][mode.removeprefix('explicit_')]
                    # Old helper pins False. New helper consults the installed
                    # one_str default, changed only by a global or joint edit.
                    inner = i == 1 and 'one_str' in affected and not client
                    prediction = predict(t, case['args'], option, inner)
                    if not equal(t, y, prediction):
                        model_disagreement.append([where, prediction, y])
            data[t, i, key] = rows
    check(not variants, ('Missing variants', list(variants)))
    check(len(batches) == len(set(batches.values())), 'Non-distinct batches')
    # Verify the local substitution against the recorded explicit call on the
    # same release, not against an expectation about the other release.
    local_misses = []
    for (t, i, key), rows in data.items():
        if key.startswith('local-'):
            for case, modes in rows.items():
                for mode, out in modes.items():
                    local_comparisons += 1
                    original_mode = 'explicit_' + SIDES[1-i] if key == 'local-' + t and mode == 'omitted' else mode
                    base = data[t, i, 'original'][case][original_mode]
                    if not equal(t, out, base):
                        local_misses.append([t, i, key, case, mode, out, base])
    return data, dict(inputs=hashes, recorded_python=log['runtime'], trees=validation,
                      records=len(log['receipts']), outputs=n, distinct_batches=len(batches),
                      references=references, local_comparisons=local_comparisons,
                      receipt_digest=log['sha256'], source_digest_matches=len(log['receipts']) if STORE else None,
                      unverified_receipt_inputs=sorted(set(log['inputs']) - set(hashes)),
                      unverified_dependency_wheels=sorted(sources['dependencies']),
                      model_mismatches=model_disagreement, reference_oracle_mismatches=oracle_disagreement,
                      reference_int_float_only=type_only, local_mismatches=local_misses)


def compare(t, orig, target, actual, legacy):
    counts = Counter()
    changed = []
    for case in orig:
        for mode in MODES:
            a, b = orig[case][mode], target[case][mode]
            y, z = actual[case][mode], legacy[case][mode]
            migration = mode == 'omitted'
            prefix = 'omitted' if migration else 'explicit'
            counts[prefix + '_total'] += 1
            counts[prefix + '_reference_changes'] += int(not equal(t, a, b))
            ref = b if migration else a
            counts[prefix + '_correct'] += int(equal(t, y, ref))
            counts[prefix + '_type_only'] += int(equal(t, y, ref) and encode(y) != encode(ref))
            counts[prefix + '_returns_before'] += int('return' in a)
            counts[prefix + '_legacy_changes'] += int(not equal(t, a, z))
            counts[prefix + '_legacy_changed_returns'] += int('return' in a and not equal(t, a, z))
            counts[prefix + '_legacy_returns_to_raises'] += int('return' in a and 'raises' in z)
            if not equal(t, a, z):
                changed.append(dict(case=case, mode=mode, installed=a, observed=z))
    counts['pass'] = bool(counts['omitted_reference_changes'] and
                          all(counts[p + '_total'] == counts[p + '_correct'] for p in ['omitted', 'explicit']))
    return dict(counts=counts, changed=changed)


def score(data):
    totals = {}
    directions = []
    collateral = []
    for event, names in enumerate(EVENTS):
        for name in names:
            for i in range(2):
                a, b = data[name, i, 'original'], data[name, 1-i, 'original']
                def evaluate(key):
                    candidate = data[name, i, key]
                    return compare(name, a, b, candidate, a if key.startswith('local-') else candidate)
                results = {'unchanged': evaluate('original'),
                           'target': compare(name, a, b, b, b),
                           'global': evaluate('global-' + name),
                           'local': evaluate('local-' + name)}
                proposals = {k: evaluate(k) for t, j, k in data if t == name and j == i and k.startswith('tool-')}
                if proposals:
                    def rank(k):
                        counts = proposals[k]['counts']
                        return (counts['pass'], counts['omitted_correct'] + counts['explicit_correct'],
                                counts['omitted_correct'])
                    best = max(proposals, key=rank)
                    results['tool'] = proposals[best]
                    ties = [k for k in proposals if rank(k) == rank(best)]
                else:
                    ties = []
                for method in ('unchanged', 'target', 'global', 'local', 'tool'):
                    totals.setdefault(method, Counter())
                    totals[method]['directions'] += 1
                    if method in results:
                        c = results[method]['counts']
                        totals[method].update(c)
                        totals[method]['available'] += 1
                        totals[method]['legacy_changed_directions'] += bool(c['omitted_legacy_changes'] + c['explicit_legacy_changes'])
                        totals[method]['legacy_changed_return_directions'] += bool(c['omitted_legacy_changed_returns'] + c['explicit_legacy_changed_returns'])
                directions.append(dict(name=name, from_side=SIDES[i], installed=a, target=b, methods=results,
                                       proposals=proposals, best_ties=ties))
                if event == 1:
                    other = next(t for t in names if t != name)
                    for change in ('global-' + other, 'local-' + other, 'both'):
                        collateral.append(dict(observed_task=name, from_side=SIDES[i], intervention=change,
                                               **evaluate(change)))
    return dict(totals=totals, directions=directions, utilities=collateral)



def main():
    global STORE
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archives",type=Path)
    args=p.parse_args()
    STORE=args.archives
    previous=json.loads(gzip.decompress((HERE/"verified.json.gz").read_bytes()),object_pairs_hook=unique)
    data,checks=inspect(*read_raw(),trees=previous['checks']['trees'])
    for k in ['model_mismatches','reference_oracle_mismatches','local_mismatches']:
        check(not checks[k], k)
    result=score(data)
    result['checks']=checks
    if STORE is None:
        previous['checks']['source_digest_matches']=None
    check(canon(result)==canon(previous),"archived audit")
    check(result['totals']==json.loads((HERE/"totals.json").read_bytes()), "method totals")
    print("Compared",checks["records"],"batches,",checks["outputs"],"outputs,",
          checks["references"],"reference predictions,",checks["local_comparisons"],"local checks.")
    if STORE:
        print("Verified",len(checks["trees"]),"source archives and",checks["source_digest_matches"],"edits.")
    else:
        print("Using the archived source inventory. No dependency code executed.")


if __name__=="__main__":
    main()
