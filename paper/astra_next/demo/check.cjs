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
