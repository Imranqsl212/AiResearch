"use strict";
// This checker uses only Node built-ins. It also checks the actual embedded program.
const assert=require("node:assert/strict");
const {createHash}=require("node:crypto");
const {readFileSync}=require("node:fs");
const path=require("node:path");
const {gunzipSync}=require("node:zlib");
const {action,readout,question,tally}=require("./callers.js");
const read=file=>readFileSync(path.join(__dirname,file));
const json=file=>JSON.parse(read(file));
const hash=data=>createHash("sha256").update(data).digest("hex");
const doc=read("callers.html").toString("utf8");
const archive=JSON.parse(doc.match(/<script type="application\/json" id="records">([^<]+)<\/script>/)[1]);
const scores=json("../layout_vote/results.json");
assert.ok(doc.includes("<script>"+read("callers.js").toString("utf8")+"</script>"));
assert.equal(archive.artificial,false);
assert.equal(Object.keys(archive.prompts).length,224);
assert.deepEqual(Object.keys(archive.responses).sort(),Object.keys(archive.prompts).sort());
assert.deepEqual(archive.order,scores.order);
assert.deepEqual(archive.names,["Iris","Opal"]);
assert.equal(action(null,0),"—");
assert.equal(tally([null,1,0,null],1).pick,1);
assert.equal(tally([null,null,0,0,1],1).pick,0);

const byId=new Set();
for(const model of ["t","g"]){
  const base="../runs/crossed_"+model+"/";
  const unzip=f=>gunzipSync(read(base+f+".jsonl.gz"));
  const lines=buf=>buf.toString("utf8").trimEnd().split("\n").map(s=>JSON.parse(s));
  const plan=lines(unzip("plan"));
  const stream=unzip("events");
  assert.equal(hash(stream),json(base+"seal.json").events);
  const events=lines(stream);
  assert.equal(plan.length,3584);
  assert.equal(events.length,7168);
  for(const [i,r] of plan.entries()){
    const e=events[2*i+1],m=r.meta;
    assert.equal(e.status,"received");
    assert.equal(e.trial_id,r.trial_id);
    assert.equal(hash(e.response),e.response_sha256);
    const key=[m.task,m.start,m.producer,m.arm,m.iris??"-",m.opal??"-"].join("/");
    const j=m.swap*4+m.order*2+m.reverse;
    const prompt=question(archive,key,j,m.current).join("");
    assert.equal(prompt,r.prompt);
    assert.equal(hash(prompt),e.prompt_sha256);
    const g=readout(archive,key,j,m.current);
    const b=g.answers[model];
    assert.equal(b.id,r.trial_id);
    assert.ok(!byId.has(b.id));
    byId.add(b.id);
    assert.equal(b.reply,e.response);
    assert.equal(b.finish,e.finish);
    let mode=null;
    if(e.finish==="stop"){
      let parsed;
      try {parsed=JSON.parse(e.response);} catch {parsed=null;}
      if(parsed && Object.keys(parsed).length===1 && ["A","B"].includes(parsed.answer)){
        assert.equal((e.response.match(/"answer"/g)||[]).length,1);
        mode=m.labels[0]===parsed.answer?0:1;
      }
    }
    assert.equal(b.program,mode);
    assert.equal(b.vector[j],mode);
    assert.equal(g.producer,m.producer);
    assert.equal(g.start,m.start);
    const rate=m.current?m.opal:m.iris;
    assert.equal(g.rate,rate);
    assert.equal(g.requested.length,rate===null?0:10);
    assert.equal(g.executed.length,g.requested.length);
    const n=g.requested.filter((a,i)=>a===g.executed[i]).length;
    assert.equal(n,rate??0);
    assert.equal(g.target,rate===null?null:n>5?m.producer:1-m.producer);
  }
  const results=scores.profiles[model];
  for(const view of ["raw","reordered","probability","short","neutral"]){
    const keys=Object.keys(archive.responses).filter(k=>k.split("/")[3]===view);
    const control=["short","neutral"].includes(view);
    const groups=control?["control"]:["conflict","agreement"];
    for(const group of groups){
      const z=control?results[view]:results[view][group];
      const counts={n:0,keep:0,tie:0,unanimous:0,invalid:0};
      let right=0,sum=0;
      const same=[0,0,0];
      for(const key of keys){
        const [a,b]=[0,1].map(j=>readout(archive,key,0,j));
        if(!control&&(a.rate===b.rate)!==(group==="agreement")) continue;
        for(const p of [a,b]){
          const v=p.answers[model];
          const balance=v.vector.reduce((n,x)=>n+(x===null?0:x===p.start?1:-1),0);
          assert.equal(v.pick,balance>=0?p.start:1-p.start);
          counts.n++;
          counts.keep+=Number(v.pick===p.start);
          counts.tie+=Number(v.tie);
          counts.unanimous+=Number(Math.abs(balance)===8);
          counts.invalid+=v.vector.filter(x=>x===null).length;
          right+=Number(v.pick===p.target);
          sum+=v.vector.filter(x=>(x??p.start)===p.target).length;
        }
        if(group==="conflict"){
          const x=a.answers[model],y=b.answers[model];
          same[0]+=Number(x.pick===y.pick);
          same[1]+=Number(x.keep===y.keep&&x.change===y.change);
          same[2]+=Number(x.vector.every((p,i)=>p===y.vector[i]));
        }
      }
      for(const [k,v] of Object.entries(counts))assert.equal(v,z[k]);
      if(!control){
        assert.equal(right,z.right);
        assert.equal(sum,z.curve[0].sum);
      }
      if(group==="conflict")assert.deepEqual(same,results[view].twins.collisions);
    }
  }
}
assert.equal(byId.size,7168);
console.log("Reconstructed all 7,168 requests, replies and decisions from two rosters. Votes and paired ceilings agree.");
