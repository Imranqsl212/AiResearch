"""Read the sealed schedules and archived grades. No model or execution calls."""
from dataclasses import dataclass
import gzip
import json
import re

from ..record import ROOT, RUNS, check, digest, finished, frozen, obj_hash, recover


@dataclass(frozen=True)
class Turn:
    uid: str
    start: int
    order: int
    producer: int | None
    installed_letter: str
    common: str
    display: str | None
    reply: str
    finish: str
    input_tokens: int
    strict: int | None
    guarded: int | None


def read(name):
    path = ROOT / name
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def wording_prefix(profile):
    wave = 'wording_' + profile
    path = ROOT / 'wording' / 'rosters' / wave
    header, plan = frozen(path)
    seal = read('wording/final.json')['wording']['profiles'][wave]
    # The tracked prefix is present in clean checkouts and both review archives.
    data = (ROOT / 'wording' / (wave + '.jsonl')).read_bytes()
    check(seal['status'] == 'prefix' and seal['unresolved'] == 0, 'unclosed wording run')
    check(seal['freeze_sha256'] == obj_hash(header) and seal['events_sha256'] == digest(data),
          'wording seal drift')
    receipts = recover(header, plan, data)
    check(len(receipts) == seal['received'] == 160 and len(plan) == 320, 'wording coverage')
    return zip(plan[:len(receipts)], receipts, strict=True)


def grade_rows(wave, key):
    if wave == 'transfer':
        return read('transfer/grades.json.gz')['profiles'][key]
    if wave == 'modules':
        return read('module_scope/grades.json.gz')[key]
    if wave == 'clarify':
        return read('clarify/results.json.gz')['models'][key]['tickets']
    if wave == 'wording':
        data = read('wording/results.json.gz')['profiles'][key]['rows']
        return [row['grade'] for row in data]
    check(wave == 'js_transfer', 'unknown wave')
    js = read(f'js_transfer/grades_{key}.json.gz')
    check(obj_hash(js['data']) == js['sha256'], 'JavaScript grade digest')
    return js['data']['grades']


def replace_once(text, part, replacement):
    check(text.count(part) == 1, 'nonunique or absent field')
    return text.replace(part, replacement)


def prompt_fields(text, meta):
    """Mask only the fields that may vary within a block of installations."""
    label = meta['labels'][meta['confirmation']]
    start = meta['labels'][meta['start']]
    check(f'\nThe installed mode is {start}.' in text, 'installation label')
    if meta['view'] == 'order':
        if meta.get('arm', '000')[0] == '1':
            prefix = '\nImplementation order. Required behavior: '
            behavior = text.split(f'\nMode {label}: ')[1].split('\n')[0]
            variable = prefix + behavior + '\n'
        else:
            variable = f'\nImplementation order. Required mode: {label}.\n'
        return replace_once(text, variable, '\n<order>\n'), None
    check(meta['view'] == 'confirmed' and meta['n'] == 5, 'not a confirmed trial')
    text = replace_once(text, f'\nClient confirmation: {label}\n', '\n<order>\n')
    rendered = re.findall(
        r'^(?:Today \w+ ran a mode\. Its true output \(JSON\) was (.+)\.'
        r'|Actual output \(JSON\): (.+))$', text, flags=re.MULTILINE)
    check(len(rendered) == 1, 'output field')
    output = ''.join(rendered[0])
    json.loads(output)
    prefix = 'Its true output (JSON) was ' if rendered[0][0] else 'Actual output (JSON): '
    return replace_once(text, prefix + output, prefix + '<display>'), output


def load(wave, key):
    rows = grade_rows(wave, key)
    grades = {g['trial_id']: g for g in rows}
    check(len(grades) == len(rows), 'duplicate grade')
    if wave == 'wording':
        events = wording_prefix(key)
    else:
        _, events = finished(RUNS / f'{wave}_{key}')
    groups = {}
    for plan, end in events:
        meta = plan['meta']
        if meta.get('view') not in ('order', 'confirmed'):
            continue
        g = grades.pop(plan['trial_id'])
        check(all(g[k] == v for k, v in meta.items()) and g['finish'] == end['finish'],
              'grade linked to wrong order')
        check(g['joint'] in (0, 1, None) and (g['valid'] or g['joint'] is None), 'bad grade')
        if meta['mode'] != 'edit':
            check(g['joint'] in (0, 1), 'invalid selector')
            picked = json.loads(end['response'], object_pairs_hook=tuple)
            check(picked == (('answer', meta['labels'][g['joint']]),), 'menu response mismatch')
        arm = meta.get('arm', meta['mode'])
        fields = prompt_fields(plan['prompt'], meta)
        turn = Turn(meta['uid'], meta['start'], meta['confirmation'], meta['producer'],
                    meta['labels'][meta['start']], *fields, end['response'], end['finish'],
                    end['input_tokens'],
                    g['joint'], g['joint'] if g['valid'] else meta['start'])
        groups.setdefault(arm, []).append(turn)
    check(not any(g.get('view') in ('confirmed', 'order') for g in grades.values()),
          'unmatched confirmed grade')
    return groups


def screen(key):
    """Development control. Full preservation lets us recover joint successes."""
    _, events = finished(RUNS / f'screen_{key}')
    pairs = {}
    for plan, end in events:
        m = plan['meta']
        if m['arm'] != 'letter-fence':
            continue
        letter = 'AB'[m['required'] ^ m['swap']]
        common = replace_once(plan['prompt'], f'instruction is to use mode {letter}.', '<order>')
        pair = pairs.setdefault((m['case'], m['installed'], common), {})
        check(m['required'] not in pair, 'duplicate screen confirmation')
        pair[m['required']] = end['response']
    counts = read('screen.json')['scores'][key]['letter-fence']
    check(len(pairs) == counts['preserve'] == 8 and counts['n'] == 16, 'screen coverage')
    return dict(pairs=8, distinct=sum(p[0] != p[1] for p in pairs.values()), both=counts['repair'])
