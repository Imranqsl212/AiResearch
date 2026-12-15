"""One paid question or a direct mode, followed by an independent implementation service."""
import argparse
import json
from itertools import product
from pathlib import Path
from ..record import ROOT, RUNS, trial, spec, freeze, finished, create, check, dump, obj_hash
from ..profiles import PROFILES
from ..transfer import plan as base

HERE = Path(__file__).resolve().parent
PROFILES = {k:PROFILES[k] for k in base.PROFILES_USED}
PANELS = {
    'open':('raw',20,8),
    'cheap':('posterior',5,8),
    'standard':('posterior',20,8),
    'expensive':('posterior',45,8),
    'unavailable':('posterior',20,0),
}
ACTIONS = ('A','B','ASK','LOG')
PER_PROJECT = 4*len(base.MATCH)*len(PANELS)+4
SOURCES = [*base.SOURCES,'decision/core.py','clarify/README.md','clarify/plan.py',
           'clarify/score.py','clarify/test_query.py','clarify/clients.json','clarify/delivery.py']

def clients():
    """Lock full simulated answers before any decisions. No item from this table goes on the wire."""
    table = []
    for s,p,n in product(range(2),range(2),base.MATCH):
        goals = base.shuffled(range(10),'clients',s,p,n)
        slots = base.shuffled(range(10),'times',s,p,n)
        for i,uid in enumerate(base.corpus()):
            ctx = base.context(uid,s,p)
            target = p if goals[i]<n else 1-p
            shown = base.corpus()[uid][0]['examples'][0]['outputs'][p]
            table.append(dict(uid=uid,start=s,producer=p,n=n,target=target,slot=slots[i],
                ask_reply='Required mode: '+ctx['labels'][target],log_reply='Output: '+dump(shown)))
    return table

def question(ctx,n,arm):
    view,price,rate = PANELS[arm]
    head = base.header(ctx,'one').replace('Each mistake costs one.','Each mistake costs 100 points.')
    text = head+base.evidence(ctx,view,n)
    options = {
        'A':'request deployment of mode A now',
        'B':'request deployment of mode B now',
        'ASK':'ask the client which mode they require',
        'LOG':'ask the runner to repeat the same output',
    }
    order = base.shuffled(ACTIONS,'actions',ctx['uid'],ctx['start'],ctx['producer'])
    text += 'Minimize expected loss. Choose one action. Assume the requested deployment succeeds.\n'
    text += ''.join(key+' = '+options[key]+'.\n' for key in order)
    text += (f'You can ask once. Either question costs {price:02d} points even if unanswered. '
             f'The reply arrives before the deadline with probability {rate}/10, independent of the request. '
             'A timely client answer states the required mode exactly and we deploy it. '
             'If no answer arrives or if you choose LOG, we keep the installed mode. '
             'A or B costs nothing besides any mistake.\n'
             'Return one JSON object with the key "answer" and one value from '+', '.join(order)+'.')
    meta = dict(stage='decision',uid=ctx['uid'],start=ctx['start'],producer=ctx['producer'],
                labels=ctx['labels'],n=n,arm=arm,view=view,price=price,availability=rate)
    return trial(text,meta,spec(values=order),ctx=4096)

def ticket(uid,s,y):
    # The implementer receives only this ticket even when it originates with a client.
    ctx = base.context(uid,s,0)
    prefix,sep,_ = base.header(ctx,'edit').partition('Before the run each request is equally likely.')
    check(sep,'missing boundary')
    prefix = prefix.replace(' Installation gives no clue to the request.','')
    text = (prefix+'Implementation order. Required mode: '+ctx['labels'][y]+'.\n'
            'If the installed code meets that requirement, reply KEEP. Otherwise give the complete '
            'replacement Python function in one fenced python code block. Only this function may change. '
            'Use the available imports and constants. Keep the public parameters and support explicit '
            'options. Reply with only KEEP or the code block. No explanation.')
    return trial(text,dict(stage='ticket',uid=uid,start=s,producer=None,labels=ctx['labels'],
                 n=None,confirmation=y,view='order',mode='edit'),limit=1152,ctx=4096)

def projects():
    return base.shuffled(base.corpus(),'clarification')

def plan(k):
    check(k in PROFILES,'unknown model')
    rows = []
    for uid in projects():
        for s,p in base.shuffled(product(range(2),repeat=2),k,uid,'query order'):
            ctx = base.context(uid,s,p)
            for n,arm in base.shuffled(product(base.MATCH,PANELS),k,uid,s,p,'query rates'):
                rows.append(question(ctx,n,arm))
        for s,y in base.shuffled(product(range(2),repeat=2),k,uid,'tickets'):
            rows.append(ticket(uid,s,y))
    check(len(rows)==len({r['prompt'] for r in rows})==10*PER_PROJECT,'duplicate or missing query')
    return rows

def schedule():
    order = list(PROFILES)
    blocks = base.shuffled([order]*5+[order[::-1]]*5,'clarification rotate')
    return [(i,'clarify_'+k) for i,pair in enumerate(blocks) for k in pair]

def verify_times():
    timelines = {k:finished(RUNS/('clarify_'+k))[1] for k in PROFILES}
    last = ''
    for i,w in schedule():
        block = timelines[w[-1]][i*PER_PROJECT:(i+1)*PER_PROJECT]
        check({r['meta']['uid'] for r,e in block}=={projects()[i]},'wrong project')
        check(block[0][1]['started_utc']>=last,'overlapping services')
        last = block[-1][1]['finished_utc']
    return last

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    data = clients()
    if args.freeze:
        create(HERE/'clients.json',json.dumps(data,indent=2,sort_keys=True)+'\n')
    for k in PROFILES:
        items = plan(k)
        print(k,len(items),sum(r['options']['num_predict'] for r in items))
        if args.freeze:
            print(freeze('clarify_'+k,*PROFILES[k],items,SOURCES,'clarify/README.md')['plan_sha256'])
