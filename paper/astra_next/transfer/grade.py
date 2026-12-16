"""Recompute each response under both possible requirements, keeping failures in place."""
import argparse
import ast
import gzip
import json
from pathlib import Path
import platform

from .checks import (corpus,source_index,excerpt,outcome,wrapped,evaluation_key,HERE,
                     ROOT,check,digest,dump)
from .plan import PROFILES_USED, N_RUN, plan
from .. import sandbox
from ..interfaces import parse
from ..record import RUNS, obj_hash, create, finished, frozen, recover
from ..trees import suite
from ..trees.check import allowed

SCORES = ('primary','independent','complete','upstream','joint')
RUNNERS = ('sandbox.py','upstream/splice.py','trees/suite.py','trees/child.py','trees/acquire.py',
           'trees/check.py','transfer/grade.py','transfer/checks.py')

def runner():
    return obj_hash({k:digest((ROOT/k).read_bytes()) for k in RUNNERS})

def narrow(source):
    """The import boundary in the real tree is more restrictive than in excerpt tests."""
    permitted = set('re string typing itertools operator'.split())
    banned = set('eval exec print open vars globals locals compile dir memoryview input breakpoint '
                 'super classmethod staticmethod setattr delattr quit exit'.split())
    for n in ast.walk(ast.parse(source)):
        if isinstance(n,ast.Attribute) and n.attr.startswith('_'):
            return False
        if isinstance(n,ast.Name) and (n.id.startswith('__') or n.id in banned):
            return False
        if isinstance(n,ast.Import) and any(v.name not in permitted for v in n.names):
            return False
        if isinstance(n,ast.ImportFrom) and (n.level or n.module not in permitted or
                any(v.name.startswith('_') or v.name=='*' for v in n.names)):
            return False
        if isinstance(n,(ast.Global,ast.Nonlocal,ast.ClassDef,ast.AsyncFunctionDef)):
            return False
    return True

class Bank:
    """Data only by default. Live execution resumes from completed file and tree checks."""
    def __init__(self,root=None,receipt=None):
        self.root = root
        self.controls = sandbox.ReceiptBank(HERE/'controls.json.gz')
        self.refs = json.loads((ROOT/'trees/references.json').read_bytes())
        self.used = {'tests':{},'trees':{}}
        self.unique = {}
        self.modules = {}
        self.receipt = receipt or HERE/'executions.json.gz'
        self.identity = runner()
        if self.root is None:
            self.data = json.loads(gzip.decompress(self.receipt.read_bytes()))
            check(self.data['runner']==self.identity,'execution code changed')
        else:
            check(not self.receipt.exists(),'refusing to recollect executions')
            self.storage = self.root/'execution-cache'/self.identity/platform.python_version()
            self.storage.mkdir(parents=True,exist_ok=True)
            self.data = {}

    def entry(self,kind,key,fn):
        seen = self.used[kind]
        if key in seen:
            return seen[key]
        if self.root is None:
            item = self.data[kind][key]
        else:
            path = self.storage/(kind+'-'+key+'.json')
            if not path.exists():
                result = fn()
                create(path,dump(dict(key=key,result=result,sha256=obj_hash(result)))+'\n')
            row = json.loads(path.read_bytes())
            item = row['result']
            check(row['key']==key and obj_hash(item)==row['sha256'],'bad cache')
        seen[key] = item
        return item

    def __call__(self,program,x):
        key = evaluation_key(program,x)
        if key in self.controls.entries:
            return self.controls(program,x)
        return self.entry('tests',key,lambda:sandbox.execute(program,x))

    def tree(self,uid,index,source):
        refs = self.refs[f'{uid}-{index}']
        case = corpus()[uid][0]
        if source in case['files']:
            result = refs[case['files'].index(source)]
        else:
            key = obj_hash([uid,index,source])
            def evaluate():
                module = suite.candidate(self.root,uid,index,source)
                receipt = suite.dispatch(self.root,uid,index,module)
                return dict(module=digest(module),**receipt)
            result = self.entry('trees',key,evaluate)
        return dict(module=result['module'],status=result['status'],passes=allowed(refs,result),
                    failed_tests=sum(t['result']!='passed' for t in result['tests'].values()))

    def evaluate(self,uid,start,source):
        index = source_index(uid,start)
        key = (uid,index,source)
        if key not in self.unique:
            standalone = outcome(uid,source,self)
            if narrow(source) and not set(standalone['status']).intersection(
                    ('memory','timeout','process','size','syntax','interface')):
                integrated = self.tree(uid,index,source)
            else:
                integrated = dict(module=None,status='excluded',passes=[False,False],failed_tests=None)
            self.unique[key] = (standalone,integrated)
        return self.unique[key]

    def close(self,seal=True):
        if self.root is None:
            check(all(v==self.data[k] for k,v in self.used.items()),'unused execution data')
        elif seal:
            self.data = dict(runner=self.identity,python=platform.python_version(),**self.used)
            create(self.receipt,gzip.compress((dump(self.data)+'\n').encode(),mtime=0))
        return dict(new_file_input_pairs=len(self.used['tests']),new_tree_runs=len(self.used['trees']),
            reference_pairs_used=len(self.controls.seen),distinct_insertions=len(self.unique))

