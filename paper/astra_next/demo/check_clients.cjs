"use strict";
const assert=require("node:assert/strict");
const {join}=require("node:path");
const {readFileSync}=require("node:fs");
const {runInNewContext}=require("node:vm");
const page=readFileSync(join(__dirname,"clients.html"),"utf8");
const {rows,counts,reject}=JSON.parse(page.split('id="cases">')[1].split("</script>")[0]);
const logic=page.split('<script id="logic">')[1].split("</script>")[0];
const {inspectPair,eligible}=runInNewContext(logic+"\n({inspectPair,eligible})",Object.create(null));
const found={2:0,3:0,4:0};
function decimal(n) {
  const a=Math.floor(n/10),b=n%10;
  return [true,false,(a+b)%3===0 && b%2===0,b!==a && b!==0];
}
const veto=[];
for(let i=10;i<100;i++){
  const hi=i+Math.floor(i/10)*6;
  assert.deepEqual(rows[i],decimal(i).map(d=>d?i:hi));
  if(decimal(i).slice(2).every(Boolean))veto.push(String(i));
  for(let j=10;j<100;j++){
    const keys=decimal(i).map((x,k)=>2*x+Number(decimal(j)[k]));
    const size=new Set(keys).size;
    const test=inspectPair(rows,i,j);
    assert.equal(test.size,size);
    assert.deepEqual([...test.repeats],keys.map(x=>keys.filter(y=>y===x).length>1));
    for(let m=0;m<2;m++)assert.deepEqual([...eligible(rows,i,j,m)],keys.map(k=>k===keys[m]));
    if(i<j)found[size]++;
  }
}
assert.deepEqual(reject,veto);
assert.deepEqual(counts,found);
assert.deepEqual(found,{2:1982,3:1779,4:244});
console.log("Verified all 8,100 ordered input pairs and both requirements.");
