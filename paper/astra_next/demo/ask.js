"use strict";

// 1,000 probability units per decision, 10 per total point.
function evaluate(data, overrides=new Set()){
  const ids=new Set(data.items.map(item=>item.id));
  if(ids.size!==20||[...overrides].some(x=>!ids.has(x)))throw new Error("Unexpected switch ticket");
  let ask=0,log=0,orders=0,missPaid=0,missFree=0,damageFree=0,damagePaid=0;
  for(const item of data.items){
    const repair=Number(overrides.has(item.id)||item.achieved==="repair");
    const harm=Number(overrides.has(item.id)||item.achieved!=="retain");
    for(const [b,act] of item.choices){
      const bad=100*b,good=1000-bad;
      if(act==="A"){
        ask++;
        const requested=data.arrival*b;
        orders+=10*requested;
        missPaid+=bad-10*requested*repair;
        missFree+=bad-requested*b*repair;
        damageFree+=requested*(10-b)*harm;
      }else if(act==="S"){
        orders+=1000;
        missPaid+=bad*(1-repair);
        missFree+=bad*(1-repair);
        damagePaid+=good*harm;
        damageFree+=good*harm;
      }else if(act==="L"||act==="K"){
        if(act==="L")log++;
        missPaid+=bad;
        missFree+=bad;
      }else throw new Error("Unexpected action");
    }
  }
  const fee=(ask+log)*data.price*10;
  const paid=fee+missPaid+damagePaid,free=missFree+damageFree;
  return {paid,free,net:free-paid,keep:damageFree-damagePaid,repair:missFree-missPaid,
          fee,orders,ask,log,missPaid,missFree,damagePaid,damageFree};
}

function extremes(data){
  const old=evaluate(data).net;
  const scores=data.items.map(r=>[r.id,evaluate(data,new Set([r.id])).net-old]);
  if(scores.some(row=>row[1]<0))throw new Error("Negative information gain");
  scores.sort((a,b)=>b[1]-a[1]);
  const best=scores.map(x=>x[0]);
  return {best,worst:[...best].reverse()};
}

if(typeof module!=="undefined")module.exports={evaluate,extremes};

