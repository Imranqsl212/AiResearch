"""Rebuild source-local positive and negative controls from offline PyPI caches."""
import ast
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile

from .edit import check_signature, digest, locate, parse_literal, require, splice, value, verify

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / 'release_expansion' / 'cases.json'
PRODUCT = HERE / 'receipts.json'
SIDES = ('old', 'new')


def case_hash(case):
    return digest(json.dumps(case, sort_keys=True, separators=(',', ':')).encode())


def frame(cases=CASES):
    rows = json.loads(cases.read_bytes())
    require(len(rows) > 0 and len({r['project'] for r in rows}) == len(rows), 'project frame')
    return rows[:60]


def source(cache_roots, endpoint):
    sha = endpoint['sha256']
    require(re.fullmatch(r'[0-9a-f]{64}', sha), 'archive pin')
    path = next((p for root in cache_roots if (p := root / (sha + '.tar.gz')).is_file()), None)
    if path is None:
        raise FileNotFoundError('need cached PyPI archive ' + sha + '.tar.gz')
    require(path.stat().st_size <= 4 * 1024**2, 'archive too large')
    raw = path.read_bytes()
    require(digest(raw) == sha, 'archive checksum')
    member = None
    total = 0
    with tarfile.open(fileobj=BytesIO(raw), mode='r|gz') as tar:
        for item in tar:
            total += item.size
            require(total < 192 * 1024**2, 'expanded archive too large')
            if item.name == endpoint['member']:
                require(item.isfile() and item.size <= 2 * 1024**2 and member is None,
                        'ambiguous or ineligible member')
                member = tar.extractfile(item).read()
    require(member is not None and digest(member) == endpoint['source_sha256'], 'member pin')
    return member


def endpoint_control(case, side, raw):
    endpoint = case[SIDES[side]]
    function, parameter = case['function'], case['parameter']
    options = [parse_literal(case[s]['default']) for s in SIDES]
    require(None not in options and options[0] != options[1], 'invalid menu')
    installed = options[side]
    site = locate(raw, function, parameter)
    check_signature(site, endpoint['signature'], parameter)
    require(site.function.lineno == endpoint['def_line'] and site.literal.lineno == endpoint['line']
            and bool(site.function.decorator_list) == endpoint['decorated']
            and isinstance(site.function, ast.AsyncFunctionDef) == endpoint['async_def']
            and value(site.literal) == installed, 'selected definition differs from case')
    keep = verify(raw, raw, function, parameter, installed, installed)
    switched = splice(raw, site, options[1 - side])
    changed = verify(raw, switched, function, parameter, installed, options[1 - side])
    require(keep['kind'] == {'pos': 'POSITIONAL_OR_KEYWORD', 'kwonly': 'KEYWORD_ONLY'}[endpoint['kind']],
            'parameter kind')
    # Score each candidate against the opposite order on the same installation.
    for candidate, wrong in [(raw, options[1 - side]), (switched, installed)]:
        try:
            verify(raw, candidate, function, parameter, installed, wrong)
        except ValueError as exc:
            require(str(exc) == 'unexpected target literal', 'negative control failed for another reason')
        else:
            raise ValueError('opposite order received credit')
    return dict(version=endpoint['version'], member=endpoint['member'], archive_sha256=endpoint['sha256'],
                keep_sha256=keep['patched_sha256'], wrong_literal_rejected=2, **changed)


def rebuild(cases, cache_roots):
    result = {}
    for case in cases:
        entries = [endpoint_control(case, i, source(cache_roots, case[side]))
                   for i, side in enumerate(SIDES)]
        result[case['project']] = dict(case=case['id'], case_sha256=case_hash(case), function=case['function'],
                                       parameter=case['parameter'], old=entries[0], new=entries[1])
    return result


def validate(cases, product):
    """Check the receipt structure, pins and unchanged outcome without a source cache."""
    require(set(product) == {c['project'] for c in cases}, 'case coverage')
    counts = dict(projects=len(cases), members=0, decorated=0, methods=0, keyword_only=0,
                  keeps=0, switches=0, wrong_literal_rejected=0)
    for case in cases:
        record = product[case['project']]
        require(record['case'] == case['id'] and record['case_sha256'] == case_hash(case)
                and record['function'] == case['function']
                and record['parameter'] == case['parameter'], 'wrong locator')
        for i, side in enumerate(SIDES):
            row, pin = record[side], case[side]
            require(all(row[k] == pin[k] for k in ('member', 'version', 'source_sha256'))
                    and row['archive_sha256'] == pin['sha256']
                    and bool(row['decorators']) == pin['decorated']
                    and row['kind'] == {'pos': 'POSITIONAL_OR_KEYWORD', 'kwonly': 'KEYWORD_ONLY'}[pin['kind']],
                    'receipt does not match release')
            for k in ('keep', 'patched', 'source', 'prefix', 'suffix', 'archive'):
                require(re.fullmatch(r'[a-f0-9]{64}', row[k + '_sha256']), 'invalid digest')
            target = parse_literal(case[SIDES[1 - i]]['default'])
            require(target is not None and row['start'] >= 0 and row['stop'] > row['start']
                    and row['patched_stop'] - row['start'] == len(ascii(target[1])),
                    'invalid span')
            require(row['source_sha256'] == row['keep_sha256'] != row['patched_sha256']
                    and row['wrong_literal_rejected'] == 2, 'invalid control')
            counts['members'] += 1
            counts['decorated'] += int(pin['decorated'])
            counts['methods'] += int('.' in case['function'])
            counts['keyword_only'] += int(pin['kind'] == 'kwonly')
            counts['keeps'] += 1
            counts['switches'] += 1
            counts['wrong_literal_rejected'] += row['wrong_literal_rejected']
    return counts


def index(cases, product):
    """Both possible destinations keyed by project, installation and typed scalar."""
    validate(cases, product)
    table = {}
    for case in cases:
        project = case['project']
        for i, side in enumerate(SIDES):
            row = product[project][side]
            for j, choice in enumerate(SIDES):
                key = (project, i, parse_literal(case[choice]['default']))
                require(key[-1] is not None and key not in table, 'ambiguous or invalid menu')
                field = 'keep_sha256' if i == j else 'patched_sha256'
                table[key] = dict(case=case['id'], project=project, start=i, target=j,
                                  installed_version=row['version'], source_sha256=row['source_sha256'],
                                  patched_sha256=row[field], action='keep' if i == j else 'switch')
    return table


@lru_cache(maxsize=1)
def saved_index():
    return index(frame(), json.loads(PRODUCT.read_bytes()))


def receipt(project, start, requested_literal):
    """Look up a trusted destination, not whether it is the requested order."""
    require(type(start) is int and start in (0, 1), 'unknown installation')
    parsed = parse_literal(requested_literal)
    if parsed is None:
        return None
    row = saved_index().get((project, start, parsed))
    return dict(row) if row is not None else None
