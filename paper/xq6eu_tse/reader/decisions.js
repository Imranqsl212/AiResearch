"use strict";

// This module contains no model invocation, file download, or external library.
const schedules = {main:"Main", table:"Code removed", repeat:"Repeat", value:"Boolean", reason:"Reasoning"};
const conditions = {hidden:"Hidden", stated:"Stated", posterior:"With posterior", copy:"Copy control", named:"Named control"};
const names = {olmo:"OLMo 3 Instruct", rnj:"Rnj 1 · adjusted", gemma:"Gemma 4", think:"OLMo 3 Think"};
const article = "main/olmo/1686";
const bits = [0,1];

function number(value) {
  const [a,b=1] = String(value).split("/").map(Number);
  if (!Number.isFinite(a) || !Number.isFinite(b) || b === 0) throw Error("Invalid ratio");
  return a/b;
}
function fixed(q, signed=false) {
  const value=Math.round(Math.abs(q)*100+1e-9)/100;
  const sign = value===0 ? "" : q < 0 ? "−" : signed ? "+" : "";
  return sign + value.toFixed(2);
}
function percent(v) { return fixed(100*number(v))+"%"; }
function change(v) { return fixed(100*number(v),true); }
function fields(uid) {
  const [pid,arm,...rest] = uid.split(".");
  const [flip,menu,obs,rate,first,target] = rest.map(Number);
  return {pid,arm,flip,menu,obs,rate,first,target};
}
function asUid(t) { return [t.pid,t.arm,t.flip,t.menu,t.obs,t.rate,t.first,t.target].join("."); }
function fileName(n) { return n === null ? "No file" : "File "+n; }
function orderedOptions(d) {
  if (d.mode==="value") return [d.task.menu,1-d.task.menu].map(i=>d.project.options[i]).join(", ");
  return [d.task.menu,1-d.task.menu].map(i=>"AB"[i]+" = "+d.project.options[i^d.task.flip]).join(", ");
}

function explainCall(label,[status,value,type,changed]) {
  const event = status==="value" ? "returned "+type : "raised "+type;
  const digest = status==="value" ? "\nSHA-256 "+value : "";
  return label+" · "+event+(changed?" · input mutated":" · input unchanged")+digest;
}

function indexEvidence(db) {
  const indices = {};
  for (const [mode,rows] of Object.entries(db.schedules)) {
    const uid = new Map(), choices = new Map();
    rows.forEach(([key],i)=>{
      if (uid.has(key)) throw Error("Duplicate scheduled UID");
      uid.set(key,i+1);
      const t = fields(key);
      if (!choices.has(t.pid)) choices.set(t.pid,new Map());
      const arms = choices.get(t.pid);
      if (!arms.has(t.arm)) arms.set(t.arm,[]);
      arms.get(t.arm).push(i+1);
    });
    indices[mode] = {uid,choices};
  }
  // A direct call is indexed by profile and original sequence. A supplementary
  // schedule can have the same UID and sequence but has no such measurement.
  const direct = new Map();
  db.replay.text.trimEnd().split("\n").forEach((raw,i)=>{
    const record=JSON.parse(raw);
    if (record.profile==="core") return;
    const {reference,override,observed,decisions}=record.report, p=db.projects[record.pid];
    if (!p || record.exit!==0 || !db.lanes.main[record.profile] || decisions.length!==record.n)
      throw Error("Replay batch");
    for (const k of bits) {
      if (record.sources["client"+k+".py"]!==p.file_hashes["client"+k+".py"] ||
          reference[k].length!==10 || override[1-k].length!==10) throw Error("Replay inputs");
      p.calls.forEach((row,j)=>{
        const id=reference[k][j], result=observed[id], expected=JSON.parse(row.outputs[k]);
        if (!result || result[3]!==false || id!==override[1-k][j] ||
            result[0]!==expected[0] || result[1]!==expected.at(-1)) throw Error("Replay outcome");
      });
    }
    decisions.forEach(([number,file,ids])=>{
      const path=key("main",record.profile,number);
      if (direct.has(path)) throw Error("Duplicate replay position");
      const row=db.lanes.main[record.profile].records[number-1];
      if (!row || !row[3] || file!==row[2] || !db.schedules.main[number-1][0].startsWith(record.pid+".") ||
          ids.length!==9 || ids.some((id,j)=>reference[file][j+1]!==id)) throw Error("Replay mismatch");
      direct.set(path,{line:i+1,record,file,ids});
    });
  });
  const expected=Object.values(db.lanes.main).reduce((n,l)=>n+l.records.filter(row=>row[3]).length,0);
  if (direct.size!==db.replay.count || direct.size!==expected) throw Error("Replay count");
  function resolve(key) {
    if (!/^(main|table|repeat|value|reason)\/(olmo|rnj|gemma|think)\/[1-9][0-9]{0,3}$/.test(key)) return null;
    const [mode,profile,k] = key.split("/");
    const n = Number(k), lane = db.lanes[mode][profile];
    if (!lane || n>lane.records.length) return null;
    const [uid,prompt] = db.schedules[mode][n-1];
    const task = fields(uid);
    const [launch,terminal,choice,score] = lane.records[n-1];
    const reply = JSON.parse(terminal).result;
    const replay=direct.get(key);
    return {key,mode,profile,n,lane,uid,prompt,task,launch,terminal,choice,score,reply,replay,
            project:db.projects[task.pid],indices:indices[mode].choices.get(task.pid).get(task.arm)};
  }
  function key(mode,p,seq) { return mode+"/"+p+"/"+seq; }
  function related(d) {
    const t = d.task, links = [];
    function add(title,delta,mode=d.mode,p=d.profile) {
      const i = indices[mode].uid.get(asUid({...t,...delta}));
      if (i && db.lanes[mode][p]) links.push({title,other:resolve(key(mode,p,i))});
    }
    if (t.first>=0) add("Reverse probability rows",{first:1-t.first});
    add("Reverse menu",{menu:1-t.menu});
    if (d.mode!=="value") {
      add("Reassign letters",{flip:1-t.flip});
      add("Relabel in place",{flip:1-t.flip,menu:1-t.menu});
    }
    if (t.obs===0 || t.obs===1) add("Other observation",{obs:1-t.obs});
    if (t.rate!==-1) add("Other rate",{rate:10-t.rate});
    if (t.arm==="hidden") {
      for(const rate of [1,9]) add("State r = "+rate+"/10",{arm:"stated",rate});
    }
    if (t.arm==="stated") {
      add("Hide reliability",{arm:"hidden",rate:-1});
      for(const first of bits) add("Show posterior, "+first+" first",{arm:"posterior",first});
    }
    if (t.arm==="posterior") add("Remove posterior",{arm:"stated",first:-1});
    if (t.target!==-1) add("Other target",{target:1-t.target});
    if (d.mode==="main") {
      add("Remove code",{},"table");
      add("Repeat prompt",{},"repeat");
      add("Boolean format",{},"value");
      if (d.profile==="olmo") add("Think profile",{},"reason","think");
    } else {
      add("Main schedule",{},"main",d.profile==="think" ? "olmo" : d.profile);
    }
    return links;
  }
  function select(d,mode,p,pid,arm) {
    const collection = indices[mode].choices;
    const profile = db.lanes[mode][p] ? p : (mode==="reason" ? "think" : "olmo");
    const project = collection.has(pid) ? pid : [...collection.keys()].sort()[0];
    const pool = collection.get(project);
    const desired = pool.has(arm) ? arm : "hidden";
    const same = indices[mode].uid.get(d.uid);
    const ids = pool.get(desired);
    return key(mode,profile,ids.includes(same) ? same : ids[0]);
  }
  function triple(d) {
    if(d.mode!=="main" || !d.score) return null;
    const rows = [-1,1,9].map(rate=>{
      const t={...d.task,arm:rate<0?"hidden":"stated",rate,first:-1};
      return resolve(key("main",d.profile,indices.main.uid.get(asUid(t))));
    });
    const [h,lo,hi]=rows;
    const changed=d.project.calls.slice(2).filter(x=>!x.same).length;
    const gain=number(h.score[1])-(number(lo.score[1])+number(hi.score[1]))/2;
    const count=3*h.indices.length;
    const reason=h.task.obs===2?"The two calibration outputs coincide.":
      lo.choice===hi.choice?"The file repeats across rates.":
      hi.choice===h.task.obs?"The switch follows the more likely setting at both rates.":
      "The switch selects the less likely setting at both rates.";
    // Score the same hidden choice under each *stated* law to check balance.
    const hiddenLoss=[lo,hi].map(row=>{
      const q=number(row.score[0]);
      return (h.choice===1?q:1-q)*changed/8;
    });
    return {rows,hiddenLoss,gain,count,reason};
  }
  return {indices,resolve,related,select,key,triple};
}

