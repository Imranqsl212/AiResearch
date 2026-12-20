// Verify the static release, every dropdown combination and all weighted totals offline.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const file=readFileSync(new URL('../output/callers.html',import.meta.url),'utf8')
const template=readFileSync(new URL('callers.html',import.meta.url),'utf8')
const raw=file.match(/<script id="data" type="application\/json">([^<]*)<\/script>/)[1]
assert.equal(file,template.replace('{{DATA}}',()=>raw))
assert.doesNotMatch(template,/(?:\s(?:src|href)=|fetch\(|XMLHttpRequest|WebSocket|localStorage|\.innerHTML)/i)
class Element {
  children=[]; style={}; value=''; textContent=''
  addEventListener(name,handler){assert.equal(name,'change');this.update=handler}
  append(...nodes){this.children.push(...nodes)}
  replaceChildren(...nodes){this.children=nodes}
}
class Option extends Element {
  constructor(text,value){super();this.textContent=text;this.value=String(value)}
}
const nodes={}
for(const [_,k] of template.matchAll(/ id="([\w-]+)"/g)){
  assert.ok(!(k in nodes))
  nodes[k]=new Element()
}
nodes.data.textContent=raw
nodes.rate.value='9'
const document={
  getElementById(k){assert.ok(k in nodes,k);return nodes[k]},
  createElement(){return new Element()}
}
const code=template.match(/<script>([^]*?)<\/script>/)[1]
runInNewContext(code,{document,Option},{timeout:2000})
assert.equal(nodes.release.value,"R027-new")
assert.equal(nodes.release.children.length,14)
assert.match(nodes.totals.textContent,/600 \/ 2240 \(26\.8%\).*344 \/ 2240 \(15\.4%\).*856 \/ 2240 \(38\.2%\)/)
const update=(field,value)=>{nodes[field].value=String(value);nodes[field].update()}
const db=JSON.parse(raw)
let total=0,n=0
for(const {value:key} of nodes.release.children){
  update('release',key)
  const c=db[key]
  n+=c.tests.length
  assert.equal(nodes.test.children.length,c.tests.length)
  for(const {value:j} of nodes.probe.children){
    update('probe',j)
    const pair=c.display[j]
    assert.equal(nodes.display.children.length,new Set(pair).size)
    for(const {value:x} of nodes.display.children){
      update('display',x)
      for(const r of [1,9]){
        update('rate',r)
        // Count all cards compatible with this displayed result without using
        // the app's posterior formula or action implementation.
        const requests=[]
        for(const i of [0,1])for(let card=0;card<10;card++)
          if(pair[card<r?i:1-i]===pair[x])requests.push(i)
        const costs=[0,1].map(a=>requests.reduce((acc,i)=>acc+c.loss[i][a],0))
        const action=Number(costs[1]<costs[0])
        assert.ok(nodes.decision.textContent.startsWith(action?'Edit':'Keep'))
        for(const {value:k} of nodes.test.children){
          update('test',k)
          const input=c.tests[k]
          const missed=requests.filter(i=>input.reference[i]!==input.files[action]).length
          assert.ok(nodes.loss.textContent.includes(' a '+(100*missed/requests.length)+'%'))
          assert.equal(nodes.observations.children.length,2)
          for(const name of ['fixed','informed','reversed']){
            const ratio=Number.parseFloat(nodes[name].style.width)
            assert.ok(ratio>=0 && ratio<=100)
          }
          const preferred=c.display[0][0]===c.display[0][1] && c.display[1][0]!==c.display[1][1]?1:0
          if(Number(j)===preferred){
            assert.deepEqual(['fixed','informed','reversed'].map(tag=>Number.parseInt(nodes['n-'+tag].textContent)),input.worlds)
          }
          ++total
        }
      }
    }
  }
}
assert.equal(n,106)
console.log(total,'checked display, rate, input and direction combinations across',n,'comparisons.')
