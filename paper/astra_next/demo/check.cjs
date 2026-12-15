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
{
  const fn=page.split('<script id="probe-calculation">')[1].split("</script>")[0];
  const bounds=vm.runInNewContext(fn+"\nreplayBounds",Object.create(null));
  const req=data.example.request;
  let count=0;
  for(const item of data.probes){
    const ran=data.example.runs[item.matches];
    const decks=[];
    for(let mask=0;mask<1024;mask++){
      const code=[...req].map((_,i)=>(mask>>i)&1?"B":"A");
      const all=[...req,...req].map((a,i)=>[i<10?a:a==="A"?"B":"A",i<10?ran[i]:code[i-10]]);
      if(all.filter(([a,b])=>b==="B").length===10){
        decks.push({code,t:all.filter(([a,b])=>a==="B"&&b==="B").length});
      }
    }
    for(const name of ["stated","other","tie"]){
      for(let mask=0;mask<1024;mask++){
        const checks={};
        for(let i=0;i<10;i++)if((mask>>i)&1)checks[i]=item[name][i];
        const idx=Object.keys(checks);
        const ts=decks.filter(x=>idx.every(i=>x.code[i]===checks[i])).map(x=>x.t);
        const {lo,hi}=bounds(req,ran,checks);
        assert.equal(lo,Math.min(...ts));
        assert.equal(hi,Math.max(...ts));
        assert.equal(new Set(ts).size,hi-lo+1);
        if(mask===1023)assert.equal(lo,name==="tie"?5:name==="other"?10-item.matches:item.matches);
        if(name==="stated")assert.equal(idx.length<3&&(lo>5||hi<5),false);
        count++;
      }
    }
  }
  assert.equal(count,6144);
  console.log("Checked all 6144 probe sets for both logs and three runner rules.");
}
{
  const guide=JSON.parse(fs.readFileSync(path.join(__dirname,"..","fieldguide","values.json"),"utf8"));
  const presets=vm.runInNewContext("("+page.split("const presets=")[1].split(";")[0]+")",Object.create(null));
  const defaults={runner:"Iris",prior:50,damage:100,miss:100,delivery:100,arrival:80,failure:"break",regime:"deck"};
  for(const [i,key] of ["four","six","ask","risk"].entries()){
    const args={...defaults,...presets[key]};
    const {loss,winners,denominator}=calculate({...args,n:args.iris});
    assert.equal(winners.length,1);
    assert.deepEqual(guide.rows[i],[args.iris+"/10",args.delivery+"%",String(args.fee),
      ...["KEEP","SWITCH","ASK"].map(k=>String(loss[k]/denominator)),winners[0]]);
  }
  console.log("All four worked decisions agree with the one-page guide.");
}
{
  const code=page.split('<script id="question-calculation">')[1].split("</script>")[0];
  const fit=vm.runInNewContext(code+"\nmatchingVersions",Object.create(null));
  const book=JSON.parse(fs.readFileSync(path.join(__dirname,"..","mechanical","questions.json"),"utf8"));
  assert.deepEqual(data.questions,book);
  const {ordering,truncation}=book;
  assert.deepEqual(ordering.map(r=>r.arguments[0]),[[137,137],[137,211]]);
  const candidates={installed:[true,true],strict:[false,true],reverse:[true,false]};
  const choices=[null,true,false,"other"];
  for(const a of choices)for(const b of choices){
    const expected=Object.keys(candidates).filter(name=>
      (a===null||candidates[name][0]===a)&&(b===null||candidates[name][1]===b));
    assert.deepEqual(Array.from(fit(ordering,[a,b])).sort(),expected.sort());
  }
  assert.equal(truncation.length,8);
  for(const item of truncation){
    const [s,k]=item.arguments;
    assert.deepEqual([s,k],["a "+"x".repeat(k-1)+" b",item.budget]);
    assert.equal(s.length,item.minimum);
    assert.deepEqual(item.answers,{installed:"a b",save_order:"a",word_boundary:s.substring(0,k)});
    for(const [name,value] of Object.entries(item.answers))assert.deepEqual(Array.from(fit([item],[value])),[name]);
    assert.equal(fit([item],[null]).length,3);
    assert.equal(fit([item],["other"]).length,0);
  }
  assert.throws(()=>fit(ordering,[true]));
  console.log("30 program returns and 56 possible client reply states verified.");
}
{
  const code=page.split('<script id="tree-calculation">')[1].split("</script>")[0];
  const compareReads=vm.runInNewContext(code+"\ncompareReads",Object.create(null));
  const theoretical={
    fixed210:[[140,140],[146,152],[155,169],[168,188],[178,208],[192,210]],
    full420:[[280,280],[280,280],[310,310],[310,310],[350,350],[350,350]],
    bit210:[[140,140],[155,155],[155,155],[175,175],[175,175],[210,210]],
    quad60:[[40,40],[40,40],[46,46],[48,60],[54,60],[58,60]],
    cycle40:[[28,28],[28,28],[40,40],[40,40],[40,40],[40,40]]
  };
  assert.deepEqual(Object.keys(data.limits).sort(),Object.keys(theoretical).sort());
  let traces=0;
  for(const [name,levels] of Object.entries(theoretical)){
    const test=data.limits[name];
    assert.equal(new Set(test.rows).size,Number(name.match(/\d+/)[0]));
    for(const [offset,hits] of levels.entries()){
      const k=offset+3,{results,diff}=compareReads(test,k);
      const observed=[0,0],different=[];
      const path=new Map();
      for(const [index,r] of results.entries()){
        assert.equal(r.word,test.rows[index]);
        assert.match(r.word,/^[01]{10}$/);
        assert.equal(r.goal,[...r.word].reduce((n,x)=>n+Number(x),0));
        assert([4,6].includes(r.goal));
        for(const [j,rule] of r.rules.entries()){
          const {columns,guess}=rule;
          assert(columns.length<=k&&columns.length===new Set(columns).size);
          if(j===0)assert.equal(columns.join(),results[0].rules[0].columns.join());
          let answers="";
          for(const c of columns){
            assert(Number.isInteger(c)&&c>=0&&c<10);
            if(j===1){
              if(path.has(answers))assert.equal(path.get(answers),c);
              path.set(answers,c);
            }
            answers+=r.word[c];
          }
          if(j===1){
            if(path.has(answers))assert.equal(path.get(answers),null);
            path.set(answers,null);
          }
          const compatible=results.filter(q=>columns.every(c=>q.word[c]===r.word[c]));
          const low=compatible.filter(q=>q.goal===4).length;
          assert.equal(rule.four,low);
          assert.equal(rule.six,compatible.length-low);
          assert.equal(guess,2*low>=compatible.length?4:6);
          observed[j]+=Number(guess===r.goal);
          traces++;
        }
        if(r.rules[0].guess!==r.rules[1].guess)different.push(index);
      }
      assert.deepEqual(observed,hits);
      assert.deepEqual([...diff],different);
    }
  }
  assert.equal(traces,11280);
  console.log("Reconstructed",traces,"fixed and adaptive paths, including each decision and tie.");
}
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
