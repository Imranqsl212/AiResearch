"""Post hoc. Compare two different groups of four on the same 14,400 pairs.

A literal data cube is reconstructed without using legacy_analysis' groupings.
The sampling unit for the composition check is a repository namespace. Each
resample preserves every site's complete before/after and profile vectors.
"""
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from statistics import mean
from .legacy_extract import rows
from .stats import bootstrap, check, save, sensitivity

B = (0,1)
LAYOUTS = tuple(product(B,B))
AXES = ('individual','menus','presentations','original','both_rates')
N = (16,8,4,4,2)


def unpack(path, name, cases):
    """Decode the fixed eight control / stratum order from the stored answer stream.

    Each site has four layouts. Each layout contributes four controls and
    eight inference calls. A is file flip. The older prompts always put
    posterior rows in the same order as displayed settings.
    """
    raw = json.loads((path/(name+'-aid.json')).read_bytes())
    check(raw['profile']==name and raw['part']=='aid','stream identity')
    seq = iter(raw['choices'])
    result = {}
    for site in cases:
        pid = site['case']
        x,y,letters = {},{},{}
        for flip,menu in LAYOUTS:
            for _ in range(4):
                next(seq)
            for observed,high in product(B,B):
                before,after = next(seq),next(seq)
                check({before,after}<=set('AB'),'invalid archived response')
                b = observed ^ (1-high) ^ flip
                label = 'AB'[b]
                q = observed,high,flip,menu
                x[q] = int(before==label)
                y[q] = int(after==label)
                letters[q] = (before,after)
        result[pid] = x,y,letters
    check(next(seq,None) is None, 'extra input')
    return result


def groups(a):
    return (
        list(a.values()),
        [min(a[o,h,f,m] for m in B) for o,h,f in product(B, repeat=3)],
        [min(a[o,h,f,m] for f,m in LAYOUTS) for o,h in LAYOUTS],
        [min(a[o,h,f,m] for h,f in LAYOUTS) for o,m in LAYOUTS],
        [min(a[o,h,f,m] for h,f,m in product(B,repeat=3)) for o in B])


def tally(name, pid, x, y):
    before, after = groups(x), groups(y)
    for unit, n, left, right in zip(AXES,N,before,after,strict=True):
        check(len(left)==len(right)==n, 'assignment coverage')
        pairs = Counter(zip(left,right))
        yield dict(profile=name,case=pid,unit=unit,n=n,before=sum(left),after=sum(right),
                 gained=pairs[0,1],lost=pairs[1,0],unchanged_good=pairs[1,1],unchanged_bad=pairs[0,0])


def uncertainty(pairs, blocks):
    """Use paired draws. Each project contrast already averages all profiles."""
    deltas = [(r['after']-r['before']) / r['n'] for r in pairs]
    return dict(**sensitivity(deltas),**bootstrap(deltas,blocks))


def run(root):
    catalog = json.loads((root/'cells/roster.json').read_bytes())
    ids = [c['case'] for c in catalog]
    checks = {r['profile']:r for r in rows(root/'robustness.csv') if r['control_pass']}
    names = list(checks)
    passed = [n for n in names if checks[n]['control_pass']=='True']
    check(len(names)==15 and len(ids)==60,'sample')
    dep = defaultdict(list)
    for i,c in enumerate(catalog):
        dep[c['namespace']].append(i)
    blocks = list(dep.values())
    check(len(blocks)==54,'namespace frame')
    sites = {}
    histories = []
    for p in names:
        for pid, (x,y,labels) in unpack(root/'cells',p,catalog).items():
            for item in tally(p,pid,x,y):
                sites[p,pid,item['unit']] = item
            for o,h in LAYOUTS:
                b = sum(x[o,h,f,m] for f,m in LAYOUTS)
                a = sum(y[o,h,f,m] for f,m in LAYOUTS)
                histories.append(dict(profile=p,case=pid,obs=o,rate=1+8*h,before=b,after=a,
                    gained=sum(x[o,h,f,m]<y[o,h,f,m] for f,m in LAYOUTS),
                    lost=sum(x[o,h,f,m]>y[o,h,f,m] for f,m in LAYOUTS),
                    B_when_B_first=sum(labels[o,h,f,1].count('B') for f in B)))
        for u,h in zip(AXES, ('item','both_menus','all_presentations','original_block','all_eight'), strict=True):
            for k in ('before','after','gained','lost'):
                check(int(checks[p][h+'_'+k])==sum(sites[p,t,u][k] for t in ids),
                      'mismatched margins '+p+' '+h+' '+k)
    save(root/'layout_groups.csv',sites.values())
    save(root/'layout_history.csv',histories)
    groups = {'all': names,'two_7B':['c7','a7'],'other_13':[p for p in names if p not in ('c7','a7')],
              'control_pass': passed}
    cols = ('n','before','after','gained','lost','unchanged_good','unchanged_bad')
    report=[]
    cells=[]
    for label, selection in groups.items():
        for u in AXES:
            recs=[]
            for t in ids:
                recs.append({col:sum(sites[p,t,u][col] for p in selection) for col in cols})
            summary={k:sum(r[k] for r in recs) for k in cols}
            info=uncertainty(recs,blocks)
            check(summary['gained']-summary['lost']==summary['after']-summary['before'],'net')
            report.append(dict(group=label,profiles=len(selection),unit=u,**summary,**info))
        tab=Counter((r['before'],r['after']) for r in histories if r['profile'] in selection)
        for b,a in product(range(5),repeat=2):
            cells.append(dict(group=label,before=b,after=a,n=tab[b,a]))
    save(root/'layout_summary.csv',report)
    save(root/'layout_matrix.csv',cells)
    print('Verified',len(histories),'presentation groups against five previous definitions.')


if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
