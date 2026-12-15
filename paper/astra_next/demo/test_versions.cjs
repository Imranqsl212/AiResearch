"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  const issues=[];
  try{
    async function open(mobile){
      const ctx=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:930}});
      const p=await ctx.newPage();
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text())});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      await p.goto(pathToFileURL(path.join(__dirname,"versions.html")).href);
      return p;
    }
    async function capture(p,name){
      if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,name+".png"),fullPage:true});
    }
    const p=await open(false);
    await capture(p,"releases");
    const action=async expected=>assert.equal(await p.textContent("#action"),expected);
    const prob=async expected=>assert.deepEqual(await p.locator("#posterior td:last-child").allTextContents(),expected);
    await action("Run again · 62 pts");
    await prob(["30%","35%","35%"]);
    await p.locator('[data-k="2"]').press("Enter");
    await prob(["60%","40%"]);
    await action("Deploy now · 40 pts");
    await p.locator('[data-k="4"]').press("Space");
    await p.getByRole("button",{name:"SomethingV2"}).click();
    await prob(["20%","26.67%","26.67%","26.67%"]);
    await action("Ask the client · 63 pts");
    await p.locator("#probe").fill("V2-");
    assert.equal(await p.locator(".path").count(),3);
    await action("Run again · 62 pts");
    await p.locator("#fee").press("ArrowRight");
    await action("Tie · Run again / Ask the client · 63 pts");
    await p.locator("#obs").selectOption("2");
    await prob(["25%","25%","25%","25%"]);
    assert.equal(await p.locator(".path").count(),4);
    await p.locator("#probe").fill("<x>");
    assert.equal(await p.locator("#warning").isVisible(),true);
    assert.equal(await p.locator("#paths").isVisible(),false);
    await action("Ask the client · 63 pts");
    await p.locator("#q").press("End");
    await p.locator("#obs").selectOption("1");
    await prob(["100%","0%","0%","0%"]);
    await action("Deploy now · 0 pts");
    await p.locator("#probe").fill("V2-a");
    await p.locator("#q").press("Home");
    await prob(["0%","33.33%","33.33%","33.33%"]);
    await p.locator("#reset").click();
    await action("Run again · 62 pts");
    await p.locator('[data-k="2"]').click();
    for(let i=0;i<10;i++)await p.locator("#q").press("ArrowRight");
    await prob(["50%","50%"]);
    await p.locator("#fee").press("Home");
    await p.locator("#ask").press("Home");
    for(let i=0;i<5;i++)await p.locator("#ask").press("PageUp");
    await action("Tie · Deploy now / Run again / Ask the client · 50 pts");
    await p.locator("#reset").click();
    await p.locator('[data-k="4"]').click();
    await p.locator("#obs").selectOption("2");
    await p.locator("#probe").fill("ABc1Xy".repeat(4)+"ABc1");
    for(const summary of await p.locator("summary").all())await summary.click();
    for(const width of [320,360,390,500,501,640,760,761,850,930,931,1024,1200,1440]){
      await p.setViewportSize({width,height:920});
      const overflow=await p.evaluate(()=>Array.from(document.querySelectorAll(
        "html,body,header,section,button,td,th,.trace,.ledger,.path,code,summary"
      )).filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)
        .map(e=>[e.tagName,e.className,e.textContent.slice(0,20),e.scrollWidth-e.clientWidth]));
      if(overflow.length)issues.push([width,overflow]);
    }
    const m=await open(true);
    await capture(m,"releases-sm");
    await m.locator('[data-k="4"]').tap();
    await m.getByRole("button",{name:"SomethingV2"}).tap();
    assert.equal(await m.textContent("#action"),"Ask the client · 63 pts");
    await m.locator("#reset").tap();
    assert.equal(await m.textContent("#action"),"Run again · 62 pts");
    assert.deepEqual(issues,[]);
    console.log("Release lab verified offline with touch, keyboard and 14 widths.");
  }finally{
    await browser.close();
  }
})().catch(err=>{console.error(err);process.exitCode=1});
