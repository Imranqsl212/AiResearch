"use strict";

/* Optional browser check. The decision code itself has no dependencies. */
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");

(async () => {
  const browser = await chromium.launch({headless:true,chromiumSandbox:true,
    args:["--disable-gpu","--disable-background-networking","--no-first-run"],
    executablePath:process.env.BROWSER_PATH||undefined});
  try {
    const context = await browser.newContext({
      offline:true, serviceWorkers:"block", reducedMotion:"reduce",
      viewport:{width:1340,height:1080}});
    const page = await context.newPage();
    const issues = [];
    page.on("pageerror",e=>issues.push(e.message));
    page.on("console",m=>{if(m.type()==="error") issues.push(m.text());});
    page.on("request",r=>{if(!r.url().startsWith("file:")) issues.push(r.url());});
    page.setDefaultTimeout(4200);
    const get = selector => page.locator(selector).textContent();
    const count = selector => page.locator(selector).count();
    const select = (id,value) => page.selectOption("#"+id,String(value));
    const setRange = (id,value) => page.locator("#"+id).evaluate((e,v)=>{
      e.value=v;
      e.dispatchEvent(new Event("input",{bubbles:true}));
    },String(value));
    const snap = async name => {
      if(!process.env.SHOTS) return;
      const views = name==="phone" ? ["header","#runners","#how","#recorded"] : ["header"];
      for (const [i,selector] of views.entries()) {
        await page.locator(selector).evaluate(elem=>elem.scrollIntoView({block:"start"}));
        await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))));
        const file = "study-"+name+(i?"-"+i:"")+".png";
        await page.screenshot({path:path.join(process.env.SHOTS,file),fullPage:name!=="phone"});
      }
      await page.evaluate(()=>window.scrollTo(0,0));
    };
    const fit = async () => {
      const excess = await page.evaluate(()=>Array.from(document.querySelectorAll(
        "body,main,section,.pair,header,footer,button,h1,h2,p,details,.record,.runner,.trace,.workspace,.answer,table,.line"))
        .filter(c=>c.clientWidth && c.scrollWidth>c.clientWidth+2)
        .map(c=>[c.id||c.className||c.nodeName,c.clientWidth,c.scrollWidth]));
      assert.deepEqual(excess,[]);
    };
    await page.goto(pathToFileURL(path.join(__dirname,"index.html")).href);
    assert.equal(await count("#project option"),7);
    assert.equal(await get("#shown"),'"a26162"');
    assert.equal(await count("#replies tr"),4);
    assert.equal(await count(".runner.active .filled"),9);
    assert.match(await get("#posterior"),/90% for False/);
    assert.equal(await get("#switchRisk output"),"5");
    assert.equal(await get("#keepRisk output"),"45");
    assert.equal(await get("#askRisk output"),"12");
    const records = await get("#replies"), test = await get("#heldout");
    await page.click('[data-pick="SWITCH"]');
    assert.match(await get("#verdict"),/^Lowest/);
    await fit();
    await snap("large");
    await select("q1",5);
    assert.match(await get("#posterior"),/90% for False/);
    await select("q1",1);
    await page.check('input[name="source"][value="1"]');
    assert.equal(await get("#shown"),'"a26162"');
    assert.equal(await get("#keepRisk output"),"5");
    assert.match(await get("#verdict"),/Keep costs less/);
    await select("probe",1);
    assert.equal(await count("#result option"),1);
    assert.equal(await page.isDisabled("#result"),true);
    assert.match(await get("#posterior"),/50% for False/);
    assert.equal(await get("#keepRisk output"),"25");
    await page.click('[data-pick="ASK"]');
    assert.match(await get("#verdict"),/^Lowest/);
    await setRange("fee",25);
    assert.match(await get("#verdict"),/Tied/);
    assert.equal(await count(".meter.best"),3);
    await page.click("#settings summary");
    await setRange("priorOld",100);
    await select("probe",0);
    await select("q1",0);
    assert.equal(await count(".actions button:disabled"),3);
    assert.equal(await get("#verdict"),"Impossible observation");
    await select("result",1);
    assert.equal(await count(".actions button:disabled"),0);
    assert.equal(await get("#heldout"),test);
    assert.equal(await get("#replies"),records);
    await page.click("#reset");
    assert.equal(await get("#verdict"),"Make your choice");
    await select("regime","low");
    assert.notEqual(await get("#replies"),records);
    await select("regime","hidden");
    await select("sample","site");
    assert.match(await get("#scope"),/msgpack/);
    assert.equal(await count("#replies tr"),4);
    await page.setViewportSize({width:390,height:840});
    await fit();
    await snap("phone");
    await page.setViewportSize({width:320,height:730});
    const names = await page.locator("#project option").evaluateAll(v=>v.map(i=>i.value));
    for (const name of names) {
      await select("project",name);
      for (const side of [0,1]) {
        await select("direction",side);
        for (const input of [0,1]) {
          await select("probe",input);
          assert.equal(await count("#cal tr"),2);
          assert.match(await get("#heldout"),/four other inputs/);
          await fit();
        }
      }
    }
    await select("project","simplejson");
    await select("probe",0);
    await select("result",1);
    assert.equal(await get("#shown"),"Raises ValueError");
    await page.setViewportSize({width:768,height:1080});
    await fit();
    await page.click("#reset");
    await page.focus('[data-pick="SWITCH"]');
    await page.keyboard.press("Enter");
    assert.equal(await page.getAttribute('[data-pick="SWITCH"]',"aria-pressed"),"true");
    await page.reload();
    assert.equal(await count('[aria-pressed="true"]'),0);
    assert.deepEqual(issues,[]);
    console.log("7 packages, 14 directions, 28 observations, 4 screen widths, keyboard, reset and offline behavior passed.");
  } finally {
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
