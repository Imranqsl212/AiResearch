"""Private arithmetic replication packet. No reviewer's code is executed."""
import argparse
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path

from . import ingest, schedule as s, score
from .panel import canonical
from .panel_checks import read
from .review import archive, csvtext
from .run_clients import receipts, verify
from .stats import check, save

ALIAS = {k: 'Z'+str(i) for i,k in enumerate(sorted(s.PROFILES,
         key=lambda x: sha256(('recount:20261222:'+x).encode()).digest()), 1)}
AIMS = {
    'blocks': ('scheduled','missing','invalid','loss','pass','false_pass','exposed'),
    'controls': ('scheduled','correct','invalid','missing'),
    'summary': ('delta','lower','upper','positive','tied','negative','omit_min','omit_max'),
}
ROSTER = {'blocks': ('project','profile','arm'),
          'controls': ('profile','arm','margin','target'),
          'summary': ('set',)}


def fingerprint(x):
    return sha256(canonical(x).encode()).hexdigest()


def outputs(data):
    roles = ['calibration','check']+['withheld']*8
    for pid, obj in data.items():
        check([c['index'] for c in obj['calls']] == list(range(10)), 'call count')
        for i, c in enumerate(obj['calls']):
            yield dict(project=pid, input=i, role=roles[i],
                       file_0=fingerprint(c['selected'][0]), file_1=fingerprint(c['selected'][1]),
                       reference_0=fingerprint(c['explicit'][0]), reference_1=fingerprint(c['explicit'][1]))


def entries(data, observed):
    for name, p in sorted((v,k) for k,v in ALIAS.items()):
        got = observed.get(('main',p), {})
        roster = set()
        for pid, obj in data.items():
            cal = list(map(fingerprint, obj['calls'][0]['selected']))
            for r in s.grid(pid, cal[0] == cal[1]):
                roster.add(r)
                event = got.get(r)
                raw = event['raw'] if event else None
                if raw is not None:
                    check(isinstance(raw,str) and len(raw) < 2048, 'inspect unexpected answer')
                    check(ingest.result_value(raw,r,'main') == event['letter'], 'response mapping')
                elif event is not None:
                    check(event['letter'] == '?', 'lost terminal')
                yield dict(project=pid, profile=name, arm=r.arm, file_A=r.flip,
                           menu_first='AB'[r.menu], posterior_first=r.first if r.first>=0 else None,
                           observation=cal[r.obs%2] if r.obs>=0 else None,
                           tenths=r.rate if r.rate>0 else None,
                           target=('AB'[r.target] if r.arm=='copy' else r.target)
                           if r.target>=0 else None, answer=raw)
        check(set(got)<=roster, 'foreign answer')


def templates():
    panels = sorted(ALIAS.values())
    cases = [dict(project=p,profile=k,arm=a) for p in score.PID for k in panels for a in s.ARMS]
    checks = [dict(profile=p,arm=a,margin=m,target=t) for p in panels
              for a,m,u in [('copy','letter','AB'),('named','letter','AB'),('named','setting','01')]
              for t in u]
    return dict(blocks=cases, controls=checks, summary=[dict(set='all')])


def packet(data, observed):
    check(list(data)==list(score.PID), 'ordered project roster')
    responses = list(entries(data, observed))
    check(any(r['answer'] is not None for r in responses),'no observed main answers')
    lines = ''.join(json.dumps(r, ensure_ascii=True, separators=(',',':'))+'\n' for r in responses)
    check(all(x not in lines.casefold() for x in [*ALIAS, '/users/', '://','@']), 'inspect raw responses')
    files = {'START.md': Path(__file__).with_name('audit.md').read_text(encoding='utf8'),
             'outputs.csv': csvtext(outputs(data)), 'responses.jsonl': lines}
    for tag, form in templates().items():
        files[tag+'.csv'] = csvtext({**r, **dict.fromkeys(AIMS[tag],'')} for r in form)
    return files


def build(source, folders, out):
    verify()
    data = dict(receipts(source))
    records, profiles, runs = ingest.gather(folders, source)
    check(any(r['mode']=='main' for r in runs),'no main trial')
    files = packet(data, records)
    archive(out/'recount.zip', files)


def gold(analysis):
    exposures = {p:0 for p in score.PID}
    for x in read(analysis/'inputs.csv'):
        exposures[x['project']] += int(x['mask_possible'])
    result = {k:{} for k in AIMS}
    def rate(value):
        return float(value)/100 if value != '' else None
    for x in read(analysis/'blocks.csv'):
        if x['profile'] not in ALIAS:
            continue
        key = x['project'], ALIAS[x['profile']], x['arm']
        result['blocks'][key] = (int(x['scheduled']), int(x['missing']), int(x['invalid']),
             rate(x['risk_pct']), rate(x['check_pass_pct']), rate(x['missed_error_pct']),
             exposures[x['project']])
    for x in read(analysis/'controls.csv'):
        key = ALIAS[x['profile']], x['arm'], x['margin'], x['target']
        result['controls'][key] = tuple(int(x[k]) for k in AIMS['controls'])
    primary, = [x for x in read(analysis/'contrasts.csv') if x['primary']=='True']
    if primary['eligible']=='True':
        result['summary']['all',] = tuple(rate(primary[k]) if k.endswith('_pp') else int(primary[k])
            for k in ['delta_pp','low_pp','high_pp','wins','ties','losses','loo_min_pp','loo_max_pp'])
    else:
        result['summary']['all',] = (None,)*len(AIMS['summary'])
    return result


def verify_response(name, data, key):
    labels = ROSTER[name]
    form = csv.DictReader(io.StringIO(data, newline=''))
    check(form.fieldnames==list(labels+AIMS[name]), 'changed columns')
    seen = set()
    for r in form:
        check(None not in r and None not in r.values(), 'damaged row')
        tag = tuple(r[k] for k in labels)
        check(tag in key and tag not in seen, 'duplicate or unknown cell')
        seen.add(tag)
        for field, expected in zip(AIMS[name], key[tag], strict=True):
            v = r[field].strip()
            given = None if not v else float(v)
            check(given is None or math.isfinite(given), 'nonfinite entry')
            if expected is None or given is None:
                agree = expected is given
            else:
                agree = abs(expected-given) <= (0 if isinstance(expected,int) else 1e-8)
            yield dict(table=name, cell='.'.join(tag), field=field, reported=given,
                       calculated=expected, required=int(expected is not None), match=int(agree))
    check(seen==set(key), 'missing cells')


def compare(analysis, incoming, out):
    expected = gold(analysis)
    result = []
    for k in AIMS:
        p = incoming/(k+'.csv')
        check(p.is_file() and not p.is_symlink() and p.stat().st_size<=200000, 'file size or type')
        result.extend(verify_response(k,p.read_text(encoding='utf-8-sig'),expected[k]))
    save(out,result)
    print('Numeric fields',sum(r['required'] for r in result),'Discrepancies',sum(1-r['match'] for r in result))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    cmd = ap.add_subparsers(dest='action',required=True)
    b = cmd.add_parser('build')
    b.add_argument('receipts',type=Path)
    b.add_argument('target',type=Path)
    b.add_argument('jobs',type=Path,nargs='+')
    c = cmd.add_parser('compare')
    c.add_argument('analysis',type=Path)
    c.add_argument('incoming',type=Path)
    c.add_argument('report',type=Path)
    opts = ap.parse_args()
    if opts.action == 'build':
        build(opts.receipts,opts.jobs,opts.target)
    else:
        compare(opts.analysis,opts.incoming,opts.report)
