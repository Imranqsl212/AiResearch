# Astra JavaScript compatibility cases

C07–C34 are 28 newly authored adapter pairs across seven upstream lineages, four per library. They are development candidates. They provide no evidence about repairs to upstream projects or performance of any model. Construction used registry entries, API documentation and pinned packages, without consulting model replies.

## Data and entry point

In `cases.json`, the indices 0 and 1 align `contracts`, `files` and each example's `outputs` with registry contracts A and B. Each file is a complete UTF-8 Node ES module. Save one as an `.mjs` file under the isolated npm installation and call `await transform(x)` via its named export. Give it one JSON value. Match returned values by type and structure, preserving array order, whitespace and final newlines. Object member order does not affect equality.

Only example 0 is diagnostic. The other seven are for scoring, with at least four distinguishing inputs and at least one common result per pair. Both modes, both labels and all examples are present in this development file. Keep undisplayed examples and the target file out of prompts. These examples are not secret once the file is shared.

## Replay

Recorded with Node v26.10.0 and npm 11.19.1. From this directory run the following commands. The install downloads public packages. Verification uses local files and needs no network.

```sh
work="$(mktemp -d)"
cp package.json package-lock.json "$work/"
(cd "$work" && npm ci --ignore-scripts --no-audit --no-fund --cache .npm-cache)
node verify.mjs "$work" > "$work/replay.json"
cmp receipt.json "$work/replay.json"
```

For a separate clean install with a populated npm cache, replace the install command with `(cd "$work" && npm ci --ignore-scripts --no-audit --no-fund --offline --cache "$cache")`, setting `cache` to the absolute cache directory beforehand. The initial lock used `npm install --ignore-scripts --no-audit --no-fund --cache .npm-cache --registry https://registry.npmjs.org --fetch-retries=0` in a clean directory containing only the manifest. The recorded Node version is part of the byte comparison.

`verify.mjs` checks installed versions, direct license labels, pinned public tarballs and integrity fields. It matches the editable files against `adapters.mjs` and executes only the trusted reference modules. Never use this process to evaluate untrusted submissions. It compares 448 input-mode combinations, checks for input mutation and repeats all combinations in reverse example order. On the hidden subset, it also rejects the other mode and the constant diagnostic output for each of the 56 targets. `receipt.json` includes file hashes and per-case separation counts.

## Expected values and limits

The expected values were written by hand before replay, without a library-output generation step. `checks.mjs` adds per-case consistency tests using only built-ins, including reconstruction of CSV header rows, YAML unfolding, query encoding, option aliases and version tuples. These are partial checks on the finite examples. The published expectations have not received independent human adjudication.

Initial replay exposed two incorrect assumptions. A single overlong word can cause a [folded YAML scalar](https://raw.githubusercontent.com/nodeca/js-yaml/4.1.0/lib/dumper.js) even without an internal break. [Markdown typography](https://raw.githubusercontent.com/markdown-it/markdown-it/14.1.0/lib/rules_core/replacements.mjs) can turn two periods into an ellipsis. Those exploratory probes were excluded and replaced with a 17-character phrase and a single sentence-ending period, respectively. The final fixtures therefore test narrower behavior.

The formats and inputs are deliberately bounded. CSV uses commas and returns only data rows. Prettier uses Babel, with print width 20 in C14. C15 takes ordered pairs so key order survives JSON transport. C16 uses width 18 or unlimited. C17 builds a sequence containing two references to the input because JSON cannot convey shared identity. Markdown is rendered locally. Query examples use dense arrays and ordered fields. CLI input is a token array, with camel-case expansion disabled in both C30 files. Version coercion returns the normalized version string without build metadata or returns null.

## Provenance

The `source` fields retain the registry documentation URLs. Papa Parse and Prettier use live documentation, and the registry links to the yargs-parser main branch. The package pins govern execution. The license links below point to the corresponding release manifests. The lock records the transitive dependency graph. No dependency implementation is bundled here.

| IDs | API | npm package and version | License |
| --- | --- | --- | --- |
| C07–C10 | [Papa Parse](https://www.papaparse.com/docs) | papaparse 5.4.1 | [MIT](https://raw.githubusercontent.com/mholt/PapaParse/5.4.1/package.json) |
| C11–C14 | [Prettier](https://raw.githubusercontent.com/prettier/prettier/3.5.3/docs/options.md) | prettier 3.5.3 | [MIT](https://raw.githubusercontent.com/prettier/prettier/3.5.3/package.json) |
| C15–C18 | [js-yaml](https://raw.githubusercontent.com/nodeca/js-yaml/4.1.0/README.md) | js-yaml 4.1.0 | [MIT](https://raw.githubusercontent.com/nodeca/js-yaml/4.1.0/package.json) |
| C19–C22 | [markdown-it](https://raw.githubusercontent.com/markdown-it/markdown-it/14.1.0/README.md) | markdown-it 14.1.0 | [MIT](https://raw.githubusercontent.com/markdown-it/markdown-it/14.1.0/package.json) |
| C23–C26 | [qs](https://raw.githubusercontent.com/ljharb/qs/v6.14.0/README.md) | qs 6.14.0 | [BSD-3-Clause](https://raw.githubusercontent.com/ljharb/qs/v6.14.0/package.json) |
| C27–C30 | [yargs-parser](https://raw.githubusercontent.com/yargs/yargs-parser/yargs-parser-v22.0.0/README.md) | yargs-parser 22.0.0 | [ISC](https://raw.githubusercontent.com/yargs/yargs-parser/yargs-parser-v22.0.0/package.json) |
| C31–C34 | [node-semver](https://raw.githubusercontent.com/npm/node-semver/v7.7.2/README.md) | semver 7.7.2 | [ISC](https://raw.githubusercontent.com/npm/node-semver/v7.7.2/package.json) |
