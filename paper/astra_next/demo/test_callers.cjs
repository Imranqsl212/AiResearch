"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
const url=pathToFileURL(process.argv[2]||path.join(__dirname,"callers.html")).href;
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  try{
    const issues=[];
    const ctx=await browser.newContext({offline:true,viewport:{width:1420,height:1050}});
    const p=await ctx.newPage();
    p.on("pageerror",e=>issues.push(e.message));
    p.on("console",m=>{if(m.type()==="error")issues.push(m.text());});
    p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
    p.setDefaultTimeout(3500);
    const get=s=>p.locator(s).textContent();
    const count=s=>p.locator(s).count();
    const snap=async name=>{
      if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,"callers-"+name+".png"),fullPage:true});
    };
    const fit=async()=>{
      const errors=await p.evaluate(()=>[...document.querySelectorAll(
        "body,main,header,footer,.factors,.runner,.cards,.boxes,.vote,.log,dd,section,h1,h2,p,button,details")]
        .filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2)
        .map(e=>[e.tagName,e.id||e.className,e.scrollWidth,e.clientWidth]));
      assert.deepEqual(errors,[]);
    };
    await p.goto(url);
    await p.waitForSelector(".vote");
    assert.match(await get(".status"),process.argv[2]?/Artificial/:/7,168 recorded/);
    assert.equal(await count(".boxes span"),32);
    assert.equal(await count(".picked"),4);
    assert.equal(await count(".receipt code"),4);
    assert.equal(await count(".source:first-child .yes"),9);
    assert.equal(await count(".source:last-child .yes"),1);
    assert.match(await get(".source:first-child .answer"),/^Keep/);
    assert.match(await get(".source:last-child .answer"),/^Switch/);
    await fit();
    await snap("large");
    await p.click("#prompt summary");
    const first=await get("#text");
    await p.check('input[value="1"]');
    assert.equal(await get("#text"),first.replace("Today Iris","Today Opal"));
    await p.selectOption("#start","1");
    await p.selectOption("#producer","1");
    await p.selectOption("#rates","19");
    await p.selectOption("#task","C50");
    await p.selectOption("#view","probability");
    await p.click("#choice button:last-child");
    await p.waitForURL(url+"#C50/1/1/probability/19/7");
    assert.equal(await count(".picked:last-child"),4);
    assert.equal(await count(".source:last-child .yes"),9);
    assert.match(await get("#text"),/Opal probability of running the requested mode: 9\/10/);
    assert.match(await get(".source:first-child .answer"),/^Switch/);
    const receipts=await get("#receipts");
    await p.reload();
    assert.equal(await get("#receipts"),receipts);
    await p.click("#prompt summary");
    for(const view of ["reordered","short","neutral","raw","probability"]){
      await p.selectOption("#view",view);
      const hidden=["short","neutral"].includes(view);
      assert.equal(await count(".cards b"),hidden?0:40);
      assert.equal(await p.isDisabled("#rates"),hidden);
      if(hidden)assert.equal(await count(".source .blank"),2);
      for(const key of ["totals","C07","C35","C50"]){
        await p.selectOption("#task",key);
        for(const width of [320,390,609,685,768,902,1100,1350]){
          await p.setViewportSize({width,height:850});
          await fit();
        }
      }
    }
    await p.setViewportSize({width:375,height:844});
    await p.selectOption("#rates","11");
    assert.equal(await count(".yes"),2);
    await p.click("#reset");
    assert.equal(await get("#text"),first);
    assert.equal(await count(".picked:first-child"),4);
    await p.click("#prompt summary");
    await snap("small");
    await p.goto(url+"#fake/4/4/raw/91/NaN");
    await p.waitForFunction(()=>document.querySelector("#task").value==="totals");
    assert.equal(await get("#text"),first);
    assert.deepEqual(issues,[]);
    console.log("Caller inspector passed offline at 8 widths, 4 tasks and 5 views");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
