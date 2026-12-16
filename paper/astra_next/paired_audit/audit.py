"""Factorial order checks and finite-sample bounds. No model-based inference."""
from collections import defaultdict
from itertools import combinations, product

from ..record import check
from .records import load, read, screen

BITS = (0, 1)
SQUARE = set(product(BITS, BITS))
TICKETS = {(None, i) for i in BITS}


def blocks(rows, design):
    """Group by physical installation and verify which cells were actually observed."""
    grouped = defaultdict(dict)
    for row in rows:
        b = grouped[row.uid, row.start]
        cell = row.producer, row.order
        check(cell not in b, 'duplicate cell')
        b[cell] = row
    for b in grouped.values():
        check(len({(x.common, x.installed_letter) for x in b.values()}) == 1,
              'a field other than the order and display changed')
        if design == 'ticket':
            check(b.keys() == TICKETS and all(x.display is None for x in b.values()),
                  'incomplete no-display pair')
            continue
        displays = {(x.producer, x.display) for x in b.values()}
        check(len(displays) == len({v for _, v in displays}) == 2 and
              {p for p, _ in displays} == {0, 1}, 'display is not fixed by producer')
        if design == 'square':
            check(b.keys() == SQUARE, 'not fully crossed')
        else:
            check(design == 'diagonal' and len(b) == 2 and {i for _, i in b} == {0, 1},
                  'missing opposite order on the other display')
    return grouped


def group_by(units, field):
    groups = defaultdict(list)
    for u in units:
        groups[u[field]].append(u)
    return groups


def summarize(units, fields):
    return dict(starts=len(units), **{f: sum(u[f] for u in units) for f in fields})


def omissions(units, fields, size):
    owners = sorted({u['cluster'] for u in units})
    result = {}
    for drop in combinations(owners, size):
        subset = [u for u in units if u['cluster'] not in drop]
        totals = summarize(subset, fields)
        result[','.join(drop)] = [totals[f] for f in ['starts', *fields]]
    return dict(columns=['starts', *fields], counts=result)


def square(cells):
    """Two order edges, two output edges. A single receipt participates in both."""
    by_display = [(cells[p, 0], cells[p, 1]) for p in BITS]
    by_order = [(cells[0, i], cells[1, i]) for i in BITS]
    result = {}
    for name, edges in [('order', by_display), ('display', by_order)]:
        for attr in ('reply', 'guarded', 'strict'):
            result[name + '_' + attr] = sum(getattr(a, attr) != getattr(b, attr)
                                            for a, b in edges)
    for attr in ('guarded', 'strict'):
        both = sum(getattr(a, attr) == 0 and getattr(b, attr) == 1
                   for a, b in by_display)
        result['paired_' + attr] = both
        result['four_' + attr] = int(both == 2)
    result['four_decodable'] = int(result['order_reply'] == 2)
    result['order_minus_display'] = result['order_reply'] - result['display_reply']
    return result


def two(cells):
    a, b = sorted(cells.values(), key=lambda x: x.order)
    keep, change = (a, b) if a.start == 0 else (b, a)
    passed = int(a.guarded == 0 and b.guarded == 1)
    return dict(distinct=int(a.reply != b.reply), preserve=int(keep.guarded == keep.order),
                repair=int(change.guarded == change.order), both=passed,
                both_strict=int(a.strict == 0 and b.strict == 1))


def margins(n, preserve, repair):
    check(0 <= preserve <= n and 0 <= repair <= n, 'impossible margin')
    return max(0, preserve + repair - n), min(preserve, repair)


def report(rows, design, owners):
    grouped = blocks(rows, design)
    units = []
    for (uid, start), cells in sorted(grouped.items()):
        first = next(iter(cells.values()))
        stats = square(cells) if design == 'square' else two(cells)
        units.append(dict(uid=uid, start=start, cluster=owners[uid],
                          letter=first.installed_letter,
                          equal_tokens=len({x.input_tokens for x in cells.values()}) == 1,
                          **stats))
    if design == 'square':
        fields = list(square(next(iter(grouped.values()))))
        omit_fields = ['order_minus_display', 'four_decodable', 'four_guarded']
    else:
        fields = ['distinct', 'preserve', 'repair', 'both', 'both_strict']
        omit_fields = ['distinct', 'both']
    result = summarize(units, fields)
    result['installed'] = {k: summarize(v, fields) for k, v in group_by(units, 'letter').items()}
    if design == 'ticket':
        return result
    result['omit_one'] = omissions(units, omit_fields, 1)
    result['clusters'] = {k: summarize(v, fields) for k, v in group_by(units, 'cluster').items()}
    if design == 'square':
        result['omit_two'] = omissions(units, omit_fields, 2)
        result['releases'] = summarize([u for u in units if u['uid'] in ('U01', 'U02')], fields)
        result['equal_tokens'] = summarize([u for u in units if u['equal_tokens']], fields)
        result['projects'] = {k: summarize(v, omit_fields)
                              for k, v in group_by(units, 'uid').items()}
    else:
        result['four_bounds'] = [0, result['both']]
        ranges = []
        for cluster in result['clusters'].values():
            n = cluster['starts']
            check(n == 4, 'unbalanced packages')
            limits = margins(n, cluster['preserve'], cluster['repair'])
            check(limits[0] <= cluster['both'] <= limits[1], 'impossible overlap')
            ranges.append(limits)
        result['both_from_package_margins'] = [sum(x) for x in zip(*ranges)]
    return result


def run():
    owners = {k: v['repository'].split('/')[0] for k, v in read('upstream/provenance.json').items()}
    packages = {item['id']: item['project'] for item in read('cases/js/cases.json')}
    check(len(owners) == 10 and len(set(owners.values())) == 9, 'owner registry')
    js_ids = {'C%02d' % n for n in (8, 9, 11, 12, 15, 16, 19, 20, 23, 24, 27, 28, 31, 32)}
    protocol = {
        'transfer': ('square', set(owners), {'edit', 'one', 'pair'}),
        'modules': ('square', {'U01', 'U07', 'U09'}, {'edit'}),
        'clarify': ('ticket', set(owners), {'edit'}),
        'wording': ('ticket', {'U02', 'U04', 'U06', 'U09', 'U10'}, {f'{i:03b}' for i in range(8)}),
        'js_transfer': ('diagonal', js_ids, {'edit', 'one'}),
    }
    out = {}
    for profile in ('t', 'g'):
        entry = out[profile] = {'screen': screen(profile)}
        for wave, (design, uids, arms) in protocol.items():
            data = load(wave, profile)
            check(set(data) == arms, 'arm coverage')
            entry[wave] = {}
            for name, rows in data.items():
                check({(r.uid, r.start) for r in rows} == set(product(uids, BITS)),
                      'installation coverage')
                entry[wave][name] = report(rows, design, packages if wave == 'js_transfer' else owners)
    return out
