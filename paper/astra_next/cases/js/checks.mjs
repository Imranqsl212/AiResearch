// Finite-domain consistency checks on the authored fixtures. No npm packages.
import assert from 'node:assert/strict';
const eq = assert.deepStrictEqual;
const fields = (obj, f) => Object.fromEntries(Object.entries(obj).map(f));
const decodeCell = s => {
  if (s === '') return null;
  if (/^(true|false|TRUE|FALSE)$/.test(s)) return s.toLowerCase() === 'true';
  return Number.isNaN(Number(s)) ? s : Number(s);
};

// The query fixtures use ordered, non-integer object keys and dense arrays.
function query(obj, variant, root = '') {
  return Object.entries(obj).flatMap(([key, value]) => {
    const name = !root ? key
      : Array.isArray(obj) && variant === 'C23' ? root
      : variant === 'C24' ? root + '.' + key
      : root + '[' + key + ']';
    if (value !== null && typeof value === 'object') return query(value, variant, name);
    if (value === null && variant === 'C25') return [];
    const end = value === null && variant === 'C26' ? '' : '=' + encodeURIComponent(value ?? '');
    return [encodeURIComponent(name) + end];
  });
}

function flatten(obj, prefix = '') {
  return Object.entries(obj).flatMap(([k, v]) => Array.isArray(v) || typeof v !== 'object'
    ? [[prefix + k, v]] : flatten(v, prefix + k + '.'));
}

function version(s, rtl) {
  const groups = s.match(/\d+(?:\.\d+)*/g);
  if (!groups) return null;
  const parts = groups.at(rtl ? -1 : 0).split('.');
  return (rtl ? parts.slice(-3) : parts).concat('0', '0').slice(0, 3).join('.');
}

const string = v => typeof v === 'string';
const object = v => v !== null && typeof v === 'object' && !Array.isArray(v);

function checkDomain(id, input, outputs) {
  const n = Number(id.slice(1));
  if (n <= 14 || n === 16 || (n >= 19 && n <= 22) || n === 31 || n === 32) assert(string(input), id);
  if (n === 15) assert(Array.isArray(input) && input.every(pair =>
    Array.isArray(pair) && pair.length === 2 && string(pair[0])), id);
  if (n >= 23 && n <= 26) assert(object(input), id);
  if ((n >= 27 && n <= 30) || n >= 33) assert(Array.isArray(input) && input.every(string), id);
  if (n >= 33) assert.equal(input.length, 2, id);
  if (n <= 10) assert(outputs.every(Array.isArray), id);
  else if (n <= 26) assert(outputs.every(string), id);
  else if (n <= 30) assert(outputs.every(v => object(v) && Array.isArray(v._)), id);
  else if (n <= 32) assert(outputs.every(v => v === null || string(v)), id);
}

export function checkPair(id, { input: x, outputs: [a, b] }) {
  checkDomain(id, x, [a, b]);
  switch (id) {
    case 'C07':
      return eq(a, b.slice(1).map(row => Object.fromEntries(b[0].map((k, j) => [k, row[j]]))));
    case 'C08':
      return eq(a, b.map(row => row.map(decodeCell)));
    case 'C09': {
      const notes = x.split(/\r?\n/).filter(s => s.startsWith('#'));
      return eq(a, b.filter(row => !notes.includes(row.join(','))));
    }
    case 'C10': return eq(a, b.filter(row => row.length !== 1 || row[0] !== ''));
    case 'C11': return eq(a.replace(/;$/gm, ''), b.replace(/^;/gm, ''));
    case 'C12': return eq(a.replaceAll('{ ', '{').replaceAll(' }', '}'), b);
    case 'C13': return eq(a.replace(/\((\w+)\) =>/g, '$1 =>'), b);
    case 'C14': return eq(a.replace(/,\n(?=[}\])])/g, '\n'), b);
    case 'C15': {
      const lines = x.map(([key, value]) => key + ': ' + value + '\n');
      eq(b, lines.join('') || '{}\n');
      // The keys "key10" and "key2" sort lexically.
      return eq(a, lines.sort().join('') || '{}\n');
    }
    case 'C16': {
      eq(b, x + '\n');
      if (x.length <= 18) return eq(a, b);
      assert(a.startsWith('>-\n  '));
      const lines = a.slice(5, -1).split('\n  ');
      assert(lines.every(line => line.length <= 18));
      return eq(lines.join(' '), x);
    }
    case 'C17': {
      if (x === null || typeof x !== 'object') return eq(a, b);
      assert(b.startsWith('- &ref_0') && b.endsWith('- *ref_0\n'));
      const first = b.replace(/^- &ref_0(?:\n  | )/, '- ').replace(/- \*ref_0\n$/, '');
      return eq(a, first.repeat(2));
    }
    case 'C18': {
      const unquote = s => s.replace(/'((?:[^']|'')*)'/g, (_, v) => v.replaceAll("''", "'"));
      return eq(unquote(a), unquote(b));
    }
    case 'C19': return eq(a.replaceAll('<br>\n', '\n'), b.replaceAll('<br>\n', '\n'));
    case 'C20': {
      const text = html => html.replace(/<a href="[^"]+">([^<]*)<\/a>/g, '$1');
      return eq(text(a), text(b));
    }
    case 'C21':
      return eq(a.replaceAll('…', '...').replaceAll('©', '(c)').replaceAll('–', '--')
        .replace(/[“”]/g, '&quot;'), b);
    case 'C22': return eq(a.replaceAll(' />', '>'), b);
    case 'C23': case 'C24': case 'C25': case 'C26':
      eq(a, query(x, id).join('&'));
      return eq(b, query(x, null).join('&'));
    case 'C27': {
      const aliases = fields(b, ([k, v]) => [k.replace(/-([a-z])/g, (_, c) => c.toUpperCase()), v]);
      return eq(a, { ...b, ...aliases });
    }
    case 'C28': return eq(Object.fromEntries(flatten(a)), b);
    case 'C29': {
      const stringify = v => typeof v === 'number' ? String(v) : v;
      return eq(b, fields(a, ([k, v]) => [k, Array.isArray(v) ? v.map(stringify) : stringify(v)]));
    }
    case 'C30': return eq(a, fields(b, ([k, v]) => k.startsWith('no-') ? [k.slice(3), false] : [k, v]));
    case 'C31': return eq([a, b], [version(x, true), version(x, false)]);
    case 'C32':
      eq(b, version(x, false));
      return eq(a, b === null ? null : b + (x.split('+')[0].match(/-.+$/)?.[0] ?? ''));
    case 'C33':
      assert([a, b].every(n => [-1, 0, 1].includes(n)));
      if (x[0].split('+')[0] === x[1].split('+')[0]) return eq(b, 0);
      return eq(a, b);
    case 'C34': {
      const [v, range] = x;
      assert(typeof a === 'boolean' && typeof b === 'boolean');
      return eq(b, a && (!v.includes('-') || range.includes(v.split('-')[0] + '-')));
    }
    default: assert.fail(id);
  }
}
