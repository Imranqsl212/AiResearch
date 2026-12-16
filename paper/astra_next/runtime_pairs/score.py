"""Classify stored caller observations. Offline, including for non-macOS readers."""
from collections import Counter
import argparse
import ast
import json
from ..record import check, digest, dump
from ..source_patch.replay import frame, PRODUCT, SIDES
from .run import HERE, OUTPUT, PANEL


def evaluate(data):
    check(data['driver']==digest((HERE/'child.py').read_bytes()),'driver')
    check(data['policy']==digest((HERE.parent/'trees/child.py').read_bytes()),'isolation policy')
    check(set(data['records'])==set(PANEL),'panel')
    cases = {c['project']:c for c in frame()}
    verified = json.loads(PRODUCT.read_bytes())
    scores, summary = {}, Counter()
    for package in PANEL:
        case = cases[package]
        group = data['records'][package]
        options = [ast.literal_eval(case[side]['default']) for side in SIDES]
        observed = {}
        check(set(group)=={'old','old_patch','new','new_patch'},'four files')
        for name,row in group.items():
            side = name.split('_')[0]
            changed = '_patch' in name
            which = SIDES.index(side)^int(changed)
            check(row['target']==verified[package][side]['patched_sha256' if changed else 'keep_sha256'],
                  'unverified edit')
            check(len(row['tree'])==64 and len(row['calls'])==6,'incomplete tree')
            for i,response in enumerate(row['calls']):
                probe,slot = divmod(i,3)
                choice = (None,0,1)[slot]
                check((response['probe'],response['choice'])==(probe,choice),'assignment')
                val = options[which if choice is None else choice]
                expected = [type(val).__name__,repr(val)]
                check(all(v==expected for v in response['seen']),'entry mismatch')
                entry = bool(response['seen'])
                obs = response['observation']
                check(obs[0] in ('ok','error') and (entry or obs[0]=='error'),'missing trace')
                observed[probe,name,choice] = dump(obs) if entry else None
                summary['calls'] += 1
                summary['traced'] += entry
        scores[package]=[]
        for probe in (0,1):
            complete = all(v is not None for (q,_,_),v in observed.items() if q==probe)
            pair = [observed[probe,side,None] for side in SIDES]
            if not complete:
                label='incomplete'
            elif any(json.loads(v)[0]!='ok' for v in pair):
                label='exception'
            else:
                label='same' if pair[0]==pair[1] else 'different'
            summary[label] += 1
            record = dict(status=label)
            if complete:
                for i,side in enumerate(SIDES):
                    moved = observed[probe,side+'_patch',None]
                    stable = [observed[probe,side,x]==observed[probe,side+'_patch',x] for x in (0,1)]
                    hit = moved==pair[1-i] and all(stable)
                    record[side] = dict(other=moved==pair[1-i],stable=stable,pass_all=hit)
                    summary[label+'_matches'] += hit
                    summary['stable_overrides'] += sum(stable)
                    summary['tested_overrides'] += 2
            scores[package].append(record)
    return dict(outcomes=scores,counts=dict(summary))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    scores=evaluate(json.loads(OUTPUT.read_bytes()))
    report=HERE/'results.json'
    if args.write:
        report.write_text(json.dumps(scores,indent=2,sort_keys=True)+'\n')
    check(json.loads(report.read_bytes())==scores,'caller summary changed')
    print(scores['counts'])


if __name__=='__main__':
    main()