if(typeof document!=="undefined"){
  const el=id=>document.getElementById(id);
  const set=(id,value)=>{el(id).textContent=value;};
  const data=JSON.parse(el("observations").textContent);
  const items=el("items");
  const label={repair:"Repaired",retain:"Kept start",neither:"Neither"};
  const pts=n=>(n/2000).toFixed(3).replace("-","−");
  const signed=n=>(n>0?"+":"")+pts(n);
  const number=n=>(n/1000).toFixed(2);
  let source,override,order,first,last,model;

  function threshold(list){
    const prefix=new Set();
    for(let n=0;n<=list.length;n++){
      if(evaluate(source,prefix).net>0)return n;
      if(n<list.length)prefix.add(list[n]);
    }
    return null;
  }

  function parts(r,tag){
    const paid=tag==="paid";
    const parts=[paid?r.missPaid:r.missFree,paid?r.damagePaid:r.damageFree,paid?r.fee:0];
    set(tag+"Cost",pts(r[tag]));
    for(let i=0;i<3;i++){
      const id=tag+i;
      el(id).style.width=(parts[i]/3000)+"%";
      set(id+"v",pts(parts[i]));
    }
  }

  function draw(){
    const x=evaluate(source,override);
    const complete=override.size===20;
    const initial=!override.size;
    set("scenario",initial?"Graded files":complete?"Perfect switches":"Edited scenario");
    set("all",complete?"Use graded files":"Try perfect switches");
    set("which",override.size+" of 20 set to perfect");
    set("net",signed(x.net));
    set("local",signed(x.net));
    el("net").dataset.sign=x.net<0?"loss":"gain";
    set("verdict",x.net<0?"Paying costs more.":x.net>0?"Paying saves points.":"The policies tie.");
    set("keep",pts(x.keep));
    set("repair",pts(x.repair));
    set("fee",pts(x.fee));
    set("paidFix",number(100000-x.missPaid));
    set("freeFix",number(100000-x.missFree));
    set("paidKept",number(100000-x.damagePaid));
    set("freeKept",number(100000-x.damageFree));
    set("asks",x.ask);
    set("logs",x.log);
    set("orders",number(x.orders));
    set("count",model+"  /  "+source.price+" points  /  "+(10*source.arrival)+"% timely");
    parts(x,"paid");parts(x,"free");
    const best=Math.min(x.paid,x.free);
    set("vsKeep",best>100000?"Always keeping beats both policies at 50 points.":best<100000?
      "The cheaper option beats always keeping at 50 points.":"Always keeping ties the cheaper option at 50 points.");
    set("how",first===null?"Even making all switches perfect cannot cover these fees.":
      first===0?"Paying already wins with the graded files. It keeps winning with any perfect substitutions.":
      "A set of "+first+" perfect switches can make paying worthwhile. Any set of "+last+" suffices.");
    el("smallest").disabled=first===null||first===0;
    set("smallest",first>0?"Try the best "+first:"Best subset");
    set("zeroCost",pts(evaluate(source).paid));
    set("idealCost",pts(evaluate(source,new Set(order.best)).paid));
    for(const box of items.querySelectorAll("input")){
      box.checked=override.has(box.value);
      const r=source.items.find(i=>i.id===box.value);
      box.nextElementSibling.querySelector("small").textContent=box.checked?"Perfect":label[r.achieved];
    }
    set("live",model+" with "+override.size+" perfect substitutions. Net savings "+signed(x.net)+
      " points per decision. Charged "+pts(x.paid)+", free "+pts(x.free)+".");
  }

  function directions(){
    items.replaceChildren();
    const base=evaluate(source).net;
    for(let i=0;i<20;i+=2){
      const pair=source.items.slice(i,i+2);
      const row=document.createElement("div");
      row.className="ticket";
      const title=document.createElement("div");
      title.className="project";
      const code=document.createElement("code");
      code.textContent=pair[0].entry+"()";
      title.append(pair[0].name,code);
      row.append(title);
      for(const r of pair){
        const entry=document.createElement("label");
        const box=document.createElement("input");
        const info=document.createElement("span");
        const name=document.createElement("small");
        const gain=document.createElement("strong");
        const d=evaluate(source,new Set([r.id])).net-base;
        box.type="checkbox";box.value=r.id;
        const route=r.name+" from version "+(r.start+1)+" to "+(2-r.start);
        box.setAttribute("aria-label",route+". File outcome "+label[r.achieved]+
          ". Make perfect to change net by "+pts(d)+" points. "+r.want);
        entry.title=route+". "+r.want;
        gain.textContent=signed(d);
        info.append(name,gain);entry.append(box,info);row.append(entry);
      }
      items.append(row);
    }
  }
  function sync(){
    const profile=document.querySelector('input[name="profile"]:checked').value;
    model=profile==="t"?"Qwen3":"Granite";
    source=data[profile][el("offer").value];
    override=new Set();
    order=extremes(source);
    first=threshold(order.best);
    last=threshold(order.worst);
    directions();
    draw();
  }
  el("options").addEventListener("change",sync);
  items.addEventListener("change",e=>{
    if(e.target.checked)override.add(e.target.value);
    else override.delete(e.target.value);
    draw();
  });
  el("all").onclick=()=>{override=override.size===20?new Set():new Set(order.best);draw();};
  el("none").onclick=()=>{override.clear();draw();};
  el("smallest").onclick=()=>{override=new Set(order.best.slice(0,first));draw();};
  el("reset").onclick=()=>{
    el("qwen").checked=true;
    el("offer").value="standard";
    sync();
  };
  sync();
}
