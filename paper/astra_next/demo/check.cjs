"use strict";
// Offline numerical cross-check by summing elementary events, without browser libraries.
const fs=require("node:fs");
const path=require("node:path");
const vm=require("node:vm");
const assert=require("node:assert/strict");
const page=fs.readFileSync(path.join(__dirname,"index.html"),"utf8");
const script=page.split('<script id="calculation">')[1].split("</script>")[0];
const calculate=vm.runInNewContext(script+"\ncalculate",Object.create(null));
const data=JSON.parse(page.split('id="data">')[1].split("</script>")[0]);
for(const [n,word] of data.example.runs.entries()){
  assert.equal(word.length,10);
  assert.equal([...word].filter((x,i)=>x===data.example.request[i]).length,n);
}
for(const series of data.series){
  assert(series.columns.length>0);
  for(const [label,...cells] of series.rows){
    assert(label.length>0);
    assert.equal(series.columns.length,cells.length);
    for(const entry of cells)if(entry!==null){
      const [m,n]=entry;
      assert(Number.isInteger(n)&&Number.isInteger(m)&&n>0&&m>=0&&m<=n);
    }
  }
}
// The reset mixture is formed before observing the producer. The original part
// has two pseudocounts, the reset part consists of three equally large fair decks.
function enumerate(s){
  const out={KEEP:0,SWITCH:0,ASK:0};
  let total=0,bWanted=0;
  const decks=s.regime==="deck"?[[s.n,10-s.n]]:[[s.n+1,11-s.n]];
  if(s.regime==="reset")decks.push([6,6],[6,6],[6,6]);
  for(const [matches,opposites] of decks){
    for(const want of ["A","B"]){
      const prior=want==="A"?100-s.prior:s.prior;
      const compatible=want==="B"?matches:opposites;
      for(const answer of [true,false])for(const succeeds of [true,false]){
        const mass=prior*compatible*(answer?s.arrival:100-s.arrival)*(succeeds?s.delivery:100-s.delivery);
        total+=mass;
        if(want==="B")bWanted+=mass;
        const deploy=succeeds?"B":s.failure==="restore"?"A":"X";
        const cost=letter=>want===letter?0:want==="A"?s.damage:s.miss;
        out.KEEP+=mass*cost("A");
        out.SWITCH+=mass*cost(deploy);
        out.ASK+=mass*(s.fee+cost(answer&&want==="B"?deploy:"A"));
      }
    }
  }
  return {out,bWanted,total};
}
let scenarios=0;
for(let n=0;n<=10;n++)for(const regime of ["deck","sample","reset"])
for(const prior of [5,20,50,75,95])for(const damage of [25,100,300])
for(const miss of [25,100,300])for(const delivery of [0,50,95,100])
for(const arrival of [0,80,100])for(const fee of [0,5,20,45,100])
for(const failure of ["broken","restore"]){
  const scenario={n,regime,prior,damage,miss,delivery,arrival,fee,failure};
  const actual=calculate(scenario), expected=enumerate(scenario);
  const {out,bWanted,total}=expected;
  assert.equal(total,actual.denominator);
  assert.equal(actual.b,bWanted/total);
  for(const act of ["KEEP","SWITCH","ASK"])assert.equal(actual.loss[act],out[act]);
  const winning=Object.entries(out).filter(([k,v])=>v===Math.min(...Object.values(out))).map(([k])=>k);
  assert.deepEqual(Array.from(actual.winners),winning);
  scenarios++;
}
for(const [prior,n] of [[0,10],[100,0]])assert.throws(()=>calculate({prior,n,regime:"deck"}),/Impossible/);
console.log("Verified",scenarios,"decision scenarios using elementary events, two impossible displays and all embedded cell shapes.");

const obs=data.observations, choices=new Map();
assert.equal(obs.contexts.length,16);
const grand={Raw:[0,0,0],Map:[0,0,0],Flags:[0,0,0]};
const flips=[0,0,0], toward=[0,0,0], away=[0,0,0];
for(const ctx of obs.contexts){
  assert.equal(ctx.rows.length,60);
  const coverage=new Set();
  assert.equal(ctx.pairs.length,80);
  for(const [i,p] of ctx.pairs.entries()){
    const [x,y]=p.map(j=>ctx.rows[j]);
    assert.equal(x.n,4);
    assert.equal(y.n,6);
    assert.equal([...x.word].filter((l,j)=>l!==y.word[j]).length,i<50?2:10);
    if(i<50){
      assert.equal([...x.word].sort().join(""),[...y.word].sort().join(""));
      for(let k=0;k<3;k++){
        const a=x.choices.Raw[k],b=y.choices.Raw[k];
        if(a!==b)(b===ctx.producer?toward:away)[k]++;
      }
    }else{
      for(const id of p)coverage.add(id);
      for(let k=0;k<3;k++)flips[k]+=Number(x.choices.Raw[k]!==y.choices.Raw[k]);
    }
  }
  assert.equal(coverage.size,60);
  for(const row of ctx.rows){
    const flags=[...row.word].map((v,i)=>v===ctx.requested[i]?"Y":"N");
    assert.equal(flags.filter(x=>x==="Y").length,row.n);
    for(const layout of ["Raw","Map","Flags"]){
      const [pre,end]=ctx.templates[layout];
      const prompt=pre+(layout==="Flags"?flags:[...row.word]).join(" ")+end;
      assert(!choices.has(prompt));
      assert(/^[AB]{3}$/.test(row.choices[layout]));
      choices.set(prompt,row.choices[layout]);
      for(let k=0;k<3;k++)grand[layout][k]+=Number((row.choices[layout][k]===ctx.producer)===(row.n===6));
    }
  }
}
assert.equal(choices.size,2880);
assert.deepEqual(grand,{Raw:[480,487,482],Map:[481,477,481],Flags:[484,480,480]});
assert.deepEqual(flips,[0,63,28]);
assert.deepEqual(toward,[0,27,15]);
assert.deepEqual(away,[0,9,6]);
console.log("All 1280 pairs and 8640 decisions reproduced from the browser file.");
if(process.argv.includes("--sealed")){
  const zlib=require("node:zlib");
  for(const [k,model] of [..."qgt"].entries()){
    const folder=path.join(__dirname,"..","runs","panel_"+model);
    const read=name=>zlib.gunzipSync(fs.readFileSync(path.join(folder,name+".jsonl.gz"))).toString("utf8").trim().split("\n").map(s=>JSON.parse(s));
    const receipts=new Map(read("events").filter(e=>e.status==="received").map(e=>[e.trial_id,e]));
    const found=new Set();
    for(const r of read("plan")){
      if(!["raw","flags"].includes(r.meta.arm))continue;
      assert(choices.has(r.prompt));
      assert.equal(JSON.parse(receipts.get(r.trial_id).response).answer,choices.get(r.prompt)[k]);
      found.add(r.prompt);
    }
    assert.equal(found.size,choices.size);
  }
  console.log("Every decoded choice and literal message matches the sealed profiles.");
}
