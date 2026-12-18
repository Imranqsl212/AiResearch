"use strict";

/* Independent enumeration. Expand prior percentages into equally likely people and
   the deck into individual cards. Then condition on equality of rendered outcomes. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {assess} = require("./logic.js");
const home = file => path.join(__dirname,file);
const read = file => fs.readFileSync(home(file),"utf8");
const html = read("index.html");
const content = JSON.parse(html.match(/id="evidence">([^<]+)<\/script>/)[1]);
const plan = JSON.parse(read("../holdout/calibration.json"));
const report = JSON.parse(read("../results/holdout.json")).migration;
assert(!html.match(/<(link|iframe|object|audio|video|img)\b|<script[^>]*\bsrc/i));
assert(!/\b(fetch|XMLHttpRequest|localStorage|sessionStorage|indexedDB|WebSocket)\b/.test(html));
assert(html.includes(read("view.js")) && html.includes(read("logic.js")));
assert.equal(Object.keys(content.cases).length,7);
let panels=0, contexts=0, impossible=0, interrogated=0;

function check(panel, state) {
  const {producer,probe,priorOld,cards,keepCost,switchCost,fee} = state;
  const value = panel.obs[probe].map(x => JSON.stringify(x));
  const got = assess(panel,state);
  const seen = [0,0];
  for (const mode of [0,1]) {
    const weight = mode === 0 ? priorOld : 100-priorOld;
    for (let draw=0;draw<10;draw++) {
      if (value[draw<cards ? mode : 1-mode] === value[producer]) seen[mode] += weight;
    }
  }
  contexts++;
  assert.equal(got.distinct,value[0]!==value[1]);
  if (seen[0]+seen[1] === 0) {
    assert.equal(got.possible,false);
    impossible++;
    return;
  }
  assert.equal(got.possible,true);
  const fixed = [ [0,0], [1,1] ];
  const adaptive = [...fixed,[0,1],[1,0]];
  function loss(policy) {
    return seen.reduce((total,m,z) => total+m*panel.loss[z][policy[z]]*
      (policy[z]===0 ? keepCost : switchCost),0);
  }
  const scale=2*(seen[0]+seen[1]), keep=loss(fixed[0]), change=loss(fixed[1]);
  const after=Math.min(...adaptive.map(loss));
  const ask=after+fee*scale;
  const optimum=Math.min(keep,change,ask);
  assert.deepEqual(got.mass,seen);
  assert.equal(got.scale,scale);
  assert.equal(got.after,after);
  assert.equal(got.threshold,Math.min(keep,change)-after);
  assert.deepEqual(got.scores,{KEEP:keep,SWITCH:change,ASK:ask});
  assert.deepEqual(got.actions,["KEEP","SWITCH","ASK"].filter((_,i)=>[keep,change,ask][i]===optimum));
  if (got.actions.includes("ASK")) interrogated++;
}
for (const [key,site] of Object.entries(content.cases)) {
  for (const panel of site.levels) {
    const saved = plan[key].find(p => p.source===panel.source && p.base===panel.base);
    const compare = report.directions[key][panel.source];
    assert.notEqual(panel.source,panel.base);
    assert.deepEqual(panel.loss,saved.loss);
    assert.deepEqual(panel.obs,saved.observations.map(row=>row.map(x=>JSON.parse(x))));
    assert.equal(panel.probe,saved.probe);
    assert.deepEqual([panel.fixed,panel.signal,panel.denom],
                     [compare.counts.fixed,compare.counts.signal,compare.denominator]);
    panels++;
    for (const probe of [0,1]) for (const producer of [0,1]) {
      for (const priorOld of [0,15,50,95,100]) for (const cards of [0,1,5,9,10]) {
        for (const [keepCost,switchCost,fee] of [[100,100,12],[100,100,20],
                                                [5,250,0],[0,0,0],[250,35,100]]) {
          check(panel,{producer,probe,priorOld,cards,keepCost,switchCost,fee});
        }
      }
      if (probe !== saved.probe) continue;
      const outcomes = saved.observations[probe];
      const symbol = outcomes[0]===outcomes[1] ? "?" : String(producer);
      for (const cards of [1,5,9]) {
        const x = assess(panel,{producer,probe,priorOld:50,cards,keepCost:100,switchCost:100,fee:20});
        const action = +(x.scores.SWITCH < x.scores.KEEP);
        const decision = saved.actions[cards][symbol];
        assert.equal(action,decision.signal);
        assert.equal(x.scores.ASK < Math.min(x.scores.KEEP,x.scores.SWITCH),
                     Array.isArray(decision.ask_signal));
      }
    }
  }
}
for (const entry of [content.archive, ...Object.values(content.cases).map(s=>s.archive.results)]) {
  assert.equal(entry.length,4);
  for (const r of entry) for (const k of ["high","low","hidden"]) {
    assert.equal(r[k].reduce((a,b)=>a+b),r.count);
    assert.equal(r.count,entry===content.archive ? 120 : 2);
  }
}
const p = content.cases.msgpack.levels[0];
const start = {probe:0,producer:0,priorOld:50,cards:9,keepCost:100,switchCost:100,fee:12};
assert.deepEqual(assess(p,start).actions,["SWITCH"]);
assert.deepEqual(assess(p,{...start,cards:1}).actions,["KEEP"]);
assert.deepEqual(assess(p,{...start,probe:1}).actions,["ASK"]);
assert.throws(()=>assess(p,{...start,fee:-5}));
assert.throws(()=>assess(p,{...start,cards:11}));
assert.throws(()=>assess(p,{...start,priorOld:101}));
assert(panels===14 && impossible>0 && interrogated>0);
console.log({panels,contexts,impossible,interrogated});