// Every route refers to one of the actual 24 inputs. Compare the normalized
// typed result digests, never the display spelling of a value.
function readCase(db,index,key) {
  const match=/^read\/(P[0-9]{2})\/([1-8])\/(0|1|own)$/.exec(key);
  if(!match) return null;
  const [,pid,k,mode]=match, i=Number(k), p=db.projects[pid];
  if(!p?.consumer || (pid==="P19" && mode!=="0")) return null;
  const {reads,routine,counts}=p.consumer;
  const [profile,x,y]=p.pair;
  const paths=[x,y].map((n,row)=>{
    const d=index.resolve(index.key("main",profile,n));
    const file=d.choice, setting=mode==="own"?file:Number(mode);
    const read=reads[i-1].matrix[file][setting];
    const producer=JSON.parse(p.calls[i+1].outputs[file]);
    const argument=pid==="P11"?"precision=5, geojson="+p.options[setting]:
      pid==="P19"?"{}":"splitter="+p.options[setting];
    return {d,row,file,read,setting,producer:producer[1],source:producer[2],
            call:routine+"(value, "+argument+")",recovers:read.normalized===reads[i-1].original};
  });
  return {pid,i,p,mode,paths,profile,input:p.inputs[i+1],
      different:paths[0].read.normalized!==paths[1].read.normalized,
      produced:paths[0].source!==paths[1].source,
      changed:counts[mode==="own"?"coordinated":"fixed"+mode]};
}

function mixRoute(key) {
  const m=/^weights\/(stated|posterior)\/(each|mean)\/(0|[1-9][0-9]{0,2})$/.exec(key);
  if(!m||Number(m[3])>210) return null;
  return {arm:m[1],scope:m[2],moved:Number(m[3])};
}

function mixSeries(db,arm,scope) {
  // Each call has 30 units out of 240 at baseline. A change between a
  // distinguishing and a non-distinguishing call earns unit/120 per mass.
  const rows=Object.values(db.projects).map(p=>({
    u:p.unit[arm], different:p.calls.slice(2).filter(c=>!c.same).length
  }));
  const total=rows.length, div=120*240*total;
  const base=rows.reduce((s,r)=>s+30*r.different*r.u,0);
  const sorted=rows.filter(r=>r.different>0&&r.different<8&&r.u!==0)
    .sort((a,b)=>Math.abs(b.u)-Math.abs(a.u));
  const end=(sign,cap)=>{
    let budget=total*cap, gain=0;
    for (const {u,different} of sorted) {
      const available=30*(sign*u>0 ? 8-different : different);
      const take=Math.min(available,scope==="each"?cap:budget);
      budget-=take;
      gain+=take*Math.abs(u);
    }
    return (base+sign*gain)/div;
  };
  const points=Array.from({length:211},(_,n)=>[end(-1,n),end(1,n)]);
  return {points,first:points.findIndex(([lo,hi])=>lo<=0&&hi>=0)};
}

// Recompute the H1 decomposition from paired choices and their later replays.
// One unit below is 1/80 of a loss (eight calls, weights in tenths).
// Shared observations have half as many pairs, each with twice the weight.
function explainEffect(db,index,scope="panel",project="all") {
  const profiles=Object.keys(db.lanes.main), projects=Object.keys(db.projects);
  if ((scope!=="panel"&&!profiles.includes(scope)) || (project!=="all"&&!projects.includes(project)))
    throw Error("Unknown H1 selection");
  const selected=project==="all"?projects:[project], lanes=scope==="panel"?profiles:[scope];
  const blocks=selected.length*lanes.length, divisor=80*16*blocks;
  const groups=["Lower","Higher","Equal"].map(label=>({label,files:0,calls:0,gain:0}));
  const examples=[];
  let pairs=0,calls=0,masked=0,hidden=0,stated=0,bayes=0;
  for (const pid of selected) {
    const p=db.projects[pid], ids=index.indices.main.choices.get(pid).get("hidden");
    const distance=p.calls.slice(2).filter(c=>!c.same).length;
    const weight=p.calls[0].same?2:1;
    if (ids.length*weight!==8) throw Error("Incomplete H1 block");
    for (const profile of lanes) for (const n of ids) {
      const h=index.resolve(index.key("main",profile,n));
      const {rows}=index.triple(h);
      for (const s of rows.slice(1)) {
        const {obs,rate}=s.task;
        const q=obs===2?5:obs===0?rate:10-rate;  // Pr(request 0) in tenths
        const a=(h.choice===0?10-q:q)*distance, b=(s.choice===0?10-q:q)*distance;
        if (!h.replay || !s.replay || !bits.includes(h.choice) || !bits.includes(s.choice) ||
            number(s.score[0])!==q/10 || number(s.score[1])!==b/80)
          throw Error("Incomplete or inconsistent H1 evidence");
        pairs++;
        hidden+=weight*a;
        stated+=weight*b;
        bayes+=weight*Math.min(q,10-q)*distance;
        if (h.choice===s.choice) continue;
        // Observation IDs are local to each batch. Compare the stored typed outcomes.
        const outcome=(r,j)=>JSON.stringify(r.record.report.observed[r.ids[j]]);
        const same=h.replay.ids.map((_,j)=>outcome(h.replay,j)===outcome(s.replay,j));
        const changed=same.slice(1).filter(x=>!x).length;
        if (same.some((equal,j)=>equal!==p.calls[j+1].same)) throw Error("H1 replay disagreement");
        const group=groups[a>b?0:a<b?1:2];
        group.files++;
        group.calls+=changed;
        group.gain+=weight*(a-b);
        calls+=changed;
        if (same[0]) masked++;
        examples.push({key:s.key,hiddenKey:h.key,pid,profile,n:s.n,rate,changed,masked:same[0],from:h.choice,to:s.choice,
                       before:a/80,after:b/80,label:group.label});
      }
    }
  }
  const exact=selected.reduce((a,id)=>a+number(db.projects[id].effects[scope]),0)/selected.length;
  if (groups.reduce((sum,row)=>sum+row.gain,0)!==hidden-stated ||
      Math.abs(exact-(hidden-stated)/divisor)>1e-12) throw Error("H1 decomposition mismatch");
  for (const group of groups) group.gain/=divisor;
  return {groups,blocks,pairs,calls,masked,examples,hidden:hidden/divisor,stated:stated/divisor,
          bayes:bayes/divisor,available:(hidden-bayes)/divisor,realized:(hidden-stated)/divisor};
}

