// Replay only the authored adapters. This is not a runner for submitted code.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { isDeepStrictEqual as same } from 'node:util';
import { adapters } from './adapters.mjs';
import { checkPair } from './checks.mjs';

assert.equal(process.argv.length, 3, 'Usage: node verify.mjs <isolated npm install directory>');
const root = resolve(process.argv[2]);
const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const cases = JSON.parse(read('cases.json'));
const manifest = JSON.parse(read('package.json'));
const lock = JSON.parse(read('package-lock.json')).packages;
const sources = ['adapters.mjs', 'checks.mjs', 'verify.mjs', 'cases.json', 'package.json', 'package-lock.json'];
const report = {
  node: process.version,
  sha256: Object.fromEntries(sources.map(f => [f, createHash('sha256').update(read(f)).digest('hex')])),
  dependencies: {},
  cases: cases.length,
  diagnostics: 0, hidden: 0, hiddenSeparating: 0, hiddenInvariant: 0,
  comparisons: 0, reversedRepeatChecks: 0, rejectedOtherMode: 0, rejectedDiagnosticConstant: 0,
  hiddenSeparatingByCase: {},
};

for (const file of ['package.json', 'package-lock.json']) {
  assert.equal(readFileSync(join(root, file), 'utf8'), read(file), file);
}
assert.deepEqual(manifest.dependencies, lock[''].dependencies);
assert.equal(Object.keys(manifest.dependencies).length, 7);
for (const [path, entry] of Object.entries(lock)) {
  if (!path) continue;
  assert(entry.resolved.startsWith('https://registry.npmjs.org/') && entry.integrity.startsWith('sha512-'));
  const installed = JSON.parse(readFileSync(join(root, path, 'package.json')));
  assert.equal(installed.version, entry.version, path);
  if (Object.hasOwn(manifest.dependencies, installed.name)) {
    assert.equal(manifest.dependencies[installed.name], installed.version);
    assert.equal(entry.license, installed.license);
    report.dependencies[installed.name] = { version: installed.version, license: installed.license };
  }
}

assert.equal(cases.length, 28);
assert.equal(cases.length, adapters.length);
const temp = mkdtempSync(join(root, 'replay-'));
try {
  for (const [i, item] of cases.entries()) {
    const { id, project, pkg, files } = adapters[i];
    const { contracts, examples } = item;
    const { version, license } = report.dependencies[pkg];
    assert.equal(id, 'C' + String(i + 7).padStart(2, '0'));
    assert.deepEqual([item.id, item.project, item.version, item.language, item.license],
      [id, project, version, 'JS', license], id);
    assert.equal(new URL(item.source).protocol, 'https:');
    assert.equal(contracts.length, 2);
    assert(contracts.every(s => typeof s === 'string' && s.trim()) && contracts[0] !== contracts[1]);
    assert.deepEqual(item.files, files, id);
    assert.equal(examples.length, 8);
    for (const [j, ex] of examples.entries()) {
      assert(Object.hasOwn(ex, 'input') && Array.isArray(ex.outputs) && ex.outputs.length === 2, id);
      assert(!examples.slice(0, j).some(prev => same(ex.input, prev.input)), id);
      checkPair(id, ex);
    }
    const [diagnostic, ...hidden] = examples;
    assert(!same(...diagnostic.outputs), id);
    const separates = hidden.filter(ex => !same(...ex.outputs)).length;
    assert(separates >= 4 && separates < hidden.length, id);
    report.diagnostics++;
    report.hidden += hidden.length;
    report.hiddenSeparating += separates;
    report.hiddenInvariant += hidden.length - separates;
    report.hiddenSeparatingByCase[id] = separates;

    for (const [mode, source] of files.entries()) {
      const path = join(temp, id + '-' + mode + '.mjs');
      writeFileSync(path, source, { flag: 'wx' });
      const { transform } = await import(pathToFileURL(path).href);
      const run = async ({ input, outputs }) => {
        const copy = structuredClone(input);
        const actual = await transform(copy);
        assert.deepEqual(copy, input, id + ' mutated its input');
        assert.deepEqual(actual, outputs[mode], id + ' mode ' + mode + ' on ' + JSON.stringify(input));
        return actual;
      };
      const results = [];
      for (const ex of examples) {
        results.push(await run(ex));
        report.comparisons++;
      }
      for (const ex of [...examples].reverse()) {
        await run(ex);
        report.reversedRepeatChecks++;
      }

      // A result from the other mode and a constant diagnostic answer must both fail on hidden data.
      const accepts = (predictions, goal) => hidden.every((ex, j) => same(predictions[j], ex.outputs[goal]));
      assert(accepts(results.slice(1), mode), id);
      assert(!accepts(results.slice(1), 1 - mode), id);
      report.rejectedOtherMode++;
      assert(!accepts(hidden.map(() => results[0]), mode), id);
      report.rejectedDiagnosticConstant++;
    }
  }
} finally {
  rmSync(temp, { recursive: true, force: true });
}
console.log(JSON.stringify(report, null, 2));