def grade(row,end,bank):
    m = row['meta']
    uid,s = m['uid'],m['start']
    result = dict(m,trial_id=row['trial_id'],finish=end['finish'],kind='invalid',
                  valid=False,**{k:None for k in SCORES})
    if m['mode']!='edit':
        label = parse(end)
        if label is not None:
            y = m['labels'].index(label)
            result.update(valid=True,kind='choice',**{k:y for k in SCORES})
        return result
    answer = parse(end,'fence')
    if answer is None:
        return result
    source = excerpt(uid,s,answer)
    if source is None:
        result.update(kind='rejected')
        return result
    stats,integrated = bank.evaluate(uid,s,source)
    restored = source==corpus()[uid][0]['files'][s]
    kind = 'keep' if answer=='KEEP' else 'same' if restored else 'change'
    result.update(valid=True,kind=kind,details=stats,integration=integrated)
    for k in ('primary','independent','complete'):
        if any(stats[k]):
            result[k] = stats[k].index(True)
    # The upstream suite alone can be ambiguous, so assign only uniquely identified sides.
    passes = integrated['passes']
    if sum(passes)==1:
        result['upstream'] = passes.index(True)
    if result['complete'] is not None and passes[result['complete']]:
        result['joint'] = result['complete']
    if restored:
        check(result['joint']==s,'wrong unchanged grade')
    return result

def records(profile,partial=False):
    path = RUNS/('transfer_'+profile)
    if partial and not (path/'seal.json').exists():
        h,items = frozen(path)
        log = path/'events.jsonl'
        if not log.exists():
            return []
        raw = log.read_bytes().splitlines(keepends=True)
        if raw and not raw[-1].endswith(b'\n'):
            raw.pop()
        if len(raw)%2:
            raw.pop()
        ends = recover(h,items,b''.join(raw))
        pairs = list(zip(items[:len(ends)],ends,strict=True))
    else:
        h,pairs = finished(path)
    template = plan(profile)
    check(len(pairs)<=len(template)==N_RUN,'wrong denominator')
    for i,(r,e) in enumerate(pairs):
        check({k:r[k] for k in template[i]}==template[i],'changed assignment')
    return pairs

def score_all(root=None,partial=False):
    check(not partial or root is not None,'partial replay unavailable')
    bank = Bank(root)
    results = {}
    for profile in PROFILES_USED:
        grades = []
        for i,(row,end) in enumerate(records(profile,partial)):
            if root and i%108==0:
                print(profile,'working',i,flush=True)
            grades.append(grade(row,end,bank))
        results[profile] = grades
    data = dict(executions=bank.close(seal=not partial),profiles=results)
    if not partial:
        target = HERE/'grades.json.gz'
        if root is not None:
            create(target,gzip.compress((dump(data)+'\n').encode(),mtime=0))
        check(dump(data)==gzip.decompress(target.read_bytes()).decode().rstrip('\n'),'changed grades')
    return data

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute-in',type=Path,help='Use the pinned macOS cache. Requires explicit opt-in.')
    p.add_argument('--partial',action='store_true',help='Prepare completed controls without sealing artifacts.')
    args = p.parse_args()
    print(score_all(args.execute_in,args.partial)['executions'])
