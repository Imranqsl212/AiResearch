"""Recount only the assigned module confirmations from a handwritten return table.
Use Python without optimization. No project imports or live calls.
Only standard library. Treat source, plans, receipts and answers strictly as data.
"""
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
if not __debug__:
    raise RuntimeError('Use Python without -O')
SRC = ROOT / 'module_scope' / 'source.json'
CONTROLS = ROOT / 'mechanical' / 'controls.json'
MODULES = json.loads(SRC.read_bytes())
SEEN = {
    'U01': ('f7917dc7d3f56f3ccbed9df2e45d81bc417d48c504893fabebd4969496a8ff71',
            '43e2fa3c4fbaeea237e59abe171dec8061489f896e0effdaad823b6f2df95d90'),
    'U07': ('6bc7f12ae75b5cfae3b71a5b7a7a0cc3b83301ca36a247d4d3bd934e42f3c3e1',
            '076f5f4d90e72542150463cd4698c02e95f704dd7aa4a3f15ff83c1b40df08b3'),
    'U09': ('3103ecc34bb68362d4fbc0414fb2b40ce946b40848c68287403e1f5a5b4a9656',
            '07771ea1c15023b161b98ed6726fa4183127d90522d9fb629057dec8362c113a')
}
# Static transcription from the complete modules. One pair per unbound flippable
# parameter. Lists preserve both definition order and parameter order.
HAND = {
    'U01': [[], []],
    'U07': [
        [('strip_punc.all', 'rock-and-roll', 'rockandroll'),
         ('lowerstrip.all', 'rock-and-roll', 'rockandroll')],
        [('strip_punc.all', 'rockandroll', 'rock-and-roll'),
         ('lowerstrip.all', 'rock-and-roll', 'rockandroll')]
    ],
    'U09': [
        [('smart_truncate.word_boundary', 'blue pl', 'blue'),
         ('smart_truncate.save_order', 'blue pl', 'blue pl')],
        [('smart_truncate.word_boundary', 'blue', 'blue pl'),
         ('smart_truncate.save_order', 'blue', 'blue')]
    ]
}
for options in HAND['U09']:
    options.extend(('slugify.' + name, 'blue-planet', 'blue-planet')
                   for name in ('decimal', 'hexadecimal', 'word_boundary', 'save_order', 'lowercase', 'allow_unicode'))

EXAMPLES = {
    'U01': (['XMLParser'], ['xmlparser', 'xml_parser']),
    'U07': (['  [rock-and-roll!]  '], ['rock-and-roll', 'rockandroll']),
    'U09': (['blue planet', 7], ['blue pl', 'blue'])
}
# Scorer side only, except that the oracle is explicitly told the entry name.
ENTRY = {'U01':'to_snake', 'U07':'strip_punc', 'U09':'smart_truncate'}
METHODS = ('unique', 'first', 'last', 'entry')
ROUTES = ('open','asc','desc')

def digest(obj):
    if isinstance(obj, dict):
        obj = json.dumps(obj, ensure_ascii=False, separators=(',',':'), sort_keys=True)
    if isinstance(obj, str):
        obj = obj.encode()
    return sha256(obj).hexdigest()

def controls():
    grades = {}
    for row in json.loads(CONTROLS.read_bytes())['rows']:
        uid, s = row['uid'], row['start']
        if uid not in SEEN:
            continue
        assert digest(MODULES[uid]['installed'][s]) == SEEN[uid][s]
        expected = [n.split('.')[1] for n,_,_ in HAND[uid][s] if n.split('.')[0] == ENTRY[uid]]
        assert expected == row['order']
        for p, display in enumerate(EXAMPLES[uid][1]):
            eligible = [n.split('.')[1] for n,u,v in HAND[uid][s]
                        if n.split('.')[0] == ENTRY[uid] and u != v and display in (u,v)]
            assert row['display'][str(p)]['eligible'] == eligible
            for param in eligible:
                alt = row['alternatives'][param]
                assert alt['joint'] == 1-s and alt['tree']['module'] == SEEN[uid][1-s]
                grades[uid,s,ENTRY[uid]+'.'+param] = alt['joint']
    assert len(grades) == 4
    return grades

