"""Offline checks in a fresh S8 extraction. Standard library, CPython 3.11 on Unix.

No model calls, package installation, external code execution or network access.
Raw execution records are inputs to recalculation, not evidence of a new run.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from . import benchmark, consequences, history, consumer, diagnostics, explorer, ingest, layout_recount, legacy_analysis, legacy_extract
from . import panel, panel_checks, parse_again, registration, run_clients, witness
from .stats import check, save

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT/'Statistics'
INPUT = ROOT/'Inputs'
CALLER = ROOT/'paper/caller_study'
PLAN = DATA/'Receipts'


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def certified():
    contents=(ROOT/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    checked=set()
    for text in contents:
        h,name=text.split('  ',1)
        p=ROOT/name
        check(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and p.is_file()
              and name not in checked and digest(p)==h,'missing, repeated or changed '+name)
        checked.add(name)
    check('README.md' in checked and 'Explorer.html' in checked,'invalid package')
    print(len(checked),'archived members verified.')


def match(actual, expected, names=None):
    if names is None:
        names={p.relative_to(actual) for p in actual.rglob('*') if p.is_file()}
    check(names,'no regenerated files')
    for filename in sorted(names):
        a,b=actual/filename,expected/filename
        check(a.is_file() and b.is_file() and digest(a)==digest(b),'change in '+str(filename))
    print(len(names),'regenerated files match in',expected.name)


def verify_clients(work):
    when=registration.registration().timestamp()
    check(digest(DATA/'Panel/panel.json')==run_clients.PANEL,'ordered input hash')
    panel.files(work/'sources')
    history.validate(DATA/'Panel',work)
    check(digest(work/'reuse.csv')==digest(DATA/'Panel/reuse.csv'),'project overlap')
    count=0
    for pid,meta in run_clients.receipts(PLAN):
        one,two=[json.loads((INPUT/'Executions'/f'{pid}-{i}.json').read_bytes()) for i in (0,1)]
        count+=1
        check(when<=ingest.timestamp(one['started'])<=ingest.timestamp(one['ended'])
              <=ingest.timestamp(two['started'])<=ingest.timestamp(two['ended']),'timing')
        for entry in (one,two):
            for col in ['client_files','driver','pid','isolation','interpreter','calls']:
                check(panel.canonical(entry[col])==panel.canonical(meta[col]),'client repeat '+pid)
        for filename,expected in meta['client_files'].items():
            check(digest(work/'sources'/pid/filename)==expected,'client source')
        for key in ('peak_kib','cpu_ms','started','ended'):
            check(meta[key]==one[key],'first run metadata')
        check((meta['repeat_start'],meta['repeat_end'],meta['repeat_cpu_ms'],meta['repeat_peak_kib'])==
              (two['started'],two['ended'],two['cpu_ms'],two['peak_kib']),'second run metadata')
    check(count==30,'roster')
    print('All',count,'project pairs, 2,400 client calls and 120 generated files verified.')


def review_reader(work):
    out=[]
    clients=panel.cases()
    for key in ('P03','P04','P05','P07','P20'):
        data=json.loads((DATA/'Readback'/(key+'.json')).read_bytes())
        calls=json.loads((PLAN/(key+'.json')).read_bytes())['calls']
        for c,pair in zip(calls,data['pairs'],strict=True):
            i=c['index']
            check(pair['native_equal']==c['reparsed_match'],'native projection')
            left,right=map(parse_again.normalize,pair['output'])
            check((left==right)==pair['keys_ignored_equal'],'mapped projection')
            original=clients[key].inputs[i]
            if key=='P03':
                original=dict(s=original)
            request=parse_again.normalize(original)
            out.append(dict(project=key,package=clients[key].package,index=i,
                role=('calibration' if i==0 else 'check' if i==1 else 'withheld'),
                text_changes=int(c['selected'][0]!=c['selected'][1]),
                native_changes=int(not pair['native_equal']),unordered_changes=int(left!=right),
                preserves_0=None if key=='P07' else left==request,
                preserves_1=None if key=='P07' else right==request))
    check(len(out)==50,'readback coverage')
    save(work/'readback.csv',out)
    match(work,DATA/'Readback',{'readback.csv'})


def verify_older(work):
    src=DATA/'Legacy'
    target=work/'Legacy'
    shutil.copytree(src/'cells',target/'cells')
    cases=json.loads((src/'cells/roster.json').read_bytes())
    packed=legacy_extract.verify_packet(INPUT/'check-7b.zip',cases)
    for name,letters in packed.items():
        original=json.loads((src/'cells'/(name+'-aid.json')).read_bytes())
        check(letters==original['choices'],'masked packet disagrees with choices')
    legacy_analysis.run(target,CALLER)
    receipt=json.loads((src/'decoder_receipt.json').read_bytes())
    check(receipt['inputs_hash']==legacy_extract.sha(consumer.collect(CALLER)),'reader inputs')
    consumer.aggregate(target,receipt)
    consumer.trace_switches(target,receipt)
    witness.witness(target,CALLER,INPUT/'witness-source.zip')
    layout_recount.run(target)
    from .family_weights import calculate as tag_sensitivity
    tag_sensitivity(target)
    cases=[r for r in panel_checks.read(target/'robustness.csv') if r['profile'] in ('a7','c7')]
    supplied=json.loads((INPUT/'provided-result.json').read_bytes())
    check(supplied['zip_sha256']==digest(INPUT/'check-7b.zip') and len(cases)==2,'masked analysis')
    for c in cases:
        item=supplied['exploratory'][legacy_extract.opaque('P',c['profile'])]
        for a,b in [('single','item'),('menu_order','both_menus'),('label_assignment','both_assignments'),
                    ('all_presentations','all_presentations'),('original_block','original_block')]:
            for stage in ('before','after'):
                check(item[a]['all_correct_'+stage]==int(c[b+'_'+stage]),'supplied margins')
            cells=panel_checks.read(target/'transitions.csv')
            rebuilt={r['before']+'->'+r['after']:int(r['n']) for r in cells if r['unit']==b and
                     r['profile']==c['profile']}
            check(rebuilt==item[a]['correct_counts_before_to_after'],'supplied transitions')
    match(target,src,{p.relative_to(src) for p in src.rglob('*') if p.is_file()
                      and p.name!='decoder_receipt.json' and p.parent.name!='cells'})


def source_lane(folder, profile, part):
    """Optional deep check, with S2/S3 provided alongside the packet."""
    key=profile+'-'+part
    expected=json.loads((DATA/'Legacy/cells'/(key+'.json')).read_bytes())
    records=panel_checks.read(CALLER/'output/Combined/Statistics/coverage.csv')
    ref,=[r for r in records if r['model']==profile and r['group']==expected['group']]
    sites=json.loads((DATA/'Legacy/cells/roster.json').read_bytes())
    archive=folder/('S2_File.zip' if part=='aid' else 'S3_File.zip')
    check(legacy_extract.lane(archive,ref,sites,part)==expected,'transcript or metadata differs')
    print(key,'all selected responses verified.')


def model_tables(work):
    names=json.loads((INPUT/'jobs.json').read_bytes())
    paths=[INPUT/'Runs'/name for name in names]
    for p in paths:
        privacy=json.loads((p/'privacy.json').read_bytes())
        check(privacy['is_private'] is True and privacy['enable_gpu'] is True and
              privacy['enable_tpu'] is False,'privacy or hardware request')
    out=work/'Prospective'
    ingest.validate(PLAN,out,paths)
    match(out,DATA/'Prospective',{p.name for p in (DATA/'Prospective').glob('*') if p.is_file()})


def extra_tables(work):
    out=work/'Diagnostics'
    panel_checks.run(PLAN,DATA/'Prospective',out)
    diagnostics.main(PLAN,DATA/'Prospective',out)
    consequences.analyze(DATA,out)
    from .httpx_demo import compare
    compare(DATA/'HTTPX', INPUT/'Starlette/patch.csv', out)
    from . import public_httpx
    public_httpx.compare(DATA/'PublicBodies',out)
    from . import public_pairs
    public_pairs.calculate(DATA/'PublicBodies',out)
    from . import toml_fixtures
    toml_fixtures.compare(DATA,out)
    from . import kombu_replay
    kombu_replay.compare(DATA/'Kombu',DATA/'Legacy/Witness',out)
    from zipfile import ZipFile
    kit=work/'benchmark'
    kit.mkdir()
    expected=benchmark.contents(PLAN)
    with ZipFile(ROOT/'Benchmark.zip') as z:
        check(set(z.namelist())==set(expected),'benchmark files')
        for fn,want in expected.items():
            check(z.read(fn)==want,'benchmark input '+fn)
            (kit/fn).write_bytes(want)
    benchmark.validate(DATA/'Prospective',kit)
    match(out,DATA/'Diagnostics',{p.name for p in (DATA/'Diagnostics').iterdir() if p.suffix in ('.csv','.json')})
    explorer.build(DATA,work/'Explorer.html',DATA/'Prospective/main_ledger.csv')
    check(digest(work/'Explorer.html')==digest(ROOT/'Explorer.html'),'explorer mismatch')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part',choices=['all','integrity','clients','readers','legacy','models','extras','deep'])
    ap.add_argument('--archive-dir',type=Path)
    ap.add_argument('--lane',help='optional one archived stream such as a7-aid')
    args=ap.parse_args()
    if args.part in ('all','integrity'):
        certified()
    for name,f in [('clients',verify_clients),('readers',review_reader),
                   ('legacy',verify_older),('models',model_tables),('extras',extra_tables)]:
        if args.part in ('all',name):
            with tempfile.TemporaryDirectory(prefix='study-recount-') as folder:
                f(Path(folder))
    if args.part=='deep':
        check(args.archive_dir is not None,'give path to S2 and S3')
        paths=sorted((DATA/'Legacy/cells').glob('*-*.json'))
        check(len(paths)==30,'transcript count')
        selected=[p.stem for p in paths if args.lane is None or args.lane==p.stem]
        check(selected,'unrecognized lane')
        for name in selected:
            source_lane(args.archive_dir,*name.split('-'))
    print(args.part,'OK')


if __name__=='__main__':
    main()
