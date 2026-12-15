"""Extract production paths and scope-limited modules from the twelve verified revisions."""
import argparse
import ast
from functools import lru_cache
import json
from pathlib import Path

from ..record import check, create, digest
from ..transfer.checks import corpus, source_index
from ..trees.suite import tree, candidate

HERE = Path(__file__).resolve().parent
CONTEXT = HERE/'source.json'
ELIGIBLE = ('U01','U07','U09')
LIMIT = 6500


def from_trees(root):
    sources = {}
    for uid, (case, record) in corpus().items():
        revisions = []
        for i, info in enumerate(record['sources']):
            files, path, _, _ = tree(root, uid, i)
            prefix = path.split('/')[0]+'/' if '/' in path else path
            paths = sorted(f for f in files if f.startswith(prefix) and f.endswith('.py'))
            check(path in paths and len(paths) <= 99, 'unexpected package')
            sizes = [len(candidate(root, uid, i, program)) for program in case['files']]
            revisions.append(dict(paths=paths, target=path, sizes=sizes))
        ok = max(size for r in revisions for size in r['sizes']) <= LIMIT
        installed = []
        if ok:
            for s, program in enumerate(case['files']):
                module = candidate(root, uid, source_index(uid, s), program)
                installed.append(module.decode())
        sources[uid] = dict(revisions=revisions, installed=installed)
    return sources


def validate(sources):
    check(set(sources) == set(corpus()), 'cases')
    digests = json.loads((HERE.parent/'upstream/source-audit.json').read_bytes())
    audit = {(r['id'], r['source_index']): r['spliced_module_sha256'] for r in digests}
    for uid, (case, record) in corpus().items():
        units = sources[uid]['revisions']
        full = sources[uid]['installed']
        for rev, info in zip(units, record['sources'], strict=True):
            keys = rev['paths']
            check(keys == sorted(set(keys)) and info['path'] == rev['target'] in keys, 'target path')
            check(all(p.endswith('.py') and '..' not in p and not p.startswith('/') for p in keys), 'path')
        ok = max(m for r in units for m in r['sizes']) <= LIMIT
        check(ok == (uid in ELIGIBLE) and len(full) == 2*ok, 'eligibility')
        for s, module in enumerate(full):
            i = source_index(uid, s)
            check(digest(module) == audit[uid,i][s], 'installed module')
            check(len(module.encode()) == units[i]['sizes'][s], 'wrong bytes')
            nodes = [n.name for n in ast.parse(module).body if isinstance(n, ast.FunctionDef)]
            check(len(nodes)>1 and nodes.count(case['entry']) == 1, 'location cues')
    return sources


@lru_cache(maxsize=1)
def sources():
    return validate(json.loads(CONTEXT.read_bytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, help='Optional offline cache containing archives/')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.work:
        built = validate(from_trees(args.work))
        if args.write:
            create(CONTEXT, json.dumps(built, indent=2, sort_keys=True)+'\n')
        check(sources() == built, 'production listing drift')
    elif args.write:
        parser.error('--write requires --work')
    for u, entry in sources().items():
        print(u, [(len(r['paths']), max(r['sizes'])) for r in entry['revisions']], bool(entry['installed']))
