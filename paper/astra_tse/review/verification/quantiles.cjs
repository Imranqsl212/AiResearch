// Check the two empirical percentiles at each of 66 endpoints with integer arithmetic.
// Also runnable under Node.js using only built-in modules.
"use strict";

function quantiles(csv, saved) {
  function check(ok, why) {
    if (!ok) throw new Error(why);
  }
  function gcd(a, b) {
    while (b) [a, b] = [b, a % b];
    return Math.abs(a);
  }
  function sum(values) {
    return values.reduce((a, b) => a + b, 0);
  }
  function fraction(num, den) {
    const d = gcd(num, den);
    return den === d ? String(num / d) : (num / d) + "/" + (den / d);
  }
  function percentage(num, den) {
    // Round 100 times the fraction to four places. Break exact ties toward even.
    const value = Math.abs(num) * 1_000_000;
    const q = Math.floor(value / den);
    const rem = value - q * den;
    return Math.sign(num) * (q + Number(2 * rem > den || (2 * rem === den && q % 2))) / 10000;
  }

  // An observation a/b is below u/v just when a*v - b*u is negative.
  // Test the same inequality on the sum of a sample of positive-denominator groups.
  // P counts the projected scores for one draw, shifted so the smallest index is 0.
  // For Q = P^n use P Q' = n P' Q to compute only the terms up to score zero.
  function mass(points, u, v) {
    const n = points.length;
    const raw = points.map(([a,b]) => a * v - b * u);
    const scale = raw.reduce(gcd, 0) || 1;
    const s = raw.map(z => z / scale);
    const first = Math.min(...s);
    const end = -first * n;
    check(end >= 0 && Math.max(...s) >= 0 && end <= 200000, "outside panel support");
    const weights = new Map();
    for (const z of s) weights.set(z - first, (weights.get(z - first) || 0) + 1);
    const p0 = BigInt(weights.get(0));
    weights.delete(0);
    const q = [p0 ** BigInt(n)];
    let upto = q[0];
    for (let k = 1; k <= end; ++k) {
      let a = 0n;
      for (const [i, count] of weights) {
        if (i <= k) a += BigInt(((n + 1) * i - k) * count) * q[k - i];
      }
      const b = BigInt(k) * p0;
      check(a >= 0n && a % b === 0n, "non-integral coefficient");
      q.push(a / b);
      upto += q[k];
    }
    return [upto - q[end], upto];
  }

  // Check the coefficient recurrence against direct enumeration, with ties
  // and a varying denominator. This example gives 27 ordered samples.
  const trial = [[-1, 2], [0, 1], [1, 3]];
  for (const [u,v] of [[0,1],[-1,2],[1,3],[-1,5],[1,9]]) {
    let lt = 0n, le = 0n;
    for (const x of trial) for (const y of trial) for (const z of trial) {
      const d = v * (x[0] + y[0] + z[0]) - u * (x[1] + y[1] + z[1]);
      if (d < 0) lt++;
      if (d <= 0) le++;
    }
    const [l,r] = mass(trial,u,v);
    check(l === lt && r === le, "three-group example");
  }

  // This export uses a rectangular CSV of plain fields with no quoted commas.
  check(!csv.includes('"'), "unexpected quoted field");
  const [head,...lines] = csv.trimEnd().split(/\r?\n/).map(s => s.split(","));
  const panels = new Map();
  const owners = new Map();
  for (const line of lines) {
    check(line.length === head.length, "field count");
    const row = Object.fromEntries(head.map((field,i) => [field,line[i]]));
    const {series, task, namespace, case:id} = row;
    if (series === "release_c") continue;
    if (!owners.has(id)) owners.set(id,namespace);
    check(owners.get(id) === namespace, "namespace");
    if (!panels.has(series)) panels.set(series,new Map());
    const roster = panels.get(series);
    if (!roster.has(id)) roster.set(id,{});
    check(["direct","evidence"].includes(task) && !roster.get(id)[task], "task");
    roster.get(id)[task] = row;
  }
  check(panels.size === 6 && owners.size === 60 && new Set(owners.values()).size === 54, "panel");
  const ids = [...owners.keys()];
  const metrics = new Map();
  for (const [series,roster] of panels) {
    for (const [label,field,base] of [["prompt","hits",4],["pair","both",2],["installation","passed",1]]) {
      metrics.set(series + "_" + label, [base,ids.map(id => {
        const r = roster.get(id);
        return r.direct[field] - r.evidence[field];
      })]);
    }
  }
  const primary = id => panels.get("pickrelease_t").get(id);
  metrics.set("pickrelease_t_identical",[2,ids.map(id => +primary(id).evidence.exact)]);
  metrics.set("pickrelease_t_gain",[40,ids.map(id => {
    const row = primary(id).evidence;
    return row.raw_repair - row.masked_repair + (row.raw_preserve - row.masked_preserve);
  })]);
  for (const [term,series] of [["strict","release_t"],["recovered","release_t_read"]]) {
    metrics.set("letter_vs_" + term,[1,ids.map(id =>
      primary(id).direct.passed - panels.get(series).get(id).direct.passed)]);
  }

  let laws = 0, tails = 0;
  check(Object.keys(saved).length === metrics.size, "number of contrasts");
  for (const [key,[base,values]] of metrics) {
    check(Object.keys(saved[key]).length === 3 && values.every(Number.isSafeInteger),key);
    for (const scheme of ["project","namespace","equal_namespace"]) {
      const buckets = new Map();
      ids.forEach((id,i) => {
        const group = scheme === "project" ? id : owners.get(id);
        if (!buckets.has(group)) buckets.set(group,[]);
        buckets.get(group).push(values[i]);
      });
      const obs = [...buckets.values()].map(xs => {
        const scale = scheme === "equal_namespace" ? 10 / xs.length : 1;
        check(Number.isInteger(scale),"cluster size");
        return [sum(xs) * scale,base * xs.length * scale];
      });
      const data = saved[key][scheme];
      const n = obs.length, total = BigInt(n) ** BigInt(n);
      check(data.groups === n && BigInt(data.ordered_draws) === total,"sample size");
      const center = [0,1].map(i => sum(obs.map(ab => ab[i])));
      check(fraction(...center) === data.fractions[0] && percentage(...center) === data.estimate,key);
      for (const idx of [0,1]) {
        const [u,v=1] = data.fractions[idx + 1].split("/").map(Number);
        check(v > 0 && fraction(u,v) === data.fractions[idx + 1], "rational form");
        check(percentage(u,v) === data.percentiles[idx],"printed limit");
        const [lt,le] = mass(obs,u,v);
        const rank = idx ? 39n : 1n;
        check(40n * lt < rank * total && rank * total <= 40n * le,key + " percentile");
        const [l,r] = data.bracket_counts[idx];
        check(lt === BigInt(l) && le === BigInt(r),key + " mass");
        ++tails;
      }
      ++laws;
    }
  }
  check(laws === 66 && tails === 132,"coverage");
  return {contrasts:metrics.size,centers:laws,limits:tails,counts:tails*2};
}

if (typeof module !== "undefined" && require.main === module) {
  const {readFileSync} = require("node:fs");
  const {join} = require("node:path");
  const read = name => readFileSync(join(__dirname,"../../results",name),"utf8");
  console.log(quantiles(read("projects.csv"),JSON.parse(read("finite.json"))));
}
