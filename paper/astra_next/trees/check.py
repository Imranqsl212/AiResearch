"""Replay the full-source relevance checks without running any submitted program."""
from collections import Counter
import json
from .suite import HERE,selectors
from ..record import check, digest

def allowed(reference,candidate):
    """Each mode requires every upstream test passed by that mode's reference."""
    keys = reference[0]['tests'].keys()
    if candidate['status']!='ok' or candidate['tests'].keys()!=keys:
        return [False,False]
    return [all(t['result']!='passed' or candidate['tests'][name]['result']=='passed'
                for name,t in run['tests'].items()) for run in reference]

def summarize():
    matrix = json.loads((HERE/'references.json').read_bytes())
    pins = json.loads((HERE.parent/'upstream/source-audit.json').read_bytes())
    check(len(matrix)==len(pins)==12,'revision count')
    totals = Counter()
    detail = {}
    for row in pins:
        u,i = row['id'],row['source_index']
        key = u+'-'+str(i)
        a,b = matrix[key]
        check([a['module'],b['module']]==row['spliced_module_sha256'],'module mismatch')
        check(a['status']==b['status']=='ok' and a['tests'].keys()==b['tests'].keys(),'coverage')
        stats = Counter()
        for name,x in a['tests'].items():
            y = b['tests'][name]
            check(x['called']==y['called'],'runtime exposure differs')
            check(x['result'] in ('failed','passed') and y['result'] in ('failed','passed'),'test skipped')
            check(not name.startswith('/') and '/Users/' not in name and '/private/' not in name,'local path')
            check((x,y)[i]['result']=='passed','unmodified source fails')
            stats['nodes'] += 1
            stats['called'] += int(x['called'])
            if x['result']!=y['result']:
                check(x['called'],'indirect differential failure')
                stats['different'] += 1
            elif x['called']:
                stats['both_called_passed'] += 1
        check(stats['called']>0 and stats['both_called_passed']>0,'untested function')
        for j in [0,1]:
            check(allowed([a,b],(a,b)[j])[j],'false rejection')
        totals.update(stats)
        detail[key] = dict(stats)
    check(totals['called']==totals['different']+totals['both_called_passed'],'partition')
    return {'by_revision':detail,'counts':dict(totals)}

if __name__=='__main__':
    print(json.dumps(summarize(),indent=2))
