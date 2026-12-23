// Headless logic check for the locally authored viewer. Only render our own template.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const template = readFileSync(new URL('inspect.html',import.meta.url),'utf8')
const file = readFileSync(new URL(process.argv.includes('--preview') ?
    '../../../.research-state/caller-lab/preview.html' : '../output/inspect.html',import.meta.url),'utf8')
const source = file.match(/<script id="data" type="application\/json">([^<]*)<\/script>/)[1]
assert.equal(file,template.replace('{{DATA}}',()=>source))
assert.equal(/(?:\s(?:src|href)=|fetch\(|XMLHttpRequest|WebSocket|localStorage|\.innerHTML)/i.test(template),false)
const raw = JSON.parse(source)
class Element {
  constructor(){
    this.children=[];this.style={};this.dataset={};this.parentElement={};this.value=''
  }
  replaceChildren(...args){this.children=args}
  append(...nodes){this.children.push(...nodes)}
  add(o){this.append(o)}
  addEventListener(kind,f){assert.equal(kind,'change');this.update=f}
}
const el={}
for(const [,k] of template.matchAll(/ id="([\w-]+)"/g)){
  assert.ok(!(k in el),'duplicate '+k)
  el[k]=new Element()
}
el.data.textContent=source
el.map.value='0'
el.task.value='high'
const document={
  getElementById(k){assert.ok(el[k],'unknown node '+k);return el[k]},
  createElement(){return new Element()},
  querySelectorAll(k){assert.equal(k,'.loss');return [el['loss-title']]}
}
const script=template.match(/<script>([^]*?)<\/script>/)[1]
runInNewContext(script,{document,Option:class{}},{timeout:1000})
assert.equal(el.package.children.length,60)
let count=0,measured=0
for(const [id,site] of Object.entries(raw.sites)){
  el.package.value=id
  for(const [flip,map] of Object.entries(site.maps)){
    el.map.value=flip
    for(const [arm,trial] of Object.entries(map.arms)){
      el.task.value=arm;el.task.update()
      assert.equal(el.message.textContent,trial.prompt)
      assert.equal(el.deck.children.map(c=>c.textContent).join(''),trial.cards)
      assert.equal(el.answers.children.length,raw.models.length)
      if(arm==='low'||arm==='high'){
        const observed=map.labels.A===site.shown?'A':'B'
        const a=(arm==='high')===(observed==='A')
        assert.equal(el.probA.textContent,a?'90%':'10%')
        assert.equal(el['mode'+trial.target].dataset.preferred,'yes')
        if(!el['loss-title'].hidden)measured++
      }
      for(const [i,r] of el.answers.children.entries()){
        const k=trial.letters[i]
        assert.equal(r.children[1].textContent,k)
        assert.equal(r.children[2].textContent,map.labels[k]??'—')
        assert.equal(r.children.length,Object.keys(trial.loss).length?5:4)
        if(r.children.length===5&&map.labels[k]){
          assert.equal(r.children[4].textContent,Object.values(trial.loss)[0][k].toFixed(1)+'%')
        }
      }
      count++
    }
  }
}
assert.equal(count,600)
assert.equal(measured,28)
console.log(count,'prompt states,',raw.models.length,'profiles,',measured,'cases with caller costs.')
