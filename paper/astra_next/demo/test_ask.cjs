"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
const url=pathToFileURL(path.join(__dirname,"ask.html")).href;
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  const issues=[];
  try{
    async function page(mobile){
      const p=await browser.newPage({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1320,height:900}});
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text());});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      await p.goto(url);
      await p.waitForSelector("#items input");
      return p;
    }
    const snap=async(p,name,fullPage=true)=>{
      if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,"ask-"+name+".png"),fullPage});
    };
    const fit=async(p)=>{
      const invalid=await p.evaluate(()=>[...document.querySelectorAll("body,header,main,section,div,figure,h1,h2,p,th,td,button,label,details,footer")]
        .filter(x=>x.id!=="live"&&x.clientWidth&&x.scrollWidth>x.clientWidth+2)
        .map(x=>[x.tagName,x.id,x.className,x.scrollWidth,x.clientWidth]));
      assert.deepEqual(invalid,[]);
    };
    const p=await page(false);
    const read=id=>p.locator("#"+id).innerText();
    assert.equal(await read("net"),"−11.856");
    assert.equal(await read("paidCost"),"63.700");
    assert.equal(await read("paidFix"),"4.00");
    assert.equal(await read("orders"),"73.68");
    await snap(p,"large");
    await p.keyboard.press("Tab");
    await p.keyboard.press("ArrowRight");
    assert.equal(await read("net"),"−14.624");
    await p.keyboard.press("Tab");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"offer");
    await p.keyboard.press("Tab");
    await p.keyboard.press("Enter");
    assert.equal(await read("net"),"+7.764");
    assert.match(await read("live"),/Granite with 20 perfect/);
    await p.keyboard.press("Enter");
    assert.equal(await read("net"),"−14.624");
    await p.keyboard.press("Enter");
    assert.equal(await p.locator("#items :checked").count(),20);
    await p.locator("#items input").first().focus();
    await p.keyboard.press("Space");
    assert.equal(await p.locator("#items :checked").count(),19);
    await p.locator("#smallest").click();
    assert.equal(await p.locator("#items :checked").count(),11);
    assert.match(await read("net"),/^\+/);
    await p.locator("#none").click();
    assert.equal(await read("net"),"−14.624");
    await p.locator("#reset").click();
    assert.equal(await read("net"),"−11.856");
    await p.locator("summary").click();
    for(const name of ["standard","expensive","cheap","unavailable","open"]){
      await p.locator("#offer").selectOption(name);
      assert.equal(await p.locator("#items :checked").count(),0);
      assert.equal(await read("local"),await read("net"));
      if(name==="unavailable"){
        const observed=await read("net");
        await p.locator("#all").click();
        assert.equal(await read("net"),observed);
        assert.ok(await p.locator("#smallest").isDisabled());
      }
      for(const width of [1440,1280,1080,1024,971,960,891,890,820,768,720,600,571,570,440,390,360,320]){
        await p.setViewportSize({width,height:850});
        await fit(p);
      }
    }
    const m=await page(true);
    await snap(m,"small");
    await m.locator("#smallest").tap();
    assert.equal(await m.locator("#items :checked").count(),9);
    assert.match(await m.locator("#local").innerText(),/^\+/);
    await m.locator("#items label").last().tap();
    await fit(m);
    await snap(m,"tapped",false);
    await m.locator("#none").tap();
    assert.equal(await m.locator("#local").innerText(),"−11.856");
    await m.locator('[value="g"]').tap();
    assert.equal(await m.locator("#local").innerText(),"−14.624");
    await m.locator("#all").tap();
    assert.equal(await m.locator("#net").innerText(),"+7.764");
    await m.locator("footer a").last().tap();
    await m.waitForURL("**/orders.html");
    assert.deepEqual(issues,[]);
    console.log("18 widths × 5 offers, plus keyboard, subset selection, touch and offline links.");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
