"""How much do the retrospective results depend on the mix of model tags?"""
from collections import Counter,defaultdict
from fractions import Fraction as F
import json
from math import lcm
from pathlib import Path
from statistics import mean
from .legacy_extract import rows
from .stats import check,save,bootstrap,sensitivity

PREFIXES={'qwen2.5':'Qwen2.5','granite':'Granite','mistral':'Mistral','phi4':'Phi-4','smollm2':'SmolLM2'}
COUNTS=(8,3,2,1,1)


def label(tag):
    names=[v for p,v in PREFIXES.items() if tag.casefold().startswith(p)]
    check(len(names)==1,'unmapped model tag')
    return names[0]


def weights(tags):
    """Weights are across tested profiles within a site. Never resample tags."""
    names=sorted(tags)
    sizes=Counter(tags.values())
    check(len(sizes)>1,'empty or singleton grouping')
    def fixed(subset):
        return {p:F(1,len(subset)) for p in subset}
    yield 'profiles','all',fixed(names)
    yield 'balanced','all',{p:F(1,len(sizes)*sizes[tags[p]]) for p in names}
    for g in sorted(sizes):
        yield 'only',g,fixed([p for p in names if tags[p]==g])
        yield 'omit',g,fixed([p for p in names if tags[p]!=g])


def estimate(cells,group,ids,unit):
    check(sum(group.values())==1,'profile weights')
    result=[]
    for pid in ids:
        obs=[(cells[p,pid,unit],w) for p,w in group.items()]
        n=16 if unit=='individual' else 4
        check(all(int(r['n'])==n for r,w in obs),'site size')
        a,b,g,l=[sum(int(r[k])*w for r,w in obs)/n for k in ('before','after','gained','lost')]
        check(b-a==g-l and 0<=a<=1 and 0<=b<=1,'transitions')
        result.append((a,b,b-a))
    return result


def calculate(root):
    roster=json.loads((root/'cells/roster.json').read_bytes())
    namespaces=defaultdict(list)
    for i,c in enumerate(roster):
        namespaces[c['namespace']].append(i)
    ids=[c['case'] for c in roster]
    blocks=list(namespaces.values())
    check(len(set(ids))==len(ids)==60 and len(blocks)==54,'site set')
    checks={r['profile']:r['control_pass']=='True' for r in rows(root/'robustness.csv')
            if r['control_pass']}
    group={}
    for p in sorted(checks):
        a,b=(json.loads((root/'cells'/(p+'-'+suffix+'.json')).read_bytes())
             for suffix in ('aid','display'))
        check(a['profile']==b['profile']==p and a['model']==b['model'] and
              a['manifest']==b['manifest'],'model provenance')
        group[p]=label(a['model'])
    check(Counter(group.values())==Counter(dict(zip(PREFIXES.values(),COUNTS,strict=True))),
          'expected five tag groups')
    cells={(r['profile'],r['case'],r['unit']):r for r in rows(root/'layout_groups.csv')}
    declared={r['unit']:r for r in rows(root/'layout_summary.csv') if r['group']=='all'}
    summary=[]
    for mode,tag,scale in weights(group):
        for unit in ('individual','presentations'):
            estimates=estimate(cells,scale,ids,unit)
            before,after,values=zip(*estimates)
            # Integer sums keep tied resamples exact and avoid repeatedly adding fractions.
            den=lcm(*(v.denominator for v in values))
            resampled=bootstrap([int(x*den) for x in values],blocks)
            info={k:float(v) if isinstance(v,F) else v for k,v in sensitivity(values).items()}
            info.update(blocks=resampled["blocks"],
                        low_pp=resampled["low_pp"]/den,high_pp=resampled["high_pp"]/den)
            if mode=='profiles':
                for key in ('delta_pp','low_pp','high_pp'):
                    check(abs(float(declared[unit][key])-info[key])<1e-8,'profile mean '+key)
            summary.append(dict(weighting=mode,tag=tag,unit=unit,profiles=len(scale),
                                passed=sum(checks[p] for p in scale),
                                before_pct=float(100*mean(before)),after_pct=float(100*mean(after)),**info))
    for unit in ('individual','presentations'):
        lines={r['tag']:r for r in summary if r['unit']==unit and r['weighting']=='only'}
        balanced,=[r for r in summary if r['unit']==unit and r['weighting']=='balanced']
        for key in ('before_pct','after_pct','delta_pp'):
            check(abs(mean(r[key] for r in lines.values())-balanced[key])<1e-8,'profile mix')
    save(root/'profile_weights.csv',summary)
    print(len(summary),'paired estimates by representation and tag weighting')


if __name__=='__main__':
    import sys
    calculate(Path(sys.argv[1]))
