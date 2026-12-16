"use strict";
// Compare browser arithmetic with a closed form, and behavior with release fingerprints.
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const {createHash}=require("node:crypto");
const {runInNewContext}=require("node:vm");
const assert=require("node:assert/strict");
const page=readFileSync(join(__dirname,"versions.html"),"utf8");
const reference=JSON.parse(readFileSync(join(__dirname,"../usage_evidence/releases.json"),"utf8"));
const data=JSON.parse(page.split('id="data" type="application/json">')[1].split("</script>")[0]);
const script=page.split('<script id="math">')[1].split("</script>")[0];
const {snake,decide}=runInNewContext(script+"\n({snake,decide})",Object.create(null));
const cases=new Set(data.extra);
function generate(s){
  cases.add(s);
  if(s.length<6)for(const c of "aA0_-")generate(s+c);
}
generate("");
const domain=[...cases].sort();
assert.equal(domain.length,reference.domain);
assert.equal(domain.length,19596);
for(let i=0;i<4;i++){
  const ys=domain.map(x=>snake(x,data.flags[i]));
  assert.equal(createHash("sha256").update(JSON.stringify(ys)).digest("hex"),reference.fingerprints[i]);
  for(const [x,y] of Object.entries(reference.answers))assert.equal(snake(x,data.flags[i]),y[i]);
  assert.equal(snake("ItemCount",data.flags[i]),"item_count");
}
function* groups(k,s=[],next=0){
  if(s.length===k)yield s;
  else for(let j=0;j<=next;j++)yield* groups(k,[...s,j],Math.max(j+1,next));
}
function optimum(xs){
  return xs.map((_,i)=>i).filter(i=>xs[i]===Math.min(...xs));
}
let n=0;
for(const k of [2,3,4]){
  const ids=Array.from({length:k},(_,i)=>i);
  for(let mask=1;mask<1<<k;mask++){
    const ok=ids.filter(i=>(mask>>i)&1);
    for(const labels of groups(k)){
      const c=ok.length,l=new Set(ok.map(i=>labels[i])).size;
      for(let q=0;q<=100;q++,n++){
        const fee=n%101,ask=Math.floor(n/4)%101;
        const z=decide(k,ok,q,labels,fee,ask);
        const D=100*(k-1)*c;
        function hit(r){
          if(q*k>=100)return (100-q)*c+(q*k-100)*r;
          return c===k&&r===1 ? D/k : (100-q)*c;
        }
        assert.equal(z.count,D);
        assert.equal(z.gain,100*(hit(l)-hit(1)));
        const costs=[100*(D-hit(1)),100*(D-hit(l))+D*fee,D*ask];
        assert.deepEqual([...z.losses],costs);
        assert.deepEqual([...z.winners],optimum(costs));
        assert.equal(z.second.branches.length,l);
        for(const b of [z.first,...z.second.branches]){
          const group=ok.filter(i=>b===z.first||labels[i]===b.output);
          const p=ids.map(i=>(100-q)*group.length+(group.includes(i)?q*k-100:0));
          assert.deepEqual([...b.row],p);
          assert.deepEqual([...b.picks],optimum(p.map(v=>-v)));
          assert.equal(b.size,100*(k-1)*group.length);
        }
      }
    }
  }
}
assert.equal(n,26866);
console.log("Release lab verified on",4*cases.size,"returns and",n,"runner scenarios.");
