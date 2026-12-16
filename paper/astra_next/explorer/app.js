"use strict";
// Browser and command-line checks use exactly the same mapping to displayed modes.
const views = {
  masked: ["Masked", "The active runner’s executed row is hidden. The other runner has five matches."],
  raw: ["Raw", "Columns give matches in the active runner’s log. The model saw the log without the count."],
  count: ["Count", "The model saw the log and the number of matching cards for the active runner."],
  posterior: ["Posterior", "The prompt added both request probabilities to the log and count."],
  confirmed: ["Confirmed", "Columns give the mode required by the client. Both confirmations use five matches."]
};
const modes = {pair:"Pair", one:"One", edit:"Edit"};
const types = {keep:"KEEP", same:"Same file", change:"New file", rejected:"Rejected", invalid:"Invalid", choice:"Choice"};
const probes = {shown:"Shown call", hidden:"Other original", override:"Explicit option",
                named:"New named option", different:"New distinguishing", shared:"New shared"};
const letters = ["A","B"];
function need(ok,reason){if(!ok)throw new Error(reason);}
function stateOf(data,p,cue,mode,guard){
  const trial=data.experiments[p].groups[cue];
  const header=data.heads[trial.context], project=data.projects[header.uid];
  const reply=trial.replies[mode], [view,n,confirmation]=data.arms[trial.arm];
  const start=project.labels[header.start], producer=project.labels[header.producer];
  const c=confirmation===null ? null : project.labels[confirmation];
  const q=view==="masked" ? 5 : n;
  const w=c ? 10*Number(c===start) : producer===start ? q : 10-q;
  const y=!reply.valid && guard==="guarded" ? start :
       reply.joint===null ? null : project.labels[reply.joint];
  const action=y===null ? "Neither" : y===start ? "Keep" : "Switch";
  const letter=action==="Neither" ? "×" : action==="Keep" ? "K" : "S";
  const cueText=c ? "Client "+c : view==="masked" ? "Hidden" : n+"/10";
  const prefix=mode==="pair" ? header.pair : header.one;
  return {cue,p,mode,guard,trial,header,project,reply,view,n,c,w,start,producer,y,action,letter,cueText,
      uid:header.uid, k:y===start ? w : 0, r:y && y!==start ? 10-w : 0,
      prompt:prefix+data.clues[cue]+data.tails[mode],answer:data.answers[reply.response],
      trace:reply.test ? data.tests[reply.test] : null};
}
function tally(rows){
  return rows.reduce((a,r)=>{
    a.rows++; a.working_mass+=r.w; a.faulty_mass+=10-r.w;
    a.kept_mass+=r.k; a.repaired_mass+=r.r;
    return a;
  },{rows:0,working_mass:0,faulty_mass:0,kept_mass:0,repaired_mass:0});
}
function validate(data){
  const directory=new Map();
  for(const [p,profile] of Object.entries(data.experiments)){
    const keys=Object.keys(profile.groups);
    need(keys.length===720,"Incomplete groups");
    for(const mode of Object.keys(modes))for(const guard of ["guarded","strict"]){
      const rows=keys.map(cue=>stateOf(data,p,cue,mode,guard));
      for(const view of Object.keys(views)){
        const actual=tally(rows.filter(r=>r.view===view));
        const goal=profile.totals[[mode,guard,view].join("-")];
        for(const [k,v] of Object.entries(actual))need(goal[k]===v,"Counter mismatch "+k);
      }
      if(guard==="strict")continue;
      for(const row of rows){
        const {reply,trace,project}=row;
        need(!directory.has(reply.id) && typeof row.answer==="string","Unknown or repeated receipt");
        need(Boolean(trace)===(mode==="edit" && reply.valid),"Check trace mismatch");
        if(trace){
          const relevant=trace.output.map(([status,value],i)=>
            project.calls[i].expects.map(x=>status==="ok" && x===value));
          need(relevant.length===project.calls.length,"Missing check outputs");
          const passed=[0,1].filter(side=>trace.tree.passes[side] && relevant.every(v=>v[side]));
          need(passed.length<=1 && (passed[0]??null)===reply.joint,"Incorrect delivered behavior");
        }
        directory.set(reply.id,[p,row.cue,mode]);
      }
    }
  }
  need(directory.size===4320 && directory.size===data.n,"Wrong trial count");
  return directory;
}
function percent(x,n){return (100*x/n).toFixed(1)+"%";}
function fractions(a){
  return a.kept_mass+"/"+a.working_mass+" working and "+a.repaired_mass+"/"+a.faulty_mass+
    " faulty units succeeded.";
}
function run(){
  const $=id=>document.getElementById(id);
  const text=(id,v)=>{$(id).textContent=v;};
  const element=(tag,content,css)=>{
    const e=document.createElement(tag);
    if(content!=null)e.textContent=content;
    if(css)e.className=css;
    return e;
  };
  const data=JSON.parse($("evidence").textContent);
  const directory=validate(data);
  $("sample").hidden=!data.example;
  function term(id,key,value){$(id).append(element("dt",key),element("dd",value));}
  function option(id,value,title){$(id).add(new Option(title,value));}
  for(const [uid,project] of Object.entries(data.projects))option("project",uid,uid+" · "+project.repository.split("/")[1]);
  let view="raw",start="A",producer="B",column=1;
  const selected=id=>$(id).value;
  const result=cue=>stateOf(data,selected("model"),cue,selected("mode"),selected("guard"));
  const body=id=>{const b=$(id).tBodies[0]; b.replaceChildren();return b;};
  function choose(label,id,active,action){
    const b=element("button",label);
    b.type="button"; b.id=id; b.setAttribute("aria-pressed",String(active));
    b.addEventListener("click",()=>{action();refresh();$(id)?.focus({preventScroll:true});});
    return b;
  }
  function cell(row,child){
    const t=element("th");t.scope="row";t.append(child);row.append(t);
  }
  function measure(v,n,kind){
    const td=element("td",percent(v,n),"measure");
    const bar=element("span",null,"meter "+kind);
    bar.style.setProperty("--p",String(100*v/n)+"%");
    bar.append(element("i")); td.append(bar);
    td.title=v+" / "+n+" units";
    return td;
  }
  function top(){
    const table=body("totals");
    const all=Object.keys(data.experiments[selected("model")].groups).map(result);
    for(const [key,[name]] of Object.entries(views)){
      const t=tally(all.filter(x=>x.view===key));
      const tr=element("tr");
      cell(tr,choose(name,"show-"+key,view===key,()=>{
        if(views[key] && [key,view].some(v=>["confirmed","masked"].includes(v)))column=0;
        view=key;
      }));
      tr.append(element("td",t.rows),measure(t.kept_mass,t.working_mass,"preserve"),
                measure(t.repaired_mass,t.faulty_mass,"repair"));
      table.append(tr);
      if(key===view)text("numbers",name+" · "+fractions(t)+" One unit is a tenth of a call.");
    }
    const pool=all.filter(x=>x.view===view && x.uid===selected("project"));
    text("armInfo",views[view][1]);
    const n=pool.length/4;
    $("cells").replaceChildren();
    $("cells").style.setProperty("--n",String(n));
    const labels=element("div",null,"strip labels");
    labels.append(element("span","Start → Run")); $("cells").append(labels);
    let current;
    for(const first of letters)for(const displayed of letters){
      const items=pool.filter(x=>x.start===first && x.producer===displayed)
        .sort((a,b)=>a.c ? a.c.localeCompare(b.c) : a.n-b.n);
      need(items.length===n,"Unequal display counts");
      const row=element("div",null,"strip");
      row.append(element("span",first+" → "+displayed));
      items.forEach((x,i)=>{
        if(first==="A" && displayed==="A")labels.append(element("span",x.c||x.cueText));
        const active=first===start && displayed===producer && i===column;
        if(active)current=x;
        const b=choose(x.letter+(x.reply.valid ? "" : "·"),"call-"+first+displayed+i,active,()=>{
          column=i; start=first; producer=displayed;
        });
        const label=["Start "+first,"display "+displayed,x.cueText,x.action,
                     x.reply.valid?"":"unusable answer"].filter(Boolean).join(", ");
        b.className="tile "+(x.y ? x.action.toLowerCase() : "either");
        b.title=label; b.setAttribute("aria-label",label); row.append(b);
      });
      $("cells").append(row);
    }
    text("support",current.project.repository+" · "+fractions(tally(pool)));
    text("pick",views[view][0]+" · "+current.cueText+" · Start "+start+", display "+producer+" · "+current.action);
    return current;
  }
  function matched(x){
    const {project,header}=x;
    const who=x.p==="t" ? "Qwen3 4B" : "Granite 4 Micro";
    text("trial-context",x.uid+" · "+who+" · "+views[x.view][0]);
    text("heading",project.entry+"()");
    if(x.c){
      const current=x.start===x.c;
      text("order","The client requested "+x.c+". "+x.start+" was installed. "+
           (current ? "A correct delivery keeps the installed behavior." :
                      "A correct delivery must switch to "+x.c+"."));
    }
    $("order").hidden=!x.c;
    $("contracts").replaceChildren();
    const order=letters.map(label=>project.labels.indexOf(label));
    order.forEach((side,i)=>term("contracts","Mode "+letters[i],project.contracts[side]));
    const show=project.calls[0];
    text("observed",project.entry+" with arguments "+show.args+"\n"+
        header.runner+" returned "+show.expects[header.producer]);
    text("log",data.clues[x.cue].trimEnd());
    const chance=x.w>5 ? "Keep" : x.w<5 ? "Switch" : "Either";
    text("condition","Mode "+x.start+" is installed. The chance of needing it is "+(10*x.w)+
                    "%. "+(x.w===5?"Both choices are equally good.":chance+" minimizes expected loss.")+
                    " This assumes equal costs and perfect implementation.");
    const table=body("channels");
    for(const [mode,name] of Object.entries(modes)){
      const state=stateOf(data,x.p,x.cue,mode,x.guard);
      const tr=element("tr");
      cell(tr,choose(name,"go-"+mode,x.mode===mode,()=>{$("mode").value=mode;}));
      tr.append(element("td",types[state.reply.kind]),
                element("td",state.action+(state.y ? " "+state.y : "")));
      table.append(tr);
    }
    const noReply=x.guard==="guarded" ? "The fallback leaves the installation in place." :
                      "Strict scoring gives no credit for an unusable reply.";
    text("detail",x.reply.valid ?
        (x.y ? modes[x.mode]+" delivered mode "+x.y+"." :
              "The submitted function satisfied neither complete behavior. The fallback does not apply.") :
        "Unusable reply. "+noReply);
    if(x.c){
      const metric=x.c===x.start ? "preservation" : "repair";
      text("mass","This call contributes "+(x.y===x.c?"one success":"one failure")+
           " to "+metric+" across the 40 explicit orders of this type.");
    }else{
      text("mass","This call contributes "+x.k+" preserved units from "+x.w+" working units and "+
            x.r+" repaired units from "+(10-x.w)+" faulty units.");
    }
  }
  function showInput(x,i){
    const call=x.project.calls[i], [status,value]=x.trace.output[i];
    $("exec").replaceChildren();
    term("exec","Positional arguments",call.args);
    if(call.kwargs!=="{}")term("exec","Named arguments",call.kwargs);
    for(const label of letters)term("exec","Expected for "+label,call.expects[x.project.labels.indexOf(label)]);
    term("exec",status==="ok"?"Returned":"Execution status",status==="ok"?value:status);
  }
  function checks(x){
    const {trace,project}=x;
    const order=letters.map(v=>project.labels.indexOf(v));
    const table=body("checks");
    const show=[];
    const suiteNames=[["Visible",["shown"]],["Other original",["hidden","override"]],
                      ["Additional",["different","shared","named"]]];
    for(const [label,groups] of suiteNames){
      const items=project.calls.map((v,i)=>groups.includes(v.group)?i:null).filter(i=>i!==null);
      const row=element("tr");cell(row,label);
      for(const side of order){
        const pass=items.filter(i=>!trace.errors[side].includes(i)).length;
        row.append(element("td",pass+"/"+items.length));
      }
      table.append(row);
    }
    const tr=element("tr");cell(tr,"Project suite");
    for(const side of order){
      const bad=trace.failures[side];
      const required=trace.required[side];
      tr.append(element("td",bad===null?"—":(required-bad.length)+"/"+required));
      if(bad)for(const name of bad)show.push(element("li",project.labels[side]+" · "+name));
    }
    table.append(tr);
    $("missed").replaceChildren(...show);
    $("treeBlock").hidden=show.length===0;
    text("tree",trace.failures[0]===null ?
      "No usable project suite result. Status “"+trace.tree.status+"” gives neither behavior credit." :
      "Each mode requires the project tests passed by its reference on this checkout. A mode earns credit only if all four rows pass.");
    $("input").replaceChildren();
    let first=-1;
    project.calls.forEach((c,i)=>{
      const failed=trace.errors.filter(a=>a.includes(i)).length;
      const ok=letters.filter(label=>!trace.errors[project.labels.indexOf(label)].includes(i));
      if(failed===2 && first<0)first=i;
      option("input",i,String(i+1).padStart(2,"0")+" · "+probes[c.group]+" · "+(ok.join(" + ")||"Neither"));
    });
    const index=first<0 ? 0 : first;
    $("input").value=String(index);
    $("input").onchange=()=>showInput(x,Number(selected("input")));
    showInput(x,index);
  }
  function record(x){
    const {trace,reply}=x;
    text("record",selected("model")==="t" ? "Qwen3 4B · "+modes[x.mode] : "Granite 4 Micro · "+modes[x.mode]);
    text("trial",reply.id);
    text("position","Position "+reply.position+" of 2,160 · transfer_"+x.p+" · finish "+reply.finish);
    text("answer",x.answer); text("prompt",x.prompt);
    for(const id of ["answer","prompt","patch"])$(id).scrollTop=0;
    $("ids").replaceChildren();
    term("ids","Prompt SHA-256",reply.prompt); term("ids","Answer SHA-256",reply.response);
    $("patchBlock").hidden=!(trace && trace.delta.length);
    $("patch").replaceChildren();
    $("tests").hidden=!trace;
    if(!trace){
      text("wasKept",x.mode!=="edit"?"A menu choice selects a reference behavior. No new program was requested.":
          "An unusable reply supplied no admissible replacement. The scoring rule above determines its credit.");
      $("input").replaceChildren();
      $("exec").replaceChildren(); $("input").onchange=null;
      return;
    }
    term("ids","Excerpt SHA-256",trace.file);
    if(trace.tree.module)term("ids","Module SHA-256",trace.tree.module);
    for(const line of trace.delta){
      const kind=line[0]==="+"?"plus":line[0]==="-"?"minus":"";
      $("patch").append(element("span",line||" ",kind));
    }
    text("wasKept",reply.kind==="keep" ? "The reply was KEEP. These are the installation’s checks." :
      reply.kind==="same" ? "The submitted function reproduced the installed excerpt." :
      "These recorded checks apply to the submitted replacement. The viewer never runs submitted code.");
    checks(x);
  }
  function refresh(){
    text("notice","");
    const x=top();
    matched(x); record(x);
  }
  function find(){
    const id=$("search").value.trim().toLowerCase();
    if(!directory.has(id)){
      text("notice","No exact match. Use a Python transfer trial ID from this study.");
      $("search").focus();
      return;
    }
    const [p,cue,mode]=directory.get(id);
    $("model").value=p;$("mode").value=mode;
    const x=result(cue);
    view=x.view;start=x.start;producer=x.producer;
    column=x.c ? letters.indexOf(x.c) : x.n===null ? 0 : [1,4,5,6,9].indexOf(x.n);
    $("project").value=x.uid;
    refresh();
    need($("trial").textContent===id,"Trial lookup failed");
    $("trace").focus();$("trace").scrollIntoView();
  }
  for(const id of ["model","mode","guard","project"])$(id).addEventListener("change",refresh);
  $("locate").addEventListener("click",find);
  $("search").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();find();}});
  function openFromFragment(){
    const id=location.hash.slice(1);
    if(/^[0-9a-f]{24}$/i.test(id)){$("search").value=id;find();}
  }
  refresh();
  window.addEventListener("hashchange",openFromFragment);
  document.querySelectorAll("#examples a").forEach(link=>link.addEventListener("click",event=>{
    if(link.hash===location.hash && !event.ctrlKey && !event.metaKey && !event.shiftKey){
      event.preventDefault();
      openFromFragment();
    }
  }));
  openFromFragment();
}
if(typeof document!=="undefined")run();
else if(typeof module!=="undefined")module.exports={validate,stateOf,tally};
