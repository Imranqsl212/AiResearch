"use strict";
const assert=require("node:assert/strict");
const path=require("node:path");
const read=file=>require("node:fs").readFileSync(path.join(__dirname,file),"utf8");
const compare=require("./orders.js");
const page=read("orders.html");
assert.ok(page.includes("<script>"+read("orders.js")+"</script>"));
const records=JSON.parse(page.match(/id="records">([^\n]+)<\/script>/)[1]);
const report=JSON.parse(read("../mailbox_control/prices.json"));
const explorer=read("../explorer/index.html");
let cases=0;
const linked=new Set();
for(const p of ["t","g"]) {
  const rows=records[p];
  assert.equal(rows.length,40);
  for(const row of rows){
    for(const r of [...row.one,...row.edit]){
      assert.ok(explorer.includes(r.id));
      linked.add(r.id);
    }
  }
  for(const [name,v] of Object.entries(report[p].costs)){
    if(name==="equal_owner")continue;
    let skip=name==="all"?"":name.slice(5);
    const [n,c,a,b]=[v.total,v.collisions,v.damage,v.missed].map(Number);
    const offered=report[p].rows.filter((r,i)=>r.offered&&rows[i].owner!==skip).length;
    for(let price=25;price<=700;price++){
      const x=compare(rows,skip,price);
      assert.deepEqual([x.n,x.same,x.damage,x.miss],[n,c,a,b]);
      assert.equal(x.losses.client,(n-offered)*100);
      assert.equal(x.losses.one,a*price+b*100);
      assert.equal(x.losses.ideal,Math.min(price*c,100*c));
      assert.deepEqual(x.range,v.wins.map(item=>item==="infinity"?"∞":item));
      cases++;
    }
  }
}
assert.equal(cases,13520);
assert.equal(linked.size,320);
console.log(cases,"price settings verified,",linked.size,"unique trial links.");