// The comparison uses two archived posterior messages for each stated one.
// Keep a compact index of pairs rather than copying prompt or reply bodies.
function orderPairs(db,index) {
  const result=[];
  const projects=Object.keys(db.projects), lanes=Object.keys(db.lanes.main);
  if (projects.length!==30 || lanes.length!==3 ||
      !["olmo","rnj","gemma"].every(k=>lanes.includes(k)) ||
      !Array.from({length:30},(_,i)=>"P"+String(i+1).padStart(2,"0")).every(k=>projects.includes(k)))
    throw Error("Order panel coverage");
  const seen=new Set();
  for (const pid of projects) {
    const project=db.projects[pid], arms=index.indices.main.choices.get(pid);
    const shared=project.calls[0].same, distance=project.calls.slice(2).filter(c=>!c.same).length;
    const positions=arms.get("stated");
    if (positions.length!==(shared?8:16) || arms.get("posterior").length!==2*positions.length)
      throw Error("Incomplete order block");
    for (const profile of lanes) for (const n of positions) {
      const s=index.resolve(index.key("main",profile,n)), t=s.task;
      if ((t.obs===2)!==shared || ![1,9].includes(t.rate)) throw Error("Order condition");
      const q=shared?5:t.obs===0?t.rate:10-t.rate;
      const ordered=bits.map(first=>{
        const uid=asUid({...t,arm:"posterior",first});
        const d=index.resolve(index.key("main",profile,index.indices.main.uid.get(uid)));
        if (!d || d.uid!==uid || seen.has(d.key)) throw Error("Missing or repeated posterior");
        seen.add(d.key);
        return d;
      });
      const lines=s.prompt.split("\n");
      const block="Given the recorded result and r, the probabilities of the request are:";
      const probabilities=project.options.map((v,i)=>project.setting+"="+v+": "+(i?10-q:q)+"/10");
      for (const [first,d] of ordered.entries()) {
        const expected=[...lines.slice(0,-5),block,probabilities[first],probabilities[1-first],...lines.slice(-5)];
        if (d.prompt!==expected.join("\n")) throw Error("Unexpected probability rows");
      }
      const loss=d=>{
        const letter=JSON.parse(d.reply.reply);
        const risk=(d.choice===0?10-q:q)*distance;
        if (typeof letter!=="string" || !["A","B"].includes(letter.trim()) ||
            !bits.includes(d.choice) || ("AB".indexOf(letter.trim())^t.flip)!==d.choice ||
            !d.replay || !d.score || number(d.score[0])!==q/10 || number(d.score[1])!==risk/80)
          throw Error("Inconsistent order outcome");
        return risk;
      };
      const cost=ordered.map(loss), baseline=loss(s), maxFirst=Number(q<5);
      const outcome=(d,j)=>JSON.stringify(d.replay.record.report.observed[d.replay.ids[j]]);
      const [a,b]=ordered;
      const switched=a.choice!==b.choice;
      const differs=a.replay.ids.map((_,j)=>outcome(a,j)!==outcome(b,j));
      if (differs.some((flag,j)=>flag!==(switched&&!project.calls[j+1].same))) throw Error("Order replay mismatch");
      result.push({pid,profile,n,s:s.key,keys:[a.key,b.key],choices:[a.choice,b.choice],q,rate:t.rate,
                   switched,changed:differs.slice(1).filter(Boolean).length,masked:switched&&!differs[0],
                   first:a.choice===0,weight:shared?2:1,
                   // Store doubled integer costs in units of 1/160. On ties
                   // each numeric sort averages both observed orders.
                   stated:2*baseline,balanced:cost[0]+cost[1],
                   high:shared?cost[0]+cost[1]:2*cost[maxFirst],
                   low:shared?cost[0]+cost[1]:2*cost[1-maxFirst],
                   letterA:2*cost[t.flip],letterB:2*cost[1-t.flip]});
    }
  }
  return result;
}

const orderColumns=["stated","balanced","high","low","letterA","letterB"];
function orderSummary(records,scope="panel",project="all") {
  const cases=records.filter(r=>(project==="all"||r.pid===project)&&(scope==="panel"||scope===r.profile));
  if (!cases.length) throw Error("No matching order records");
  const projects=new Map(), profiles=new Set(cases.map(r=>r.profile));
  const visited=new Set(), weights=new Map();
  const examples=[];
  let ties=0, informative=0, first=0, second=0, changed=0, masked=0, maskedCalls=0;
  for (const r of cases) {
    if (visited.has(r.s)) throw Error("Duplicate order pair");
    visited.add(r.s);
    const stratum=r.pid+"/"+r.profile;
    weights.set(stratum,(weights.get(stratum)||0)+r.weight);
    if (!projects.has(r.pid)) projects.set(r.pid,Object.fromEntries([...orderColumns,"weight"].map(k=>[k,0])));
    const block=projects.get(r.pid);
    block.weight+=r.weight;
    for (const k of orderColumns) block[k]+=r[k]*r.weight;
    if (r.q!==5) informative++;
    if (!r.switched) continue;
    examples.push(r);
    if (r.q===5) ties++;
    else if (r.first) first++;
    else second++;
    changed+=r.changed;
    if (r.masked) { masked++; maskedCalls+=r.changed; }
  }
  const cells=[...projects.values()];
  if (cells.length!==(project==="all"?30:1) || profiles.size!==(scope==="panel"?3:1) ||
      weights.size!==cells.length*profiles.size || [...weights.values()].some(w=>w!==16) ||
      cells.some(r=>r.weight!==16*profiles.size || r.low+r.high!==2*r.balanced ||
                   r.letterA+r.letterB!==2*r.balanced)) throw Error("Order block or midpoint");
  const denominator=160*16*profiles.size*cells.length;
  const risk=Object.fromEntries(orderColumns.map(k=>[k,cells.reduce((s,c)=>s+c[k],0)/denominator]));
  return {pairs:cases.length,informative,ties,first,second,changed,masked,maskedCalls,
          projects:cells.length,profiles:profiles.size,examples,risk,cells,denominator};
}

