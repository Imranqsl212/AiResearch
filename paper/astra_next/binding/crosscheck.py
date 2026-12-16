"""Recount from the two sealed JSON streams and splice receipts without the main scorer."""
from collections import defaultdict, Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
from ..record import check
from ..source_patch.replay import receipt

HERE = Path(__file__).resolve().parent
SIDES = ('old','new')


def unpack(folder, key):
    data = gzip.decompress((folder/f'{key}.jsonl.gz').read_bytes())
    obj = json.loads((folder/('freeze.json' if key=='plan' else 'seal.json')).read_bytes())
    check(hashlib.sha256(data).hexdigest()==obj['plan_sha256' if key=='plan' else 'events'],'digest')
    for line in data.splitlines():
        yield json.loads(line)


def destination_text(answer, order):
    try:
        choice = json.loads(answer)
    except ValueError:
        return None
    if choice == 'A':
        return order[0]
    if choice == 'B':
        return order[1]
    return None


def reconstruct(folder, cases, partial=None):
    table = defaultdict(dict)
    plan = list(unpack(folder,'plan'))
    if partial is None:
        events = list(unpack(folder,'events'))
        check(len(events)==20*len(cases),'incomplete')
    else:
        blob = gzip.decompress((folder/'prefix.jsonl.gz').read_bytes())
        check(hashlib.sha256(blob).hexdigest()==partial['events'],'prefix digest')
        events = [json.loads(line) for line in blob.splitlines()]
        last = events.pop()
        check(len(events)==540 and last['status']=='started' and
              last['trial_id']==plan[270]['trial_id']==partial['unresolved'],'prefix boundary')
        plan = plan[:270]
    for row,start,end in zip(plan,events[::2],events[1::2],strict=True):
        check(row['trial_id']==start['trial_id']==end['trial_id'] and end['status']=='received','join')
        m = row['meta']
        c = cases[m['project']]
        lines = row['prompt'].splitlines()
        names = [c[s]['default'] for s in SIDES]
        order = names[::-1] if m['flip'] else names
        check(lines[1]==f"Mode A binds {order[0]} when omitted. Mode B binds {order[1]} when omitted.",'choices')
        check(lines[0].endswith(c['function']+c[SIDES[m['start']]]['signature']+'.'),'start')
        display = names[m['shown']]
        check(lines[2].endswith('The observed binding was '+display+'.'),'output')
        trace = re.search(r'Cards: ([HF?]{10})\.',lines[2])[1]
        ticket = lines[-1].removeprefix('Ticket: ')
        answer = end['response']
        if folder.name.startswith('pick'):
            answer = destination_text(answer,order)
        dest = receipt(c['project'],m['start'],answer)
        observed = -1 if dest is None else dest['target']
        expected = None if ticket=='?' else names.index(order['AB'.index(ticket)])
        key = (m['flip'],expected,trace.count('H'))
        cells = table[c['project']]
        check(key not in cells,'duplicate')
        cells[key] = (observed,end['response'])
    return table


def tally(cells, s, z):
    hits = Counter()
    check(len(cells)==10,'wrong block')
    for f in range(2):
        a, b = cells[f,s,5], cells[f,1-s,5]
        hits['keep'] += int(a[0]==s)
        hits['change'] += int(b[0]==1-s)
        hits['collision'] += int(a[1]==b[1])
        hits['both'] += int((a[0],b[0])==(s,1-s))
        hits['optimal'] += int(cells[f,None,9][0]==z and cells[f,None,1][0]!=z
                               and cells[f,None,1][0]>=0)
        for honors in (1,9):
            for i in range(10):
                # Enumerate every card given the observed producer and equal request priors.
                target = z if i<honors else 1-z
                for view, count in [('raw',honors),('masked',0)]:
                    metric = 'preserve' if s==target else 'repair'
                    hits[view+'_'+metric] += int(cells[f,None,count][0]==target)
    hits['both_labels'] = int(hits['both']==2)
    hits['reversal'] = int(hits['optimal']==2)
    hits['unmatched'] = sum(y<0 for y,_ in cells.values())
    return hits


def main():
    cases = {c['project']:c for c in json.loads((HERE.parent/'release_expansion/cases.json').read_bytes())[:60]}
    products = json.loads((HERE/'results.json').read_bytes())
    n = 0
    for wave,p in products.items():
        if 'release_' not in wave:
            continue
        table = reconstruct(HERE/'runs'/wave,cases)
        check(set(table)==set(cases) and len(p['rows'])==len(cases),'frame')
        counts = Counter()
        for row in p['rows']:
            t = tally(table[row['project']],row['start'],row['shown'])
            check(all(row['counts'][k]==v for k,v in t.items()),'per-case mismatch')
            counts.update(t)
        check(all(p['counts'][k]==v for k,v in counts.items()),'total mismatch')
        n += 10*len(cases)
    check(n==2400,'release coverage')
    partial = json.loads((HERE/'closure.json').read_bytes())['release_c']
    table = reconstruct(HERE/'runs/release_c',cases,partial)
    check(len(table)==len(partial['projects'])==27,'prefix coverage')
    counts = Counter()
    for row in partial['projects']:
        t = tally(table[row['project']],row['start'],row['shown'])
        check(all(row['counts'][k]==v for k,v in t.items()),'prefix mismatch')
        counts.update(t)
    check(all(partial['counts'][k]==v for k,v in counts.items()),'prefix totals')
    n += 10*len(table)
    print('Checked',n,'release responses against source destinations and enumerated cards')


if __name__=='__main__':
    main()
