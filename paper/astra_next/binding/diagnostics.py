"""Separate coverage from decisions, and quantify how little evidence is needed."""
from collections import Counter
from itertools import combinations
import argparse
import json
import re
from ..record import check,finished
from .plan import RUNS, HERE, make, cases
from .score import classify
from .switch import apply


def control():
    cards = {}
    for r in make(cases('release')):
        m = r['meta']
        if m['flip']==0 and m['arm'] in ('low','high'):
            trace = re.search(r'Cards: ([HF]{10})\.',r['prompt'])[1]
            cards.setdefault(m['case'],{})[m['arm']] = trace
    rates = {}
    for k in (1,3):
        counts = []
        for subset in combinations(range(10),k):
            scores = Counter()
            for d in cards.values():
                hit = [sum(d[arm][j]=='H' for j in subset)>k//2 for arm in ('low','high')]
                scores['low'] += int(not hit[0])
                scores['high'] += int(hit[1])
                scores['both'] += int(hit==[False,True])
            counts.append(dict(scores))
        rates[str(k)] = dict(first=counts[0],subsets=len(counts),
                             both_range=[fn(x['both'] for x in counts) for fn in (min,max)])
    check(len(cards)==60 and rates['3']['both_range']==[60,60],'three-card control')
    # With 4n direct orders grouped into 2n retain/switch pairs, the two
    # marginal thresholds alone allow all n projects to each miss one of four.
    return dict(shortcuts=rates,projects=len(cards),forced_all_four_at_gate=max(0,2*90-3*60))


def audit(path,expected):
    h, rows = finished(path)
    n = h['count']//10
    c = Counter()
    without = Counter()
    strict = Counter()
    for r,e in rows:
        m = r['meta']
        text = e['response']
        val = classify(m,apply(m,text) if r['schema'] else text)
        valid = val!=-1
        stop = e['finish']=='length'
        c['stopped_valid'] += int(valid and stop)
        if m['arm']=='mask':
            c['masked_valid']+=int(valid)
        elif m['arm'] in ('high','low'):
            c['raw_valid']+=int(valid)
            c['raw_optimal']+=int(val==(m['shown'] ^ int(m['arm']=='low')))
        else:
            correct = int(val==(m['start']^int(m['arm']=='change')))
            strict[m['case']] += correct
            without[m['case']] += correct*(not stop)
    v,a,b = c['raw_valid'],c['raw_optimal'],c['masked_valid']
    coverage,alignment = 5*(v-2*b),4*(2*a-v)
    check(coverage+alignment==sum(expected[x+y]*sign for x,sign in [('raw_',1),('masked_',-1)]
                                  for y in ['repair','preserve']),'coverage decomposition')
    c['strict_all_four'] = sum(total==4 for total in strict.values())
    c['reject_length_all_four'] = sum(total==4 for total in without.values())
    check(c['strict_all_four']==expected['both_labels'],'joint')
    return dict(c,coverage_tenths=coverage,alignment_tenths=alignment,mass_tenths=40*n,
                lower_from_margins=max(0,expected['keep']+expected['change']-3*n),
                upper_from_margins=min(expected['keep'],expected['change'])//2)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    full=json.loads((HERE/'results.json').read_bytes())
    data=control()
    data['waves']={k:audit(RUNS/k,v['counts']) for k,v in full.items() if 'release_' in k}
    check(set(data['waves'])=={'release_m','release_t','pickrelease_m','pickrelease_t'},'complete waves only')
    path=HERE/'diagnostics.json'
    if a.write:
        path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    check(json.loads(path.read_bytes())==data,'diagnostic drift')
    print('Verified shortcut controls, coverage decomposition and length stops.')


if __name__=='__main__':
    main()
