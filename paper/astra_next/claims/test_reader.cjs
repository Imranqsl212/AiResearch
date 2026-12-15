"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {join}=require("node:path");
const {pathToFileURL}=require("node:url");
const records=require("./ledger.json");
const displays=require("../article/index.json").claims;
const url=pathToFileURL(join(__dirname,"index.html")).href;
(async()=>{
  const b=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  const issues=[];
  try{
    async function open(width,mobile=false,hash=""){
      const p=await b.newPage({offline:true,isMobile:mobile,hasTouch:mobile,viewport:{width,height:800}});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text())});
      p.on("pageerror",e=>issues.push(e.message));
      await p.goto(url+hash);
      return p;
    }
    async function capture(p,name){
      if(process.env.SHOTS)await p.screenshot({path:join(process.env.SHOTS,name+".png")});
    }
    const p=await open(1280);
    await capture(p,"claims");
    async function visible(){
      return (await p.locator(".record:not([hidden])").evaluateAll(xs=>xs.map(x=>x.id.slice(6)))).sort();
    }
    assert.deepEqual(await visible(),Object.keys(records).sort());
    for(const [key,claims] of Object.entries(displays)){
      await p.locator("#display").selectOption(key);
      assert.deepEqual(await visible(),claims.slice().sort());
    }
    await p.locator("#clear").press("Enter");
    await p.locator("#query").fill("Pydantic");
    assert.ok((await visible()).includes("third_release"));
    await p.locator("#kind").selectOption("control");
    await p.locator("#claim-third_release > summary").press("Enter");
    const select=p.locator("#claim-third_release .runner button");
    await select.press("Space");
    assert.equal(await p.evaluate(()=>window.getSelection().toString()),records.third_release.command);
    await p.locator("#query").fill("zz2974500");
    assert.deepEqual(await visible(),[]);
    assert.ok(await p.locator("#empty").isVisible());
    await p.locator("#clear").click();
    const saved=await p.evaluate(()=>{
      const entries={};
      for(const d of document.querySelectorAll(".record")){
        d.open=true;
        for(const h of d.querySelectorAll("details"))h.open=true;
        entries[d.id.slice(6)]=[d.querySelector(".sentence").textContent,d.querySelector(".runner code").textContent,
          [...d.querySelectorAll("li")].map(x=>x.querySelector(".path").textContent+"#"+x.querySelector(".digest code").textContent)];
      }
      return entries;
    });
    for(const [k,v] of Object.entries(records)){
      assert.deepEqual(saved[k],[v.claim,v.command,v.evidence.map(e=>e.key+"#"+e.sha256)]);
    }
    for(const width of [320,360,390,440,441,560,561,640,760,840,841,900,1060,1440]){
      await p.setViewportSize({width,height:820});
      const bad=await p.evaluate(()=>Array.from(document.querySelectorAll(
        "html,body,.heading,.source li,.runner,code,.digest,.row,.sentence,.unit,.inside"
      )).filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)
        .map(e=>[e.className,e.textContent.slice(0,25),e.scrollWidth-e.clientWidth]));
      if(bad.length)issues.push([width,bad.slice(0,2)]);
    }
    const m=await open(390,true,"#claim-raw_policy");
    await m.locator("#claim-raw_policy .runner").waitFor({state:"visible"});
    await capture(m,"claims-sm");
    await m.locator("#claim-raw_policy > summary").tap();
    assert.equal(await m.locator("#claim-raw_policy .runner").isVisible(),false);
    await m.locator('a[href="#reading"]').tap();
    assert.ok(await m.locator("#reading p").first().isVisible());
    assert.deepEqual(issues,[]);
    console.log("Offline register verified at 14 widths.",Object.keys(records).length,"records.");
  }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
