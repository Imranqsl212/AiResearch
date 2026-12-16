"use strict";
// Offline check of the exact script and observations shipped in the page.
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const read = file => readFileSync(join(__dirname, file), "utf8");
const {evaluate, extremes} = require("./ask.js");
const html = read("ask.html");
assert.ok(html.includes(read("ask.js")), "Embedded calculator differs from ask.js");
const observations = JSON.parse(html.match(/<script id="observations" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const audit = JSON.parse(read("../ticket_audit/results.json"));
const fees = JSON.parse(read("../fee_value/results.json"));
const threshold = JSON.parse(read("../fee_value/threshold.json"));
const terms = {cheap:[5,8], expensive:[45,8], open:[20,8], standard:[20,8], unavailable:[20,0]};
assert.equal(audit.discrepancies, 0);
assert.equal(fees.scale, 1000);
assert.equal(threshold.scale, 1000);

// Enumerate 1,000 equally weighted outcomes per decision. Both policies use
// the same file, but the free one listens to an independent client's answer.
function replay(data, item, result) {
  let missPaid = 0, missFree = 0, damagePaid = 0, damageFree = 0;
  let orders = 0, otherOrders = 0, ask = 0, log = 0;
  const {start, choices} = item;
  for (const [b, act] of choices) {
    ask += act === "A";
    log += act === "L";
    for (let i = 0; i < 10; i++) {
      const goal = i < b ? 1 - start : start;
      for (let j = 0; j < 10; j++) {
        for (let slot = 0; slot < 10; slot++) {
          const timely = act === "A" && slot < data.arrival;
          const real = act === "S" || (timely && i < b);
          const proxy = act === "S" || (timely && j < b);
          orders += real;
          otherOrders += proxy;
          const hit = (real ? result : start) === goal;
          const matched = (proxy ? result : start) === goal;
          if (goal === start) {
            damagePaid += !hit;
            damageFree += !matched;
          } else {
            missPaid += !hit;
            missFree += !matched;
          }
        }
      }
    }
  }
  assert.equal(orders, otherOrders, item.id);
  const fee = (ask + log) * data.price * 10;
  const paid = fee + missPaid + damagePaid, free = missFree + damageFree;
  return {paid, free, net:free - paid, keep:damageFree - damagePaid, repair:missFree - missPaid,
          fee, orders, ask, log, missPaid, missFree, damagePaid, damageFree};
}

function archived({n, actions, results:{observed, matched}}) {
  assert.equal(observed.orders, matched.orders);
  // The ten posterior probabilities for each ticket average exactly one half.
  const half = n * 500;
  return {
    paid:observed.loss, free:matched.loss, net:0 - matched.saved,
    keep:observed.kept - matched.kept, repair:observed.repaired - matched.repaired,
    fee:observed.fee, orders:observed.orders, ask:actions.A || 0, log:actions.L || 0,
    missPaid:half - observed.repaired, missFree:half - matched.repaired,
    damagePaid:half - observed.kept, damageFree:half - matched.kept
  };
}

let checks = 0, prefixes = 0;
assert.deepEqual(Object.keys(observations).sort(), ["g", "t"]);
for (const [profile, offers] of Object.entries(observations)) {
  const {tickets, arms} = audit.profiles[profile];
  const changes = tickets.filter(t => t.start !== t.goal);
  const ids = changes.map(t => t.trial_id);
  assert.equal(new Set(ids).size, 20);
  assert.deepEqual(Object.keys(offers).sort(), Object.keys(terms));
  for (const [offer, data] of Object.entries(offers)) {
    const label = profile + "/" + offer;
    const report = fees.profiles[profile][offer];
    const standard = offer === "standard" && threshold.profiles[profile];
    const demand = arms[offer].expected_reuse;
    assert.deepEqual([data.offer, data.price, data.arrival], [offer, ...terms[offer]], label);
    assert.deepEqual(data.items.map(x => x.id).sort(), [...ids].sort(), label);
    const rows = changes.map(t => {
      const item = data.items.find(x => x.id === t.trial_id);
      const outcome = t.guarded === t.goal ? "repair" : t.guarded === t.start ? "retain" : "neither";
      assert.deepEqual([item.uid, item.start, item.achieved], [t.uid, t.start, outcome], item.id);
      assert.deepEqual(item.choices.map(([b]) => b).sort(), [1,1,4,4,5,5,6,6,9,9], item.id);
      for (const pair of item.choices) {
        assert.equal(pair.length, 2);
        assert.ok(["K","S","A","L"].includes(pair[1]));
      }
      const delivered = replay(data, item, t.guarded);
      const ideal = replay(data, item, t.goal);
      const delta = ideal.net - delivered.net;
      assert.equal(delivered.orders, (demand.demand_by_ticket[item.id] || 0) * 10, item.id);
      if (standard) {
        assert.equal(delta, standard.increments[item.id], item.id);
        assert.equal(delivered.ask, standard.questions[item.id] || 0, item.id);
      }
      return {id:item.id, uid:item.uid, delivered, ideal, delta};
    });

    function total(overrides, subset = rows) {
      const sum = {};
      for (const row of subset) {
        const values = overrides.has(row.id) ? row.ideal : row.delivered;
        for (const [key, n] of Object.entries(values)) sum[key] = (sum[key] || 0) + n;
      }
      return sum;
    }
    function check(selected) {
      const overrides = new Set(selected);
      const expected = total(overrides);
      const actual = evaluate(data, overrides);
      assert.deepEqual(actual, expected, label + " with " + selected.join(","));
      checks++;
      return actual;
    }
    assert.deepEqual(evaluate(data), archived(report.implementation), label + " default");
    for (const [stage, selected] of [["implementation", []], ["selection", ids]]) {
      assert.deepEqual(check(selected), archived(report[stage]), label + "/" + stage);
      for (const [uid, project] of Object.entries(report[stage].by_project)) {
        const group = rows.filter(r => r.uid === uid);
        assert.deepEqual(total(new Set(selected), group), archived(project), label + "/" + uid);
      }
    }

    const order = extremes(data);
    for (const [side, bound, sign] of [["best", "high", -1], ["worst", "low", 1]]) {
      const ranked = order[side];
      assert.deepEqual([...ranked].sort(), [...ids].sort(), label + "/" + side);
      const gains = rows.map(row => row.delta).sort((a, b) => sign * (a - b));
      assert.deepEqual(ranked.map(id => rows.find(r => r.id === id).delta), gains, label + "/" + side);
      for (let k = 0; k <= ids.length; k++) {
        const {net} = check(ranked.slice(0, k));
        if (standard) {
          assert.equal(net, standard.subsets[k][bound], label + "/" + side + "/" + k);
          prefixes++;
        }
      }
    }
    // A stride coprime to 20 exercises mixed subsets of every size, including
    // every singleton and every all-but-one selection, independently of rank.
    for (let start = 0; start < ids.length; start++) {
      const mixed = ids.map((_, i) => ids[(start + 7 * i) % ids.length]);
      for (let k = 1; k < ids.length; k++) check(mixed.slice(0, k));
    }
  }
}
assert.equal(prefixes, 84);
console.log("Clarification verified across", checks, "selections and", prefixes, "Standard bounds.");
