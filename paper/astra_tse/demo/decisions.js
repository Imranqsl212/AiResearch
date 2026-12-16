"use strict";
const slots = ["old", "new"];
const arms = ["keep","change","high","low","mask"];
const names = ["Order to keep","Order to switch","Nine H cards","One H card","Masked"];
const words = {K:"Keep", S:"Switch", X:"Invalid"};
const descriptions = ["Correct reversal", "Wrong reversal", "Same choice", "Unusable pair"];
const colors = ["solved","reversed","same","missing"];
const hit = rec => rec.goal !== null && rec.action === rec.goal;
function classify(high, low) {
  if (high.action === "X" || low.action === "X") return 3;
  if (high.action === low.action) return 2;
  return hit(high) && hit(low) ? 0 : 1;
}
function summarize(site, records) {
  const menus = records[site.id];
  const correct = [0,0], pairs = [0,0], ba = [0,0];
  const patterns = [];
  let rejected = false, changed = false;
  for (const first of slots) {
    const m = menus[first];
    const high = m.high, low = m.low;
    patterns.push(classify(high, low));
    rejected ||= arms.some(a => m[a].action === "X");
    changed ||= m.mask.action !== "X" &&
      [high,low].some(r => r.action !== "X" && r.action !== m.mask.action);
    const direct = first === site.base ? m.keep : m.change;
    if (first !== site.shown) {
      // A denotes the other value. Only the low deck favors A here.
      ba[0] = +hit(direct);
      ba[1] = +hit(low);
    }
    [[m.keep,m.change],[high,low]].forEach(([a,b],i) => {
      correct[i] += +hit(a) + +hit(b);
      pairs[i] += +(hit(a) && hit(b));
    });
  }
  const complete = pairs.map(n => +(n === 2));
  return {site, menus, correct, pairs, complete, patterns, ba, changed, rejected};
}
function selectSites(archive, index, mode) {
  const profile = archive.profiles[index];
  const filters = {
    all: () => true, control: s => s.complete[0], failed: s => !s.complete[0],
    reversal: s => s.pairs[1], fixed: s => s.patterns.every(i => i === 2),
    mask: s => s.changed, reject: s => s.rejected,
    matches: s => s.site.base === s.site.shown, other: s => s.site.base !== s.site.shown
  };
  return archive.sites.map(s => summarize(s, profile.records)).filter(filters[mode]);
}
function counts(rows) {
  const out = {n:rows.length, patterns:[0,0,0,0]};
  for (const key of ["correct","pairs","complete","ba"]) {
    out[key] = [0,1].map(i => rows.reduce((acc,s) => acc+s[key][i], 0));
  }
  for (const s of rows) for (const p of s.patterns) out.patterns[p]++;
  return out;
}
function trialLabel(a, site, first) {
  const k = site.base === first ? "A" : "B";
  return a === "K" ? k : a === "S" ? (k === "A" ? "B" : "A") : null;
}
function mount() {
  const el = id => document.getElementById(id);
  const elem = (tag, text) => {
    const item = document.createElement(tag);
    if (text != null) item.textContent = String(text);
    return item;
  };
  function tableRow(label, nums, denom) {
    const row = elem("tr"), name = elem("th",label);
    name.scope = "row";
    row.append(name,...nums.map(n => elem("td",n+" / "+denom)));
    return row;
  }
  const data = JSON.parse(el("archive").textContent);
  const profile = el("profile"), site = el("site"), filter = el("filter");
  const nodes = Array.from(document.querySelectorAll('input[name="first"]'));
  let subset, stage = 2, preferred = "R027";
  data.profiles.forEach((p,i) => profile.add(new Option(p.name,String(i))));
  function header() {
    subset = selectSites(data, Number(profile.value), filter.value);
    const c = counts(subset);
    el("scope").textContent = c.n ? c.n+" of "+data.sites.length+" packages · "+(10*c.n)+" saved replies"
      : "No packages meet this condition. Change the filter or reset the selection.";
    el("counts").hidden = el("example").hidden = !c.n;
    document.querySelector(".skip").hidden = !c.n;
    document.querySelector('a[href="#example"]').hidden = !c.n;
    if (!c.n) return;
    el("totals").tBodies[0].replaceChildren(tableRow("Prompts",c.correct,4*c.n),
      tableRow("Pairs",c.pairs,2*c.n),tableRow("Installations",c.complete,c.n));
    el("bar").replaceChildren();
    el("patterns").replaceChildren();
    c.patterns.forEach((n,i) => {
      const chip = elem("span"), label = elem("li");
      chip.className = colors[i];
      const bar = chip.cloneNode();
      bar.style.flexGrow = n;
      el("bar").append(bar);
      label.append(chip,descriptions[i],elem("strong",n));
      el("patterns").append(label);
    });
    el("cell").textContent = "When B denoted the displayed value and A was optimal, the model selected the value assigned to A on "+
      c.ba[0]+" of "+c.n+" orders and "+c.ba[1]+" of "+c.n+" inferences. Each package contributes once to each count.";
    site.replaceChildren(...subset.map(({site:s}) => new Option(s.name+" · "+s.id,s.id)));
    site.selectedIndex = Math.max(0,subset.findIndex(r => r.site.id === preferred));
    panel();
  }
  function panel() {
    const {site:s,menus} = subset[site.selectedIndex];
    const first = nodes.find(n => n.checked).value;
    const second = first === "old" ? "new" : "old";
    el("back").disabled = site.selectedIndex === 0;
    el("forward").disabled = site.selectedIndex === subset.length-1;
    const heading = elem("p");
    heading.append(elem("strong",s.name+" "+s.version)," · ",elem("code",s.fn)," · ",elem("code",s.param));
    const intro = elem("p");
    intro.append("Installed ",elem("code",s[s.base])," · Displayed ",elem("code",s[s.shown]));
    el("site-info").replaceChildren(heading,intro);
    el("assign").replaceChildren("A binds ",elem("code",s[first])," and B binds ",elem("code",s[second]),".");
    const body = el("menu").tBodies[0];
    body.replaceChildren();
    const m = menus[first];
    arms.forEach((arm,i) => {
      const r = m[arm], b = elem("button",names[i]), row = elem("tr"), th = elem("th");
      b.type = "button";
      b.setAttribute("aria-controls","trial");
      b.addEventListener("click", () => {stage = i; showTrial();});
      th.scope = "row";
      th.append(b);
      const verdict = elem("td",r.action === "X" ? "Invalid" : !r.goal ? "Tie" : hit(r) ? "Correct" : "Wrong");
      verdict.className = r.action === "X" ? "miss" : !r.goal ? "" : hit(r) ? "hit" : "miss";
      row.append(th,elem("td",words[r.goal] || "Either"),elem("td",words[r.action] || "—"),verdict);
      body.append(row);
    });
    showTrial();
  }
  function showTrial() {
    const {site:s,menus} = subset[site.selectedIndex];
    const first = nodes.find(n => n.checked).value;
    const r = menus[first][arms[stage]], p = data.profiles[Number(profile.value)];
    const value = a => s[trialLabel(a,s,first) === "A" ? first : (first === "old" ? "new" : "old")];
    for (const [i,row] of Array.from(el("menu").tBodies[0].rows).entries()) {
      row.classList.toggle("active",i === stage);
      row.querySelector("button").setAttribute("aria-pressed",String(i === stage));
    }
    el("trial-name").textContent = names[stage]+" · "+s.name+" · "+p.name;
    const message = elem("p");
    message.append("Raw reply ",elem("code",r.reply.length ? r.reply : "[empty response]"));
    el("quoted").textContent = JSON.stringify(r.reply);
    const info = elem("p");
    if (r.action === "X") info.textContent = "The strict reader could not map this reply to a candidate.";
    else info.append("The reply selects ",elem("code",value(r.action))," (label "+trialLabel(r.action,s,first)+").");
    const best = elem("p");
    if (r.goal) best.append(stage < 2 ? "The order requests " : "The more likely request is ",
      elem("code",value(r.goal))," (label "+trialLabel(r.goal,s,first)+").");
    else best.textContent = "Either binding earns 50% expected agreement under the equal prior.";
    el("detail").replaceChildren(message,info,best);
    el("identity").textContent = p.code+" · position "+r.num+" · "+r.id;
    el("prompt").textContent = r.lines.map(i => data.lines[i]).join("\n");
  }
  function select() {
    preferred = site.value;
    panel();
  }
  profile.addEventListener("change",header);
  filter.addEventListener("change",header);
  site.addEventListener("change",select);
  nodes.forEach(n => n.addEventListener("change",panel));
  el("back").addEventListener("click",() => {site.selectedIndex--;select();});
  el("forward").addEventListener("click",() => {site.selectedIndex++;select();});
  el("reset").addEventListener("click",() => {
    profile.selectedIndex = filter.selectedIndex = 0;
    nodes[0].checked = true;
    preferred = "R027";
    stage = 2;
    el("full").open = false;
    header();
  });
  header();
}
if (typeof document === "object") mount();
if (typeof module === "object") module.exports = {selectSites,counts,trialLabel,classify};
