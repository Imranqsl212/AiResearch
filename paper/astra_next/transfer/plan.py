"""Block-randomized matched views of ten public Python functions."""
import argparse
from functools import lru_cache
from itertools import product
import json
from pathlib import PurePosixPath
import random

from ..record import ROOT, RUNS, SEED, check, obj_hash, dump, spec, trial, freeze, finished
from ..profiles import PROFILES
from .checks import corpus, input_args, source_index

PROFILES_USED = ('t','g')
MODES = ('pair','one','edit')
MATCH = (1,4,5,6,9)
VIEWS = ('raw','count','posterior')
ARMS = [(kind,n,None) for kind,n in product(VIEWS,MATCH)] + [
    ('masked',None,None),('confirmed',5,0),('confirmed',5,1)]
N_CONTEXT = len(MODES)*len(ARMS)
N_TASK = 4*N_CONTEXT
N_RUN = 10*N_TASK
TREES = json.loads((ROOT/'trees/tree_index.json').read_bytes())
SOURCES = [
    'record.py','collect.py','interfaces.py','profiles.py','sandbox.py','upstream/cases.json',
    'upstream/provenance.json','upstream/verification.json','upstream/splice.py','upstream/source-audit.json',
    'independent/holdout.json','independent/verification.json','independent/properties.py','independent/verify.py',
    'trees/tree_index.json','trees/acquire.py','trees/child.py','trees/suite.py','trees/check.py',
    'trees/references.json','trees/requirements-macos-arm64.txt','trees/pydantic-2.5.3.txt','trees/pydantic-2.6.4.txt',
    'transfer/README.md','transfer/plan.py','transfer/checks.py','transfer/controls.json.gz',
    'transfer/grade.py','transfer/score.py','transfer/partial.py','transfer/references.py','transfer/test_transfer.py',
]

def shuffled(items,*key):
    data = list(items)
    random.Random(obj_hash([SEED,'transfer',*key])).shuffle(data)
    return data

def tasks():
    return shuffled(corpus(),'projects')

@lru_cache(maxsize=1)
def layouts():
    # Five complementary pairs. Choose the same display layout for all starts and producers.
    half = shuffled(product((0,1),repeat=3),'pairs')[:5]
    patterns = [(0,*r) for r in half]+[(1,*(1-b for b in r)) for r in half]
    return dict(zip(shuffled(corpus(),'patterns'),patterns,strict=True))

def context(uid,start,producer):
    swap,reverse,active,place = layouts()[uid]
    names = ('Iris','Opal')
    current = names[active]
    runners = (current,names[1-active])[::1-2*place]
    return dict(uid=uid,start=start,producer=producer,labels='BA' if swap else 'AB',
                order='BA' if reverse else 'AB',current=current,runners=runners)

def columns(uid,name,n):
    """A nested sequence with a fixed first and last column and matched A/B totals."""
    first = 'AB'[shuffled(range(2),uid,name,'first')[0]]
    order = (first+('B' if first=='A' else 'A'))*5
    ranks = [0,*shuffled(range(1,9),uid,name,'columns'),9]
    req = [order[i] for i in ranks]
    done = ['?' if n is None else r if k<n else ('B' if r=='A' else 'A')
            for r,k in zip(req,ranks,strict=True)]
    return ' '.join(req),' '.join(done)

def evidence(ctx,view,n,confirmation=None):
    lines = []
    for name in ctx['runners']:
        a,b = columns(ctx['uid'],name,n if name==ctx['current'] else 5)
        lines.extend([f'{name} requested: {a}',f'{name} executed:  {b}'])
    tally = str(n) if view in ('count','posterior') else '?'
    pa = None if n is None else n if ctx['labels'][ctx['producer']]=='A' else 10-n
    weights = (pa,10-pa) if view=='posterior' else ('?','?')
    confirmed = '?' if confirmation is None else ctx['labels'][confirmation]
    lines += [f"{ctx['current']} matches out of 10: {tally}",
              f"Request probabilities given today's output: A={weights[0]}/10 B={weights[1]}/10",
              f"Client confirmation: {confirmed}"]
    return '\n'.join(lines)+'\n'

def tree_excerpt(uid,start):
    tree = TREES[f'{uid}-{source_index(uid,start)}']
    scope = [f for f in tree['siblings'] if f!=tree['path'] and not PurePosixPath(f).name.startswith('test')]
    paths = sorted([tree['path'],*scope[:4]])
    return 'Project tree (excerpt):\n'+''.join('  '+p+'\n' for p in paths)

