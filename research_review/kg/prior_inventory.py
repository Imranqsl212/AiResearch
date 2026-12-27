"""Index references in the historical checkout, without resolving a URL.

Run before filing. Emits no URLs, GitHub handles, source excerpts or subject names.
Locations and fingerprints can be linkable. Keep the result out of the public kit.
"""
import os
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OFFLINE=dict(os.environ,GIT_ALLOW_PROTOCOL='',GIT_NO_LAZY_FETCH='1')
sys.path.insert(0,str(ROOT/'author_review/github/filing_a'))
import exposure

BASE='c93cc05e80b1d27d531a5b148c0fff949f3dcbd8'
SUFFIXES={'.md','.tex','.bib','.rst','.txt','.csv','.json','.jsonl'}
MAX_SIZE=32*1024*1024
URL=re.compile(rb'https?://github[.]com/([\w.-]+/[\w.-]+)/(issues|pull)/(\d+)(?![\w-])',re.I)


def collect(path, data, roster, records):
    for found in URL.finditer(data):
        repo,typ,number=found.groups()
        repo=repo.decode('ascii').casefold()
        typ=typ.decode('ascii').casefold()
        key=sha256(f'{repo}/{typ}/{int(number)}'.encode()).hexdigest()
        row=records.setdefault(key,dict(kind=typ,project=roster.get(repo),locations=[]))
        row['locations'].append([path,found.start()])


def inventory():
    # Historical blobs only. Do not include future corpora or the investigator's private data.
    git=['git','ls-tree','-rlz',BASE]
    listing=subprocess.check_output(git,cwd=ROOT,env=OFFLINE).split(b'\0')
    paths=[]
    skipped=0
    for pair in filter(None,listing):
        header,p=pair.split(b'\t',1)
        mode,kind,oid,size=header.split()
        path=p.decode()
        if kind!=b'blob' or mode==b'120000' or Path(path).suffix not in SUFFIXES:
            continue
        if int(size)>MAX_SIZE:
            skipped+=1
            continue
        paths.append((path,oid,int(size)))
    spec=json.loads((HERE.parent/'v2/design.json').read_text())
    roster={r['github'].casefold():r['project'] for r in spec['roster']}
    refs={}
    with subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,env=OFFLINE,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as batch:
        for path,oid,size in paths:
            batch.stdin.write(oid+b'\n')
            batch.stdin.flush()
            if batch.stdout.readline().split()!=[oid,b'blob',str(size).encode()]:
                raise ValueError('missing local historical blob')
            data=batch.stdout.read(size)
            if len(data)!=size or batch.stdout.read(1)!=b'\n':
                raise ValueError('incomplete local blob')
            collect(path,data,roster,refs)
        batch.stdin.close()
    if batch.returncode:
        raise ValueError('historical read failed')
    public=exposure.summary(ROOT)
    seed, _, _ = exposure.seed(ROOT)
    same_id=[row['project'] for row in spec['roster']
             if str(row['repo_id']) in seed['repo_id']]
    return {'status':'UNSIGNED_REFERENCE_INDEX_ONLY','commit':BASE,
            'scope':'tracked text files, no traversal into archives','suffixes':sorted(SUFFIXES),
            's9_frame_overlaps':same_id,
            'max_bytes':MAX_SIZE,'files':len(paths),'oversize_omitted':skipped,
            'historical_seed':public,'distinct_links':len(refs),
            'matched_links':sum(v['project'] is not None for v in refs.values()),
            'occurrences':sum(len(v['locations']) for v in refs.values()),
            'locations':'relative historical source path and zero-based byte offset',
            'fingerprint':'SHA-256 of lower-case owner/repository/issues-or-pull/number',
            'references':refs}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    output=parser.parse_args().out.resolve()
    if output.is_relative_to(ROOT) or output.parent.stat().st_mode & 0o077:
        parser.error('use an existing private folder outside the repository')
    result=inventory()
    with os.fdopen(os.open(output,os.O_WRONLY | os.O_CREAT | os.O_EXCL,0o600),'w',encoding='utf-8') as fp:
        json.dump(result,fp,ensure_ascii=False,sort_keys=True,indent=2)
        fp.write('\n')
    print({k:v for k,v in result.items() if type(v) is int})
