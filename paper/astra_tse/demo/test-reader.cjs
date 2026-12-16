"use strict";
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");

(async () => {
  const browser = await chromium.launch({headless:true,chromiumSandbox:true,
    args:["--disable-gpu","--disable-background-networking","--no-first-run"],
    executablePath:process.env.BROWSER_PATH||undefined});
  try {
    const context = await browser.newContext({offline:true,serviceWorkers:"block",reducedMotion:"reduce",
      viewport:{width:1230,height:1000}});
    const page = await context.newPage(), issues = [];
    page.on("pageerror",e=>issues.push(e.message));
    page.on("console",msg=>{if(msg.type()==="error") issues.push(msg.text());});
    page.on("request",q=>{if(!q.url().startsWith("file:")) issues.push(q.url());});
    page.setDefaultTimeout(3500);
    const get = s => page.locator(s).textContent();
    const change = (s,v) => page.selectOption("#"+s,String(v));
    const shot = async name => {
      if (process.env.SHOTS)
        await page.screenshot({path:path.join(process.env.SHOTS,"reader-"+name+".png"),fullPage:true});
    };
    await page.goto(pathToFileURL(path.join(__dirname,"decisions.html")).href);
    assert.deepEqual(issues,[]);
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.className),"skip");
    await page.keyboard.press("Enter");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"trial");
    assert.equal(await get("#detail p:first-child code"),'"B"');
    assert.equal(JSON.parse(await get("#quoted")),await get("#detail p:first-child code"));
    await page.evaluate(()=>window.scrollTo(0,0));
    assert.match(await get("#scope"),/60 of 60/);
    assert.match(await get("#site-info"),/msgpack/);
    assert.deepEqual(await page.locator("#totals td").allTextContents(),[
      "229 / 240","119 / 240","109 / 120","6 / 120","50 / 60","0 / 60"]);
    assert.match(await get("#cell"),/50 of 60 orders and 0 of 60 inferences/);
    await shot("desktop");
    await page.locator("#menu button").nth(3).focus();
    await page.keyboard.press("Enter");
    assert.match(await get("#trial-name"),/One H/);
    const before = await get("#prompt");
    assert.ok(before.includes("Mode A binds False"));
    await page.locator('input[value="old"]').focus();
    await page.keyboard.press("ArrowRight");
    assert.ok((await get("#prompt")).includes("Mode A binds True"));
    await page.locator("#full summary").focus();
    await page.keyboard.press("Space");
    assert.ok(await page.isVisible("#prompt"));
    assert.match(await get("#identity"),/pickrelease_t/);
    await page.click("#forward");
    assert.doesNotMatch(await get("#site-info"),/msgpack/);
    await page.click("#back");
    assert.match(await get("#site-info"),/msgpack/);
    await change("filter","reject");
    assert.match(await get("#scope"),/No packages/);
    assert.ok(await page.isHidden("#counts") && await page.isHidden("#example"));
    await change("profile",3);
    assert.ok(await page.isVisible("#trial"));
    await change("filter","control");
    assert.ok(await page.isHidden("#example"));
    await change("profile",0);
    assert.match(await get("#scope"),/50 of 60/);
    await page.click("#reset");
    assert.equal(await get("#prompt"),before.replace(/Cards: [HF]+\./,"Cards: HHHHHHHHFH."));
    await page.click("#full summary");
    for (const width of [1230,780,394,320]) {
      await page.setViewportSize({width,height:840});
      for (const id of ["R001","R027","R060"]) {
        await change("site",id);
        const issues = await page.evaluate(() => Array.from(document.querySelectorAll(
          "html,body,.bound,#menu,#totals,#trial,pre,#patterns,#site-info,th,td"
        )).filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.id||e.tagName));
        assert.deepEqual(issues,[],width+"px "+id+" "+JSON.stringify(issues));
      }
      if (width === 394) {
        await change("site","R027");
        await shot("phone");
      }
    }
    await change("profile",1);
    await change("filter","reject");
    assert.match(await get("#trial-name"),/Literals/);
    await change("profile",2);
    await change("filter","all");
    assert.equal(await page.locator("#site option").count(),60);
    assert.deepEqual(issues,[]);
    console.log("Offline reader passed keyboard, filters, raw trial, 320–1230px, isolation and console checks.");
  } finally {
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
