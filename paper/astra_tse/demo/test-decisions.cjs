"use strict";
const check = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const crypto = require("node:crypto");
const read = name => fs.readFileSync(path.join(__dirname,name),"utf8");
const page = read("decisions.html"), {counts,selectSites,trialLabel,classify} = require("./decisions.js");
const embedded = page.match(/<script type="application\/json" id="archive">([^<]+)<\/script>/);
check.ok(embedded);
const d = JSON.parse(embedded[1]);
const summary = JSON.parse(read("../results/summary.json")).profiles;
const matched = JSON.parse(read("../results/matched.json"));
for (const [tag,base] of [["style","css"],["script","js"]]) {
  const src = read("decisions."+base);
  const expected = crypto.createHash("sha256").update(src).digest("base64");
  check.ok(page.includes("<"+tag+">"+src+"</"+tag+">"));
  check.ok(page.includes(tag+"-src 'sha256-"+expected+"'"));
}
check.equal(d.sites.length,60);
check.equal(d.profiles.length,4);
let n = 0;
for (const [i,series] of d.profiles.entries()) {
  const selected = mode => selectSites(d,i,mode);
  const rows = selected("all"), stats = counts(rows);
  const result = summary[series.code].all;
  const ba = matched[series.code].all.cells.BA;
  for (const [k,f] of [["correct","hits"],["pairs","both"],["complete","passed"]]) {
    check.deepEqual(stats[k],[result.direct[f],result.evidence[f]]);
  }
  check.deepEqual(stats.ba,[ba.explicit,ba.inferred]);
  check.deepEqual(stats.patterns,["both","opposite","same","invalid"].map(k => result.evidence[k]));
  for (const [a,b] of [["matches","other"],["control","failed"]]) {
    const left = selected(a), right = selected(b);
    check.equal(left.length+right.length,60);
    check.equal(new Set(left.concat(right).map(r=>r.site.id)).size,60);
    if (a==="matches") check.equal(left.length,30);
    if (a==="control") check.equal(left.length,result.direct.passed);
  }
  check.equal(selected("reversal").length,rows.filter(r=>r.pairs[1]>0).length);
  const positions = new Set(), ids = new Set();
  for (const {site,menus} of rows) {
    for (const [slot,menu] of Object.entries(menus)) {
      check.equal(Object.keys(menu).length,5);
      check.equal(trialLabel("K",site,slot),site.base===slot ? "A":"B");
      check.equal(trialLabel("S",site,slot),site.base===slot ? "B":"A");
      check.equal(trialLabel("X",site,slot),null);
      const shown = site.base===site.shown ? "K":"S";
      check.equal(menu.high.goal,shown);
      check.equal(menu.low.goal,shown==="K" ? "S":"K");
      check.equal(menu.keep.goal,"K");
      check.equal(menu.change.goal,"S");
      check.equal(menu.mask.goal,null);
      for (const r of Object.values(menu)) {
        n++;
        positions.add(r.num);
        ids.add(r.id);
        const prompt = r.lines.map(k=>d.lines[k]).join("\n");
        const ticket = r===menu.keep||r===menu.change ? trialLabel(r.goal,site,slot) : "?";
        check.ok(prompt.includes("Mode A binds "+site[slot]+" when omitted."));
        check.ok(prompt.includes("The observed binding was "+site[site.shown]+"."));
        check.ok(prompt.endsWith("Ticket: "+ticket));
        if (series.code.startsWith("pick")) check.equal(JSON.parse(r.reply),trialLabel(r.action,site,slot));
      }
    }
  }
  check.equal(positions.size,600);
  check.equal(ids.size,600);
}
check.equal(n,2400);
check.equal(selectSites(d,0,"fixed").length,48);
check.equal(selectSites(d,0,"reject").length,0);
check.equal(selectSites(d,0,"mask").length>0,true);
check.equal(selectSites(d,2,"control").length,0);
for (const high of "KSX") for (const low of "KSX") {
  const got = classify({action:high,goal:"S"},{action:low,goal:"K"});
  check.equal(got,high==="X"||low==="X" ? 3 : high===low ? 2 : high==="S" ? 0 : 1);
}
console.log("Validated the four panels, prompt text, label orientation and scoring for",n,"offline trials.");
