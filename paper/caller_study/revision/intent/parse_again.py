"""Post-plan consumer check for the five pre-existing document projections.

No recalibration or new model input. Reparse only the actual observed text,
in a separate child with the same isolation as the main execution. The second
comparison recursively ignores key order in mappings (lists stay ordered).
"""
import json
from pathlib import Path
import runpy
import sys

def normalize(x):
    if isinstance(x,dict):
        return ['map',[[k,normalize(x[k])] for k in sorted(x)]]
    if isinstance(x,list):
        return ['list',list(map(normalize,x))]
    return [type(x).__name__,x]

def probe(task):
    d=runpy.run_path(str(Path(__file__).with_name('isolated.py')))
    pid=task['pid']
    guard=d['isolate']([Path(q).resolve(strict=True) for q in task['wheels']])
    pairs=[]
    for a,b in task['serialized']:
        left,right=d['project'](pid,a),d['project'](pid,b)
        if left is None or right is None:
            raise ValueError('no parser')
        pairs.append(dict(native_equal=left==right,keys_ignored_equal=normalize(left)==normalize(right),
            output=[left,right],types=[type(left).__name__,type(right).__name__]))
    return dict(pid=pid,isolation=guard,pairs=pairs)

def analyze(work,raw,out):
    from .run_clients import require,receipts,verify,DEPS,wheel,atomic
    from .stats import save
    from .panel import cases,canonical
    from .resources import slot,ready
    import subprocess
    targets=('P03','P04','P05','P07','P20')
    catalog=verify()
    summaries=[]
    data=dict(receipts(raw))
    for pid in targets:
        c=cases()[pid]
        calls=data[pid]['calls']
        require(all(x[0]=='value' for row in calls for x in row['selected']),'non-value')
        paths=[wheel(work/'wheels',catalog[n]) for n in [c.package,*DEPS.get(pid,[])]]
        task=dict(pid=pid,wheels=paths,serialized=[[x[1] for x in z['selected']] for z in calls])
        with slot(work):
            ready(work,'readback-'+pid)
            proc=subprocess.run([sys.executable,'-I','-B','-S',str(Path(__file__).resolve())],
                cwd=work/'clients'/pid,timeout=15,env={'LC_ALL':'C','TZ':'UTC','PATH':'/usr/bin:/bin'},
                input=canonical(task).encode(),capture_output=True)
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode('utf8','replace')[-500:])
        result=json.loads(proc.stdout)
        require(result['pid']==pid and result['isolation']=='read-only-v1','identity')
        for row,q in zip(calls,result['pairs'],strict=True):
            i=row['index']
            require(row['reparsed_match'] is q['native_equal'],'reparse differed')
            original=c.inputs[i]
            if pid=='P03':
                original={'s':original}
            same=[normalize(x)==normalize(original) if pid!='P07' else None for x in q['output']]
            summaries.append(dict(project=pid,package=c.package,index=i,role=(
                'calibration' if i==0 else 'check' if i==1 else 'withheld'),
                text_changes=int(row['selected'][0]!=row['selected'][1]),
                native_changes=int(not q['native_equal']),
                unordered_changes=int(not q['keys_ignored_equal']),
                preserves_0=same[0],preserves_1=same[1]))
        out.mkdir(parents=True,exist_ok=True)
        atomic(out/(pid+'.json'),result)
    save(out/'readback.csv',summaries)
    fixed=[r for r in summaries if r['role']=='withheld']
    print(len(fixed),'held-out pairs.',
          {k:sum(r[k] for r in fixed) for k in ('text_changes','native_changes','unordered_changes')})

if __name__=='__main__':
    if __package__:
        analyze(*map(Path,sys.argv[1:]))
    else:
        print(json.dumps(probe(json.loads(sys.stdin.buffer.read())),ensure_ascii=True))
