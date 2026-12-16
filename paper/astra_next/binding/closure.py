"""Account for the administrative stop without completing or retrying any request."""
from collections import Counter
from datetime import datetime
import argparse
import gzip
import json
from ..record import check, create, digest, lines, obj_hash, recover, started
from .plan import HERE, RUNS, validate
from .score import project

COMPLETE = {'release_m','release_t','pickrelease_m','pickrelease_t'}
DEV = {'dev_m','dev_t','dev_c','dev_g','pickdev_m','pickdev_t'}


def summarize(raw):
    h, rows = validate(RUNS/'release_c')
    _, unseen = validate(RUNS/'release_g')
    parts = raw.splitlines(keepends=True)
    check(len(parts)==541 and len(rows)==len(unseen)==600, 'unexpected stop position')
    received = recover(h, rows, b''.join(parts[:-1]))
    last = json.loads(parts[-1])
    check(lines([last])==parts[-1] and last==started(h,rows[270],obj_hash(received[-1]),last['started_utc']),
          'orphan start mismatch')
    at = datetime.fromisoformat(last['started_utc'])
    check(at.utcoffset().total_seconds()==0 and at>=datetime.fromisoformat(received[-1]['finished_utc']),
          'orphan timestamp')
    blocks = []
    counts = Counter()
    for i in range(0,len(received),10):
        group = list(zip(rows[i:i+10],received[i:i+10],strict=True))
        check(len({r['meta']['project'] for r,e in group})==1,'mixed project')
        p = project(group)
        counts.update(p['counts'])
        blocks.append(p)
    check(len({p['project'] for p in blocks})==27,'prefix blocks')
    bounds = {k:[counts[k],counts[k]+33*d,60*d] for k,d in
              [('both_labels',1),('reversal',1),('keep',2),('change',2),('collision',2)]}
    return dict(reason='Stopped for host workload concerns. No retries or imputation.',
                release=dict(planned=3600,received=2400+len(received),unresolved=1,unstarted=329+len(unseen)),
                development=dict(received=240),release_g=dict(received=0,unstarted=len(unseen)),
                release_c=dict(freeze=obj_hash(h),events=digest(raw),received=len(received),
                    unresolved=last['trial_id'],unstarted=329,counts=dict(counts),projects=blocks,
                    bounds_min_max_total=bounds,model=h['model']))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    check({p.parent.name for p in RUNS.glob('*/seal.json')}==COMPLETE|DEV,'seals')
    for name in ('release_c','release_g'):
        check(not (RUNS/name/'events.jsonl.gz').exists(),'unexpected whole roster')
    check(not (RUNS/'release_g/events.jsonl').exists(),'unexpected Granite responses')
    path=RUNS/'release_c'
    journal=path/'events.jsonl'
    archive=path/'prefix.jsonl.gz'
    raw=gzip.decompress(archive.read_bytes()) if archive.exists() else journal.read_bytes()
    check(not journal.exists() or raw==journal.read_bytes(),'prefix mismatch')
    result=summarize(raw)
    target=HERE/'closure.json'
    encoded=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.write:
        if not archive.exists():
            create(archive,gzip.compress(raw,compresslevel=1,mtime=0))
        if not target.exists():
            create(target,encoded)
    check(gzip.decompress(archive.read_bytes())==raw and target.read_text()==encoded,'closure changed')
    print(result['release'],result['release_c']['bounds_min_max_total'])


if __name__=='__main__':
    main()
