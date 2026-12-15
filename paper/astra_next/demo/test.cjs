"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  try{
    const issues=[];
    async function open(mobile=false){
      const ctx=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,reducedMotion:"reduce",
        viewport:mobile?{width:390,height:844}:{width:1440,height:930}});
      const p=await ctx.newPage();
      p.on("pageerror",e=>issues.push(e.message));
      p.on("console",m=>{if(m.type()==="error")issues.push(m.text())});
      p.on("request",r=>{if(!r.url().startsWith("file:"))issues.push(r.url())});
      await p.goto(pathToFileURL(path.join(__dirname,"index.html")).href);
      return p;
    }
    const page=await open();
    const best=()=>page.locator("#conclusion").innerText();
    const text=id=>page.locator("#"+id).innerText();
    const shots=async (p,key)=>{
      if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,key+".png"),animations:"disabled",fullPage:true});
    };
    assert.equal(await page.locator("#result").isVisible(),false);
    await shots(page,"start");
    const press=key=>page.keyboard.press(key);
    await press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.className),"skip");
    for(let i=0;i<4;i++)await press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.textContent),"KEEP");
    await press("Enter");
    assert.match(await best(),/SWITCH/);
    assert.match(await text("comparison"),/80 points/);
    await press("Tab");
    await press("Space");
    assert.match(await text("comparison"),/minimizes/);
    await page.locator("#jade").focus();
    await press("End");
    assert.match(await best(),/SWITCH/);
    await press("Home");
    await page.selectOption("#runner","Jade");
    assert.match(await best(),/KEEP/);
    assert.match(await text("posterior"),/ 0%/);
    await page.selectOption("#runner","Iris");
    await page.locator("#iris").focus();
    for(let i=0;i<4;i++)await press("ArrowLeft");
    assert.match(await best(),/ASK/);
    await page.locator("#fee").focus();
    await press("End");
    assert.match(await best(),/Tie · KEEP or SWITCH/);
    const preset=name=>page.locator('[data-preset="'+name+'"]').click();
    await preset("four");
    assert.match(await best(),/KEEP/);
    const a=await text("history");
    await preset("six");
    const b=await text("history");
    assert.match(await best(),/SWITCH/);
    assert.equal([...b].filter((x,i)=>x!==a[i]).length,2);
    await preset("prior");
    assert.match(await text("posterior"),/27\.3%/);
    assert.match(await best(),/KEEP/);
    await page.locator("#miss").focus();
    await press("End");
    assert.match(await best(),/ASK/);
    assert.match(await text("bars"),/61\.36/);
    await page.locator("#fee").focus();
    await press("End");
    assert.match(await best(),/SWITCH/);
    await preset("risk");
    assert.match(await best(),/KEEP/);
    await page.selectOption("#failure","restore");
    assert.match(await best(),/SWITCH/);
    await preset("ask");
    assert.match(await best(),/ASK/);
    await page.locator("#arrival").focus();
    await press("Home");
    assert.match(await best(),/SWITCH/);
    await page.selectOption("#regime","sample");
    assert.match(await text("posterior"),/58\.3%/);
    await page.selectOption("#regime","reset");
    assert.match(await text("posterior"),/52\.1%/);
    await page.locator("#reset").click();
    await page.locator('[data-choice="ASK"]').click();
    await preset("ask");
    const cells=page.locator("#observed td");
    assert.equal(await cells.count(),12);
    assert.equal(await cells.first().innerText(),"65/128");
    await page.selectOption("#series","1");
    assert.equal(await cells.first().innerText(),"69/128");
    await page.selectOption("#series","2");
    assert.deepEqual(await cells.allInnerTexts(),["480/960","481/960","484/960","487/960","477/960","480/960","482/960","481/960","480/960"]);
    await page.locator("#next").focus();
    await press("Space");
    assert.equal(await page.locator("#pair").inputValue(),"1");
    await page.locator("#back").click();
    assert.equal(await page.locator("#pair").inputValue(),"0");
    await page.locator("#messages summary").click();
    const checked=await page.evaluate(()=>{
      const data=JSON.parse(document.querySelector("#data").textContent).observations;
      const field=id=>document.getElementById(id);
      function set(id,index){
        field(id).selectedIndex=index;
        field(id).dispatchEvent(new Event("change"));
      }
      let read=0, jumped=0;
      for(let i=0;i<16;i++){
        set("case",Math.floor(i/4));
        set("context",i%4);
        const ctx=data.contexts[i];
        for(let j=0;j<3;j++){
          set("view",j);
          const mode=["Raw","Map","Flags"][j];
          for(const k of [0,2,49,50,79]){
            set("pair",k);
            const [a,b]=ctx.pairs[k].map(id=>ctx.rows[id]);
            const prompts=Array.from(document.querySelectorAll("#texts pre"),v=>v.textContent);
            [a,b].forEach((row,x)=>{
              const [left,right]=ctx.templates[mode];
              const cells=[...row.word].map((ch,p)=>j===2?(ch===ctx.requested[p]?"Y":"N"):ch);
              if(left+cells.join(" ")+right!==prompts[x])throw Error("Exact user message mismatch");
              read++;
            });
            const cols=Array.from(document.querySelectorAll("#paired-results tbody tr:nth-child(n+2) span"),v=>v.textContent);
            if(cols.length!==6||cols.some((ch,index)=>ch!==[a,b][index%2].choices[mode][Math.floor(index/2)]))throw Error("Model row drift");
            if(!field("different").disabled){
              field("different").click();
              const chosen=field("pair").selectedIndex;
              const [lo,hi]=ctx.pairs[chosen].map(id=>ctx.rows[id].choices[mode]);
              if(chosen===k||lo===hi||(chosen<50)!==(k<50))throw Error("Wrong changed pair");
              jumped++;
            }
          }
        }
      }
      return {read,jumped};
    });
    assert.equal(checked.read,480);
    assert(checked.jumped>0);
    console.log("Displayed user messages and jumps",checked);
    await page.selectOption("#view","Raw");
    await page.selectOption("#pair","0");
    await page.selectOption("#case",{index:1});
    await page.locator("#derive summary").click();
    console.log("Keyboard, evidence swap, irrelevance, price, prior, delivery, timing and archive passed");
    const pathIndex=()=>page.locator("#path-id").inputValue();
    assert.match(await text("path-totals"),/155 .* 210 correct/);
    assert.match(await text("path-totals"),/169 .* 210 correct/);
    assert.deepEqual(await page.locator("#paths .path-answer").allTextContents().then(a=>a.map(s=>s.split(" · ")[1])),["miss","correct"]);
    const initial=await pathIndex();
    await page.locator("#path-change").focus();
    await page.keyboard.press("Enter");
    assert.notEqual(await pathIndex(),initial);
    for(const deck of ["cycle40","quad60","full420","bit210","fixed210"]){
      await page.selectOption("#deck",deck);
      await page.selectOption("#path-id","0");
      await page.locator("#prev-word").click();
      assert.equal(Number(await pathIndex())+1,Number(deck.match(/\d+/)[0]));
      await page.locator("#next-word").click();
      assert.equal(await pathIndex(),"0");
      for(const k of ["3","4","6","7","8","5"]){
        await page.selectOption("#budget",k);
        assert.equal(await pathIndex(),"0");
        assert.equal(await page.locator("#paths .path-cells").count(),2);
        assert.equal(await page.locator("#paths .path-cells").first().locator(".read").count(),Number(k));
        assert((await page.locator("#paths .path-cells").last().locator(".read").count())<=Number(k));
      }
    }
    await page.selectOption("#path-id",initial);
    console.log("All 30 history and budget settings, keyboard and wraparound passed");
    const answerButton=(i,j)=>page.locator("#suggestions fieldset").nth(i).locator("button").nth(j);
    const verdict=()=>text("question-summary");
    const liveVariants=()=>page.locator("#change-options .option:not(.out) strong").allTextContents();
    assert.equal((await liveVariants()).length,3);
    await answerButton(0,0).focus();
    await press("Space");
    assert.deepEqual(await liveVariants(),["Ascending","Descending"]);
    await answerButton(1,1).click();
    assert.deepEqual(await liveVariants(),["Descending"]);
    await answerButton(0,1).click();
    assert.match(await verdict(),/None fit/);
    await answerButton(1,0).click();
    assert.deepEqual(await liveVariants(),["Strictly ascending"]);
    await answerButton(1,0).click();
    assert.deepEqual(await liveVariants(),["Strictly ascending"]);
    assert.equal(await answerButton(1,0).getAttribute("aria-pressed"),"false");
    await page.locator("#clear-replies").click();
    assert.match(await verdict(),/Three versions/);
    await page.locator("#try-clip").click();
    const budgets=await page.locator("#char-limit option").allTextContents();
    assert.equal(budgets.length,8);
    for(const k of budgets){
      await page.selectOption("#char-limit",k);
      assert.equal((await liveVariants()).length,3);
      for(const [j,title] of ["Skip a word","Clip the text","Stop at a long word"].entries()){
        await answerButton(0,j).click();
        assert.deepEqual(await liveVariants(),[title]);
      }
      await answerButton(0,3).click();
      assert.match(await verdict(),/None fit/);
    }
    await answerButton(0,1).click();
    console.log("Both client examples, changed replies, all limits, inconsistent and unknown replies passed");
    const options=await page.locator("#series option").count();
    const liveProbe=()=>text("probe-live");
    const firstProbe = page.locator("#probe-cards button").first();
    await firstProbe.focus();
    await page.keyboard.press("Space");
    assert.equal(await firstProbe.getAttribute("aria-pressed"),"true");
    await page.keyboard.press("Enter");
    assert.equal(await firstProbe.getAttribute("aria-pressed"),"false");
    for(const [history,rule,t] of [["0","stated",4],["1","stated",6],["0","other",6],["1","other",4],["0","tie",5],["1","tie",5]]){
      await page.selectOption("#history-count",history);
      await page.selectOption("#test-deck",rule);
      assert.match(await liveProbe(),/0 of 10 checked/);
      await page.click("#probe-short");
      if(rule==="stated")assert.match(await liveProbe(),t===4?/KEEP is better/:/SWITCH is better/);
      await page.click("#probe-all");
      assert.equal(await page.locator("#probe-live h3").innerText(),t+"0%");
      await page.click("#probe-clear");
    }
    await page.selectOption("#history-count","0");
    await page.selectOption("#test-deck","stated");
    await page.click("#probe-short");
    for(const width of [1440,1100,1024,961,820,801,768,541,540,390,360,320]){
      await page.setViewportSize({width,height:900});
      await page.waitForFunction(()=>innerWidth>800||document.querySelector("#vote").previousElementSibling.matches(".console"));
      if(width<=800){
        assert(await page.evaluate(()=>document.querySelector(".console").getBoundingClientRect().bottom <= document.querySelector("#vote").getBoundingClientRect().top));
      }
      for(let series=0;series<options;series++){
        await page.selectOption("#series",String(series));
        const metrics=await page.evaluate(()=>{
          const elements=sel=>Array.from(document.querySelectorAll(sel)).filter(e=>e.getClientRects().length);
          return {
            overflow:document.documentElement.scrollWidth-innerWidth,
            small:elements("input,button,select,summary,a").filter(e=>e.getBoundingClientRect().height<44).map(e=>e.outerHTML.slice(0,90)),
            clipped:elements("button,select,table,th,td,.cell,.version,code,.bits,.cost,output,.display,.log,.control,.runner-top,.lead,.message pre").filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0).map(e=>e.outerHTML.slice(0,100))
          };
        });
        assert.deepEqual(metrics,{overflow:0,small:[],clipped:[]},width+"px "+series+" "+JSON.stringify(metrics));
      }
      if(process.env.SHOTS&&[1440,390,320].includes(width))await page.locator("#replay").screenshot({path:path.join(process.env.SHOTS,"probes-"+width+".png")});
      if([1440,820,390,320].includes(width))await shots(page,"review-"+width);
      if(process.env.SHOTS&&[1440,390].includes(width))await page.locator("#inspection").screenshot({path:path.join(process.env.SHOTS,"pair-"+width+".png")});
      if(process.env.SHOTS&&[1440,390].includes(width))await page.locator("#limits").screenshot({path:path.join(process.env.SHOTS,"limits-"+width+".png")});
      if(process.env.SHOTS&&[1440,390,320].includes(width))await page.locator("#clarification").screenshot({path:path.join(process.env.SHOTS,"ask-"+width+".png")});
      await page.locator("#try-sort").click();
      await answerButton(0,0).click();
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
      if(process.env.SHOTS&&[1440,390,320].includes(width))await page.locator("#clarification").screenshot({path:path.join(process.env.SHOTS,"sort-"+width+".png")});
      await page.locator("#try-clip").click();
      await answerButton(0,1).click();
    }
    console.log("All datasets fit from 320 to 1440 px including breakpoint pairs");
    await page.locator("#reset").click();
    assert.equal(await page.locator("#result").isVisible(),false);
    assert.equal(await page.locator("#series").inputValue(),"0");
    assert.equal(await page.locator("#iris").inputValue(),"9");
    assert.equal(await page.locator("#messages").evaluate(e=>e.open),false);
    assert.equal(await page.locator("#try-sort").getAttribute("aria-pressed"),"true");
    assert.equal(await page.locator("#char-limit").inputValue(),"3");
    assert.equal((await liveVariants()).length,3);
    const mobile=await open(true);
    await mobile.locator('[data-choice="SWITCH"]').tap();
    assert.match(await mobile.locator("#comparison").innerText(),/minimizes/);
    await mobile.locator('[data-preset="four"]').tap();
    assert.match(await mobile.locator("#conclusion").innerText(),/KEEP/);
    await mobile.locator("#next").tap();
    assert.equal(await mobile.locator("#pair").inputValue(),"1");
    await mobile.locator("#path-change").tap();
    assert.notEqual(await mobile.locator("#path-id").inputValue(),initial);
    await mobile.locator("#try-clip").tap();
    await mobile.locator("#suggestions button").first().tap();
    assert.match(await mobile.locator("#question-summary").innerText(),/Skip a word/);
    assert.match(await liveProbe(),/0 of 10 checked/);
    await mobile.locator("#probe-short").tap();
    assert.match(await mobile.locator("#probe-live").innerText(),/KEEP is better/);
    await shots(mobile,"touch");
    assert.deepEqual(issues,[]);
    console.log("Touch and reset passed, no browser errors or external requests. Chromium",browser.version());
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
