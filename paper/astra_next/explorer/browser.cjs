"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict"),path=require("node:path");
const {pathToFileURL}=require("node:url");
const file=process.argv[2]||path.join(__dirname,"index.html");
const url=pathToFileURL(path.resolve(file)).href;
const widths=[1440,1280,1080,1024,960,921,900,768,600,515,440,390,360,320];
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  try{
    const issues=[];
    async function show(mobile){
      const context=await browser.newContext({offline:true,isMobile:mobile,hasTouch:mobile,
        reducedMotion:"reduce",viewport:mobile?{width:390,height:844}:{width:1440,height:900}});
      const p=await context.newPage();
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text());});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url());});
      await p.goto(url);
      assert.equal(await p.locator("#sample").isVisible(),Boolean(process.argv[2]));
      assert.deepEqual(issues,[]);
      return p;
    }
    const p=await show(false);
    const snap=async(page,name,fullPage=false)=>{
      if(process.env.SHOTS)await page.screenshot({path:path.join(process.env.SHOTS,name+".png"),fullPage});
    };
    const check=async(page,what)=>{
      const bad=await page.evaluate(()=>[...document.querySelectorAll(
        "body,header,.intro,.split>div,#cells,td,th,button,pre,#selection,select,#contracts,footer"
      )].filter(el=>el.clientWidth>0 && el.scrollWidth>el.clientWidth+2)
        .map(el=>[el.tagName,el.id,el.scrollWidth,el.clientWidth,el.textContent.slice(0,24)]));
      assert.deepEqual(bad,[],what+" "+JSON.stringify(bad));
    };
    const id=p.locator("#trial");
    const start=await id.textContent();
    assert.match(start,/^[0-9a-f]{24}$/);
    assert.equal(await p.locator(".tile").count(),20);
    await snap(p,"top");
    await snap(p,"entire",true);
    const press=k=>p.keyboard.press(k);
    await press("Tab");
    assert.equal(await p.evaluate(()=>document.activeElement.className),"skip");
    await press("Enter");
    await press("Tab");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"model");
    await press("g");
    assert.equal(await p.locator("#model").inputValue(),"g");
    await p.locator("#show-masked").focus();
    await press("Space");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"show-masked");
    assert.equal(await p.locator(".tile").count(),4);
    await p.locator("#show-confirmed").click();
    assert.equal(await p.locator(".tile").count(),8);
    await p.locator("#call-BB1").focus();
    await press("Enter");
    assert.equal(await p.evaluate(()=>document.activeElement.id),"call-BB1");
    await p.locator("#go-one").click();
    assert.equal(await p.locator("#tests").isVisible(),false);
    assert.notEqual(await id.textContent(),start);
    await p.locator("#guard").selectOption("strict");
    await p.locator("#project").selectOption("U10");
    await p.locator("#search").fill("00112233445566778899aabb");
    await press("Enter");
    assert.match(await p.locator("#notice").textContent(),/No exact/);
    await p.locator("#search").fill(start);
    await press("Enter");
    assert.equal(await id.textContent(),start);
    assert.equal(await p.locator("#model").inputValue(),"t");
    assert.equal(await p.locator("#mode").inputValue(),"edit");
    await p.locator("#project").selectOption("U10");
    for(const v of ["masked","raw","count","posterior","confirmed"]){
      await p.locator("#show-"+v).click();
      assert.equal(await p.locator(".tile[aria-pressed=true]").count(),1);
      await check(p,v);
    }
    const traces=await p.evaluate(()=>{
      const d=JSON.parse(document.getElementById("evidence").textContent);
      const records=Object.values(d.experiments).flatMap(x=>Object.values(x.groups).map(g=>g.replies.edit));
      return [...new Set(["keep","invalid","rejected","same","change"].map(a=>records.find(r=>r.kind===a)?.id)
           .concat([records.find(r=>r.test&&r.joint===null)?.id]).filter(Boolean))];
    });
    for(const target of traces){
      await p.goto(url+"#"+target);
      await p.waitForFunction(id=>document.getElementById("trial").textContent===id,target);
      if(await p.locator("#tests").isVisible()){
        await p.locator("#input").selectOption("2");
        assert.match(await p.locator("#exec").textContent(),/Expected for A/);
      }
      await check(p,target);
    }
    await p.locator("#project").selectOption("U10");
    await p.locator("#show-posterior").click();
    await p.locator("#requestBlock summary").click();
    for(const width of widths){
      await p.setViewportSize({width,height:900});
      await check(p,width);
    }
    if(!process.argv[2]){
      const links=p.locator("#examples a");
      assert.equal(await links.count(),4);
      for(const link of await links.all()){
        const key=(await link.getAttribute("href")).slice(1);
        await link.focus();
        await press("Enter");
        await p.waitForFunction(i=>document.getElementById("trial").textContent===i,key);
        assert.equal(await p.evaluate(()=>document.activeElement.id),"trace");
        assert.equal(await p.locator("#mode").inputValue(),"edit");
        await p.locator("#go-one").click();
        await link.click();
        assert.equal(await id.textContent(),key);
        await check(p,key);
      }
      const page=await p.context().newPage();
      await page.goto(url+await links.first().getAttribute("href"));
      assert.equal(await page.locator("#trial").textContent(),(await links.first().getAttribute("href")).slice(1));
      assert.equal(await page.locator("#project").inputValue(),"U01");
      await snap(page,"example");
      await page.close();
    }
    const m=await show(true);
    await m.locator("#show-raw").tap();
    await m.locator("#call-BA3").tap();
    await m.locator("#selection a").tap();
    await m.locator("#go-pair").tap();
    assert.equal(await m.locator("#mode").inputValue(),"pair");
    await m.locator("#go-edit").tap();
    await check(m,"touch");
    await snap(m,"touch",true);
    if(!process.argv[2]){
      await m.locator("#examples a").nth(1).tap();
      await m.waitForFunction(()=>document.querySelector("#project").value==="U02");
      await check(m,"landmark on touch");
      assert.match(await m.locator("#order").textContent(),/must switch to B/);
      assert.match(await m.locator("#mass").textContent(),/one failure to repair/);
      assert.equal(await m.locator("#heading").evaluate(e=>e.offsetHeight<1.2*parseFloat(getComputedStyle(e).fontSize)),true);
      await snap(m,"landmark");
    }
    assert.deepEqual(issues,[]);
    console.log("Offline, keyboard, touch, lookup, profile, view, mode, guard and overflow checks passed",
                widths.length,"widths,",traces.length,"representative replies");
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
