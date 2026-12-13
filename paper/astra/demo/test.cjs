// Run with Playwright installed. BROWSER_PATH may point to a local Chromium build.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.BROWSER_PATH});
  try {
    const ctx = await browser.newContext({offline:true});
    const page = await ctx.newPage();
    const issues = [];
    page.on("pageerror", err=>issues.push(err.message));
    page.on("console", msg=>{if(msg.type()==="error")issues.push(msg.text())});
    page.on("request", req=>{if(!req.url().startsWith("file:"))issues.push(req.url())});
    await page.goto(pathToFileURL(path.join(__dirname,"index.html")).href);
    const answer = () => page.locator("#answer").innerText();
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.className),"skip");
    for(let i=0;i<2;i++) await page.keyboard.press("Tab");
    await page.keyboard.press("Enter");
    assert.match(await answer(),/Best action · KEEP/);
    await page.keyboard.press("Tab");
    await page.keyboard.press("Space");
    assert.match(await answer(),/SWITCH costs 0.800/);
    await page.locator("#mica").focus();
    await page.keyboard.press("Home");
    assert.match(await answer(),/Best action · SWITCH/);
    const before=await answer();
    await page.locator("#jade").focus();
    await page.keyboard.press("End");
    assert.equal(await answer(),before);
    await page.locator("#mica").focus();
    for(let i=0;i<4;i++) await page.keyboard.press("ArrowRight");
    assert.match(await answer(),/Best action · ASK/);
    await page.locator('[data-choice="ASK"]').click();
    assert.match(await answer(),/ASK minimizes/);
    await page.locator("#fee").focus();
    await page.keyboard.press("End");
    assert.match(await answer(),/Best action · KEEP or SWITCH/);
    await page.locator("#mica").focus();
    await page.keyboard.press("ArrowRight");
    await page.locator("#prior").focus();
    await page.keyboard.press("Home");
    await page.keyboard.press("ArrowRight");
    assert.match(await answer(),/27.3%/);
    assert.match(await answer(),/Best action · SWITCH/);
    await page.selectOption("#change","10");
    assert.match(await answer(),/Best action · KEEP/);
    assert.equal(await page.locator("#records td").count(),12);
    assert.equal(await page.locator("#records td").first().innerText(),"65/128");
    await page.selectOption("#source","unrelated");
    assert.equal(await page.locator("#records td").first().innerText(),"69/128");
    console.log("Keyboard, action reversal, irrelevant runner, tie, 27.3% posterior, cost reversal and archive selector passed");
    for(const width of [1440,1024,820,768,390,320]){
      await page.setViewportSize({width,height:900});
      const metrics=await page.evaluate(()=>({
        overflow:document.documentElement.scrollWidth - innerWidth,
        small:[...document.querySelectorAll("input,button,select,summary,a")].filter(e=>e.getBoundingClientRect().height < 44).length,
        clipped:[...document.querySelectorAll("button,select,table,td")].filter(e=>e.scrollWidth>e.clientWidth+1).length
      }));
      assert.deepEqual(metrics,{overflow:0,small:0,clipped:0});
      console.log(width,"px",metrics);
      if(process.env.SHOTS && [1440,390].includes(width)){
        for (const [i,section] of ["header",".controls","#measured"].entries()){
          await page.locator(section).evaluate(e=>e.scrollIntoView());
          await page.screenshot({path:path.join(process.env.SHOTS,width+"-"+i+".png"),animations:"disabled"});
        }
      }
    }
    await page.locator("#reset").click();
    assert.match(await answer(),/Choose an action/);
    assert.deepEqual(issues,[]);
    console.log("Reset passed. No browser errors or external requests. Chromium",browser.version());
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
