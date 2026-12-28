"""Known-use seed from already published S8, S9 and the historical release replay.

No code in an archive is loaded. Keep the enriched index and its review private.
"""
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

S8 = 'dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023'
S9 = '5091b426880e445850c788549dbffc9266faeab1027eb229bb37ba8c2087a6ed'
KEYS = ('project_input', 'prior_bytes', 'literal', 'commit', 'reviewed_file', 'repo_id',
        'issue', 'pull', 'historical_reference')


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(data):
    return sha256(data).hexdigest()


def encode_input(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def canonical(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':'), sort_keys=True,
                      allow_nan=False).encode('utf8')


def seed(root):
    """Use in the original evidence repository only. Return keyed sets, never source text."""
    intent = root/'paper/caller_study/output/Intent'
    evidence = root/'paper/xq6eu_tse'
    data = {key:set() for key in KEYS}
    sources = {}
    counts = {}

    def read(path, pin=None):
        blob = path.read_bytes()
        h = digest(blob)
        check(pin is None or h == pin, 'archive mismatch')
        sources[str(path.relative_to(root))] = h
        return blob

    with ZipFile(io.BytesIO(read(intent/'S8_File.zip', S8))) as z:
        panel = json.loads(z.read('Statistics/Panel/panel.json'))
        check(set(panel) == {f'P{i:02}' for i in range(1,31)}, 'S8 frame')
        for pid, row in panel.items():
            check(len(row['inputs']) == 10, 'S8 design')
            data['project_input'].update(pid+'/'+digest(encode_input(x)) for x in row['inputs'])
    lines = read(evidence/'evidence/upstream.jsonl').splitlines()
    check(len(lines)==30 and {json.loads(line)['pid'] for line in lines}==set(panel),'release frame')
    for line in lines:
        row = json.loads(line)
        pid = row['pid']
        known = {pid+'/'+key for key in row['excluded']}
        check(known == {x for x in data['project_input'] if x.startswith(pid+'/')},'panel identity')
        data['project_input'].update(pid+'/'+key for key in row['screen']['sites'])
    with ZipFile(io.BytesIO(read(intent/'S9_File.zip', S9))) as z:
        for name in z.namelist():
            if not name.startswith('inputs/facts/'):
                continue
            d = json.loads(gzip.decompress(z.read(name)))
            status = d['status']
            counts[status] = counts.get(status,0)+1
            rid = d['row']['repo_id']
            check(name == 'inputs/facts/'+rid+'.json.gz' and rid not in data['repo_id'], 'S9 ID')
            data['repo_id'].add(rid)
            if d.get('commit'):
                data['commit'].add(d['commit'])
            if status != 'ok':
                continue
            f = d['facts']
            check(f['commit']==d['commit'], 'S9 snapshot')
            data['prior_bytes'].update(f['A'])
            data['prior_bytes'].update(f['B'])
            data['literal'].update(f['C'])
            data['reviewed_file'].update(item['sha256'] for item in f['files'])
        for row in csv.DictReader(io.StringIO(z.read('inputs/prior_a.csv').decode())):
            data['prior_bytes'].add(row['fixture'])
    cases = read(evidence/'MAINTENANCE_CASES.md').decode()
    for url in re.findall(r'https://github\.com/[^)\s]+', cases):
        data['historical_reference'].add(url)
        match = re.search(r'/(?:commit|blob)/([a-f0-9]{40})(?:/|$)',url)
        if match:
            data['commit'].add(match[1])
    for k in ('prior_bytes','literal','reviewed_file','commit'):
        check(all(re.fullmatch('[0-9a-f]{40}' if k=='commit' else '[0-9a-f]{64}',h)
                  for h in data[k]),'key format '+k)
    return data, sources, counts


def summary(root):
    data, sources, counts = seed(root)
    return dict(scope='public evidence seed only, contributor declarations still required',
                sha256=digest(canonical({k:sorted(values) for k,values in data.items()})),
                sources=sources, records={k:len(v) for k,v in data.items()}, S9_status=counts)


def prior_flags(index, *, pid, repo_id, issue, pull, implementation, files=(),
                values=(), fixture_bytes=(), api_and_repr=()):
    """Screen for exact matches only. No automatic negative clearance.

    Scope serialized release arguments by panel API. Supply plain literal
    representations and raw fixture bytes in the historical S9 encodings too.
    """
    check(set(index)==set(KEYS) and all(type(bucket) is set for bucket in index.values()),'index')
    check(re.fullmatch('P(0[1-9]|[12][0-9]|30)',pid) and
          all(type(n) is int and n>0 for n in (repo_id,issue,pull)), 'identity')
    check(implementation and all(re.fullmatch('[0-9a-f]{40}',h) for h in implementation), 'commits')
    tags = {'repo_id': {str(repo_id)}, 'issue':{f'{repo_id}/{issue}'}, 'pull':{f'{repo_id}/{pull}'},
            'commit':set(implementation), 'reviewed_file': {digest(b) for b in files},
            'project_input':{pid+'/'+digest(encode_input(x)) for x in values},
            'prior_bytes':{digest(b) for b in fixture_bytes},
            'literal':{digest((api+'\0'+rep).encode()) for api,rep in api_and_repr}}
    return {k:sorted(v & index[k]) for k,v in tags.items() if v & index[k]}


if __name__=='__main__':
    print(json.dumps(summary(Path(__file__).resolve().parents[3]),indent=2,sort_keys=True))
