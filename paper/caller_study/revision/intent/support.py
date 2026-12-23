"""Build a local, allowlisted replication archive from measured records.

Never publishes data. The preview flag creates a dry distribution in the work
directory to test components while inference runs. It never overwrites S8.
"""
import argparse
from hashlib import sha256
import gzip
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED

from .panel import cases, canonical
from .package import worker,configuration,STOP
from .registration import registration
from .stats import check

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
CALLER=ROOT/'paper/caller_study'
OUT=CALLER/'output/Intent'
D=OUT/'Statistics'
WORK=ROOT/'.research-state/intent-20261222'
NAMES=('accelerator benchmark evaluate bootstrap_audit test_bootstrap_audit compat consequences consumer diagnostics explorer family_weights test_family_weights formats history httpx_demo public_inputs public_httpx public_pairs test_public_httpx toml_fixtures test_toml_fixtures kombu_replay test_kombu_replay ingest isolated layout_recount '
       'legacy_analysis legacy_extract offline package panel panel_checks parse_again passing pin_sources '
       'precision reader registration repeatability resources rnj_loader run_clients schedule score series_set stability stats test_intent '
       'test_explorer test_formats test_passing test_series_set test_evaluate test_consequences test_diagnostics test_ingest test_rnj_loader test_precision test_stability witness').split()
TEXT=('BENCHMARK.md explorer.template.html test_viewer.cjs packages.json models.json publication.json osf_answers.json '
      'pins.txt LOADER.md PROTOCOL.md CONSEQUENCES.md REPEATS.md FORMATS.md PASSING.md SOURCE_CHECK.md FAMILY_WEIGHTS.md HTTPX.md HTTPX_PUBLIC.md TOML_FIXTURES.md httpx_wheels.json KOMBU.md kombu_wheels.json').split()
ANALYSES=('Panel','Legacy','Readback','Receipts','Diagnostics','Prospective','HTTPX','Kombu','PublicBodies','TOML')
SECRET=re.compile(rb'/Users/|/var/folders/|/private/tmp/|/home/[^/ ]+/|[A-Za-z0-9_-]{3,}@[a-z0-9-]+\.[a-z]{2,}'
                  rb'|KGAT_[A-Za-z0-9_-]{8,}|gh[po]_[A-Za-z0-9]{24,}|[A-Za-z]+-Amz-Signature=')


def joined(x):
    return canonical(x).encode('ascii')+b'\n'


def item(name):
    check(not name.startswith('/') and '..' not in Path(name).parts and '\\' not in name,'member')
    z=ZipInfo(name,(2026,12,22,0,0,0))
    z.external_attr=0o100644<<16
    z.compress_type=ZIP_STORED if name.endswith(('.zip','.gz')) else ZIP_DEFLATED
    return z


def inspect_bytes(name,b):
    if name.endswith('.zip'):
        with ZipFile(BytesIO(b)) as z:
            check(not z.testzip(),name)
            for p in z.namelist():
                inspect_bytes(p,z.read(p))
    elif name.endswith('.gz'):
        with gzip.open(BytesIO(b),'rb') as f:
            for i,line in enumerate(f):
                check(SECRET.search(line) is None, 'review redaction '+name+' '+str(i))
    else:
        # Exclude the literal deny-list inside the private notebook builder.
        if name=='paper/caller_study/revision/intent/package.py':
            b=b.replace(b'/users/|/home/|/var/folders/|',b'',1)
        check(SECRET.search(b) is None, 'review redaction '+name)


def subset():
    dst=BytesIO()
    with ZipFile(CALLER/'output/Combined/S3_File.zip') as src, ZipFile(dst,'w') as z:
        for p in ('a7','c7'):
            for ext in ('.json','.jsonl.gz'):
                name='followup-data/prior-seven/'+p+ext
                z.writestr(item(name),src.read(name))
    return dst.getvalue()


def attempts():
    failures=[]
    for line in (WORK/'executions/failures.jsonl').read_text().splitlines():
        x=json.loads(line)
        end=x['error'].strip().splitlines()[-1]
        reason=end.split(':',1)[0]
        check(reason in ('NotADirectoryError','ValueError','PermissionError'),'exception')
        failures.append(dict(pid=x['project'],order=x['j'],utc=x['utc'],exception=reason))
    check([x['pid'] for x in failures]==['P01','P15','P23'],'operational record')
    return failures


