"use strict";

/* No npm packages or browser. Validate the embedded public file, including its
   executable hashes and every cross-link, directly from the two journal lines. */
const fs = require("node:fs"), path = require("node:path");
const assert = require("node:assert/strict");
const {createHash}=require("node:crypto");
const {fields,asUid,indexEvidence,explainCall,number,change,percent,orderedOptions,article,readCase,
       mount,explainEffect,mixSeries,mixRoute} = require("./decisions.js");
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
const source=fs.readFileSync(path.join(__dirname,"../evidence/dispatch.jsonl"),"utf8");
assert.equal(db.replay.text,source);
assert.equal(digest(source),db.replay.digest);
// Try corruptions in memory. A missing result must never look like an audited success.
function altered(edit) {
  const lines=source.trimEnd().split("\n"), row=JSON.parse(lines[3]);
  edit(row);
  lines[3]=JSON.stringify(row);
  return {...db,replay:{...db.replay,text:lines.join("\n")+"\n"}};
}
assert.throws(()=>indexEvidence(altered(r=>{r.report.decisions[0]=r.report.decisions[1];})),/Duplicate replay/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.decisions[0][1]^=1;})),/Replay mismatch/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.decisions[0][2].pop();})),/Replay mismatch/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.observed[0][1]="changed";})),/Replay outcome/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.override[0][2]=-1;})),/Replay outcome/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.decisions.pop();r.n--;})),/Replay count/);
assert.throws(()=>indexEvidence(altered(r=>{r.sources["client1.py"]="changed";})),/Replay inputs/);
assert.throws(()=>indexEvidence(altered(r=>{r.report.observed[0][3]=true;})),/Replay outcome/);
let called=0, overrides=0, raised=0;
for (const [i,text] of source.trimEnd().split("\n").entries()) {
  const r=JSON.parse(text), p=db.projects[r.pid];
  if (r.profile==="core") {
    assert.ok(i<3 && r.exit===1 && r.n===0 && !r.report);
    continue;
  }
  assert.deepEqual(r.sources,p.file_hashes);
  const {observed,reference,override,decisions}=r.report;
  for (const k of [0,1]) {
    assert.deepEqual(override[1-k],reference[k]);
    assert.equal(reference[k].length,10);
    for (const [j,id] of reference[k].entries()) {
      const expected=JSON.parse(p.calls[j].outputs[k]);
      assert.deepEqual(observed[id].slice(0,2),[expected[0],expected.at(-1)]);
      overrides++;
    }
  }
  const links=[];
  for (const [position,file,indices] of decisions) {
    const d=idx.resolve(idx.key("main",r.profile,position));
    assert.ok(d.score);
    assert.equal(d.task.pid,r.pid);
    assert.equal(d.replay.line,i+1);
    assert.equal(d.replay.file,file);
    assert.equal(file,"AB".indexOf(JSON.parse(d.reply.reply))^d.task.flip);
    assert.deepEqual(d.replay.ids,indices);
    assert.deepEqual(indices,reference[file].slice(1));
    links.push([d.uid,digest(d.prompt),JSON.parse(d.launch).request,d.reply.reply,position,file]);
    for (const id of indices) {
      const call=observed[id], detail=explainCall("Example",call);
      assert.ok(detail.includes(call[2]) && detail.includes("input unchanged"));
      if (call[0]==="raises") {
        raised++;
        assert.ok(detail.includes("raised") && !detail.includes("SHA-256"));
      } else assert.ok(detail.endsWith("SHA-256 "+call[1]));
    }
    called+=indices.length;
  }
  assert.equal(digest(JSON.stringify([r.pid,r.profile,r.sources,links])),r.link);
}
assert.deepEqual([db.replay.count,called,overrides,raised],[4788,43092,2340,812]);
console.log("Verified "+called+" selected client calls and "+overrides+" paired keyword overrides.");
for (const invalid of ["read/P11/0/0","read/P11/9/0","read/P11/2/2","read/P19/1/1","read/P19/7/own",
                        "read/P99/1/0","read/P10/3/1","read/P11/01/0","read/P11/2/own/"]) {
  assert.equal(readCase(db,idx,invalid),null);
}
let readRoutes=0;
for(const [pid,producer,fixed] of [["P11",6,6],["P19",4,0],["P21",5,5]]) {
  const project=db.projects[pid];
  assert.equal(project.consumer.first,2);
  assert.equal(project.calls[1].same,true);
  for (const mode of (pid==="P19"?["0"]:["0","1","own"])) {
    let outputs=0, observed=0;
    for(let i=1;i<=8;i++) {
      const view=readCase(db,idx,"read/"+pid+"/"+i+"/"+mode);
      assert.equal(view.input,project.inputs[i+1]);
      assert.equal(view.paths[0].d.task.first,0);
      assert.equal(view.paths[1].d.task.first,1);
      assert.equal(view.paths[0].file,1-view.paths[1].file);
      assert.equal(view.produced,!project.calls[i+1].same);
      assert.equal(view.changed,mode==="own"?0:fixed);
      const raw=JSON.parse(view.input);
      const decoded=[];
      for (const p of view.paths) {
        assert.equal(p.d.task.pid,pid);
        assert.equal("AB"[p.file^p.d.task.flip],JSON.parse(p.d.reply.reply));
        assert.equal(p.setting,mode==="own"?p.file:Number(mode));
        assert.equal(p.source,JSON.parse(project.calls[i+1].outputs[p.file])[2]);
        const value=JSON.parse(p.read.value);
        decoded.push(value);
        if(p.recovers) assert.deepEqual(value,raw);
        else assert.notDeepEqual(value,raw);
        if(mode==="own"||pid==="P19"||p.setting===p.file) assert.equal(p.recovers,true);
        if(pid==="P11") assert.deepEqual(value,p.setting===p.file?raw:raw.map(([a,b])=>[b,a]));
      }
      if (view.different) assert.notDeepEqual(decoded[0],decoded[1]);
      else assert.deepEqual(decoded[0],decoded[1]);
      outputs+=view.produced; observed+=view.different; readRoutes++;
    }
    assert.equal(outputs,producer);
    assert.equal(observed,mode==="own"?0:fixed);
  }
}
assert.equal(readRoutes,56);
console.log("Verified 56 readback views with 112 links to paired producer choices.");
for (const invalid of ["weights/posterior/mean/211","weights/stated/each/01","weights/hidden/each/0",
                       "weights/stated/each/-1","weights/stated/each/0/","weights/posterior/other/190"]) {
  assert.equal(mixRoute(invalid),null);
}
let budgets=0;
for (const arm of ["stated","posterior"]) {
  const coeffs=[];
  for (const [pid,p] of Object.entries(db.projects)) {
    const effects=[];
    for (const profile of Object.keys(db.lanes.main)) {
      for (const seq of idx.indices.main.choices.get(pid).get(arm)) {
        const d=idx.resolve(idx.key("main",profile,seq));
        const raw=JSON.parse(d.reply.reply);
        const a="AB".indexOf(raw)^d.task.flip;
        const best=d.task.obs^(d.task.rate===1?1:0);
        effects.push(d.task.obs===2?0:best===a?48:-48);
      }
    }
    const u=effects.reduce((a,b)=>a+b,0)/effects.length;
    assert.equal(p.unit[arm],u);
    coeffs.push({u,k:p.calls.slice(2).filter(c=>!c.same).length});
  }
  // Independently bound the gain with a per-unit price. This does not
  // sort or allocate mass as in the interactive implementation.
  for (const scope of ["mean","each"]) {
    const {points,first}=mixSeries(db,arm,scope);
    assert.equal(points.length,211);
    const check=db.mix.cuts.find(x=>x.arm===arm&&x.scope===scope);
    assert.equal(first,check.zero_tv?Math.round(number(check.zero_tv)*240):-1);
    for(const test of db.mix.grid.filter(x=>x.scope===scope&&x.arm===arm)) {
      const [a,b]=points[number(test.budget)*240];
      near(a,number(test.min_exact)); near(b,number(test.max_exact));
    }
    points.forEach(([a,b],moved)=>{
      assert.deepEqual(mixRoute("weights/"+arm+"/"+scope+"/"+moved),{arm,scope,moved});
      for(const sign of [-1,1]) {
        const terms=coeffs.map(({u,k})=>({s:k===8||!k?0:Math.abs(u),p:30*(sign*u<0?k:8-k)}));
        const prices=new Set([0,...terms.map(z=>z.s)]);
        const gain=scope==="each"?terms.reduce((v,{s,p})=>v+s*Math.min(p,moved),0):
          Math.min(...Array.from(prices,q=>q*moved*30+terms.reduce((v,{s,p})=>v+p*Math.max(0,s-q),0)));
        near(sign===1?b:a,number(check.origin)+sign*gain/(30*240*120));
      }
      if(moved) assert.ok(points[moved-1][0]>=a&&points[moved-1][1]<=b);
      budgets++;
    });
  }
}
assert.equal(budgets,844);
console.log("Verified 844 frequency limits from the recorded choices, both zero thresholds and 32 archived ranges.");
for (const invalid of ["main/rnj/0","main/olmo/2100","reason/rnj/23","reason/think/405",
  "value/think/25","table/olmo/02","not-found","main/olmo/1.5","main/olmo/1/2"]) assert.equal(idx.resolve(invalid),null);

