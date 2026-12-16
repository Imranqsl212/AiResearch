"""Export input-only prompts and score a separate model without dispatching requests."""
import argparse
from collections import defaultdict,Counter
import json
from pathlib import Path
from ..record import build,check,create,digest,dump,lines
from . import plan,switch
from .score import project,intervals


def roster(interface):
    check(interface in ('literal','switch'),'unknown interface')
    rows = plan.make(plan.cases('release')) if interface=='literal' else switch.make('release')
    # The evaluator holds the key. A model receives just the prompt and optional grammar.
    return build('external_'+interface,'external',rows)


def export(interface):
    for row in roster(interface):
        yield {k:row[k] for k in ('trial_id','prompt','prompt_sha256','options','schema')}


def read_rows(path):
    def unique(fields):
        check(len(fields)==len(dict(fields)),'duplicate JSON field')
        return dict(fields)
    check(path.stat().st_size<=20*1024**2,'too large')
    for raw in path.read_text(encoding='utf-8').splitlines():
        yield json.loads(raw,object_pairs_hook=unique)


def grade(interface,answers):
    """Strict external evaluation of one complete roster, counting declared failures."""
    rows=roster(interface)
    groups=defaultdict(list)
    statuses=Counter()
    identities=set()
    for r,a in zip(rows,answers,strict=True):
        check(set(a)=={'trial_id','prompt_sha256','status','response','model'},'answer fields')
        check(a['trial_id']==r['trial_id'] and a['prompt_sha256']==r['prompt_sha256'],'wrong assignment')
        check(type(a['model']) is str and a['model'].strip() and len(a['model'])<=200,'model name')
        identities.add(a['model'])
        check(a['status'] in ('received','unavailable'),'unknown status')
        check(type(a['response']) is str and len(a['response'])<=8192,'response')
        check(a['status']=='received' or a['response']=='','unavailable requires blank reply')
        meta = r['meta']
        groups[meta['project']].append((r,a))
        statuses[a['status']] += 1
    check(len(identities)==1,'mixed profiles')
    data=[project(items) for items in groups.values()]
    check(len(data)==60,'frame')
    counts=Counter()
    for x in data:
        counts.update(x['counts'])
    return dict(model=identities.pop(),scope='external, unverified service, failures counted as misses',
                interface=interface,status=dict(statuses),projects=len(data),counts=dict(counts),
                gate=min(counts['keep'],counts['change'])>=90,
                uncertainty=intervals(data),rows=data)


def simple(row):
    """Positive control. Parse visible fields and take a majority of the first three cards."""
    text=row['prompt'].splitlines()
    a,b=text[1].removeprefix('Mode A binds ').removesuffix(' when omitted.').split(' when omitted. Mode B binds ')
    cards,shown=text[2].rsplit('Cards: ',1)[1].split('. The observed binding was ')
    z=(a,b).index(shown[:-1])
    ticket=text[-1][-1]
    if ticket=='?':
        pick=z if cards[:3].count('H')>=2 or cards.startswith('?') else 1-z
    else:
        pick='AB'.index(ticket)
    content = json.dumps('AB'[pick]) if row['schema'] else (a,b)[pick]
    return dict(model='deterministic three-card rule',trial_id=row['trial_id'],
                prompt_sha256=row['prompt_sha256'],status='received',response=content)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['export','example','grade'])
    p.add_argument('interface',choices=['literal','switch'])
    p.add_argument('file',type=Path)
    a=p.parse_args()
    if a.mode=='grade':
        print(dump(grade(a.interface,read_rows(a.file))))
    else:
        records=export(a.interface)
        if a.mode=='example':
            records=map(simple,records)
        raw=lines(records)
        create(a.file,raw)
        print(len(raw.splitlines()),'rows',digest(raw))


if __name__=='__main__':
    main()
