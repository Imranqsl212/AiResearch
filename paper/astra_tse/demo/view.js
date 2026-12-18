"use strict";

(() => {
  const el = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const put = (id, text) => {el(id).textContent = text;};
  const dataset = JSON.parse(el("evidence").textContent);
  const cases = dataset.cases;
  const site = () => cases[el("project").value];
  const direction = () => site().levels[Number(el("direction").value)];
  const num = (id) => Number(el(id).value);
  const options = (id, items, initial) => {
    const control = el(id);
    control.replaceChildren(...items.map(([value, label]) => new Option(label, String(value))));
    control.value = String(initial);
    if (control.selectedIndex < 0) throw new Error("Unknown selection");
  };
  const dec = n => n.toLocaleString("en-US", {maximumFractionDigits:2});
  const pts = n => dec(n) + (n === 1 ? " point" : " points");
  const pct = q => dec(100*q) + "%";
  const display = ([type,value]) => type === "ok" ? JSON.stringify(value) : "Raises " + value;
  const label = (s,i) => (i === 0 ? "Older" : "Newer") + " · " + s.values[i];
  const verb = {KEEP:"Keep", SWITCH:"Switch", ASK:"Ask"};
  const speaker = () => Number(document.querySelector("input[name=source]:checked").value);
  const file = (s,i) => s.parameter + "=" + s.values[i];
  let pick = null;

  function row(parent, cells) {
    const tr = document.createElement("tr");
    cells.forEach((item,i) => {
      const cell = document.createElement(i ? "td" : "th");
      if (!i) cell.scope = "row";
      if (Array.isArray(item)) {
        cell.textContent = item[0];
        const note = document.createElement("small");
        note.textContent = item[1];
        cell.appendChild(note);
      } else cell.textContent = item;
      tr.appendChild(cell);
    });
    el(parent).appendChild(tr);
  }
  function recorded() {
    const s = site(), entry = s.archive, subset = el("sample").value === "site";
    const scope = subset ? s.label + " " + s.versions[entry.base] +
      " was installed. The displayed value was " + s.values[entry.shown] +
      ". Each row contains two assignments of the labels." :
      "Each row contains 120 replies, two label assignments at each of 60 sites. Each site has one installation.";
    put("scope", scope + " The installation and display in these prompts were set by the study.");
    el("replies").replaceChildren();
    for (const record of (subset ? entry.results : dataset.archive)) {
      const cells = record[el("regime").value].map(n => [n + "/" + record.count, pct(n/record.count)]);
      row("replies", [[record.family, record.reply], ...cells]);
    }
  }
  function resultChoices() {
    const pair = direction().obs[num("probe")];
    const choices = [0,1].map(i => [i, display(pair[i])]);
    if (JSON.stringify(pair[0]) === JSON.stringify(pair[1])) choices.pop();
    options("result", choices, 0);
    el("result").disabled = choices.length === 1;
  }
  function refreshDirection() {
    const s = site(), d = direction(), installed = d.base;
    put("file", s.label + " " + s.versions[installed] + "  /  " + s.function);
    put("original","−  " + file(s,installed) + "   (installed)");
    put("replacement","+  " + file(s,1-installed) + "   (alternative)");
    put("sourceRelease",s.label + " " + s.versions[d.source]);
    options("probe", s.inputs.map((name,i) => [i,name]), d.probe);
    resultChoices();
    put("scenario", "Keep " + s.values[installed] + " or switch to " + s.values[1-installed] +
        ". A question reveals the client's setting. You must still select one file for both inputs.");
    put("calLabel", s.projection + " · mismatches out of two");
    el("cal").replaceChildren();
    d.loss.forEach(([k,c],i) => row("cal",[label(s,i),k,c]));
    put("heldout", "On four other inputs in this direction, the rule that ignored the result " +
       "had mismatch rate " + pct(d.fixed/d.denom) + ". With the recorded result it had " +
       pct(d.signal/d.denom) + ". Both rates use the original equal prior, equal costs, no questions and " +
       "both runner laws. The study used “" + s.inputs[d.probe] + "” for the display. These rates stay fixed.");
  }
  function refreshProject() {
    const s = site();
    options("direction",s.levels.map(d => [d.source,s.versions[d.source]+" → "+s.versions[d.base]]),0);
    refreshDirection();
    recorded();
  }
  function cards() {
    for (const i of [0,1]) {
      const count = num("q"+i);
      const node = el("deck"+i);
      node.parentElement.classList.toggle("active", i === speaker());
      node.replaceChildren();
      for (let k=0;k<10;k++) {
        const card = document.createElement("span");
        if (k<count) card.className = "filled";
        node.appendChild(card);
      }
    }
  }
  function showVerdict(info) {
    const area = el("verdict").parentElement;
    all("[data-pick]").forEach(btn => {
      btn.disabled = !info.possible;
      btn.setAttribute("aria-pressed", String(pick === btn.dataset.pick && info.possible));
    });
    area.classList.toggle("issue", !info.possible || Boolean(pick && !info.actions.includes(pick)));
    if (!info.possible) {
      put("verdict","Impossible observation");
      put("reason","The prior and the active deck give this result zero probability. Change one of them or select the other result.");
    } else if (!pick) {
      put("verdict","Make your choice");
      put("reason","Which action has the lowest expected cost? Compare the estimates below.");
    } else {
      const labels = info.actions.map(a=>verb[a]).join(" or ");
      const minimum = info.scores[info.actions[0]];
      const regret = (info.scores[pick] - minimum) / info.scale;
      put("verdict",regret ? labels + " costs less" :
        info.actions.length>1 ? "Tied for lowest cost" : "Lowest expected cost");
      put("reason", verb[pick] + " costs " + pts(info.scores[pick]/info.scale) + " per input. " +
         (regret ? "You could save " + pts(regret) + " on average." :
          info.actions.length>1 ? "Equivalent choices include " + labels + "." :
          "Another deck or input may change this choice."));
    }
  }
  function update() {
    const d = direction(), s = site(), producer = num("result"), probe = num("probe");
    const priorOld = num("priorOld"), fee = num("fee");
    const count = num("q"+speaker());
    const info = assess(d, {probe,producer,priorOld,fee,cards:count,
                            keepCost:num("keepCost"),switchCost:num("switchCost")});
    put("feeValue",pts(fee));
    put("priorOldValue",priorOld+"%");
    for (const id of ["keepCost","switchCost"]) put(id+"Value",pts(num(id)));
    cards();
    put("shown",display(d.obs[probe][producer]));
    put("match",info.distinct ? "Only " + s.values[producer] + " gives this result on the reference." :
        "Both settings give this result on the reference.");
    showVerdict(info);
    const max = info.possible ? Math.max(...Object.values(info.scores),1) : 1;
    for (const [id,key] of [["keepRisk","KEEP"],["switchRisk","SWITCH"],["askRisk","ASK"]]) {
      const meter = el(id);
      meter.classList.toggle("best", info.possible && info.actions.includes(key));
      meter.querySelector("output").textContent = info.possible ? dec(info.scores[key]/info.scale) : "—";
      meter.querySelector("i").style.width = (info.possible ? 100*info.scores[key]/max : 0)+"%";
    }
    if (!info.possible) {
      put("threshold","The fee comparison requires an observation with positive probability.");
      put("posterior","There is no conditional distribution for this observation under the selected assumptions.");
      put("question","No expected cost can be computed here.");
      return;
    }
    const oldResult = pct(info.mass[0]/info.total), recentResult = pct(info.mass[1]/info.total);
    put("posterior",(info.distinct ?
        "The selected runner picks the client's setting with probability " + pct(count/10) + ". " :
        "The same result occurs with either setting, so the prior stays unchanged. ") +
        "Given the observed result, the probabilities are " + oldResult + " for " + s.values[0] +
        " and " + recentResult + " for " + s.values[1] + ".");
    const threshold = info.threshold/info.scale;
    put("threshold",threshold === 0 ? "Even a free answer cannot reduce the expected mismatch cost here." :
        "Asking is cheaper when the fee is below " + pts(threshold) + " per input. At that fee the best direct choice ties with asking.");
    put("question","With a perfect answer, the remaining expected mismatch cost is " +
       pts(info.after/info.scale) + ". The question adds " + pts(fee) +
       ". The table uses the two earlier inputs as an equally weighted calibration set.");
  }
  function reset() {
    pick = null;
    el("project").value = "msgpack";
    el("q0").value = "9";
    el("q1").value = "1";
    all("input[name=source]")[0].checked = true;
    all("input[type=range]").forEach(i => {i.value = i.defaultValue;});
    el("settings").open = false;
    el("regime").value = "high";
    el("sample").value = "all";
    refreshProject();
    update();
  }
  options("project",Object.entries(cases).map(([id,entry])=>[id,entry.label]),"msgpack");
  for (const id of ["q0","q1"]) {
    options(id,Array.from({length:11},(_,i)=>[i,i+" of 10"]),5);
  }
  el("decision").addEventListener("input",event => {
    const id = event.target.id;
    if (id === "project") refreshProject();
    if (id === "direction") refreshDirection();
    if (id === "probe") resultChoices();
    update();
  });
  el("reset").addEventListener("click",reset);
  all("[data-pick]").forEach(button=>button.addEventListener("click",() => {
    pick = button.dataset.pick;
    update();
  }));
  el("recorded").addEventListener("input",recorded);
  reset();
})();
