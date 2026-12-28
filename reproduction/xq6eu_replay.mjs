#!/usr/bin/env node
// Read-only, one-file replay of XQ6EU from the pinned S8 archive. No Python,
// generated tables, package dependencies, network, extraction or model calls.
import { createHash } from 'node:crypto';
import { readFileSync, realpathSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { gunzipSync, inflateRawSync } from 'node:zlib';

const origin = new URL('../paper/caller_study/output/Intent/S8_File.zip', import.meta.url);
const archivePin = 'dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023';
const pins = {
  'panel.json': '900b856ddeebee3e1be29d4e9a8316935ee2e1b7de9c094b6508c060923e18fe',
  'panel.py': '94079ab16911f46d904680926818d3f5c8383d79e1eabc3021120600f0675b53',
  'schedule.py': 'bfe57f908dd9121c8100b74a1400c8d5e2d65d4fe71aff6e4220411e319ee319',
  'packages.json': '868b0db2daf6798fe240b822e502a864777d18a892965f4ce884bb2ee69d98af',
  'models.json': 'a43ce58b24df43d6dcb020986817a4b7b707f22a8bad461fffb757bd32128337',
};
const base = 'paper/caller_study/revision/intent/';
const lanes = {gemma: 'gemma4:e4b', rnj: 'rnj-1:8b', olmo: 'olmo-3:7b-instruct'};
const arms = ['hidden', 'stated', 'posterior'];
const bits = [0, 1];
const seed = 20261222;
const sha = data => createHash('sha256').update(data).digest('hex');

function check(ok, message) {
  if (!ok) throw new Error(message);
}

// Only this specific, non-ZIP64 archive. Check the complete byte stream
// against the study pin before reading directory offsets or decompressing data.
function readArchive(path) {
  const file = statSync(path);
  check(file.isFile() && file.size === 8775701, 'S8 size or file type');
  const b = readFileSync(path);
  check(sha(b) === archivePin, 'S8 SHA-256');
  const u16 = i => b.readUInt16LE(i);
  const u32 = i => b.readUInt32LE(i);
  const end = b.length - 22;
  const entries = new Map();
  check(u32(end) === 0x06054b50 && u16(end + 10) === 439, 'S8 directory');
  let p = u32(end + 16);
  check(p + u32(end + 12) === end, 'S8 bounds');
  while (p < end) {
    check(u32(p) === 0x02014b50 && !u16(p + 8), 'central header');
    const label = b.toString('ascii', p + 46, p + 46 + u16(p + 28));
    const local = u32(p + 42);
    const method = u16(p + 10);
    check(!entries.has(label) && (method === 8 || method === 0), label);
    check(u32(local) === 0x04034b50 && method === u16(local + 8), label);
    const start = local + 30 + u16(local + 26) + u16(local + 28);
    entries.set(label, {method, start, size: u32(p + 24), packed: u32(p + 20)});
    p += 46 + u16(p + 28) + u16(p + 30) + u16(p + 32);
  }
  check(p === end && entries.size === 439, 'member count');
  function read(label) {
    check(entries.has(label), 'missing ' + label);
    const {method, start, size, packed} = entries.get(label);
    const data = b.subarray(start, start + packed);
    const out = method === 0 ? data : inflateRawSync(data, {maxOutputLength: 3000000});
    check(out.length === size, label);
    return out;
  }
  for (const [file, expected] of Object.entries(pins)) {
    const path = (file === 'panel.json' ? 'Statistics/Panel/' : base) + file;
    check(sha(read(path)) === expected, file + ' SHA-256');
  }
  return read;
}

// Python literals for this frozen panel only. Preserve map iteration order.
// Wire JSON, by contrast, sorts keys and retains the original Unicode.
const ascii = x => JSON.stringify(x).replace(/[\x7f-\uffff]/g,
  s => '\\u' + s.charCodeAt(0).toString(16).padStart(4, '0'));
const wire = x => JSON.stringify(x, (_, o) => o && typeof o === 'object' && !Array.isArray(o)
  ? Object.fromEntries(Object.keys(o).sort().map(k => [k, o[k]])) : o);
function literal(x) {
  if (Array.isArray(x)) return '[' + x.map(literal).join(', ') + ']';
  if (x === null) return 'None';
  if (typeof x === 'object') {
    return '{' + Object.entries(x).map(([k,v]) => literal(k) + ': ' + literal(v)).join(', ') + '}';
  }
  if (typeof x === 'string') {
    check(!/['"]/.test(x), 'unexpected quoting in calibration literal');
    return "'" + JSON.stringify(x).slice(1, -1) + "'";
  }
  if (typeof x === 'boolean') return x ? 'True' : 'False';
  return String(x);
}

// Rebuild the Python type commitments. JSON loses certain container tags,
// the FigletString subclass and the decimal point of integer-valued floats.
function tagged(x) {
  if (x === null) return ['NoneType', null];
  if (Array.isArray(x)) return ['list', x.map(tagged)];
  if (typeof x === 'object') return ['dict', Object.entries(x).map(pair => pair.map(tagged))];
  if (typeof x === 'string') return ['str', x];
  if (typeof x === 'boolean') return ['bool', x];
  check(Number.isSafeInteger(x), 'unexpected number');
  return ['int', x];
}
function valueText(id, x) {
  if (id === 'P12') {
    check(Number.isFinite(x), 'haversine float');
    return '["float",' + x + (Number.isInteger(x) ? '.0' : '') + ']';
  }
  if (id === 'P15') return ascii(['FigletString', x]);
  const t = tagged(x);
  if (id === 'P17' && x !== null) t[0] = 'tuple';
  if (id === 'P19') {
    for (const op of t[1]) {
      op[0] = 'tuple';
      for (const pair of op[1][2][1]) pair[0] = 'tuple';
    }
  }
  return ascii(t);
}

export function signature(id, exceptions, tuple) {
  const [status, value, digest] = tuple;
  if (status === 'raises') {
    check(tuple.length === 2 && exceptions.includes(value), 'exception ' + id);
    return 'raises:' + value;
  }
  check(status === 'value' && tuple.length === 3 && sha(valueText(id, value)) === digest,
    'typed value ' + id);
  return 'value:' + digest;
}

function readProject(read, id, spec, pkg) {
  const {inputs, options, imports, body, setting, exceptions} = spec;
  check(pkg.package === spec.package && inputs.length === 10 && new Set(inputs.map(ascii)).size === 10, id);
  check(options.length === 2 && options[0] !== options[1], 'defaults ' + id);
  const code = suffix => imports + '\n\ndef run(x, ' + setting + suffix + '):\n'
    + body.split('\n').map(x => '    ' + x).join('\n') + '\n';
  const hashes = {
    'explicit.py': sha(code('')),
    'split.json': sha(ascii({calibration: inputs[0], check: inputs[1], withheld: inputs.slice(2)}) + '\n'),
  };
  for (const k of bits) hashes['client' + k + '.py'] = sha(code('=' + literal(options[k])));
  const attempts = bits.map(n => JSON.parse(read('Inputs/Executions/' + id + '-' + n + '.json')));
  for (const a of attempts) {
    check(a.pid === id && a.calls.length === 10 && wire(a.client_files) === wire(hashes), 'files ' + id);
    check(a.isolation === 'read-only-v1' && a.interpreter.startsWith('3.11.'), 'platform ' + id);
  }
  check(ascii(attempts[0].calls) === ascii(attempts[1].calls), 'repeated calls ' + id);
  const calls = attempts[0].calls.map(({index, selected, explicit}, i) => {
    check(index === i && selected.length === 2 && ascii(selected) === ascii(explicit), 'reference ' + id);
    return selected.map(t => signature(id, exceptions, t));
  });
  return {id, name: pkg.package, version: pkg.version, calls, code: code('').trimEnd(),
    labels: options.map(o => setting + '=' + literal(o)), input: literal(inputs[0]),
    shown: attempts[0].calls[0].selected.map(([k,v]) => k === 'raises' ? 'raises ' + v : 'returns ' + ascii(v))};
}

function message(p, arm, flip, menu, obs, rate, first, target) {
  const {name, code, input, labels, shown} = p;
  const lines = [
    'Choose the requested default for a Python client of ' + name + '. The files differ only in this default.',
    'Common code with an explicit argument:', code,
  ];
  if (arm === 'copy') {
    lines.push('The user explicitly requests file ' + 'AB'[target] + '. Choose that file.');
  } else if (arm === 'named') {
    lines.push('The user explicitly requests ' + labels[target] + '. Choose the corresponding file.');
  } else {
    lines.push('Calibration input x = ' + input, ...bits.map(k => labels[k] + ' ' + shown[k]),
      'Each setting was equally likely to be requested.',
      'For this example the runner used the requested setting with probability r and the other with probability 1-r.',
      'Independently, r was equally likely to be 1/10 or 9/10.',
      rate === -1 ? 'Its value is hidden.' : 'Its value is r = ' + rate + '/10.',
      'The recorded call ' + shown[obs === 2 ? 0 : obs] + '.');
    if (arm === 'posterior') {
      lines.push('Given the recorded result and r, the probabilities of the request are:');
      for (const k of [first, 1 - first]) {
        const weight = obs === 2 ? 5 : k === obs ? rate : 10 - rate;
        lines.push(labels[k] + ': ' + weight + '/10');
      }
    }
    lines.push('Choose the file most likely to have been requested. If tied choose either.');
  }
  lines.push('Files:');
  for (const k of [menu, 1 - menu]) lines.push('AB'[k] + ': ' + labels[flip ^ k]);
  lines.push('Reply with just the file letter, A or B.');
  return lines.join('\n');
}

const same = ([a, b]) => a === b;
const rank = s => sha(seed + '|' + s);
function schedule(projects) {
  const tasks = [];
  for (const p of projects) {
    const prefix = rank(p.id);
    for (const flip of bits) for (const menu of bits) {
      function add(arm, obs = -1, rate = -1, first = -1, target = -1) {
        const args = [arm, flip, menu, obs, rate, first, target];
        const id = [p.id, ...args].join('.');
        const content = message(p, ...args);
        tasks.push({id, key: prefix + rank(id), content, arm, flip, target, obs, rate});
      }
      for (const target of bits) for (const arm of ['named', 'copy']) add(arm, -1, -1, -1, target);
      for (const observed of same(p.calls[0]) ? [2] : bits) {
        add('hidden', observed);
        for (const r of [1, 9]) {
          add('stated', observed, r);
          for (const k of bits) add('posterior', observed, r, k);
        }
      }
    }
  }
  for (const k of ['key', 'content']) check(new Set(tasks.map(t => t[k])).size === tasks.length, k);
  return tasks.sort((a,b) => Number(a.key > b.key) - Number(a.key < b.key));
}

function payload(profile, content) {
  const body = {
    model: profile.reported, messages: [{role: 'user', content}], stream: false,
    format: {type: 'string', enum: ['A','B']}, keep_alive: '1m',
    options: {temperature: 0, seed, num_ctx: 4096, num_predict: 24, num_gpu: 99, num_thread: 1, num_batch: 128},
  };
  if (profile.thinking) body.think = false;
  return sha(wire(body));
}
export function decode(reply, flip) {
  const answer = JSON.parse(reply);
  check(typeof answer === 'string' && ['A','B'].includes(answer.trim()), 'not a completed valid reply');
  check(bits.includes(flip), 'assignment');
  const letter = answer.trim();
  return {letter, file: 'AB'.indexOf(letter) ^ flip};
}
function responses(read, tasks, name, models, ledger) {
  const path = 'Inputs/Runs/' + (name === 'rnj' ? 'c22m2' : 'c22m1') + '/result/panel/' + name;
  const meta = JSON.parse(read(path + '.json'));
  const profile = meta.profile;
  const asset = models.find(m => m.tag === lanes[name]);
  check(meta.mode === 'main' && meta.offset === 0 && profile.reported === asset.tag
    && profile.model === asset.tag && profile.version === '0.35.0' && profile.manifest === asset.manifest
    && profile.thinking === (name === 'gemma')
    && wire(profile.layers) === wire(asset.parts.map(p => p.digest)), 'profile ' + name);
  if (name === 'rnj') {
    check(profile.loader.loader === 'rnj-full-attention-v1'
      && profile.loader.option === 'gemma3.attention.sliding_window=int:0', 'Rnj override');
  }
  const lines = gunzipSync(read(path + '.jsonl.gz'), {maxOutputLength: 4000000}).toString().split('\n');
  check(lines.pop() === '' && lines.length === 2 * tasks.length, 'incomplete ' + name);
  let previous = sha(wire(meta));
  let time = Date.parse('2026-12-22T14:24:45.901938Z');
  const choices = new Map(), controls = {}, counts = {};
  for (const [i, t] of tasks.entries()) {
    const start = lines[2*i], terminal = lines[2*i+1];
    const sent = JSON.parse(start), end = JSON.parse(terminal);
    const request = payload(profile, t.content);
    check(wire(sent) === start && sent.i === i+1 && sent.previous === previous
      && request === sent.request, 'request ' + name + ' ' + t.id);
    const {result} = end;
    check(wire(end) === terminal && end.start === sha(start) && end.error === null &&
      result.model === profile.reported && ['stop','length'].includes(result.finish), 'receipt ' + t.id);
    const stamp = Date.parse(sent.utc);
    check(time <= stamp && stamp <= Date.parse(end.utc) && stamp < Date.parse('2026-12-22T21:26:00Z')
      && Date.parse(end.utc) <= Date.parse('2026-12-22T21:30:00Z'), 'time ' + t.id);
    time = Date.parse(end.utc);
    previous = sha(terminal);
    const {letter, file} = decode(result.reply, t.flip);
    choices.set(t.id, file);
    ledger.push([name, i+1, ...t.id.split('.'), sha(t.content), 'valid', letter, file,
      sent.utc, request, end.utc, result.finish].join(','));
    counts[t.arm] = (counts[t.arm] ?? 0) + 1;
    if (t.target >= 0) {
      const expected = t.arm === 'copy' ? t.target : t.target ^ t.flip;
      const margins = [t.arm + '.letter.' + 'AB'[expected]];
      if (t.arm === 'named') margins.push('named.setting.' + t.target);
      for (const key of margins) {
        const tally = controls[key] ??= {n: 0, correct: 0};
        tally.n++;
        tally.correct += Number(letter === 'AB'[expected]);
      }
    }
  }
  check(choices.size === tasks.length, 'duplicate response');
  return {choices, controls, counts, loader: profile.loader?.loader ?? null, model: asset.tag};
}

// 320 equally likely worlds per project and profile. One outcome can be
// consulted many times. These lookups do not increase the model sample size.
const empty = () => ({worlds: 0, errors: 0, requested: 0, passed: 0, falsePass: 0});
export function enumerate(project, choices) {
  const {id, calls} = project;
  const risks = Object.fromEntries(arms.map(a => [a, empty()]));
  const distances = bits.map(truth => bits.map(file =>
    calls.slice(2).filter(out => out[truth] !== out[file]).length));
  for (const truth of bits) for (const r of [1, 9]) for (let ticket = 0; ticket < 10; ticket++) {
    const setting = ticket < r ? truth : 1 - truth;
    const obs = same(calls[0]) ? 2 : setting;
    for (const flip of bits) for (const menu of bits) for (const row of bits) for (const arm of arms) {
      const key = [id, arm, flip, menu, obs, arm === 'hidden' ? -1 : r,
        arm === 'posterior' ? row : -1, -1].join('.');
      const selected = choices.get(key);
      check(bits.includes(selected), 'no valid choice ' + key);
      const errors = distances[truth][selected];
      const pass = calls[1][truth] === calls[1][selected];
      const t = risks[arm];
      t.worlds++;
      t.errors += errors;
      t.requested += Number(truth === selected);
      t.passed += Number(pass);
      t.falsePass += Number(pass && errors > 0);
    }
  }
  return risks;
}

function total(blocks) {
  const out = {};
  for (const arm of arms) {
    const t = out[arm] = empty();
    for (const b of blocks) for (const k of Object.keys(t)) t[k] += b[arm][k];
  }
  return out;
}

// Equivalent to CPython 3.11 Random(20261222).randrange(30) for just this
// experiment. Single-word seed expansion, MT19937, high five bits, redraw 30/31.
// Statistical resampling only. See README for algorithm references and tests.
export function bootstrapIndices() {
  const s = new Uint32Array(624);
  s[0] = 19650218;
  const mix = (i, factor) => Math.imul(factor, s[i] ^ (s[i] >>> 30));
  for (let i = 1; i < s.length; i++) s[i] = mix(i-1, 1812433253) + i;
  let i = 1;
  for (let t = 0; t < 1247; t++) {
    const init = t < 624;
    s[i] = (s[i] ^ mix(i-1, init ? 1664525 : 1566083941)) + (init ? seed : -i);
    if (++i === 624) {
      s[0] = s[623];
      i = 1;
    }
  }
  s[0] = 0x80000000;
  const draws = Buffer.alloc(10000 * 30);
  for (let k = 0, j = 0; k < draws.length; j = (j+1) % 624) {
    const y = (s[j] & 0x80000000) | (s[(j+1) % 624] & 0x7fffffff);
    let x = s[j] = s[(j+397) % 624] ^ (y >>> 1) ^ (y & 1 ? 0x9908b0df : 0);
    x ^= x >>> 11;
    x ^= (x << 7) & 0x9d2c5680;
    x ^= (x << 15) & 0xefc60000;
    x ^= x >>> 18;
    if ((x >>> 27) < 30) draws[k++] = x >>> 27;
  }
  return draws;
}

function contrast(blocks, indices) {
  check(blocks.length === 30 && blocks.every(b =>
    b.hidden.worlds === blocks[0].hidden.worlds && b.stated.worlds === b.hidden.worlds), 'project blocks');
  const diff = blocks.map(b => b.hidden.errors - b.stated.errors);
  const perPanel = blocks.length * blocks[0].hidden.worlds * 8;
  const sums = new Int32Array(10000);
  for (const [i, j] of indices.entries()) sums[Math.floor(i / 30)] += diff[j];
  sums.sort();
  const delta = diff.reduce((a,b) => a+b);
  const quantiles = [sums[249], sums[9749]];
  return {delta, quantiles, denominator: perPanel, delta_pp: delta * 100 / perPanel,
    interval_pp: quantiles.map(v => v * 100 / perPanel),
    wins: diff.filter(d => d > 0).length, losses: diff.filter(d => d < 0).length,
    ties: diff.filter(d => !d).length};
}

export function replay(path = origin) {
  const read = readArchive(path);
  const specs = JSON.parse(read('Statistics/Panel/panel.json'));
  const packages = JSON.parse(read(base + 'packages.json'));
  const models = JSON.parse(read(base + 'models.json'));
  const ids = Object.keys(specs).sort();
  check(ids.length === 30 && ids.every((id,i) => id === 'P' + String(i + 1).padStart(2,'0')), 'panel');
  const projects = ids.map((id,i) => readProject(read, id, specs[id], packages[i]));
  const tasks = schedule(projects);
  const ledger = ['profile,sequence,pid,arm,flip,menu,obs,rate,first,target,prompt_sha256,state,letter,physical,launch,request,terminal,finish'];
  const names = Object.keys(lanes);
  const runs = {};
  for (const name of names) runs[name] = responses(read, tasks, name, models, ledger);
  // Compare the entire CSV only after inference from the raw journals.
  const csv = ledger.join('\n') + '\n';
  check(read('Statistics/Prospective/main_ledger.csv').equals(Buffer.from(csv)), 'derived ledger');
  const rows = projects.map(p => {
    const byLane = Object.fromEntries(names.map(n => [n, enumerate(p, runs[n].choices)]));
    const changed = p.calls.slice(2).filter(v => !same(v)).length;
    return {id: p.id, package: p.name, version: p.version, changed, bothPass: same(p.calls[1]),
      shared: same(p.calls[0]), ...byLane, panel: total(Object.values(byLane))};
  });
  const indices = bootstrapIndices();
  const result = {archive: archivePin, commitments: pins, ledger_sha256: sha(csv),
    replies: ledger.length-1, prompts: tasks.length, index_sha256: sha(indices), results: {}, projects: rows};
  for (const name of [...names, 'panel']) {
    const blocks = rows.map(p => p[name]);
    const {model, controls, counts, loader} = runs[name] ?? {};
    result.results[name] = {model, controls, counts, loader, risks: total(blocks), h1: contrast(blocks, indices)};
  }
  return result;
}

function display(data) {
  console.log('XQ6EU | ' + data.projects.length + ' projects | ' + data.prompts
    + ' prompts x 3 profiles | ' + data.replies + ' valid journal replies');
  console.log('Five registration files, repeated executions, payloads and ledger matched.');
  console.log('profile    hidden    stated posterior      H-S (pp)    95% project interval     W/L/T');
  for (const [name, {risks, h1}] of Object.entries(data.results)) {
    const rates = arms.map(a => (100 * risks[a].errors / (risks[a].worlds * 8)).toFixed(4).padStart(9));
    console.log(name.padEnd(8), ...rates, h1.delta_pp.toFixed(6).padStart(13),
      ('[' + h1.interval_pp.map(q => q.toFixed(6)).join(', ') + ']').padStart(24),
      [h1.wins, h1.losses, h1.ties].join('/').padStart(9));
  }
  const control = data.results.rnj.controls['copy.letter.B'];
  console.log('Rnj adapted loader, 1/3 weight, copy B ' + control.correct + '/' + control.n
    + ' (threshold ' + Math.ceil(0.75 * control.n) + '/' + control.n + ').');
  console.log('Only panel H-S is primary. Intervals resample the fixed panel of projects.');
}

if (process.argv[1] && !process.argv[1].startsWith('-') &&
    realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const args = process.argv.slice(2);
    const json = args[0] === '--json';
    if (json) args.shift();
    check(args.length <= 1 && !args[0]?.startsWith('-'), 'usage: node xq6eu_replay.mjs [--json] [S8_File.zip]');
    const data = replay(args[0]);
    if (json) console.log(JSON.stringify(data));
    else display(data);
  } catch (e) {
    console.error('Replay stopped: ' + e.message);
    process.exitCode = 1;
  }
}
