"use strict";

/* Integer arithmetic until rendering. We condition on the observed result itself. */
function assess(direction, settings) {
  const {probe, producer, priorOld, cards, keepCost, switchCost, fee} = settings;
  if (![0, 1].includes(probe) || ![0, 1].includes(producer)
      || ![priorOld, cards, keepCost, switchCost, fee].every(Number.isSafeInteger)
      || cards < 0 || cards > 10 || priorOld < 0 || priorOld > 100
      || keepCost < 0 || switchCost < 0 || fee < 0) throw new Error("Invalid decision inputs");
  const [old, recent] = direction.obs[probe];
  const distinct = JSON.stringify(old) !== JSON.stringify(recent);
  const same = producer === 0 ? cards : 10 - cards;
  const mass = [priorOld * (distinct ? same : 10),
                (100 - priorOld) * (distinct ? 10 - same : 10)];
  const total = mass[0] + mass[1];
  if (!total) return {possible: false, distinct};
  const costs = direction.loss.map(([k, s]) => [keepCost * k, switchCost * s]);
  const scale = 2 * total;
  const keep = mass[0] * costs[0][0] + mass[1] * costs[1][0];
  const change = mass[0] * costs[0][1] + mass[1] * costs[1][1];
  const after = mass[0] * Math.min(...costs[0]) + mass[1] * Math.min(...costs[1]);
  const scores = {KEEP:keep, SWITCH:change, ASK:fee * scale + after};
  const best = Math.min(...Object.values(scores));
  return {possible:true, distinct, total, mass, costs, scale, after, scores,
          threshold:Math.min(keep, change)-after,
          actions:Object.keys(scores).filter(label => scores[label] === best)};
}

if (typeof module !== "undefined") module.exports = {assess};