function near(a,b) { assert.ok(Math.abs(a-b)<1e-12,String(a)+" != "+String(b)); }

// The page uses only its own embedded decisions. Match all filter combinations
// against the separate, exact Python calculation and trace every linked switch.
const audit=explainEffect(db,idx);
assert.deepEqual([audit.pairs,audit.examples.length,audit.calls,audit.masked],[1368,158,840,118]);
assert.equal(audit.examples.reduce((n,e)=>n+(e.masked?e.changed:0),0),586);
assert.deepEqual(audit.groups.map(g=>[g.label,g.files,g.calls,change(g.gain)]),
                 [["Lower",66,341,"+2.37"],["Higher",82,449,"−3.12"],["Equal",10,50,"0.00"]]);
assert.deepEqual([change(audit.realized),change(audit.available),percent(audit.bayes)],["−0.75","+24.83","9.33%"]);
assert.throws(()=>explainEffect(db,idx,"think"),/Unknown H1/);
assert.throws(()=>explainEffect(db,idx,"panel","P31"),/Unknown H1/);
function damagedPair(edit) {
  return {...idx,triple(d){
    const t=idx.triple(d);
    edit(t.rows[1]);
    return t;
  }};
}
assert.throws(()=>explainEffect(db,damagedPair(s=>{s.replay=null;})),/H1 evidence/);
assert.throws(()=>explainEffect(db,damagedPair(s=>{s.score=["1/2","1"];})),/H1 evidence/);
assert.equal(new Set(audit.examples.map(e=>e.key)).size,audit.examples.length);
for (const e of audit.examples) {
  const h=idx.resolve(e.hiddenKey),s=idx.resolve(e.key);
  assert.deepEqual([s.task.pid,s.profile,s.n,s.task.rate,s.choice,h.choice],[e.pid,e.profile,e.n,e.rate,e.to,e.from]);
  assert.equal(h.profile,s.profile);
  assert.equal(asUid({...h.task,arm:"stated",rate:e.rate}),s.uid);
  assert.notEqual(h.choice,s.choice);
  assert.equal(e.changed,s.project.calls.slice(2).filter(call=>!call.same).length);
  assert.equal(e.masked,s.project.calls[1].same);
  near(e.after,number(s.score[1]));
  near(e.before+e.after,e.changed/8);
  assert.equal(e.label,e.before===e.after?"Equal":e.before>e.after?"Lower":"Higher");
}
const [header,...lines]=fs.readFileSync(path.join(__dirname,"../results/theoretical_headroom.csv"),"utf8").trim().split(/\r?\n/);
const columns=header.split(","), selections=new Set();
for (const line of lines) {
  assert.ok(!line.includes('"')); // Simple, unquoted identifiers and numeric fields in this export.
  const cells=line.split(",");
  assert.equal(cells.length,columns.length);
  const row=Object.fromEntries(columns.map((name,i)=>[name,cells[i]]));
  const v=explainEffect(db,idx,row.profile,row.project);
  selections.add(row.project+"/"+row.profile);
  assert.equal(v.pairs,Number(row.stated_decisions));
  for (const metric of ["hidden","stated","bayes","available","realized"])
    near(v[metric],number(row[metric+"_exact"]));
  near(v.groups.reduce((a,g)=>a+g.gain,0),v.realized);
  assert.deepEqual(v.examples,audit.examples.filter(e=>(row.project==="all"||e.pid===row.project) &&
                                                         (row.profile==="panel"||e.profile===row.profile)));
}
assert.equal(lines.length,124);
assert.equal(selections.size,124);
console.log("Verified 124 post hoc H1 selections, all 158 linked switches, 840 changed outcomes and Bayes losses.");

