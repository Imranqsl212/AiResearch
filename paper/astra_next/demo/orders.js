"use strict";

function comparison(records, omitted, cost) {
  if (!Number.isInteger(cost)||cost<25||cost>700) throw new RangeError("expected hundredths");
  const rows=records.filter(r=>r.owner!==omitted);
  const n=rows.length;
  if (!n) throw new Error("empty project list");
  const same=rows.filter(r=>r.edit[0].hash===r.edit[1].hash).length;
  const damage=rows.filter(r=>r.one[0].deploy!==r.start).length;
  const miss=rows.filter(r=>r.one[1].deploy!==r.other).length;
  const decline=rows.filter(r=>!r.offer).length;
  const losses={ideal:same*Math.min(100,cost),one:damage*cost+miss*100,client:decline*100};
  const ratio=(a,b)=>{
    if(!b)return "∞";
    let x=a,y=b;
    while (y) [x,y]=[y,x%y];
    return b/x===1?String(a/x):[a/x,b/x].join("/");
  };
  const range=same>damage+miss?[ratio(miss,same-damage),ratio(same-miss,damage)]:null;
  return {rows,n,same,damage,miss,decline,losses,range};
}

if (typeof module!=="undefined") module.exports=comparison;

if (typeof document!=="undefined") {
  const el=id=>document.getElementById(id);
  const data=JSON.parse(el("records").textContent);
  const radio=()=>document.querySelector('input[name="profile"]:checked').value;
  const number=x=>String(Number((x/100).toFixed(2)));
  const pick=el("case");
  let state;
  const owners=[...new Set(data.t.map(x=>x.owner))].sort();
  for (const owner of owners) {
    const names=[...new Set(data.t.filter(r=>r.owner===owner).map(x=>x.name))];
    el("omit").add(new Option(names.join(" + "),owner));
  }

  function link(place,item,text,description) {
    const a=document.createElement("a");
    a.textContent=text;
    a.href="../explorer/index.html#"+item.id;
    a.setAttribute("aria-label",description+" · "+text);
    a.title="Inspect "+item.id;
    el(place).replaceChildren(a);
  }
  function inspect() {
    const row=state.rows[pick.selectedIndex];
    el("function").textContent=row.entry+"()";
    el("pairnote").textContent="Pair "+(pick.selectedIndex+1)+" of "+state.n+". The installed mode is "+
      row.start+". The log shows the output of "+row.producer+".";
    el("start").textContent=row.start;
    el("other").textContent=row.other;
    el("rule1").textContent=row.rules[row.start];
    el("rule2").textContent=row.rules[row.other];
    el("retain").textContent="Keep "+row.start;
    el("replace").textContent="Change to "+row.other;
    for(let i=0;i<2;i++) {
      const e=row.edit[i],o=row.one[i],goal=i?"change":"keep";
      link("e"+i,e,e.hash.slice(0,8),"Open Edit "+goal+" order");
      link("a"+i,o,o.value,"Open One "+goal+" order");
      el("s"+i).textContent=e.valid?(e.value??"Neither"):"Rejected";
      el("t"+i).textContent=o.deploy;
    }
    const equal=row.edit[0].hash===row.edit[1].hash;
    const repeated=row.one[0].value===row.one[1].value;
    el("match").textContent=(equal?"Edit repeated its text. ":"Edit returned different text. ")+
      (repeated?"One repeated its choice.":"One changed its choice.");
    el("work").textContent=row.offer?"The tool can implement a switch in this context.":
      "The tool found no unique change and retained "+row.start+" in both cases.";
  }
  function refresh(changeSet) {
    const cost=Number(el("cost").value);
    const model=radio();
    const skip=el("omit").value;
    state=comparison(data[model],skip,cost);
    const {n,same,damage,miss,decline,losses,range}=state;
    el("price").textContent=(cost/100).toFixed(2)+"×";
    el("cost").setAttribute("aria-valuetext",number(cost)+" times the cost of a missed repair");
    el("same").textContent=same;
    el("pairCount").textContent="of "+n+" pairs";
    el("limit").textContent="Even a perfect implementer with only the reply and fixed context can satisfy at most "+
      (2*n-same)+" of "+(2*n)+" orders. Passing the separate One choice to the tool satisfied "+
      (2*n-damage-miss)+".";
    el("view").textContent=range?"One + tool beats the Edit bound when "+range[0]+"\u00a0<\u00a0cost\u00a0<\u00a0"+range[1]:"No winning price for One.";
    const diff=losses.ideal-losses.one;
    el("result").textContent=diff===0?"At this price, One + tool ties the Edit bound.":
      "One + tool costs "+number(Math.abs(diff))+(Math.abs(diff)===100?" unit":" units")+
      (diff>0?" less":" more")+" than the best Edit decoder.";
    el("result").dataset.better=String(diff>0);
    const peak=Math.max(100,...Object.values(losses));
    for(const [k,v] of Object.entries(losses)) {
      el(k+"Loss").textContent=number(v);
      el(k+"Bar").style.width=100*v/peak+"%";
    }
    el("idealWork").textContent=same+" indistinguishable pairs × "+number(Math.min(100,cost));
    const errors=(a,b)=>a+" damaged × "+number(cost)+" + "+b+" missed repairs";
    el("oneWork").textContent=errors(damage,miss);
    el("clientWork").textContent=errors(0,decline);
    if (changeSet) {
      const key=pick.value;
      pick.replaceChildren(...state.rows.map(r=>new Option(r.name+"  ·  "+r.start+" installed, "+r.producer+" ran",r.key)));
      const retained=state.rows.find(r=>r.key===key);
      const example=state.rows.find(r=>r.edit[0].hash===r.edit[1].hash&&r.one[0].deploy===r.start&&r.one[1].deploy===r.other);
      pick.value=(retained||example||state.rows[0]).key;
      inspect();
    }
  }
  for(const item of document.querySelectorAll("input[type=radio],#omit")) item.addEventListener("change",()=>refresh(true));
  el("cost").addEventListener("input",()=>refresh(false));
  pick.addEventListener("change",inspect);
  for (const [id,step] of [["prev",-1],["next",1]]) {
    el(id).addEventListener("click",()=>{
      pick.selectedIndex=(pick.selectedIndex+step+state.n)%state.n;
      inspect();
    });
  }
  el("reset").addEventListener("click",()=>{
    HTMLFormElement.prototype.reset.call(el("controls"));
    pick.replaceChildren();
    refresh(true);
  });
  el("controls").addEventListener("submit",event=>event.preventDefault());
  refresh(true);
}