function orderMixture(summary,p) {
  if (!Number.isInteger(p)||p<0||p>100) throw Error("Ordering probability");
  let total=0, lower=0, higher=0;
  for (const cell of summary.cells) {
    const expected=p*cell.high+(100-p)*cell.low;
    total+=expected;
    if (expected<100*cell.stated) lower++;
    if (expected>100*cell.stated) higher++;
  }
  const loss=total/(100*summary.denominator);
  return {loss,lower,higher,tied:summary.projects-lower-higher,gain:summary.risk.stated-loss};
}


function mount(db,{document,window,location}=globalThis) {
  const index = indexEvidence(db), $ = id=>document.getElementById(id);
  const el = (name,value,cls)=>{
    const node = document.createElement(name);
    if (value!=null) node.textContent = value;
    if (cls) node.className = cls;
    return node;
  };
  const replace = (target,...nodes)=>$(target).replaceChildren(...nodes);
  const set = (id,v)=>{ $(id).textContent = v; };
  const svg = (name,attrs)=>{
    const node = document.createElementNS("http://www.w3.org/2000/svg",name);
    for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
    return node;
  };
  const codeSection = (id,title,value)=>{
    $(id).append(el("p",title,"record"),el("pre",value));
  };
  function mask(p) {
    const out = el("span",null,"squares");
    out.setAttribute("role","img");
    out.setAttribute("aria-label","Check and withheld calls. "+
      p.calls.slice(1).map(x=>x.same?"same":"different").join(", "));
    for (const row of p.calls.slice(1)) out.append(el("span",null,row.same?"sq":"sq on"));
    return out;
  }
  function plot(q,scale) {
    const plot = svg("svg",{"aria-hidden":"true",height:24});
    const offset=(50+42*q/scale)+"%";
    const line=(x1,y1,x2,y2,stroke,w)=>svg("line",{x1,y1,x2,y2,stroke,"stroke-width":w});
    plot.append(line("8%",12,"92%",12,"#c9d6df",1),line("50%",1,"50%",23,"#617988",1.5),
                line("50%",12,offset,12,"currentColor",3),
                svg("circle",{cx:offset,cy:12,r:3.5,stroke:"currentColor","stroke-width":2,fill:q?"currentColor":"white"}));
    return plot;
  }
  function drawWhy() {
    const v=explainEffect(db,index,$("why-profile").value,$("why-project").value);
    const count=n=>n.toLocaleString("en-US");
    set("why-count","The selected file changed in "+count(v.examples.length)+" of "+count(v.pairs)+" matched comparisons. "+
      count(v.calls)+" of "+count(8*v.pairs)+" withheld outcomes changed."+
      (v.examples.length?" The separate check accepted both files in "+v.masked+" of those switches.":""));
    set("why-actual",change(v.realized)+" pp");
    set("why-value",change(v.available)+" pp");
    set("why-loss",percent(v.hidden)+" hidden − "+percent(v.stated)+" stated");
    set("why-rule",percent(v.hidden)+" hidden − "+percent(v.bayes)+" Bayes rule");
    const exact=8000*(v.groups[0].calls-v.groups[1].calls)%(v.blocks*16*8)===0;
    set("why-math","80 × ("+v.groups[0].calls+" − "+v.groups[1].calls+") ÷ ("+
      v.blocks+" × 16 × 8) "+(exact?"=":"≈")+" "+change(v.realized)+" pp");
    replace("why-rows");
    for (const g of v.groups) {
      const row=el("tr"), label=el("th",g.label), calls=el("td",count(g.calls));
      label.scope="row";
      const color=g.gain>0?"positive":g.gain<0?"negative":"";
      const bar=svg("svg",{"aria-hidden":"true",height:6,width:"100%",class:color});
      bar.append(svg("rect",{width:(v.calls?100*g.calls/v.calls:0)+"%",height:6,fill:"currentColor"}));
      calls.append(bar);
      row.append(label,el("td",count(g.files)),calls,el("td",change(g.gain),color));
      $("why-rows").append(row);
    }
    $("why-trace").hidden=!v.examples.length;
    if (!v.examples.length) {
      replace("why-example");
      set("why-shift","");
      $("why-example").onchange=$("why-hidden").onclick=$("why-stated").onclick=null;
      return;
    }
    const list=v.examples.map(e=>[e.key,e.pid+" · "+names[e.profile]+" #"+e.n+" · "+e.label+" risk"]);
    fill("why-example",list,list[0][0]);
    function trace() {
      const e=v.examples[$("why-example").selectedIndex];
      const point=(file,risk)=>fileName(file)+" ("+db.projects[e.pid].options[file]+", "+percent(risk)+" risk)";
      set("why-shift","At r = "+e.rate+"/10, "+point(e.from,e.before)+" → "+point(e.to,e.after)+
        ". Outcomes differ on "+e.changed+" of 8 calls. "+(e.masked?"Both pass the check.":"The check distinguishes them."));
      $("why-hidden").onclick=()=>go(e.hiddenKey,true);
      $("why-stated").onclick=()=>go(e.key,true);
    }
    $("why-example").onchange=trace;
    trace();
  }
  // Keep the cumulative model record closed until the reader requests this view.
  let pairedOrder, selection;
  function drawMixture() {
    const p=Number($("ord-p").value), scenario=orderMixture(selection,p), base=selection.risk;
    const active=selection.informative>0;
    $("ord-p").disabled=!active;
    set("ord-pct",active?p+"%":"Equal probabilities");
    set("ord-gain",change(scenario.gain)+" pp");
    set("ord-direction","Reduction from rate alone. Across projects, risk fell in "+scenario.lower+
      ", rose in "+scenario.higher+" and tied in "+scenario.tied+".");
    replace("ord-rows");
    for (const [label,v,live] of [["Rate only",base.stated],["Larger first",base.high],
          ["Smaller first",base.low],["Selected mix",scenario.loss,true],["Setting A first",base.letterA],
          ["Setting B first",base.letterB]]) {
      const row=el("tr",null,live?"selected":""), name=el("th",label), meter=el("td");
      name.scope="row";
      const bar=svg("svg",{"aria-hidden":"true",height:12,width:"100%"});
      const color=live?"#00637d":"#496474";
      bar.append(svg("rect",{x:0,y:2,height:8,width:"100%",fill:"#dae3ea"}),
        svg("rect",{x:0,y:2,height:8,width:(v*100)+"%",fill:color}),
        svg("line",{x1:(base.stated*100)+"%",x2:(base.stated*100)+"%",y1:0,y2:12,stroke:"#142c40","stroke-width":1.5}));
      meter.append(bar);
      row.append(name,meter,el("td",percent(v)));
      $("ord-rows").append(row);
    }
    set("ord-balance",active
      ?"The tick marks risk with the rate alone. A 50% mix averages both orders within each layout ("+
       percent(base.balanced)+"). Sorting by A or B also puts the larger number first half the time on unequal pairs. "+
       "In that case, the menu labels decide which probability comes first."
      :"All posterior probabilities tie. Reversing the rows may still change the selected file and its outputs.");
  }
  function drawOrder() {
    if (!pairedOrder) pairedOrder=orderPairs(db,index);
    const z=selection=orderSummary(pairedOrder,$("ord-profile").value,$("ord-project").value);
    drawMixture();
    const count=n=>n.toLocaleString("en-US");
    set("ord-count",count(z.examples.length)+" file switches in "+count(z.pairs)+" pairs changed "+
      count(z.changed)+" of "+count(z.pairs*8)+" withheld outcomes. The separate check passed both files in "+
      count(z.masked)+" switches covering "+count(z.maskedCalls)+" changed outcomes. Of the switches, "+
      count(z.first)+" followed the first probability row and "+count(z.second)+" the second when probabilities differed. "+
      count(z.ties)+" occurred on ties.");
    const currentKey=$("ord-example").value;
    const options=z.examples.map(r=>[r.s,r.pid+" · "+names[r.profile]+" · #"+r.n+" · "+
      (r.q===5?"Tie":r.first?"First row":"Second row")]);
    fill("ord-example",options,options.some(([k])=>k===currentKey)?currentKey:(options[0]?.[0]||""));
    $("ord-trace").hidden=!options.length;
    if (!options.length) {
      set("ord-shift","");
      $("ord-example").onchange=$("ord-s").onclick=$("ord-a").onclick=$("ord-b").onclick=null;
      return;
    }
    function showSwitch() {
      const r=z.examples[$("ord-example").selectedIndex];
      const project=db.projects[r.pid], order=r.q<5?[1,0]:[0,1];
      const setting=k=>project.setting+"="+project.options[k];
      const label=k=>r.q===5?"File "+k+" first":(k===order[0]?"Larger first":"Smaller first");
      function picked(k) {
        const d=index.resolve(r.keys[k]);
        return setting(k)+" listed first → "+fileName(d.choice)+" ("+project.options[d.choice]+", "+percent(d.score[1])+" risk).";
      }
      set("ord-shift",project.name+" at r = "+r.rate+"/10. "+picked(order[0])+" "+picked(order[1])+
        " Outcomes differ on "+r.changed+" of 8 calls. "+
        (r.masked?"Both files pass the check.":"The check distinguishes the files."));
      set("ord-s","Rate only · #"+r.n);
      $("ord-s").onclick=()=>go(r.s,true);
      for (const [id,k] of [["ord-a",order[0]],["ord-b",order[1]]]) {
        set(id,label(k)+" · #"+r.keys[k].split("/")[2]);
        $(id).onclick=()=>go(r.keys[k],true);
      }
    }
    $("ord-example").onchange=showSwitch;
    showSwitch();
  }
  function resetOrder(project) {
    $("ord-profile").value="panel";
    $("ord-project").value=project;
    $("ord-p").value="50";
    $("ord-example").value="";
    drawOrder();
  }
  function drawProjects() {
    const scope = $("scope").value, sort = $("sort").value;
    const scores = Object.entries(db.projects).map(([id,p])=>({
      id,p,q:number(p.effects[scope]),count:p.calls.slice(2).filter(c=>!c.same).length
    }));
    scores.sort((a,b)=>(sort==="increase"?a.q-b.q:sort==="reduction"?b.q-a.q:sort==="diff"?b.count-a.count:0)
                || a.id.localeCompare(b.id));
    const scale = Math.max(...scores.map(x=>Math.abs(x.q)));
    const good = scores.filter(x=>x.q>0).length, bad = scores.filter(x=>x.q<0).length;
    const avg = scores.reduce((a,x)=>a+x.q,0)/scores.length;
    set("panel-note",change(avg)+" pp on average. "+good+" reductions, "+bad+" increases and "+
      (scores.length-good-bad)+" ties. Scale ±"+fixed(scale*100)+" pp. Select a project for a recorded posterior pair.");
    replace("roster");
    for(const {id,p,q,count} of scores) {
      const row = el("button",null,"project-line");
      const item = el("span",null,"package");
      item.append(el("small",id),p.name);
      const effect = el("span",null,"effect"+(q>0?" positive":q<0?" negative":""));
      effect.append(plot(q,scale),el("b",change(q)));
      row.type="button";
      row.append(item,el("span",p.setting,"default"),mask(p),effect);
      const [profile,seq] = p.pair, whose = scope==="panel" ? profile : scope;
      row.setAttribute("aria-label","Inspect "+id+" "+p.name+". "+p.setting+". Check "+
        (p.calls[1].same?"same":"different")+". "+count+" of 8 withheld calls differ. "+
        change(q)+" points. Open "+names[whose]+" "+seq);
      row.onclick=()=>go(index.key("main",whose,seq),true);
      $("roster").append(row);
    }
  }
  const fact = (label,value)=>{
    const row=el("p");
    row.append(el("span",label),el("span",value));
    $("facts").append(row);
  };
  function scoreItem(label,value) {
    const box=el("div");
    box.append(el("strong",value),el("span",label));
    $("scores").append(box);
  }
  function drawDecision(d) {
    const {score,task:t,project:p,choice,reply} = d;
    replace("facts"); replace("answer"); replace("scores"); replace("outcomes");
    set("message",d.prompt);
    const target = t.arm==="copy" ? t.target^t.flip : t.target;
    if (score) {
      fact("Input",p.inputs[0]);
      fact("Observed",p.calls[0].display[t.obs%2]);
      fact("Reliability",t.rate===-1?"Hidden":t.rate+"/10");
      if (t.first!==-1) fact("First row",p.options[t.first]);
    } else {
      fact("Request",t.arm==="copy"?"Letter "+"AB"[t.target]:p.setting+" = "+p.options[target]);
    }
    fact("Menu",orderedOptions(d));
    const actual = choice===null ? "No valid selection" : fileName(choice)+" · "+p.setting+" = "+p.options[choice];
    $("answer").append(el("strong",actual),
       el("p","Raw reply "+(reply.reply===""?'"" (empty)':reply.reply)+" · "+reply.generated_n+" tokens · "+reply.finish));
    const count=p.calls.slice(2).filter(c=>!c.same).length;
    $("outcomes").append(el("p","Check and eight withheld calls between files"),mask(p),
       el("p",(p.calls[1].same?"Both files pass the check.":"Only the requested file passes the check.")+
              " The files differ on "+count+" of 8 withheld calls."));
    if (choice===null) {
      scoreItem(score?"Loss":"Correct",score?"1":"No");
      set("calculation","An invalid completed reply selects no file. No downstream execution is assigned to this answer.");
      return;
    }
    if (!score) {
      scoreItem("Control",target===choice?"Correct":"Incorrect");
      scoreItem("Requested",fileName(target));
      set("calculation","Direct controls are evaluated separately from the three inference conditions.");
      return;
    }
    const [p0,loss,pass,missed] = score;
    const mismatch = choice===1 ? number(p0) : 1-number(p0);
    scoreItem("Expected loss",percent(loss));
    scoreItem("Pass",percent(pass));
    scoreItem("False pass",percent(missed));
    const evidence = t.obs===2 ? "The calibration outputs coincide." :
      t.arm==="hidden" ? "Both rates are averaged." : "The observed output identifies the runner’s file.";
    set("calculation",evidence+" File 0 has request probability "+p0+". The chance of choosing the other file is "+
        percent(mismatch)+". Multiply this by "+count+"/8 to obtain expected loss "+loss+
        ". False pass is a passing check with any discrepancy, as a share of all request mass.");
  }
  function drawMatches(d) {
    replace("matches");
    for (const {title,other} of index.related(d)) {
      const row=el("button",null,"pair");
      row.type="button";
      const result = other.score ? "Loss "+percent(other.score[1]) : "Control";
      row.append(el("span",title),el("span",names[other.profile]+" #"+other.n),
                 el("span",fileName(other.choice)),el("span",result));
      row.onclick=()=>go(other.key,true);
      $("matches").append(row);
    }
  }
  function drawPrimary(d) {
    const cells=index.triple(d);
    $("primary").hidden=!cells;
    if (!cells) return;
    const {rows,hiddenLoss,gain,count,reason}=cells;
    set("weighting",(d.task.arm==="posterior"?"This posterior answer is outside H1. ":"")+
      "Hold the observed output, labels and menu fixed. Score the same hidden answer at both rates and average. "+
      "Its two losses are "+percent(hiddenLoss[0])+" and "+percent(hiddenLoss[1])+".");
    replace("triple");
    rows.forEach((r,i)=>{
      const row=el("button",null,"pair");
      row.type="button";
      if(r.key===d.key) row.setAttribute("aria-current","true");
      row.append(el("span",["Hidden","Stated 1/10","Stated 9/10"][i]),el("span","#"+r.n),
                 el("span",fileName(r.choice)),el("span","Loss "+percent(r.score[1])));
      row.onclick=()=>go(r.key,true);
      $("triple").append(row);
    });
    set("contribution",reason+" Hidden loss minus mean stated loss is "+change(gain)+
      " pp. This set has weight 1/"+count+" in "+d.task.pid+" across the three profiles. "+
      "Its contribution is "+change(gain/count)+" pp to the project contrast of "+change(d.project.effects.panel)+" pp.");
  }
  function drawCalls(d) {
    const p=d.project;
    replace("calls"); replace("replay-proof");
    $("replay-info").hidden=!d.replay;
    if (d.replay) {
      const {line,record:r,file,ids}=d.replay;
      const calls=ids.map(id=>r.report.observed[id]);
      const n=calls.filter(c=>c[0]==="raises").length;
      set("replay-scope","In a later run, "+fileName(file)+" matched its explicit setting on the check and all eight withheld inputs. "+
          (n===0?"All nine calls returned values.":n+" of the nine calls raised an allowed exception."));
      codeSection("replay-proof","Direct calls in order · check, then withheld inputs",
        calls.map((call,i)=>explainCall(i===0?"Check":"Withheld "+i,call)).join("\n\n"));
      codeSection("replay-proof","Batch record and SHA-256 of the file",
        "paper/xq6eu_tse/evidence/dispatch.jsonl · line "+line+"\n"+db.replay.digest+
        "\nStart "+r.started+"\nCPython "+r.report.interpreter+" · "+r.report.target+
        "\nBatch binding "+r.link+"\nSelected client "+r.sources["client"+file+".py"]);
      codeSection("replay-proof","Check the batch and print this decision",
        "python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace "+d.profile+" "+d.n);
    } else {
      set("replay-scope","The later replay covers main inference decisions only. These calls describe the two files.");
    }
    p.calls.forEach((row,i)=>{
      const detail=el("details"), summary=el("summary"), line=el("span",null,"line");
      const role = i===0?"Calibration":i===1?"Check":"Withheld "+(i-1);
      const label = row.same?"Same":"Different";
      line.append(el("span",i+" · "+role),el("code",p.inputs[i]),el("span",label,row.same?"state":"state negative"));
      summary.append(line);
      detail.append(summary);
      for(const k of bits) {
        const which = fileName(k)+" · "+p.options[k]+(d.choice===k && d.score?" · selected":"");
        detail.append(el("p",which,"record"),el("pre",row.display[k]));
      }
      const extra=el("details");
      extra.append(el("summary","Stored explicit outcomes and type digests"),el("pre",row.outputs.join("\n")));
      detail.append(extra);
      if (d.replay) {
        const {record:{report},ids}=d.replay;
        const proof=el("details"), lines=[];
        const show=(label,id)=>lines.push(explainCall(label,report.observed[id]));
        if (i>0) show("Selected file with its default",ids[i-1]);
        for(const k of bits) {
          show("Explicit "+p.options[k],report.reference[k][i]);
          show(fileName(1-k)+" with "+p.setting+" = "+p.options[k],report.override[1-k][i]);
        }
        proof.append(el("summary","Later calls with explicit arguments"+(i===0?"":" and selected default")),
          el("pre",lines.join("\n\n")));
        detail.append(proof);
      }
      if (row.read) {
        const reader = JSON.parse(row.read);
        detail.append(el("p","Native reader equality: "+(reader.native_equal?"yes":"no")+
          ". Ignoring key order: "+(reader.keys_ignored_equal?"yes":"no")+"."),el("pre",row.read));
      }
      $("calls").append(detail);
    });
  }
  function drawProof(d) {
    const p = d.project;
    replace("source"); replace("raw"); replace("metadata");
    for (const f of ["client0.py","client1.py","explicit.py","split.json"]) {
      codeSection("source",f+" · SHA-256 "+p.file_hashes[f],p.code[f]);
    }
    codeSection("raw","S8 member and SHA-256",d.lane.journal+"\n"+d.lane.digest);
    codeSection("raw","Line "+(2*d.n-1)+" · launch",d.launch);
    codeSection("raw","Line "+(2*d.n)+" · terminal",d.terminal);
    codeSection("metadata","Sequence in this schedule and full UID",d.mode+" / "+d.profile+" / "+d.n+"\n"+d.uid);
    codeSection("metadata","Model record",JSON.stringify(db.profiles[d.profile],null,2));
    codeSection("metadata","Execution record in S8 and SHA-256",p.executions+"\n"+p.execution_sha);
    if (p.readback) codeSection("metadata","Reader record in S8",p.readback);
    codeSection("metadata","S8_File.zip · SHA-256",db.archive);
    codeSection("metadata","Inspect from the extracted review archive",
       "python3.11 -ISB paper/xq6eu_tse/recount.py --mode "+d.mode+" --trace "+d.profile+" "+d.n);
  }
  function fill(id,pairs,chosen) {
    const input=$(id);
    const previous = Array.from(input.options,o=>[o.value,o.textContent]);
    if (JSON.stringify(previous)!==JSON.stringify(pairs)) {
      input.replaceChildren(...pairs.map(([id,text])=>{
        const o=el("option",text);
        o.value=id;
        return o;
      }));
    }
    input.value=chosen;
  }
  function readKey(pid) {
    return "read/"+pid+"/"+db.projects[pid].consumer.first+"/0";
  }
  let lastRead=readKey("P11");
  function drawReadback(r,focus) {
    const {pid,p,mode,paths,i,profile}=r;
    lastRead="read/"+pid+"/"+i+"/"+mode;
    fill("read-project",Object.entries(db.projects).filter(([,p])=>p.consumer)
      .map(([id,p])=>[id,id+" · "+p.name+" "+p.version]),pid);
    fill("read-call",p.calls.slice(2).map((c,i)=>[String(i+1),(i+1)+" · "+(c.same?"Equal outputs":"Different outputs")]),String(i));
    const options=pid==="P19"?[["0","Patch an empty dictionary"]]:
      [...bits.map(j=>[String(j),"Fixed at "+p.options[j]]),["own","Match each producer"]];
    fill("read-mode",options,mode);
    set("read-input",r.input);
    replace("read-paths"); replace("read-proof");
    for (const {d,row,file,read,call,producer,recovers,source} of paths) {
      const pane=el("article"), answer=JSON.parse(d.reply.reply);
      const button=el("button","Inspect "+names[profile]+" #"+d.n+" →");
      button.type="button"; button.onclick=()=>go(d.key,true);
      pane.append(el("div",fileName(row)+" probability first","fine"),
        el("h2",answer+" → "+fileName(file)+" · "+p.options[file]),
        el("div","Producer result · JSON view","eyebrow"),el("pre",JSON.stringify(producer)),
        el("p",call,"record"),el("pre",read.value,"decoded"),
        el("p",recovers?"Exact input recovered":"Input not recovered","record "+(recovers?"positive":"negative")),
        button);
      $("read-paths").append(pane);
      codeSection("read-proof",fileName(file)+" · Producer, typed readback and comparison digests",
        [source,read.typed,read.normalized].join("\n"));
    }
    const finding=el("strong",r.different?"The readbacks differ. ":"The readbacks agree. ");
    const first=r.produced?"The two files produced different results. ":"Both files produced the same result. ";
    replace("read-result",finding,el("span",first+"With this consumer, "+r.changed+" of 8 withheld inputs give different readbacks."));
    const note=pid==="P11"?
      "The coordinate order depends on both settings. With ten additional arguments drawn from release tests, coordinating the settings gives matching paths, but six of them lose input precision.":
      pid==="P19"?"A patch can contain different numbers of operations and still yield the same dictionary. An application counting events can observe the distinction.":
      "Using the wrong separator can leave a flat key where the caller expects a nested lookup. A coordinated splitter requires knowing how each dictionary was written.";
    set("read-context",note);
    set("read-coverage",names[profile]+" decisions "+paths.map(x=>x.d.n).join(" and ")+
      " both pass the original check. The two messages differ only in the order of the posterior rows. The request probability for file 0 is "+paths[0].d.score[0]+".");
    codeSection("read-proof","S8 input and explicit result · execution index "+(i+1),p.executions+"\n"+p.execution_sha);
    codeSection("read-proof","First and repeated readback files · SHA-256","evidence/consumers.jsonl\n"+
      db.receipts.initial+"\nevidence/consumers_repeat.jsonl\n"+db.receipts.repeat);
    codeSection("read-proof","From the extracted review directory","python3.11 -ISB paper/xq6eu_tse/consumers.py");
    if(focus) $("read-title").focus({preventScroll:true});
  }
  let lastMix="weights/stated/each/30", mixCache=null;
  function drawMix({arm,scope,moved},focus) {
    if(!mixCache||mixCache.arm!==arm||mixCache.scope!==scope) {
      mixCache={arm,scope,...mixSeries(db,arm,scope)};
    }
    const {points,first}=mixCache, p=arm==="posterior", avg=scope==="mean";
    lastMix="weights/"+arm+"/"+scope+"/"+moved;
    $("mix-arm").value=arm; $("mix-scope").value=scope; $("mix-limit").value=moved;
    set("mix-value",percent(moved/240));
    $("mix-limit").setAttribute("aria-valuetext",percent(moved/240));
    $("mix-cross").disabled=first<0;
    const [lo,hi]=points[moved];
    const formatted=v=>v!==0&&Math.abs(v)<0.00005?
      (v<0?"−":"+")+Math.abs(v*100).toFixed(4):change(v);
    set("mix-heading","Hidden minus "+arm+" risk");
    replace("mix-stats");
    for(const [name,v,color] of [["Equal weights",points[0][0],""],["Minimum",lo,"negative"],["Maximum",hi,"positive"]]) {
      const stat=el("div");
      stat.append(el("span",name),el("strong",formatted(v),color));
      $("mix-stats").append(stat);
    }
    // The viewBox has a fixed y-domain for a given contrast. Changing the
    // budget only moves the cross-section. Labels also work without color.
    const small=window.innerWidth<=550, width=small?330:530, h=small?187:204;
    const x=j=>39+(width-61)*j/210;
    const ymin=p?-0.005:-0.016, ymax=p?0.055:0.005;
    const y=z=>10+(h-38)*(ymax-z)/(ymax-ymin);
    const graph=svg("svg",{viewBox:"0 0 "+width+" "+h,role:"img",
      "aria-label":"Mean range at "+percent(moved/240)+" moved. "+formatted(lo)+" to "+formatted(hi)+" percentage points."});
    const line=(x1,y1,x2,y2,stroke,w)=>graph.append(svg("line",{x1,y1,x2,y2,stroke,"stroke-width":w}));
    const txt=(v,cx,cy,anchor)=>{
      const label=svg("text",{x:cx,y:cy,fill:"var(--muted)","font-size":small?12:13,"text-anchor":anchor});
      label.textContent=v; graph.append(label);
    };
    const curve=i=>points.map((v,j)=>x(j)+","+y(v[i]));
    graph.append(svg("polygon",{fill:"var(--wash)",points:curve(0).concat(curve(1).reverse()).join(" ")}));
    for(const t of (p?[0,1,2,3,4,5]:[-1.5,-1,-.5,0,.5])) {
      const pos=y(t/100);
      line(x(0),pos,x(210),pos,t===0?"var(--ink)":"var(--line)",t===0?1.15:.7);
      txt(String(t).replace("-","−"),x(0)-7,pos+4,"end");
    }
    for(const j of (small?[0,60,120,180,210]:[0,30,60,90,120,150,180,210])) {
      txt((j/2.4)+"%",x(j),h-5,"middle");
    }
    line(x(moved),8,x(moved),h-24,"var(--muted)",1);
    for(const i of bits) {
      const color=i?"var(--blue)":"var(--oxide)";
      graph.append(svg("polyline",{points:curve(i).join(" "),stroke:color,"stroke-width":2,fill:"none"}),
        svg("circle",{cx:x(moved),cy:y(points[moved][i]),r:4.3,fill:color,stroke:"white","stroke-width":1}));
    }
    replace("mix-graph",graph);
    const finding=hi<0?"All permitted means favor hiding the rate.":
      lo>0?"All permitted means favor the posterior display.":
      hi===0?"The upper bound just reaches zero.":"The range includes both signs.";
    const threshold=first<0?"No redistribution over these calls reaches zero.":
      "The first cap allowing zero is "+percent(first/240)+(avg?" on average.":" in each project.");
    replace("mix-finding",el("strong",finding+" "),el("span",threshold));
    const rule=avg?"The average limit lets some projects change more than others. ":
      "The same limit applies separately to every project. ";
    set("mix-rule",rule+(p?"The posterior comparison is descriptive. ":"Only the equal-weight estimate enters H1. ")+
      "These limits apply to the existing calls. Their real frequencies are unknown.");
    if(focus) $("mix-title").focus({preventScroll:true});
  }
  let current=index.resolve(article), pending=false;
  function show(d,focus) {
    current=d;
    const {mode,profile,n,project:p,task:t} = d;
    for(const item of document.querySelectorAll("#detail details[open]")) item.open=false;
    const choices=index.indices[mode].choices;
    set("series",mode==="main" ? "Primary schedule · "+d.lane.job : "Supplementary schedule · "+d.lane.job);
    set("title",t.pid+" / "+p.name+" "+p.version+" · #"+n);
    fill("mode",Object.entries(schedules),mode);
    fill("profile",Object.entries(names).filter(([k])=>Object.hasOwn(db.lanes[mode],k)),profile);
    fill("project",[...choices.keys()].sort().map(k=>[k,k+" "+db.projects[k].name]),t.pid);
    fill("arm",Object.entries(conditions).filter(([k])=>choices.get(t.pid).has(k)),t.arm);
    $("sequence").value=n; $("sequence").max=d.lane.records.length;
    $("sequence").title="Any sequence number from 1 to "+d.lane.records.length+" for this model and schedule";
    const pos = d.indices.indexOf(n);
    set("position", (pos+1)+" of "+d.indices.length+" in condition");
    for(const [id,dir] of [["prev",-1],["next",1]]) {
      const other=d.indices[pos+dir];
      $(id).disabled=other===undefined;
      $(id).onclick=()=>{ if (other) go(index.key(mode,profile,other),false); };
    }
    const status=[];
    if (profile==="rnj") status.push("Adjusted loader. This profile also missed the copy-B control threshold.");
    if (mode!=="main") status.push("This separate schedule contributes no responses to H1.");
    else if (t.arm!=="hidden" && t.arm!=="stated") status.push("This condition is outside the primary contrast.");
    if (t.obs===2) status.push("Both settings gave the observed result.");
    set("status",status.join(" "));
    $("read-case").hidden=!p.consumer;
    $("read-case").onclick=p.consumer?()=>go(readKey(t.pid),true):null;
    drawDecision(d); drawPrimary(d); drawMatches(d); drawCalls(d); drawProof(d);
    if (focus) $("title").focus({preventScroll:true});
  }
  function render(focus) {
    const key=location.hash.slice(1);
    if (key==="work") return;
    const d=index.resolve(key), r=readCase(db,index,key), m=mixRoute(key);
    set("notice",!d && !r && !m && key!=="" && key!=="projects" ? "No such record. Choose a project below." : "");
    $("projects").hidden=!!d||!!r||!!m;
    $("mix").hidden=!m;
    $("detail").hidden=!d;
    $("read").hidden=!r;
    $("overview").setAttribute("aria-pressed",String(!d&&!r));
    $("decision").setAttribute("aria-pressed",String(!!d));
    $("readbacks").setAttribute("aria-pressed",String(!!r));
    if (d) show(d,focus);
    else if(r) drawReadback(r,focus);
    else if(m) drawMix(m,focus);
    else {
      drawProjects();
      if (focus) $("overview-title").focus({preventScroll:true});
    }
    if(focus) window.scrollTo(0,0);
  }
  function go(key,focus) {
    if (location.hash==="#"+key) return render(focus);
    pending=focus;
    location.hash=key;
  }
  window.addEventListener("hashchange",()=>{render(pending);pending=false;});
  document.querySelector(".skip").onclick=e=>{
    e.preventDefault();
    $("work").focus();
  };
  $("scope").onchange=drawProjects; $("sort").onchange=drawProjects;
  for (const id of ["mode","profile","project","arm"]) {
    $(id).onchange=()=>go(index.select(current,$("mode").value,$("profile").value,$("project").value,$("arm").value),false);
  }
  $("jump").onsubmit=e=>{
    e.preventDefault();
    const key=index.key(current.mode,current.profile,$("sequence").valueAsNumber);
    if(index.resolve(key)) go(key,true);
  };
  $("example").onclick=()=>go(article,true);
  $("mix-open").onclick=()=>go(lastMix,true);
  $("mix-back").onclick=()=>go("projects",true);
  const mixKey=n=>"weights/"+$("mix-arm").value+"/"+$("mix-scope").value+"/"+n;
  $("mix-limit").oninput=()=>drawMix(mixRoute(mixKey($("mix-limit").value)),false);
  $("mix-scope").onchange=$("mix-arm").onchange=$("mix-limit").onchange=()=>go(mixKey($("mix-limit").value),false);
  $("mix-reset").onclick=()=>go(mixKey(0),false);
  $("mix-cross").onclick=()=>{ if (mixCache.first>=0) go(mixKey(mixCache.first),false); };
  window.addEventListener("resize",()=>{ if (!$("mix").hidden) drawMix(mixRoute(lastMix),false); });
  $("readbacks").onclick=()=>go(lastRead,true);
  $("read-project").onchange=()=>go(readKey($("read-project").value),false);
  $("read-call").onchange=$("read-mode").onchange=()=>{
    go("read/"+$("read-project").value+"/"+$("read-call").value+"/"+$("read-mode").value,false);
  };
  $("back").onclick=$("overview").onclick=()=>go("projects",true);
  $("decision").onclick=()=>go(current.key,true);
  const s=db.summary;
  set("why-delta",change(s.exact_delta));
  fill("why-profile",[["panel","Three profiles combined"],...Object.keys(db.lanes.main).map(id=>[id,names[id]])],"panel");
  fill("why-project",[["all","All projects"],...Object.entries(db.projects).map(([id,p])=>[id,id+" · "+p.name])],"all");
  $("why-project").onchange=$("why-profile").onchange=drawWhy;
  fill("ord-profile",[["panel","Three profiles combined"],...Object.keys(db.lanes.main).map(id=>[id,names[id]])],"panel");
  fill("ord-project",[["all","All projects"],...Object.entries(db.projects).map(([id,p])=>[id,id+" · "+p.name])],"all");
  $("ord-project").onchange=$("ord-profile").onchange=drawOrder;
  $("ord-p").oninput=drawMixture;
  $("ord-reset").onclick=()=>resetOrder("all");
  $("ord-case").onclick=()=>resetOrder("P09");
  $("ordering").ontoggle=()=>{ if ($("ordering").open && !selection) drawOrder(); };
  drawWhy();
  set("effect",change(s.exact_delta)+" pp");
  $("effect").className=s.delta_pp>0?"positive":"negative";
  set("interval","95% project interval ["+change(s.exact_low)+", "+change(s.exact_high)+"]");
  set("total",db.total.toLocaleString("en-US")+" recorded responses · "+Object.keys(db.projects).length+" projects");
  render(false);
}

if (typeof module!=="undefined" && module.exports)
  module.exports={indexEvidence,explainCall,explainEffect,fields,asUid,number,change,percent,orderedOptions,
                  readCase,mixSeries,mixRoute,article,mount,orderPairs,orderSummary,orderMixture};
if (typeof document!=="undefined") mount(JSON.parse(document.getElementById("evidence").textContent));
