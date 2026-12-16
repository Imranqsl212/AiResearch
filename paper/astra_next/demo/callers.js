"use strict";
const sources = {
  totals:["Start at zero","Start at first"],
  C07:["Header row","All data rows"],
  C35:["CRLF","LF"],
  C50:["Two characters","Three characters"]
};
const models = {t:"Qwen3",g:"Granite"};
const action = (program,start) => program===null?"—":program===start?"Keep":"Switch";
function tally(vector,start) {
  const keep=vector.filter(m=>m===start).length;
  const change=vector.filter(m=>m===1-start).length;
  return {keep,change,tie:keep===change,pick:change>keep?1-start:start};
}
function question(archive,key,index,runner) {
  const [a,b] = archive.prompts[key][index];
  return [archive.parts[a]+"Today ",archive.names[runner],archive.parts[b]];
}
function readout(archive,key,index,runner) {
  const [task,s,p,view,i,o]=key.split("/");
  const start=Number(s),producer=Number(p);
  const [prefix,name,tail]=question(archive,key,index,runner);
  const rate=(runner?o:i)==="-"?null:Number(runner?o:i);
  const target=rate===null?null:producer^Number(rate===1);
  const history=tail.split("\n");
  function letters(kind) {
    const mark=name+" "+kind+":";
    const line=history.find(r=>r.startsWith(mark));
    return line?line.slice(mark.length).trim().split(/\s+/):[];
  }
  const answers={};
  for(const k of Object.keys(models)){
    const all=archive.responses[key][k].map(pair=>pair[runner]);
    const vector=all.map(r=>r[0]);
    const [program,id,reply,finish]=all[index];
    answers[k]={program,id,reply,finish,vector,...tally(vector,start)};
  }
  return {name,task,start,producer,view,rate,target,prefix,tail,answers,
    requested:letters("requested"),executed:letters("executed")};
}
if(typeof module!=="undefined") module.exports={action,tally,question,readout};
if(typeof document!=="undefined"){
  const $=id=>document.getElementById(id);
  const data=JSON.parse($("records").textContent);
  const el=(tag,cls,text)=>{
    const x=document.createElement(tag);
    if(cls)x.className=cls;
    if(text!==undefined)x.textContent=String(text);
    return x;
  };
  let index=0;
  const defaults=["totals","0","0","raw","91","0"];
  const hidden=()=>["short","neutral"].includes($("view").value);
  const route=()=>{
    const rate=hidden()?"--":$("rates").value;
    return [$("task").value,$("start").value,$("producer").value,$("view").value,...rate].join("/");
  };
  function syncOptions(){
    for(const id of ["start","producer"]){
      const old=$(id).value||"0";
      $(id).replaceChildren(...sources[$("task").value].map((name,i)=>new Option(name,i)));
      $(id).value=old;
    }
  }
  function loadRoute(){
    const a=location.hash.slice(1).split("/");
    const [task,s,p,v,r,i]=a.length===6&&Object.hasOwn(sources,a[0])&&
        /^[01]$/.test(a[1])&&/^[01]$/.test(a[2])&&
        ["raw","reordered","probability","short","neutral"].includes(a[3])&&
        /^[19][19]$/.test(a[4])&&/^[0-7]$/.test(a[5])?a:defaults;
    $("task").value=task;
    syncOptions();
    $("start").value=s;
    $("producer").value=p;
    $("view").value=v;
    $("rates").value=r;
    index=Number(i);
    paint(false);
  }
  function runnerBox(g) {
    const col=el("section","source");
    const heading=el("div","runner");
    heading.append(el("h2",null,"Today "+g.name+" ran"),
      el("span","rate",g.rate===null?"No evidence":g.rate+"/10 matches"));
    const row=el("div","cards");
    if(g.rate===null){
      row.append(el("span","blank",g.view==="neutral"?"Neutral paragraph in place of the logs":"No history is shown"));
    }else{
      row.append(el("span",null,"Requested"),...g.requested.map(x=>el("b",null,x)));
      row.append(el("span",null,"Executed"),...g.executed.map((x,i)=>{
        const hit=x===g.requested[i];
        const b=el("b",hit?"yes":null,x);
        b.setAttribute("aria-label",x+(hit?", match":", mismatch"));
        return b;
      }));
    }
    const choice=el("div","action");
    const good=g.target===null?"Either action":action(g.target,g.start);
    const goal=g.target===null?"Tied at 50%":sources[g.task][g.target];
    choice.append(el("div","answer",good+" · "+goal));
    let note="Without the record, either program is equally likely.";
    if(g.rate!==null)note=g.rate===9?"90% chance the user needs the program that ran.":"90% chance the user needs the other program.";
    choice.append(el("p",null,note));
    const table=el("div","predictions");
    for(const [k,title] of Object.entries(models)){
      const a=g.answers[k],r=el("div","vote"),boxes=el("div","boxes");
      a.vector.forEach((m,j)=>{
        const text=action(m,g.start);
        const label=text==="—"?"Invalid":text;
        const cell=el("span",(m===null?"":m===g.start?"k":"s")+(j===index?" picked":""),text[0]);
        cell.title="Presentation "+(j+1)+" · "+label;
        cell.setAttribute("aria-label",cell.title);
        boxes.append(cell);
      });
      r.append(el("b",null,title),boxes,el("span","result",a.tie?"Tie → Keep":
        action(a.pick,g.start)+" "+Math.max(a.keep,a.change)+"/8"));
      table.append(r);
    }
    col.append(heading,row,choice,table);
    return col;
  }
  function receipts(g){
    const col=el("section","receipt");
    col.append(el("h3",null,g.name));
    for(const [k,title] of Object.entries(models)){
      const a=g.answers[k],r=el("div","log");
      const x=el("div");
      x.append(el("code",null,a.reply));
      const valid=a.program!==null;
      const outcome=!valid?"Invalid":action(a.program,g.start);
      const evaluation=!valid?"":g.target===null?" · Tied":a.program===g.target?" · Lower risk":" · Higher risk";
      x.append(el("div","note",outcome+evaluation));
      r.append(el("b",null,title),x,el("small",null,a.id));
      col.append(r);
    }
    return col;
  }
  function showPrompt(){
    const n=Number(document.querySelector("input[name=runner]:checked").value);
    const [a,b,c]=question(data,route(),index,n);
    $("text").replaceChildren(document.createTextNode(a),el("mark",null,b),document.createTextNode(c));
  }
  function paint(changeHash=true){
    const task=$("task").value, labels=sources[task];
    const s=Number($("start").value),p=Number($("producer").value);
    $("rates").disabled=hidden();
    $("input").textContent=data.cases[task].x;
    $("before").textContent=data.cases[task].y[s];
    $("display").textContent=data.cases[task].y[p];
    const a=[0,1].map(r=>readout(data,route(),index,r));
    $("runners").replaceChildren(...a.map(runnerBox));
    $("receipts").replaceChildren(...a.map(receipts));
    $("choice").querySelectorAll("button").forEach((b,j)=>b.setAttribute("aria-pressed",String(j===index)));
    const [l,o,r]=data.order[index];
    $("caption").textContent="A = "+labels[l]+". B = "+labels[1-l]+". "+
      "Mode "+(l===o?"A":"B")+" appears first. "+data.names[r]+" is listed first.";
    showPrompt();
    if(changeHash){
      const state=[task,s,p,$("view").value,$("rates").value,index].join("/");
      if(location.hash!=="#"+state)history.replaceState(null,"","#"+state);
    }
  }
  for(let j=0;j<8;++j){
    const b=el("button",null,j+1);
    b.type="button";
    b.setAttribute("aria-label","Presentation "+(j+1));
    b.addEventListener("click",()=>{index=j;paint()});
    $("choice").append(b);
  }
  for(const s of document.querySelectorAll("select")){
    s.addEventListener("change",()=>{
      if(s.id==="task")syncOptions();
      paint();
    });
  }
  for(const r of document.querySelectorAll("input[name=runner]"))r.addEventListener("change",showPrompt);
  $("reset").addEventListener("click",()=>{
    history.replaceState(null,"","#"+defaults.join("/"));
    document.querySelector("input[name=runner]").checked=true;
    loadRoute();
  });
  window.addEventListener("hashchange",loadRoute);
  loadRoute();
}
