// Exercise only these fixed adapters on a trusted installation. No candidate evaluator.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync as read } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { isDeepStrictEqual as same } from "node:util";

assert.equal(process.argv.length, 3, "node measure.mjs <directory with pinned install>");
const root = resolve(process.argv[2]);
const here = fileURLToPath(new URL(".", import.meta.url));
const bank = resolve(here, "../cases/js");
const data = (folder, name) => JSON.parse(read(resolve(folder, name)));
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
const reference = data(bank, "receipt.json");
const lock = data(bank, "package-lock.json").packages;
for (const f of ["package.json", "package-lock.json", "cases.json"]) {
  const bytes = read(resolve(bank, f));
  assert.equal(hash(bytes), reference.sha256[f]);
  if (f !== "cases.json") assert.deepEqual(read(resolve(root, f)), bytes);
}
for (const [path, pin] of Object.entries(lock)) {
  if (!path) continue;
  assert.match(path, /^node_modules\//);
  assert.equal(path.split("/").includes(".."), false);
  const pkg = data(root, path+"/package.json");
  assert.equal(pkg.version, pin.version);
  if (Object.hasOwn(lock[""].dependencies, pkg.name)) {
    assert.equal(pkg.version, lock[""].dependencies[pkg.name]);
    assert.equal(pkg.license, reference.dependencies[pkg.name].license);
  }
}
const require = createRequire(resolve(root, "package.json"));
const papa = require("papaparse");
const prettier = require("prettier");
const yaml = require("js-yaml");
const Markdown = require("markdown-it");
const qs = require("qs");
const parse = require("yargs-parser");
const semver = require("semver");

// r is the required setting, 0 or 1 in cases.json. Drift overrides the sibling option.
// No drift means that the sibling option is absent, as in the published reference.
const version = (x, options) => semver.coerce(x, options)?.version ?? null;
const overrides = (flag, entry) => flag ? entry : {};
async function execute(id, x, r, drift) {
  const a = r === 0;
  const sibling = entry => overrides(drift, entry);
  switch (id) {
    case "C08": return papa.parse(x, {delimiter:",", dynamicTyping:a, ...sibling({comments:"#"})}).data;
    case "C09": return papa.parse(x, {delimiter:",", comments:a ? "#" : false, ...sibling({dynamicTyping:true})}).data;
    case "C11": return prettier.format(x, {parser:"babel", semi:a, ...sibling({bracketSpacing:false})});
    case "C12": return prettier.format(x, {parser:"babel", bracketSpacing:a, ...sibling({semi:false})});
    case "C15": return yaml.dump(Object.fromEntries(x), {sortKeys:a, ...sibling({lineWidth:18})});
    case "C16": return yaml.dump(x, {lineWidth:a ? 18 : -1, ...sibling({sortKeys:true})});
    case "C19": return new Markdown({breaks:a, ...sibling({linkify:true})}).render(x);
    case "C20": return new Markdown({linkify:a, ...sibling({breaks:true})}).render(x);
    case "C23": return qs.stringify(x, {arrayFormat:a ? "repeat" : "indices", ...sibling({allowDots:true})});
    case "C24": return qs.stringify(x, {allowDots:a, ...sibling({arrayFormat:"repeat"})});
    case "C27": return parse(x, {configuration:{"camel-case-expansion":a, ...sibling({"dot-notation":false})}});
    case "C28": return parse(x, {configuration:{"dot-notation":a, ...sibling({"camel-case-expansion":false})}});
    case "C31": return version(x, {rtl:a, ...sibling({includePrerelease:true})});
    case "C32": return version(x, {includePrerelease:a, ...sibling({rtl:true})});
    default: throw new Error(id);
  }
}

const probes = data(here, "probes.json");
const extra = Object.fromEntries(Object.entries(probes).flatMap(
  ([ids,x]) => ids.split(",").map(id => [id,x])
));
const listing = data(bank, "cases.json").filter(c => Object.hasOwn(extra, c.id));
assert.equal(listing.length,14);
const records = {};
for (const {id,examples} of listing) {
  assert.equal(examples.length,8);
  assert.ok(!examples.some(e => same(e.input,extra[id])));
  const inputs = [...examples.map(e => e.input),extra[id]];
  // Six pairs share the same input shape. YAML uses a scalar and a pair list.
  if (!["C15","C16"].includes(id)) {
    const peer = Object.keys(probes).find(ids=>ids.split(",").includes(id)).split(",").find(k=>k!==id);
    for (const e of listing.find(item=>item.id===peer).examples) {
      assert.ok(!inputs.some(v=>same(v,e.input)));
      inputs.push(e.input);
    }
  }
  const cells = records[id] = [];
  for (let pass = 0; pass < 2; pass++) {
    const indices = inputs.map((_,i)=>i);
    for (const i of pass ? indices.reverse() : indices) {
      const values = [];
      for (const drift of [false,true]) for (const side of [0,1]) {
        const x = structuredClone(inputs[i]);
        values.push(await execute(id,x,side,drift));
        assert.deepEqual(x, inputs[i]);
      }
      if (i < 8) assert.deepEqual(values.slice(0,2),examples[i].outputs,id);
      if (!pass) cells.push(values);
      else assert.deepEqual(cells[i],values,id);
    }
  }
}
const phrases = listing.find(c=>c.id==="C16").examples.map(e=>e.input);
assert.equal(extra.C16.length,81);
phrases.push(extra.C16);
const widths = {};
for (const lineWidth of [-1,...Array.from({length:80},(_,i)=>i+1)]) {
  const outputs = phrases.map(phrase => yaml.dump(phrase,{lineWidth}));
  assert.deepEqual(outputs,phrases.slice().reverse().map(s=>yaml.dump(s,{lineWidth})).reverse());
  widths[lineWidth] = hash(JSON.stringify(outputs));
}
const inputs = ["probes.json","measure.mjs","../cases/js/cases.json","../cases/js/package.json","../cases/js/package-lock.json"];
const pins = Object.fromEntries(inputs.map(f=>[f,hash(read(resolve(here,f)))]));
process.stdout.write(JSON.stringify({node:process.version,pins,records,widths},null,2)+"\n");
