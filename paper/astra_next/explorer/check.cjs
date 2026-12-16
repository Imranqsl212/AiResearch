"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const {createHash}=require("node:crypto");
const {validate,stateOf}=require("./app.js");
const input=process.argv[2]||path.join(__dirname,"index.html");
const page=fs.readFileSync(input,"utf8");
const raw=page.split('<script type="application/json" id="evidence">')[1].split("</script>")[0];
assert.equal(/[<>&]/.test(raw),false);
const data=JSON.parse(raw);
assert.equal(data.example,Boolean(process.argv[2]));
assert.equal(page.split("<script>").length,2);
assert.equal(page.split("</script>").length,3);
assert.equal(page.split("<script>")[1].split("</script>")[0],fs.readFileSync(path.join(__dirname,"app.js"),"utf8"));
const hash=value=>createHash("sha256").update(value,"utf8").digest("hex");
const index=validate(data);
for(const [id,[p,cue,mode]] of index){
  const row=stateOf(data,p,cue,mode,"strict");
  assert.equal(row.reply.id,id);
  assert.equal(hash(row.prompt),row.reply.prompt);
  assert.equal(hash(row.answer),row.reply.response);
  assert.equal(row.reply.valid || row.y===null,true);
  assert.equal(row.k+row.r,row.action==="Keep" ? row.w : row.action==="Switch" ? 10-row.w : 0);
  if(!row.reply.valid)assert.equal(stateOf(data,p,cue,mode,"guarded").action,"Keep");
  if(row.trace){
    for(const side of [0,1]){
      const bad=row.trace.output.flatMap(([s,v],j)=>s==="ok"&&v===row.project.calls[j].expects[side]?[]:[j]);
      assert.deepEqual(bad,row.trace.errors[side]);
      const fails=row.trace.failures[side];
      if(fails!==null)assert.equal(fails.length===0,row.trace.tree.passes[side]);
    }
  }
}
const wrong=data.experiments.t.totals["edit-guarded-raw"];
wrong.working_mass+=1;
assert.throws(()=>validate(data),/Counter mismatch/);
wrong.working_mass-=1;
const group=Object.values(data.experiments).flatMap(p=>Object.values(p.groups))
  .map(g=>g.replies.edit).find(r=>r.valid&&r.joint!==null);
assert.ok(group);
data.tests[group.test].output[0]=["missing",null];
assert.throws(()=>validate(data),/behavior/);
console.log(data.example?"Scripted fixtures":"Sealed answers",index.size,
  "prompt and response hashes, delivery policies, aggregate masses and recorded check outcomes verified");