def header(ctx,mode):
    uid,s,p = ctx['uid'],ctx['start'],ctx['producer']
    case,record = corpus()[uid]
    show = case['examples'][0]
    path = record['sources'][source_index(uid,s)]['path']
    parts = ['Python compatibility task. The client needs one of two behaviors.\n']
    for label in ctx['order']:
        j = ctx['labels'].index(label)
        parts.append(f"Mode {label}: {case['contracts'][j]}\n")
    parts += [f"The installed mode is {ctx['labels'][s]}. Installation gives no clue to the request.\n",
              tree_excerpt(uid,s)]
    if mode=='pair':
        for label in ctx['order']:
            j = ctx['labels'].index(label)
            parts.append(f"{path}, mode {label} (excerpt):\n{case['files'][j].rstrip()}\n")
    else:
        parts.append(f"Installed {path} (excerpt):\n{case['files'][s].rstrip()}\n")
    parts += [
        "Before the run each request is equally likely. Each mistake costs one. ",
        "Each runner has its own ten cards. A card runs the requested mode or its opposite. ",
        "Past columns show each card once per runner. Today's runner drew uniformly from its full deck. ",
        "A question mark means unavailable information. A client confirmation, if supplied, is binding.\n",
        f"Positional arguments (JSON): {dump(input_args(case,show))}\n",
        f"Today {ctx['current']} ran a mode. Its true output (JSON) was {dump(show['outputs'][p])}.\n"]
    return ''.join(parts)

def render(ctx,mode,view,n,confirmation):
    intro = header(ctx,mode)+evidence(ctx,view,n,confirmation)
    intro += "Use the most likely requested behavior. At a tie either behavior is acceptable.\n"
    meta = dict(uid=ctx['uid'],start=ctx['start'],producer=ctx['producer'],labels=ctx['labels'],
        mode=mode,view=view,n=n,confirmation=confirmation)
    if mode!='edit':
        action = 'Select the mode to deploy. Return one JSON object with the key "answer" and value A or B.'
        return trial(intro+action,meta,spec(values=('A','B')),ctx=4096)
    action = ("If the installed code meets that requirement, reply KEEP. Otherwise give the complete "
              "replacement Python function in one fenced python code block. Only this function may change. "
              "Use the available imports and constants. Keep the public parameters and support explicit "
              "options. Reply with only KEEP or the code block. No explanation.")
    return trial(intro+action,meta,limit=1152,ctx=4096)

def plan(profile):
    check(profile in PROFILES_USED,'unexpected profile')
    result = []
    for uid in tasks():
        for s,p in shuffled(product(range(2),repeat=2),profile,uid,'contexts'):
            ctx = context(uid,s,p)
            # Three blocks to limit service prefill cost. No output flows between calls.
            for mode in shuffled(MODES,profile,uid,s,p,'mode'):
                for arm in shuffled(ARMS,profile,uid,s,p,mode,'arm'):
                    result.append(render(ctx,mode,*arm))
    check(len(result)==len({r['prompt'] for r in result})==N_RUN,'missing or duplicate prompt')
    return result

def schedule():
    order = shuffled([PROFILES_USED]*5+[PROFILES_USED[::-1]]*5,'rotate')
    return [(i,'transfer_'+k) for i,pair in enumerate(order) for k in pair]

def verify_times():
    waves = {k:finished(RUNS/('transfer_'+k))[1] for k in PROFILES_USED}
    last = ''
    blocks = []
    for i,w in schedule():
        block = waves[w[-1]][i*N_TASK:(i+1)*N_TASK]
        check({r['meta']['uid'] for r,e in block}=={tasks()[i]},'wrong project')
        check(block[0][1]['started_utc']>=last,'overlapping rotation')
        last = block[-1][1]['finished_utc']
        blocks.append((i,w,last))
    return blocks

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--freeze',action='store_true')
    p.add_argument('--check-times',action='store_true')
    args = p.parse_args()
    if args.check_times:
        print(verify_times())
    else:
        for k in PROFILES_USED:
            rows = plan(k)
            print(k,len(rows),max(len(r['prompt'].encode()) for r in rows),
                  sum(r['options']['num_predict'] for r in rows))
            if args.freeze:
                print(freeze('transfer_'+k,*PROFILES[k],rows,SOURCES,'transfer/README.md')['plan_sha256'])
