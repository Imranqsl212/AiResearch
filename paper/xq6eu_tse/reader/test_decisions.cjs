"use strict";

/* No npm packages or browser. Validate the embedded public file, including its
   executable hashes and every cross-link, directly from the two journal lines. */
const fs = require("node:fs"), path = require("node:path");
const assert = require("node:assert/strict");
const {createHash}=require("node:crypto");
const {fields,asUid,indexEvidence,number,change,percent,orderedOptions,article} = require("./decisions.js");
const page=fs.readFileSync(process.argv[2]||path.join(__dirname,"../output/review/Decisions.html"),"utf8");
function digest(text,kind="hex") { return createHash("sha256").update(text,"utf8").digest(kind); }
const style=page.split("<style>")[1].split("</style>")[0];
const js=page.split("<script>")[1].split("</script>")[0];
for (const [name,text,kind] of [["decisions.js",js,"script"],["layout.css",style,"style"]]) {
  assert.equal(digest(text),digest(fs.readFileSync(path.join(__dirname,name),"utf8")));
  assert.ok(page.includes(kind+"-src 'sha256-"+digest(text,"base64")+"'"));
}
assert.ok(page.includes("default-src 'none'") && page.includes("connect-src 'none'"));
assert.equal(page.split("<script").length,3);
const src=page.split('<script type="application/json" id="evidence">')[1].split("</script>")[0];
assert.ok(!src.includes("<"));
const db=JSON.parse(src), idx=indexEvidence(db);
for (const invalid of ["main/rnj/0","main/olmo/2100","reason/rnj/23","reason/think/405",
  "value/think/25","table/olmo/02","not-found","main/olmo/1.5","main/olmo/1/2"]) assert.equal(idx.resolve(invalid),null);

function near(a,b) { assert.ok(Math.abs(a-b)<1e-12,String(a)+" != "+String(b)); }
let total=0,invalid=0,main=0,edges=0,swaps=0,changed=0,outputs=0,masked=0;
const counts={},projects=new Map();
let sets=0;
for(const [pid,c] of Object.entries(db.projects)) {
  for (const [name,text] of Object.entries(c.code)) assert.equal(digest(text),c.file_hashes[name]);
  const [p,x,y]=c.pair;
  const pair=idx.resolve(idx.key("main",p,x));
  assert.equal(pair.task.pid,pid);
  assert.equal(idx.related(pair).find(r=>r.title==="Reverse probability rows").other.n,y);
  assert.equal(c.calls.length,10);
  for(const r of c.calls) {
    const sig=r.outputs.map(x=>JSON.parse(x).at(-1));
    assert.equal(r.same,sig[0]===sig[1]);
  }
}
for(const [mode,models] of Object.entries(db.lanes)) for(const [profile,lane] of Object.entries(models)) {
  let prev=null;
  for(let i=1;i<=lane.records.length;i++) {
    const key=idx.key(mode,profile,i);
    const d=idx.resolve(key),t=fields(d.uid),c=d.project;
    assert.ok(d && orderedOptions(d));
    assert.equal(asUid(t),d.uid);
    assert.ok(d.indices.includes(i));
    assert.equal(idx.select(d,mode,profile,t.pid,t.arm),key);
    const start=JSON.parse(d.launch),end=JSON.parse(d.terminal);
    assert.equal(digest(d.launch),end.start);
    if (prev!==null) assert.equal(start.previous,prev);
    prev=digest(d.terminal);
    assert.equal(start.i,i);
    let choice=null;
    if(d.reply.reply==="") invalid++;
    else {
      const raw=JSON.parse(d.reply.reply);
      if(mode==="value") choice=c.values.indexOf(raw);
      else {
        assert.ok(raw==="A"||raw==="B");
        choice="AB".indexOf(raw)^t.flip;
      }
    }
    assert.equal(choice,d.choice);
    const dist=c.calls.slice(2).filter(x=>!x.same).length;
    if(t.obs<0) {
      assert.equal(d.score,null);
      if (mode==="main") {
        const direct=t.arm==="named"?t.target:t.target^t.flip;
        const label="AB"[direct^t.flip];
        const group=profile+"/"+t.arm+"/"+label;
        counts[group]=(counts[group]||0)+Number(choice===direct);
      }
    } else {
      const [q,l,pass,fp]=d.score.map(number);
      const p=t.obs===2||t.arm==="hidden"?.5:(t.obs===0?t.rate:10-t.rate)/10;
      near(q,p);
      if(choice===null) assert.deepEqual([l,pass,fp],[1,0,0]);
      else {
        const wrong=choice===1?p:1-p;
        near(l,wrong*dist/8);
        near(pass,c.calls[1].same?1:1-wrong);
        near(fp,c.calls[1].same&&dist>0?wrong:0);
      }
    }
    const related=idx.related(d);
    const triple=idx.triple(d);
    if(mode!=="main" || t.obs<0) assert.equal(triple,null);
    else {
      const {rows,hiddenLoss,gain,count}=triple;
      const [h,a,b]=rows;
      assert.equal(h.task.arm,"hidden");
      assert.equal(a.task.rate,1);
      assert.equal(b.task.rate,9);
      near((hiddenLoss[0]+hiddenLoss[1])/2,number(h.score[1]));
      assert.equal(count,t.obs===2?12:24);
      const diff=c.calls.slice(2).filter(x=>!x.same).length;
      near(gain,(a.choice===b.choice||t.obs===2?0:b.choice===t.obs?1:-1)*diff/20);
      if (t.arm==="hidden") {
        sets++;
        const q=projects.get(t.pid)||0;
        projects.set(t.pid,q+gain/count);
      }
    }
    assert.ok(related.length>0);
    assert.equal(new Set(related.map(x=>x.other.key)).size,related.length);
    for (const {title,other} of related) {
      edges++;
      assert.equal(other.task.pid,t.pid);
      assert.notEqual(other.key,key);
      if (title==="Reverse probability rows") {
        assert.equal(t.arm,"posterior");
        assert.equal(t.first,1-other.task.first);
        assert.equal(asUid({...other.task,first:t.first}),d.uid);
        assert.equal(other.score[0],d.score[0]);
        if(mode==="main"&&t.first===0) {
          swaps++;
          if (choice!==other.choice) {
            changed++; outputs+=dist;
            if(c.calls[1].same&&dist>0) masked++;
          }
        }
      } else if (title==="Relabel in place") {
        assert.equal(other.task.flip^other.task.menu,t.flip^t.menu);
      }
    }
    total++;
    if(mode==="main") main++;
  }
}
assert.equal(counts["rnj/copy/B"],81);
assert.equal(sets,684);
assert.equal(projects.size,30);
for (const [pid,c] of Object.entries(db.projects)) near(projects.get(pid),number(c.effects.panel));
near([...projects.values()].reduce((a,b)=>a+b,0)/projects.size,-0.0075);
assert.deepEqual([total,main,invalid],[14534,6228,394]);
assert.deepEqual([swaps,changed,outputs,masked],[1368,271,1467,191]);
assert.equal(change(db.summary.exact_delta),"−0.75");
const original=idx.resolve(article);
assert.equal(original.task.pid,"P03");
assert.equal(percent(original.score[1]),"7.50%");
assert.equal(percent(idx.resolve("main/olmo/1689").score[1]),"67.50%");
assert.equal(JSON.parse(original.project.calls[7].read).native_equal,false);
console.log("All "+total+" browser records, "+edges+" comparison links, "+swaps+
            " main row pairs, "+sets+" H1 sets and both example scores verified.");