def source_files():
    for name in ['paper','paper/caller_study','paper/caller_study/kaggle',
                 'paper/caller_study/revision','paper/caller_study/revision/github_sample',
                 'paper/caller_study/revision/intent']:
        yield name+'/__init__.py',b''
    for path in [CALLER/'kaggle/worker.py',HERE.parent/'github_sample/maccontrol.py',
                 *[HERE/(n+'.py') for n in NAMES],*[HERE/n for n in TEXT]]:
        yield path.relative_to(ROOT).as_posix(),path
    for f in ['records/new_calls.jsonl.gz','records/source_calls.jsonl.gz','results/fresh_calls.csv',
              'results/source_calls.csv','output/Combined/Statistics/row_order.csv',
              'output/Combined/Statistics/aid.csv','output/Combined/Statistics/coverage.csv',
              'output/Combined/Statistics/profiles.csv']:
        yield 'paper/caller_study/'+f,CALLER/f


def executions():
    for code in cases():
        for order in [0,1]:
            name=f'{code}-{order}.json'
            yield 'Inputs/Executions/'+name,WORK/'executions'/name
    yield 'Inputs/Executions/attempts.json',joined(attempts())


def runs(jobnames):
    check(len(set(jobnames))==len(jobnames) and all(re.fullmatch('c22[a-z0-9]{2,8}',n)
                                                    for n in jobnames),'jobs')
    wanted=['local.json','submitted.json','privacy.json']
    allocated=0
    for n in jobnames:
        base=WORK/'cloud'/n
        meta=json.loads((base/'local.json').read_bytes())
        mode=meta['mode']
        spec=configuration(mode,D/'Receipts',meta['cap']-220,STOP-240,meta['offsets'],meta.get('loader'))
        check(meta['study']==worker.sha(worker.encode(spec)),'manifest')
        check(meta['notebook']==worker.digest(base/'upload/run.ipynb'),'notebook fingerprint')
        for f in wanted:
            yield 'Inputs/Runs/'+n+'/'+f,base/f
        for path in sorted((base/'result/panel').iterdir()):
            if re.fullmatch(r'(?:machine|outcome|olmo|rnj|gemma|think)\.json(?:l\.gz)?',path.name):
                yield 'Inputs/Runs/'+n+'/result/panel/'+path.name,path
        if mode=='main':
            allocated+=1
    check(allocated>0,'no main run')
    yield 'Inputs/jobs.json',joined(jobnames)


def make_files(jobs,preview):
    yield 'README.md', HERE/'REPLAY.md'
    yield 'Explorer.html',OUT/'Explorer.html'
    yield 'walkthrough.py',HERE/'walkthrough.py'
    yield 'verify_counts.py',HERE/'verify_counts.py'
    yield 'cross_files.py',HERE/'cross_files.py'
    for file in ('patch.csv','sources.csv'):
        yield 'Inputs/Starlette/'+file,CALLER/'output/Extended/Statistics/case'/file
    yield from source_files()
    yield from executions()
    yield 'Inputs/witness-source.zip',subset()
    for f in ('check-7b.zip','provided-result.json','headline.json'):
        yield 'Inputs/'+f,WORK/f
    yield 'Inputs/headline.zip',ROOT/'paper/astra_tse/output/headline.zip'
    for folder in ANALYSES:
        if preview and folder=='Prospective':
            continue
        check((D/folder).is_dir(),'missing statistics')
        for f in sorted((D/folder).rglob('*')):
            if f.is_file() and f.suffix in ('.csv','.txt','.json'):
                yield f.relative_to(OUT).as_posix(), f
    if preview:
        yield 'INCOMPLETE-TEST-ONLY.txt',b'Private packaging test. Excludes primary results.\n'
    else:
        yield 'Benchmark.zip',OUT/'Benchmark.zip'
        yield from runs(jobs)


def build(jobs,preview):
    registration()
    target=WORK/'preview.zip' if preview else OUT/'S8_File.zip'
    tmp=target.with_suffix('.partial')
    index={}
    with ZipFile(tmp,'w') as z:
        for name,path in make_files(jobs,preview):
            if isinstance(path,bytes):
                b=path
            else:
                check(path.is_file() and not path.is_symlink(),'unexpected source '+name)
                b=path.read_bytes()
            check(name not in index,'duplicate '+name)
            inspect_bytes(name,b)
            z.writestr(item(name),b)
            index[name]=sha256(b).hexdigest()
        z.writestr(item('SHA256SUMS.txt'),''.join(h+'  '+n+'\n' for n,h in sorted(index.items())))
    with ZipFile(tmp) as z:
        check(len(z.infolist())==len(index)+1,'member count')
        for p,h in index.items():
            check(sha256(z.read(p)).hexdigest()==h,'changed member')
    tmp.replace(target)
    print(target.name,target.stat().st_size,len(index),'checked members',worker.digest(target))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('jobs',nargs='*')
    opts=ap.parse_args()
    build(opts.jobs,opts.preview)
