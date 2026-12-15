"""Explicit opt-in to write a prospective roster or a summary of sealed receipts."""
import argparse
import json
from pathlib import Path

from .design import SOURCES,DESIGN,plan,PER_PROJECT,base,record,PROFILES
from .score import score

HERE = Path(__file__).resolve().parent
BOUND = (*SOURCES,'priors/replay.py')

def schedule():
    return [(i,'priors_'+k) for i,p in enumerate(base.shuffled(['tg','gt']*5,'priors-rotation'))
            for k in p]

def compare():
    actual = {}
    data = {}
    for k in base.PROFILES_USED:
        h,pairs = record.finished(record.RUNS/('priors_'+k))
        record.check((h['model'],h['manifest'])==PROFILES[k],'wrong profile')
        record.check(set(BOUND)==h['sources'].keys(),'wrong sources')
        data[k] = score(k,pairs)
        actual[k] = pairs
    last = ''
    for i,w in schedule():
        segment = actual[w[-1]][i*PER_PROJECT:(i+1)*PER_PROJECT]
        record.check(last<=segment[0][1]['started_utc'],'overlap')
        last = segment[-1][1]['finished_utc']
    return data

if __name__=='__main__':
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group()
    group.add_argument('--freeze',action='store_true')
    group.add_argument('--write',action='store_true')
    args = p.parse_args()
    if args.freeze:
        for k in base.PROFILES_USED:
            print(record.freeze('priors_'+k,*PROFILES[k],plan(k),BOUND,DESIGN)['plan_sha256'])
    else:
        result = compare()
        path = HERE/'results.json'
        if args.write:
            record.create(path,json.dumps(result,sort_keys=True,indent=2)+'\n')
        record.check(record.dump(result)==record.dump(json.loads(path.read_bytes())),'prior results')
        for key,report in result.items():
            print(key,report['pooled'])