// Exercise the page's event handlers on the actual markup IDs. These small
// stand-ins for controls check wiring and text, not browser rendering.
function checkProjectControls() {
  class Control {
    children=[];
    get options() { return this.children; }
    get selectedIndex() { return this.options.findIndex(o=>o.value===this.value); }
    append(...children) { this.children.push(...children); }
    replaceChildren(...children) { this.children=children; }
    setAttribute(name,value) { this[name]=value; }
  }
  const markup=page.slice(page.indexOf("<body>"),page.indexOf("<script"));
  const nodes=Object.fromEntries([...markup.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],new Control()]));
  const get=id=>nodes[id], location={hash:"#projects"};
  get("scope").value="panel";
  get("sort").value="roster";
  const create=()=>new Control();
  const document={getElementById:get,createElement:create,createElementNS:create,querySelector:create};
  mount(db,{document,location,window:{addEventListener(){}}});
  assert.equal(get("why-project").options.length,31);
  assert.equal(get("why-profile").options.length,4);
  assert.equal(get("why-example").options.length,158);
  assert.equal(get("why-actual").textContent,"−0.75 pp");
  assert.equal(get("why-value").textContent,"+24.83 pp");
  assert.equal(get("why-math").textContent,"80 × (341 − 449) ÷ (90 × 16 × 8) = −0.75 pp");
  const choose=(id,value)=>{ const s=get("why-"+id); s.value=value; s.onchange(); };
  choose("example",audit.examples.at(-1).key);
  for (const arm of ["hidden","stated"]) {
    get("why-"+arm).onclick();
    assert.equal(location.hash,audit.examples.at(-1)[arm==="hidden"?"hiddenKey":"key"]);
  }
  choose("project","P05");
  choose("profile","gemma");
  assert.equal(get("why-trace").hidden,true);
  assert.equal(get("why-example").options.length,0);
  assert.equal(get("why-value").textContent,"0.00 pp");
  choose("profile","rnj");
  assert.equal(get("why-trace").hidden,false);
  assert.equal(get("why-example").options.length,3);
  assert.equal(get("why-actual").textContent,"0.00 pp");
  choose("project","P01");
  assert.equal(get("why-actual").textContent,"+7.50 pp");
  assert.equal(get("roster").children.length,30);
}
checkProjectControls();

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
    assert.equal(Boolean(d.replay),mode==="main" && Boolean(d.score));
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
