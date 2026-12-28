"""Build the offline overview from the public XQ6EU author-review edition."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
from html import escape
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SUB = 'paper/xq6eu_tse'
PIN = '2b6bf8509ac012a56ae27af4f11f11c8d1471e4a99cf4b6834ca22ca3159e898'
REV = '03adc1b70e659af8d021fbc867b15e65f39dd5f8'
NAMES = dict(panel='Panel', olmo='OLMo', rnj='Rnj', gemma='Gemma')
INK, TEAL, RUST, GRAY, GRID = '#142c40', '#00637d', '#a03814', '#475e70', '#c8d5dc'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, sha):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == sha, 'Changed input ' + str(path))
    return data.decode('utf-8')


def one(rows, **filters):
    hit, = (r for r in rows if all(r[k] == v for k, v in filters.items()))
    return hit


def inputs():
    sums = checked(ROOT / SUB / 'SHA256SUMS', PIN)
    pins = {p: h for h, p in (line.split('  ') for line in sums.splitlines())}

    def read(name):
        path = f'{SUB}/results/{name}'
        return checked(ROOT / path, pins[path])

    def table(name, **filters):
        rows = csv.DictReader(io.StringIO(read(name + '.csv')))
        return [r for r in rows if all(r[k] == v for k, v in filters.items())]

    book = json.loads(read('casebook.json'))
    counts, example = book['schedules'], book['example']
    contrasts = {r['profile']: r for r in table('contrasts', left='hidden', right='stated')}
    risks = table('risks', profile='panel')
    order = table('sort_risks', scope='main')
    projects = table('projects')
    pairs = table('sort_switches', scope='main', profile='panel')
    totals = one(pairs, project='all')
    split = table('h1_decomposition', axis='direction')
    primary = contrasts['panel']
    require(counts['valid'] == counts['main'] == counts['decisions'] + counts['controls'] == 6228,
            'Main reply count')
    require(len(projects) == counts['projects'] == 30 and len(set(r['project'] for r in projects)) == 30,
            'Expected 30 distinct libraries')
    require(len([r for r in contrasts.values() if r['primary'] == 'True']) == 1
            and primary['primary'] == 'True' and primary['decision'] == 'negative', 'H1 label')
    for profile in NAMES:
        avg = sum(F(p[profile + '_delta_exact']) for p in projects) / len(projects)
        require(avg == F(contrasts[profile]['exact_delta']), 'Project mean ' + profile)
        policy = {r['policy']: F(r['loss']) for r in order if r['profile'] == profile}
        require(policy['hidden'] - policy['stated'] == avg, 'Primary weights')
        require(policy['posterior'] == (policy['high'] + policy['low']) / 2, 'Order balance')
    require(sum(F(r['contribution_exact']) for r in split) == F(primary['exact_delta']),
            'Switch decomposition')
    rows = []
    for project in projects:
        p = project['project']
        r = one(pairs, project=p)
        d = int(project['changed'])
        sw = int(r['switched'])
        both = int(project['both_pass'])
        require(sum(F(project[m + '_delta_exact']) for m in ('olmo', 'rnj', 'gemma')) / 3
                == F(project['panel_delta_exact']), 'Model weights ' + p)
        require(sw * d == int(r['changed']) and sw * both == int(r['masked'])
                and int(r['masked_calls']) == d * sw * both, 'Switch outcomes ' + p)
        rows.append(dict(id=p, package=project['package'], both=both, d=d, switches=sw,
                         pairs=int(r['pairs']), delta=number(project['panel_delta_pp'], signed=True)))
    for key in ('switched', 'changed', 'masked', 'masked_calls', 'calls', 'pairs'):
        require(sum(int(r[key]) for r in pairs if r['project'] != 'all') == int(totals[key]), key)
    require(sum(r['both'] for r in rows) == counts['masked_projects'] == 21, 'Both passed')
    trace = one(table('sort_links', mode='main', profile='olmo', project='P03'),
                p_first0=str(example['x']), p_first1=str(example['y']))
    require([trace[k] for k in ('flip', 'menu', 'p0', 'choice_first0', 'choice_first1')]
            == ['0', '0', '9', '0', '1'], 'Probability rows or A/B remapped')
    calls = table('reader_cases', project='P03', role='withheld')
    require(len(calls) == 8 and sum(int(r['wire_diff']) for r in calls) == example['wire']
            and int(one(calls, native_diff='1')['input_index']) == example['reader_index'],
            'Expected one different parsed TOML value')
    require(example['left_read']['s'] == 'a\r\nb' and example['right_read']['s'] == 'a\nb'
            and example['both'] == 1, 'TOML trace')
    # Reconstruct the five-project reader totals from the per-input evidence.
    # Each changed input counts once for each recorded file switch on that project.
    readers = table('reader_cases', role='withheld')
    evidence = one(table('reader_effects'), profile='panel', project='all')
    keep = {r['project'] for r in readers}
    require(len(keep) == 5 and len(readers) == 40, 'Reader subset')
    subset = [r for r in rows if r['id'] in keep]
    n = sum(p['pairs'] * 8 for p in subset)
    require(n == int(evidence['calls']) == 1728, 'Reader denominator')
    changes = {}
    for key in ('wire_diff', 'native_diff', 'ignore_key_order_diff'):
        changes[key] = sum(p['switches'] * int(r[key]) for p in subset for r in readers
                           if r['project'] == p['id'])
        require(changes[key] == int(evidence[key]), 'Reader count ' + key)
    return contrasts, risks, order, rows, totals, split, example, changes


def number(value, places=2, signed=False):
    v = float(value)
    return (('+' if signed and v > 0 else '') + f'{v:.{places}f}').replace('-', '−')


def label(x, y, text, anchor='start', color=INK, weight=400, size=18):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
            f'font-size="{size}" font-weight="{weight}">{escape(str(text))}</text>')


def line(x, y, end, bottom, color=GRID, width=1):
    return (f'<path d="M{x} {y} L{end} {bottom}" stroke="{color}" '
            f'stroke-width="{width}" fill="none"/>')


def chart(name, title, description, height, marks):
    # One accessible SVG for both standalone GitHub display and inline use.
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 {height}" width="660" height="{height}" '
        f'role="img" aria-labelledby="{name}-title {name}-desc" font-family="Helvetica, Arial, sans-serif">',
        f'<title id="{name}-title">{escape(title)}</title>',
        f'<desc id="{name}-desc">{escape(description)}</desc>',
        '<rect width="100%" height="100%" fill="#fff"/>', *marks, '</svg>', ''])


def forest(contrasts):
    def x(value):
        return round(128 + (float(value) + 4) * 66, 2)

    marks = [label(18, 29, 'Hidden − stated mismatch (pp)', weight=700),
             label(642, 29, '95% project intervals', 'end', GRAY, size=16)]
    for tick in range(-4, 3):
        a = x(tick)
        marks += [line(a, 48, a, 202, INK if tick == 0 else GRID),
                  label(a, 225, number(tick, 0), 'middle', GRAY, size=16)]
    for i, (name, text) in enumerate(NAMES.items()):
        r = contrasts[name]
        y = 67 + 39 * i
        low, center, high = (x(r[k + '_pp']) for k in ('low', 'delta', 'high'))
        weight, tone = (700, RUST) if not i else (400, INK)
        marks += [label(18, y + 6, text, weight=weight), line(low, y, high, y, tone, 3),
                  line(low, y - 5, low, y + 5, tone, 2), line(high, y - 5, high, y + 5, tone, 2),
                  f'<circle cx="{center}" cy="{y}" r="6" fill="{tone}"/>',
                  label(642, y + 6, number(r['delta_pp'], 4, True).rstrip('0').rstrip('.'),
                        'end', tone, weight)]
    marks += [label(18, 257, 'Negative favors hiding reliability', color=GRAY, size=16),
              label(642, 257, 'Positive favors disclosure', 'end', GRAY, size=16)]
    return chart('primary', 'Registered comparison', 'Only the equally weighted panel is primary. '
                 'Profile estimates are descriptive. Each interval resamples projects.', 274, marks)


def order_plot(risks):
    marks = [label(18, 30, 'Expected mismatch by probability order', weight=700),
             label(642, 30, 'Exploratory', 'end', RUST, 700, 16)]
    for tick in (0, 10, 20, 30, 40):
        x = 128 + 8 * tick
        marks += [line(x, 77, x, 232), label(x, 255, str(tick) + '%', 'middle', GRAY, size=16)]
    for i, (name, text) in enumerate(NAMES.items()):
        y = 98 + 39 * i
        marks.append(label(18, y + 5, text, weight=400 if i else 700))
        for j, (key, caption, color) in enumerate([('high', 'Larger first', TEAL), ('low', 'Smaller first', RUST)]):
            v = float(one(risks, profile=name, policy=key)['loss_pct'])
            tx = 539 + j * 103
            if not i:
                marks.append(label(tx, 62, caption, 'end', color, 700, 15))
            marks += [line(128, y - 6 + 12 * j, round(128 + 8 * v, 2), y - 6 + 12 * j, color, 9),
                      label(tx, y + 5, number(v) + '%', 'end', color, 700 if not i else 400)]
    return chart('order', 'Order of the two probability rows', 'Top bar in each pair lists the larger '
                 'probability first. Bottom bar lists the smaller first. Ties average both orders.', 272, marks)


def consequences(totals):
    marks = [label(18, 30, 'What did the separate check miss?', weight=700),
             label(642, 30, 'Exploratory', 'end', RUST, 700, 16)]
    for i, (caption, all_key, miss_key, base) in enumerate([
            ('File switches', 'switched', 'masked', 'pairs'),
            ('Changed call results', 'changed', 'masked_calls', 'calls')]):
        total, missed, n = (int(totals[k]) for k in (all_key, miss_key, base))
        y = 71 + 91 * i
        split = round(18 + 624 * missed / total, 2)
        marks += [label(18, y, f'{caption}  ·  {total:,} of {n:,}', weight=700),
                  line(18, y + 26, split, y + 26, RUST, 20),
                  line(split, y + 26, 642, y + 26, '#a7bec6', 20),
                  label(18, y + 58, f'{missed:,} where both pass', color=RUST, size=17),
                  label(642, y + 58, f'{total - missed:,} distinguished', 'end', INK, size=17)]
    return chart('behavior', 'Changes under row reversal', 'Each bar covers only the changed cases. '
                 'The dark segment counts changes for which both files passed.', 242, marks)


def render():
    contrasts, risks, orders, projects, totals, split, ex, changes = inputs()
    figures = {'primary': forest(contrasts), 'order': order_plot(orders), 'behavior': consequences(totals)}
    for svg in figures.values():
        ElementTree.fromstring(svg)
    primary = contrasts['panel']
    tokens = dict(figures, rev=REV, data=json.dumps(projects, separators=(',', ':')).replace('<', r'\u003c'),
                  **{k: str(v) for k, v in changes.items()},
                  trace=json.dumps(ex, separators=(',', ':')).replace('<', r'\u003c'),
                  delta=number(primary['delta_pp']), low=number(primary['low_pp'], 4),
                  high=number(primary['high_pp'], 4), wins=primary['wins'], losses=primary['losses'],
                  ties=primary['ties'], switched=totals['switched'], masked=totals['masked'],
                  outputs=f"{int(totals['changed']):,}", missed=totals['masked_calls'])
    for key in ('hidden', 'stated'):
        tokens[key] = number(one(risks, arm=key)['risk_pct'])
    for key in ('high', 'low'):
        tokens[key + '_first'] = number(one(orders, profile='panel', policy=key)['loss_pct'])
    tokens['estimates'] = ''
    tokens['orders'] = ''
    for key, name in NAMES.items():
        c = contrasts[key]
        bounds = [number(c[k + '_pp'], 4) for k in ('delta', 'low', 'high')]
        rates = [number(one(orders, profile=key, policy=k)['loss_pct']) + '%' for k in ('high', 'low')]
        for token, values in [('estimates', bounds), ('orders', rates)]:
            tokens[token] += f'<tr><th scope="row">{name}</th>' + ''.join(
                f'<td>{v}</td>' for v in values) + '</tr>\n'
    for k in ('worse', 'improved', 'equal'):
        r = one(split, level=k)
        tokens[k], tokens[k + '_calls'] = r['switched'], r['changed_calls']
    page = (HERE / 'template.html').read_text('utf-8')
    require(set(re.findall(r'@@(\w+)@@', page)) == set(tokens), 'Unknown or unused template values')
    html = re.sub(r'@@(\w+)@@', lambda m: tokens[m[1]], page)
    return {'index.html': html, **{key + '.svg': svg for key, svg in figures.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for filename, content in render().items():
        path = HERE / filename
        if args.check:
            require(path.read_bytes() == content.encode('utf-8'), f'Stale output {filename}')
        else:
            path.write_bytes(content.encode('utf-8'))
    print('Verified author-review inputs, 30 projects, three charts and the TOML trace.')
