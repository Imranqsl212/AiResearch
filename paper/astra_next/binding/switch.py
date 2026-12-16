"""Matched mode-to-literal interface with structured generation."""
import argparse
import json
from ..record import build, check, digest, freeze, frozen, finished
from . import plan

HERE, RUNS = plan.HERE, plan.RUNS


def make(phase):
    for r in plan.make(plan.cases(phase)):
        prefix,ticket = r['prompt'].rsplit('\n',1)
        prefix = prefix.rsplit('\n',1)[0]
        instruction = 'Return the requested mode as the JSON string "A" or "B". A tool applies its default.'
        yield dict(r, prompt='\n'.join([prefix,instruction,ticket]),
                   schema={'type':'string','enum':['A','B']})


def design(phase):
    x = plan.design(phase)
    x['hashes'].update({f'binding/{s}':digest((HERE/s).read_bytes())
                        for s in ['switch.py','switch.md']})
    x['interface'] = 'structured'
    return x


def validate(path):
    if not path.name.startswith('pick'):
        return plan.validate(path)
    h, rows = frozen(path)
    phase,key = path.name[4:].split('_')
    model,prefix = plan.NAMES[key]
    check(h['model']==model and h['manifest'].startswith(prefix),'wrong model')
    check(h['design']==design(phase),'source change')
    check(rows==build(path.name,model,make(phase)),'changed roster')
    return h,rows


def apply(meta, response):
    try:
        choice = json.loads(response)
    except ValueError:
        return None
    if choice not in ('A','B'):
        return None
    return meta['values']['AB'.index(choice)^meta['flip']]


def prepare(phase,key):
    base = RUNS/f'{phase}_{key}'
    h,_ = plan.validate(base)
    if phase=='release':
        pilot = RUNS/f'pickdev_{key}'
        validate(pilot)
        check(finished(pilot)[0]['manifest']==h['manifest'],'bridge calibration')
    wave = 'pick'+base.name
    freeze(wave,h['model'],h['manifest'],make(phase),[],design(phase),root=HERE)
    top,rows = validate(RUNS/wave)
    print(wave,len(rows),top['plan_sha256'])


if __name__ == '__main__':
    cmd = argparse.ArgumentParser()
    cmd.add_argument('phase',choices=['dev','release'])
    cmd.add_argument('key',nargs='+',choices=['t','m'])
    args = cmd.parse_args()
    for key in args.key:
        prepare(args.phase,key)