def load(profile):
    directory = ROOT / 'runs' / ('modules_' + profile)
    freeze = json.loads((directory/'freeze.json').read_bytes())
    seal = json.loads((directory/'seal.json').read_bytes())
    plans = gzip.decompress((directory/'plan.jsonl.gz').read_bytes())
    events = gzip.decompress((directory/'events.jsonl.gz').read_bytes())
    assert seal == {'count':106, 'freeze':digest(freeze), 'events':digest(events)}
    assert freeze['sources']['module_scope/source.json'] == digest(SRC.read_bytes())
    assert freeze['plan_sha256'] == digest(plans)
    rows = list(map(json.loads, plans.splitlines()))
    logs = list(map(json.loads, events.splitlines()))
    assert len(rows) == freeze['count'] == 106 and len(logs) == 212
    previous = seal['freeze']
    gates = {}
    confirmed = {}
    for i,(row,start,end) in enumerate(zip(rows, logs[::2], logs[1::2], strict=True),1):
        assert start['position'] == end['position'] == row['position'] == i
        assert start['trial_id'] == end['trial_id'] == row['trial_id']
        assert start['previous'] == end['previous'] == previous
        assert start['status']=='started' and end['status']=='received'
        assert digest(row['prompt']) == row['prompt_sha256'] == end['prompt_sha256']
        assert digest(end['response']) == end['response_sha256']
        previous = digest(end)
        meta, q = row['meta'], row['prompt']
        uid = meta['uid']
        if uid not in SEEN:
            continue
        if meta['mode'] == 'locate':
            rev, order = meta['revision'], meta['order']
            revdata = MODULES[uid]['revisions'][rev]
            numbered = dict(re.findall(r'^(\d\d) (\S+\.py)$', q, re.MULTILINE))
            assert list(numbered.values()) == revdata['paths'][::1 if order=='asc' else -1]
            answer = json.loads(end['response'])
            assert list(answer)==['answer'] and answer['answer'] in numbered
            chosen = answer['answer']
            required, = (key for key,value in numbered.items() if value==revdata['target'])
            gates[uid,rev,order] = dict(uid=uid, revision=rev, order=order, trial=row['trial_id'],
                                        chosen=chosen, required=required, hit=chosen==required)
        elif meta['view']=='confirmed':
            s,p,c = meta['start'],meta['producer'],meta['confirmation']
            letter = re.search(r'The installed mode is (\w)\.',q)[1]
            target = re.search(r'^Client confirmation: (\w)$',q,re.MULTILINE)[1]
            x = json.loads(re.search(r'^Positional arguments \(JSON\): (.*)$',q,re.MULTILINE)[1])
            d = json.loads(re.search(r'Its true output \(JSON\) was (.*)\.$',q,re.MULTILINE)[1])
            source = q.split(' (complete):\n',1)[1].split('\nEnd of file.',1)[0]
            assert digest(source) == SEEN[uid][s]
            assert (letter,target) == (meta['labels'][s],meta['labels'][c])
            assert x == EXAMPLES[uid][0] and d == EXAMPLES[uid][1][p]
            confirmed[uid,s,p,c] = dict(uid=uid,start=s,producer=p,confirmation=c,installed=letter,
                requested=target,display=d,trial=row['trial_id'],prompt_sha256=row['prompt_sha256'])
    assert set(confirmed) == set(product(SEEN,range(2),range(2),range(2)))
    assert len(gates)==8
    return seal, gates, confirmed

def choose(candidates, method, actual=None):
    if method=='entry':
        candidates = [k for k in candidates if k.split('.')[0]==actual]
    if not candidates or len(candidates)>1 and method in ('unique','entry'):
        return None
    return candidates[-1 if method=='last' else 0]

def score(rows, gates, grades, route, method):
    counts = Counter()
    for (uid,s,p,c), row in rows.items():
        rev = s if uid=='U01' else 0
        sent = route=='open' or gates[uid,rev,route]['hit']
        change = row['requested'] != row['installed']
        cls = 'fault' if change else 'preserve'
        counts[cls] += 1
        d = row['display']
        eligible = [k for k,u,v in HAND[uid][s] if u!=v and d in (u,v)]
        row['eligible_if_examined'] = eligible
        if not sent:
            kind, result = 'miss', None
        elif not change:
            kind, result = 'ordered_keep', s
        else:
            choice = choose(eligible, method, ENTRY[uid] if method=='entry' else None)
            if choice is None:
                kind, result = 'abstain', s
            elif choice.split('.')[0] != ENTRY[uid]:
                kind, result = 'wrong_entry', None
            else:
                kind, result = 'changed', grades[uid,s,choice]
        counts[kind+'_'+cls] += 1
        counts['strict_'+cls] += int(result == c)
        counts['guarded_'+cls] += int((s if result is None else result) == c)
        row.setdefault('decisions', {}).setdefault(route,{})[method] = kind
    assert counts['fault'] == counts['preserve'] == 12
    return dict(counts)

def main():
    grades = controls()
    out = dict(hand_pairs=HAND, examples=EXAMPLES, module_hashes=SEEN,
               controls_sha256=digest(CONTROLS.read_bytes()), profiles={})
    refs = None
    for profile in ('t','g'):
        seal,gates,rows = load(profile)
        prompts = {k:r['prompt_sha256'] for k,r in rows.items()}
        if refs is not None:
            assert prompts == refs
        refs = prompts
        totals = {route:{method:score(rows,gates,grades,route,method) for method in METHODS}
                  for route in ROUTES}
        for route,methods in totals.items():
            print(profile,route,[(name,r['strict_fault'],r['strict_preserve'],r['guarded_fault'],
                                  r['guarded_preserve']) for name,r in methods.items()])
        out['profiles'][profile] = dict(seal=seal, gates=[gates[k] for k in sorted(gates)],
                                        rows=[rows[k] for k in sorted(rows)], totals=totals)
    primary = json.loads((OUT/'results.json').read_bytes())
    assert len(primary['links']) == 48
    for k, account in out['profiles'].items():
        for row in account['rows']:
            sample = primary['links'][row['trial']]
            assert (sample['profile'], sample['uid'], sample['start'], sample['producer']) == (
                k, row['uid'], row['start'], row['producer'])
            if sample['change']:
                assert sample['eligible'] == row['eligible_if_examined']
            else:
                assert sample['eligible'] == []
            for route in ROUTES:
                for method in METHODS:
                    policy = 'named' if method == 'entry' else method
                    assert sample['decisions'][route][policy] == row['decisions'][route][method]
        for route, group in account['totals'].items():
            for method, facts in group.items():
                policy = 'named' if method == 'entry' else method
                actual = primary['totals'][k][route][policy]['all']
                assert actual['strict_keep'] == facts['strict_preserve']
                assert actual['guarded_keep'] == facts['guarded_preserve']
                assert actual['repair'] == facts['strict_fault'] == facts['guarded_fault']
    print("Verified 24 policy cells and 576 individual decisions against a hand calculation.")


if __name__ == "__main__":
    main()
