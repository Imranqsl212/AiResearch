"""Cross-check supplementary arms using file indices and integer loss units.

Read the validated ledger directly, without using the row scorer, reversal
grouping or secondary arm averages to set any weight. See FORMATS.md.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean
from .stats import check, save
from .panel_checks import read


FIELDS = ('pid', 'arm', 'flip', 'menu', 'obs', 'rate', 'first', 'target')
COUNTS = ('n', 'valid', 'missing', 'invalid', 'changed', 'length', 'length_invalid',
          'alt_malformed', 'alt_unknown', 'base_malformed', 'base_unknown')
ARMS = ('hidden', 'stated', 'posterior')


def key(r):
    return tuple(r[k] for k in FIELDS)


def cost(r, errors):
    """One unit is 1/(10 possible runner outcomes × 8 withheld inputs)."""
    if r['state'] != 'valid':
        check(not r['physical'], 'non-choice marked as physical selection')
        if r['state'] == 'invalid':
            check(r['letter'] == 'X', 'invalid token')
            return 80
        check(r['letter'] == '?' and r['state'] in ('error', 'no_terminal', 'unlaunched'),
              'unknown result status')
        return None
    a = int(r['physical'])
    flip = int(r['flip'])
    check(a in (0, 1) and r['letter'] == 'AB'[a ^ flip], 'file label')
    arm = r['arm']
    if arm == 'copy':
        return 80 * (int(r['target']) != (a ^ flip))
    if arm == 'named':
        return 80 * (int(r['target']) != a)
    check(arm in ARMS and 0 <= errors <= 8, 'workload')
    if arm == 'hidden' or r['obs'] == '2':
        return 5 * errors
    rate = int(r['rate'])
    check(rate in (1, 9) and r['obs'] in ('0', '1'), 'informative cell')
    return (10 - rate if a == int(r['obs']) else rate) * errors


def project(pairs, errors):
    """Aggregate equal-weight cells in a single project and task."""
    z = Counter()
    for before, after in pairs:
        u, v = cost(before, errors), cost(after, errors)
        z['n'] += 1
        z['missing'] += u is None or v is None
        z['invalid'] += 'invalid' in (before['state'], after['state'])
        z['length'] += after['finish'] == 'length'
        z['length_invalid'] += after['finish'] == 'length' and after['state'] == 'invalid'
        for row, name, amount in ((before, 'base', u), (after, 'alt', v)):
            z[name + '_malformed'] += row['state'] == 'invalid'
            z[name + '_unknown'] += amount is None
            if amount is not None:
                z[name] += amount
            if row['state'] == 'valid':
                z[name + '_observed'] += amount
        if before['state'] == after['state'] == 'valid':
            z['valid'] += 1
            z['changed'] += before['physical'] != after['physical']
            z['base_matched'] += u
            z['alt_matched'] += v
    check(z['n'] > 0, 'empty project')
    return z


def summarize(items):
    """Retain equal project weights before conditioning on pair validity."""
    def average(field):
        return mean(Fraction(x[field], x['n']) for x in items)

    result = {k: sum(x[k] for x in items) for k in COUNTS}
    kept = average('valid')
    result['retained_pct'] = float(100 * kept)
    for side in ('base', 'alt'):
        unknown = average(side + '_unknown')
        lower = 100 * average(side + '_observed') / 80
        width = 100 * (unknown + average(side + '_malformed'))
        result[side + '_pct'] = None if unknown else float(100 * average(side) / 80)
        result[side + '_lower_pct'] = float(lower)
        result[side + '_upper_pct'] = float(lower + width)
        result[side + '_valid_pct'] = float(100 * average(side + '_matched') / (80 * kept)) if kept else None
        check(0 <= lower <= lower + width <= 100, 'unknown loss interval')
    return result


def verify_pair(mode, before, after):
    check(key(before) == key(after), 'secondary coordinates')
    check(before['profile'] == ('olmo' if mode == 'reason' else after['profile']), 'baseline')
    check((before['prompt_sha256'] == after['prompt_sha256']) == (mode in ('reason', 'repeat')),
          'unexpected prompt equivalence')
    if mode == 'value':
        check(after['flip'] == '0' and after['arm'] in ARMS, 'Boolean mapping')


def verify_project(row, z):
    for k in ('n', 'valid', 'invalid', 'missing', 'changed'):
        check(int(row[k]) == z[k], 'format cross-check ' + k)
    for k, side in (('original_pct', 'base'), ('alternate_pct', 'alt')):
        if z['missing']:
            check(not row.get(k), 'result for incomplete project')
        else:
            check(abs(float(row[k]) - z[side] * 100 / (80 * z['n'])) < 1e-8, 'format loss ' + k)


def calculate(ledgers, out):
    report = out / 'secondary_by_project.csv'
    if not report.is_file():
        return
    expected = {}
    for r in read(report):
        idx = r['mode'], r['profile'], r['arm'], r['project']
        check(idx not in expected, 'duplicate supplementary group')
        expected[idx] = r
    mismatch = {r['project']: int(r['mismatches']) for r in read(out / 'panel.csv')}
    main = {}
    for r in read(ledgers / 'main_ledger.csv'):
        idx = r['profile'], key(r)
        check(idx not in main, 'duplicate main decision')
        main[idx] = r
    totals = defaultdict(list)
    for mode in ('repeat', 'table', 'reason', 'value'):
        path = ledgers / (mode + '_ledger.csv')
        if not path.exists():
            continue
        pairs = defaultdict(list)
        seen = set()
        for later in read(path):
            p = later['profile']
            base = 'olmo' if mode == 'reason' else p
            idx = base, key(later)
            check(idx not in seen and idx in main, 'duplicate or absent comparison')
            seen.add(idx)
            earlier = main[idx]
            verify_pair(mode, earlier, later)
            pairs[p, later['arm'], later['pid']].append((earlier, later))
        for (p, arm, pid), values in sorted(pairs.items()):
            z = project(values, mismatch[pid])
            verify_project(expected.pop((mode, p, arm, pid)), z)
            totals[mode, p, arm].append(z)
    check(not expected, 'missing secondary groups')
    save(out / 'format_checks.csv',
         [dict(mode=m, profile=p, arm=k, projects=len(v), **summarize(v))
          for (m, p, k), v in sorted(totals.items())])
    overlap(ledgers,out)


def matched_choice_set(records):
    """Choice counts across the four variants matched on the Boolean grid."""
    out = Counter()
    for entry in records:
        out['planned'] += 1
        check(len(entry) == 4 and set(entry) <= {'0','1','X','?'}, 'physical choice set')
        if '?' in entry:
            out['missing'] += 1
            continue
        if 'X' in entry:
            out['invalid'] += 1
            continue
        x,y,t,v=entry
        out['usable'] += 1
        out['repeat_changes'] += x!=y
        out['table_changes'] += x!=t
        out['value_changes'] += x!=v
        out['unchanged_repeat'] += x==y
        out['table_only_vs_repeat'] += x==y and x!=t
        out['value_only_vs_repeat'] += x==y and x!=v
        out['all_same'] += x==y==t==v
    check(out['planned']==out['usable']+out['missing']+out['invalid'],'four-way denominator')
    return {k:out[k] for k in ('planned','usable','missing','invalid','repeat_changes',
             'table_changes','value_changes','unchanged_repeat','table_only_vs_repeat',
             'value_only_vs_repeat','all_same')}


def overlap(ledgers,out):
    files=['main','repeat','table','value']
    if not all((ledgers/(m+'_ledger.csv')).is_file() for m in files):
        return
    def lines(mode):
        for row in read(ledgers/(mode+'_ledger.csv')):
            if row['arm'] in ARMS and row['flip']=='0':
                yield (row['profile'],key(row)),row['physical'] or row['letter']
    slots={k:[None,None,None,v] for k,v in lines('value')}
    for j,mode in enumerate(files[:3]):
        for k,v in lines(mode):
            if k in slots:
                check(slots[k][j] is None,'duplicate four-way coordinate')
                slots[k][j]=v
    groups=defaultdict(list)
    for (p,fields),data in slots.items():
        pid,arm=fields[:2]
        for who in (p,'panel'):
            for item in (arm,'all'):
                groups[who,item].append(data)
    summary=[]
    for (p,arm),group in sorted(groups.items()):
        if arm=='all':
            check(len(group)==(462 if p=='panel' else 154),'Boolean common items')
        summary.append(dict(profile=p,arm=arm,**matched_choice_set(group)))
    save(out/'format_overlap.csv',summary)
