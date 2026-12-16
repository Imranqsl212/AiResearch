"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
const url=pathToFileURL(path.join(__dirname,"orders.html")).href;
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  try{
    const issues=[];
    async function open(mobile=false){
      const ctx=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:980}});
      const p=await ctx.newPage();
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text());});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      await p.goto(url);
      await p.waitForSelector("#case option",{state:"attached"});
      return p;
    }
    const p=await open();
    const get=id=>p.locator("#"+id).innerText();
    const snap=async(page,name)=>{
      if(process.env.SHOTS)await page.screenshot({path:path.join(process.env.SHOTS,"orders-"+name+".png"),fullPage:true});
    };
    const fit=async(page)=>{
      const bad=await page.evaluate(()=>[...document.querySelectorAll("body,main,form,section,figure,h1,h2,p,th,td,button,details,footer")]
        .filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+2)
        .map(x=>[x.tagName,x.id,x.scrollWidth,x.clientWidth]));
      assert.deepEqual(bad,[]);
    };
    assert.equal(await get("same"),"36");
    assert.equal(await get("idealLoss"),"36");
    assert.equal(await get("oneLoss"),"30");
    assert.equal(await get("clientLoss"),"10");
    await snap(p,"large");
    await p.keyboard.press("Tab");
    await p.keyboard.press("ArrowRight");
    assert.equal(await get("same"),"40");
    assert.equal(await get("oneLoss"),"35");
    await p.keyboard.press("Tab");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"omit");
    await p.keyboard.press("Tab");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"cost");
    await p.keyboard.press("End");
    assert.equal(await get("oneLoss"),"41");
    await p.locator("#reset").click();
    const row=await p.locator("#case").inputValue();
    await p.locator("#cost").fill("200");
    assert.match(await get("result"),/ties/);
    assert.equal(await p.locator("#case").inputValue(),row);
    for (const id of ["U10-1-1","U09-0-1"]){
      await p.locator("#case").selectOption(id);
      assert.match(await get("match"),/different text.*repeated/);
      assert.notEqual(await get("e0"),await get("e1"));
    }
    await p.locator("#omit").selectOption("pallets");
    assert.equal(await get("pairCount"),"of 32 pairs");
    await p.locator("#reset").click();
    await p.locator("summary").click();
    for(const width of [1440,1280,1080,1024,960,900,810,768,720,600,515,440,390,360,320]){
      await p.setViewportSize({width,height:960});
      await p.locator("#case").selectOption("U02-0-1");
      await fit(p);
      await p.locator("#case").selectOption("U05-0-1");
      await fit(p);
    }
    const m=await open(true);
    await snap(m,"small");
    await fit(m);
    await m.locator("#next").tap();
    assert.notEqual(await m.locator("#case").inputValue(),row);
    await m.locator("#prev").tap();
    assert.equal(await m.locator("#case").inputValue(),row);
    await m.locator('input[value="g"]').tap();
    assert.equal(await m.locator("#same").innerText(),"40");
    await m.locator("#omit").selectOption("vaab");
    assert.match(await m.locator("#view").innerText(),/∞/);
    await fit(m);
    const link=await m.locator("#a0 a").getAttribute("href");
    await m.locator("#a0 a").tap();
    await m.waitForURL("**/explorer/index.html#"+link.split("#")[1]);
    assert.deepEqual(issues,[]);
    console.log("Orders page verified at 15 widths, plus touch, keyboard, tie prices and local links.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1;});
