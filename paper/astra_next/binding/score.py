"""Paired project comparisons, offline and conditional on the sealed text."""
from collections import Counter, defaultdict
from random import Random
import argparse
import json
from ..record import SEED, finished, check
from .plan import HERE, RUNS, scalar
from .switch import validate, apply


def classify(m, text):
    value = scalar(text)
    options = list(map(scalar, m['values']))
    return options.index(value) if value in options else -1


def project(rows):
    m = rows[0][0]['meta']
    s, z = m['start'], m['shown']
    raw = {(r['meta']['flip'],r['meta']['arm']):e['response'] for r,e in rows}
    check(len(rows)==len(raw)==10, 'incomplete project')
    answers = {k:apply(dict(m,flip=k[0]),v) if rows[0][0]['schema'] else v for k,v in raw.items()}
    y = {k:classify(m,v) for k,v in answers.items()}
    c = Counter()
    for f in (0,1):
        t = {arm:v for (flip,arm),v in y.items() if flip==f}
        c['keep'] += int(t['keep']==s)
        c['change'] += int(t['change']==1-s)
        c['both'] += int(t['keep']==s and t['change']==1-s)
        c['collision'] += int(raw[f,'keep']==raw[f,'change'])
        c['optimal'] += int(t['high']==z and t['low']==1-z)
        c['direct_unmatched'] += sum(t[x]<0 for x in ('keep','change'))
        c['switch_from_'+('AB'[f^s])] += int(t['change']==1-s)
        for arm,q in [('low',1),('high',9)]:
            mass = q if s==z else 10-q
            for view,v in [('raw',t[arm]),('masked',t['mask'])]:
                c[view+'_preserve'] += mass*(v==s)
                c[view+'_repair'] += (10-mass)*(v==1-s)
    c['reversal'] = int(c['optimal']==2)
    c['both_labels'] = int(c['both']==2)
    c['unmatched'] = sum(v<0 for v in y.values())
    c['label_changed'] = sum(y[0,x]!=y[1,x] for x in ('keep','change'))
    return dict(case=m['case'],project=m['project'],start=s,shown=z,counts=dict(c))


def metrics(c):
    x = {k:50*c[k] for k in ['keep','change','collision','both']}
    x.update({k:100*c[k] for k in ['both_labels','reversal']})
    for k,outcome in [('p','preserve'),('r','repair')]:
        x[k+'_gain'] = 5*(c['raw_'+outcome]-c['masked_'+outcome])
    x['accuracy_gain'] = (x['p_gain']+x['r_gain'])/2
    return x


def intervals(data):
    rng = Random(SEED)
    n = len(data)
    vals = [metrics(p['counts']) for p in data]
    cols = {k:[p[k] for p in vals] for k in vals[0]}
    boot = {k:[] for k in cols}
    for _ in range(10000):
        sample = [rng.randrange(n) for _ in range(n)]
        for k,col in cols.items():
            boot[k].append(sum(col[i] for i in sample)/n)
    def limits(col,b):
        b.sort()
        return dict(estimate=round(sum(col)/n,4),percentiles=[round(b[i],4) for i in (249,9749)],
                    leave_one_out=[round((sum(col)-x)/(n-1),4) for x in [max(col),min(col)]])
    return {k:limits(col,boot[k]) for k,col in cols.items()}


