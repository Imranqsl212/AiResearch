"""Sharp marginal extrema for undelivered edit responses in a stopped prefix."""
import argparse
from pathlib import Path
from .plan import plan, PROFILES_USED
from .grade import score_all
from .score import weights,effective
from ..record import dump, check

def bound(template,completed):
    check(len(completed)<=len(template),'impossible prefix')
    stats = {(v,k):[0,0,0] for v in ('raw','masked') for k in ('preservation','repair')}
    per_project = {}
    for i,row in enumerate(template):
        g = row['meta']
        result = completed[i] if i<len(completed) else None
        if result:
            check(all(result[k]==v for k,v in g.items()),'wrong order')
        if g['mode']!='edit' or g['view'] not in ('raw','masked'):
            continue
        if result:
            per_project.setdefault(g['uid'],[]).append(result)
        for offset,(k,mass) in enumerate(zip(('preservation','repair'),weights(g),strict=True)):
            entry = stats[g['view'],k]
            entry[2] += mass
            if result is None:
                entry[1] += mass
            elif effective(result)==(g['start']^offset):
                entry[0] += mass
                entry[1] += mass
    bounds = {}
    for k in ('preservation','repair'):
        lo1,hi1,n1 = stats['raw',k]
        lo0,hi0,n0 = stats['masked',k]
        bounds[k] = [lo1/n1-hi0/n0,hi1/n1-lo0/n0]
    paired = [u for u,v in per_project.items() if len(v)==24]
    pairs = [r for u in paired for r in per_project[u]]
    result = None
    if paired:
        # The primary contrast requires just the two views.
        from .score import select,aggregate,delta
        result = delta(aggregate(select(pairs,view='raw')),aggregate(select(pairs,view='masked')))
    return dict(delivered=len(completed),scheduled=len(template),
        tenths={v+'_'+k:x for (v,k),x in stats.items()},raw_minus_masked=bounds,
        completed_primary_projects=sorted(paired),paired_project_contrast=result)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute-in',type=Path,required=True)
    args = parser.parse_args()
    rows = score_all(args.execute_in,partial=True)['profiles']
    print(dump({k:bound(plan(k),rows[k]) for k in PROFILES_USED}))
