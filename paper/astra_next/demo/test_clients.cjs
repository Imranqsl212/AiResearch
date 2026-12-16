"use strict";
const {chromium}=require("playwright");
const {join}=require("node:path");
const {pathToFileURL}=require("node:url");
const assert=require("node:assert/strict");

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  const issues=[];
  try{
    for(const width of [1440,320,355,375,390,430,480,512,688,765,766,820,920,1024,1280]){
      const ctx=await browser.newContext({offline:true,hasTouch:width<766,isMobile:width<766,
        viewport:{width,height:width<766?850:992}});
      const p=await ctx.newPage();
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text())});
      p.setDefaultTimeout(3000);
      await p.goto(pathToFileURL(join(__dirname,"clients.html")).href);
      async function check(n) {
        assert.equal(await p.textContent("#score strong"),n+" / 4");
        const overflow=await p.evaluate(()=>[...document.querySelectorAll('body,button,td,th,div,section,h1,p')]
          .filter(el=>el.scrollWidth>el.clientWidth+1 && el.clientWidth>0)
          .map(el=>[el.tagName,el.id||el.textContent.slice(0,30),el.clientWidth,el.scrollWidth]));
        assert.deepEqual(overflow,[],String(width)+" "+JSON.stringify(overflow));
      }
      async function capture(name) {
        if(process.env.SHOTS)await p.screenshot({path:join(process.env.SHOTS,name+".png"),fullPage:true});
      }
      await check(3);
      assert.equal(await p.locator(".good").count(),4);
      assert.equal(await p.locator("tr.shared").count(),2);
      if(width===1440||width===390)await capture("clients"+width);
      if(width===1440){
        await p.locator("#grid [aria-pressed=true]").focus();
        for(let i=0;i<4;i++)await p.keyboard.press("ArrowDown");
        await p.keyboard.press("Space");
        assert.equal(await p.locator("#grid button:focus").textContent(),"60");
        await check(4);
        await p.locator(".inputs button").first().press("Enter");
        assert.equal(await p.locator(".good").count(),61);
        await p.locator("#grid [aria-pressed=true]").focus();
        await p.keyboard.press("Control+End");
        await p.keyboard.press("Enter");
        assert.equal(await p.locator(".inputs code").first().textContent(),'"99"');
      }
      await p.getByRole("button",{name:"Original examples"}).click();
      await check(3);
      assert.equal(await p.locator(".good").count(),0);
      assert.equal(await p.locator("#tie").textContent(),"Rule A and Rule B tie.");
      await p.getByRole("button",{name:"Separate all four"}).click();
      await check(4);
      assert.equal(await p.locator("tr.shared").count(),0);
      await p.locator(".lab button").first().click();
      assert.match(await p.locator("#intent").textContent(),/13, 60.*Decimal passes/);
      await p.locator(".lab button").last().click();
      assert.match(await p.locator("#intent").textContent(),/19, 96.*Hexadecimal passes/);
      await p.getByRole("button",{name:"Catch both edits"}).click();
      await check(3);
      await p.locator('#grid [value="12"]').click();
      await check(2);
      await p.locator("#reset").click();
      await check(3);
      for(const summary of await p.locator("summary").all())await summary.click();
      await check(3);
      await ctx.close();
    }
    assert.deepEqual(issues,[]);
    console.log("Verified 15 widths, keyboard, touch layouts, no remote requests or console errors.");
  }finally{
    await browser.close();
  }
})().catch(e=>{console.error(e);process.exitCode=1});