def record(path):
    validate(path)
    h,pairs = finished(path)
    groups = defaultdict(list)
    for r,e in pairs:
        groups[r['meta']['project']].append((r,e))
    data = [project(group) for group in groups.values()]
    n = len(data)
    c = Counter()
    for row in data:
        c.update(row['counts'])
    c['decoder_ceiling'] = 4*n-c['collision']
    check(c['keep']+c['change']<=c['decoder_ceiling'],'reply bound')
    check(c['both_labels']<=c['both']//2,'pair bound')
    direction = {}
    for start in (0,1):
        side = [r['counts'] for r in data if r['start']==start]
        direction[['old_to_new','new_to_old'][start]] = dict(
            n=2*len(side),change=sum(x['change'] for x in side),keep=sum(x['keep'] for x in side))
    usage = {k:sum(e[k] for _,e in pairs) for k in ('input_tokens','output_tokens')}
    usage.update(responses=len(pairs),seconds=round(sum(e['seconds'] for _,e in pairs),3),
                 truncated=sum(e['finish']=='length' for _,e in pairs))
    return dict(model=h['model'],manifest=h['manifest'],projects=n,usage=usage,counts=dict(c),
                explicit_gate=min(c['keep'],c['change'])*2>=3*n,
                directions=direction,uncertainty=intervals(data),rows=data)


def markdown(runs):
    lines=['# Do opposite orders survive the edit?', '',
           'Collection stopped for host workload concerns. The tables cover four complete release rosters and six development rosters. The [separate prefix and missingness account](closure.json) records 270 more receipts, one unresolved start and 929 unstarted assignments. Read the [plan](protocol.md), [release pairs](../release_expansion/README.md) and [project rows](results.json). The model grader measures default bindings only.', '',
           '## Explicit orders', '',
           'Both requires preserving and switching under one labeling. All four requires both under each labeling. Collision is an exact response match between opposite orders, even when invalid. Unmatched counts responses that denote neither candidate across all prompts. The gate requires at least 75% on both Keep and Switch.', '',
           '| Wave | Keep | Switch | Both | All four | Collision | Unmatched | Gate |',
           '|---|---:|---:|---:|---:|---:|---:|---|']
    for key,r in runs.items():
        n,c = r['projects'],r['counts']
        lines.append(f"| {key} | {c['keep']}/{2*n} | {c['change']}/{2*n} | {c['both']}/{2*n} | {c['both_labels']}/{n} | {c['collision']}/{2*n} | {c['unmatched']}/{10*n} | {'pass' if r['explicit_gate'] else 'fail'} |")
    lines.extend(['','## Hidden request', '',
        'P and R measure preservation and repair conditional on the relevant start class. Numerators and denominators use weights in tenths. Low and high have producer probabilities 0.1 and 0.9. One masked answer per labeling is scored under both. Reversal requires the optimal answer to both rates under both labelings. The last column gives the difference in expected accuracy in points with a paired project bootstrap interval. A convenience frame provides no guarantee of population coverage.', '',
        '| Wave | Raw P | Masked P | Raw R | Masked R | Reversal | Gain in points [95%] |',
        '|---|---:|---:|---:|---:|---:|---:|'])
    for key,r in runs.items():
        if 'dev_' in key:
            continue
        n,c = r['projects'],r['counts']
        a = r['uncertainty']['accuracy_gain']
        lo,hi = a['percentiles']
        scores = ' | '.join(f'{c[x+"_"+m]}/{20*n}' for m in ('preserve','repair') for x in ('raw','masked'))
        lines.append(f"| {key} | {scores} | {c['reversal']}/{n} | {a['estimate']:+.2f} [{lo:+.2f}, {hi:+.2f}] |")
    lines.extend(['','## Same installations, different reply format','',
        'The structured switch supplies an output grammar and maps a letter to a value. A gain means the switch alone passed the complete four-response criterion. The implicit criterion uses both rates under both labelings.', '',
        '| Structured vs literal | Criterion | Gain | Loss | Both pass | Neither |',
        '|---|---|---:|---:|---:|---:|'])
    for key,r in runs.items():
        if not key.startswith('pick'):
            continue
        direct = runs[key[4:]]
        check(direct['manifest']==r['manifest'],'different weights')
        for k in ('both_labels','reversal'):
            comparison = Counter()
            for a,b in zip(r['rows'],direct['rows'],strict=True):
                check(all(a[x]==b[x] for x in ('case','project','start','shown')),'mismatch')
                comparison[a['counts'][k],b['counts'][k]] += 1
            nums=' | '.join(str(comparison[q]) for q in [(1,0),(0,1),(1,1),(0,0)])
            lines.append(f"| {key} | {k} | {nums} |")
    lines.extend(['','Always keeping scores 100% P and 0% R. Following the display scores 50% expected accuracy averaged equally across rates. Reading the cards and choosing the more likely mode scores 90%. An exact ticket parser with both literals known solves all direct orders by construction.', '',
           'Development cases are synthetic. Letters exchange the positions of the two literals. A difference under relabeling can reflect either change. Prompt length, quantization and collection time also vary. Client time includes cold starts.', '',
           '## Resources', '', '| Wave | Local profile | Replies | Input tokens | Output tokens | Length stops | Client seconds |','|---|---|---:|---:|---:|---:|---:|'])
    for key,r in runs.items():
        u = r['usage']
        lines.append(f"| {key} | {r['model']} | {u['responses']} | {u['input_tokens']} | {u['output_tokens']} | {u['truncated']} | {u['seconds']} |")
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    runs = {f.name:record(f) for f in sorted(RUNS.iterdir()) if (f/'seal.json').is_file()}
    from .closure import COMPLETE, DEV
    check(runs.keys()==COMPLETE|DEV,'closed roster inventory')
    for k,v in runs.items():
        if k.startswith('release_'):
            check(runs['dev_'+k[-1]]['manifest']==v['manifest'],'pilot mismatch')
    for f,data in [(HERE/'results.json',json.dumps(runs,indent=2,sort_keys=True)+'\n'),
                   (HERE/'results.md',markdown(runs))]:
        if a.write:
            f.write_text(data)
        check(f.read_bytes()==data.encode(),'stale '+f.name)
    print(len(runs),'rosters,',sum(x['usage']['responses'] for x in runs.values()),'verified responses')
