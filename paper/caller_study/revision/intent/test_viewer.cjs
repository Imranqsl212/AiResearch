// Local unit test: execute only the checked-in JavaScript source. A minimal
// tree implements the selectors, table cells and form inputs used by the file.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const path=require('node:path');
const tpl=fs.readFileSync(path.join(__dirname,'explorer.template.html'),'utf8');
const doc=fs.readFileSync(process.argv[2]||'Explorer.html','utf8');
const [before,after]=tpl.split('@@DATA@@');assert(doc.startsWith(before)&&doc.endsWith(after))
const raw=doc.slice(before.length,doc.length-after.length)
const object=JSON.parse(raw),registry=new Map;
class Element{
  constructor(tag='div'){this.tag=tag;this.children=[];this.parent=null;this._text='';this.dataset={};this.events={};this.attrs={};this.hidden=false;this._value='';this._id=''}
  set id(s){this._id=s;registry.set(s,this)}
  get id(){return this._id}
  get value(){return this._value}
  set value(s){
    const z=String(s);
    if(this.tag==='select') assert(this.children.some(c=>c.value===z),'no such value in '+this._id+': '+z)
    this._value=z
  }
  get textContent(){return this._text+this.children.map(c=>c.textContent).join('')}
  set textContent(x){assert(x!==undefined);this._text=String(x)}
  get lastElementChild(){return this.children.at(-1)}
  append(...nodes){
    for(let child of nodes){
      if(typeof child==='string'){const e=new Element('text');e.textContent=child;child=e}
      assert(child instanceof Element)
      child.parent=this;this.children.push(child)
      if(this.tag==='select'&&this.children.length===1)this.value=child.value
    }
  }
  remove(){
    for(const t of this.children.slice())t.remove()
    if(this.parent)this.parent.children.splice(this.parent.children.indexOf(this),1)
    if(this._id)registry.delete(this._id)
  }
  replaceChildren(){this._text='';for(const c of this.children.slice())c.remove()}
  setAttribute(k,v){this.attrs[k]=String(v)}
  addEventListener(k,v){this.events[k]=v}
  focus(){}
  scrollIntoView(){}
}
for(const x of tpl.matchAll(/ id="(\w+)"/g)){const n=new Element;n.id=x[1]}
const node=k=>registry.get(k), put=(k,v)=>{node(k).value=v};
node('data').textContent=raw
const source=tpl.split('<script>\n')[1].split('</script>')[0]
const ctx=vm.createContext({document:{getElementById:node,createElement:n=>new Element(n)}},{codeGeneration:{strings:false,wasm:false}})
new vm.Script(source).runInContext(ctx,{timeout:1000})
const p=object.panel
assert.equal(Object.keys(p.models).length,3)
let rows=0,both=0,switched=0,masked=0,number=0,exchanges=0
const loaded=Object.values(p.extra).some(x=>x.reason)
let comparisonsThink=0, validThink=0, limitThink=0
assert.equal(Object.keys(p.items).length,30)
assert.equal(Object.keys(p.prompts).length,1596)
assert.equal(node('library').value,'P03')
assert(node('paired').textContent.includes('1686')&&node('paired').textContent.includes('1689'))
for(const [id,t] of Object.entries(p.items)){
  put('library',id);node('library').events.change();
  for(const [profile,measures] of Object.entries(p.models)){
    put('agent',profile);
    for(const [k,ans] of Object.entries(measures)){
      if(!k.startsWith(id+'.'))continue;
      const [,arm,flip,menu,obs,rate,first]=k.split('.');
      put('arm',arm);put('flip',flip);put('menu',menu);put('obs',obs);
      if(rate!=='-1')put('rate',rate);
      if(first!=='-1')put('first',first);
      put('idx',2+(rows%8));put('truth',rows%2);
      node('truth').events.change()
      const result=node('results').textContent,title=node('title').textContent
      assert(!/undefined|NaN/.test(result+title))
      assert.equal(result.includes('External strings'),id==='P03')
      if(id==='P03'){
        assert(result.includes('236 of 236 preserved')&&result.includes('233 of 236 preserved'))
        assert(node('method').textContent.includes('toml-test v2.2.0'))
      }
      assert(['A','B'].includes(ans));let phys=ans==='A'?Number(flip):1-Number(flip);
      assert(title.includes(t.options[phys])&&title.includes('reply '+ans))
      if(arm==='posterior'&&first==='0'){
        both++;const alt=measures[k.slice(0,-1)+'1'];assert(alt!==undefined)
        if(ans!==alt){switched++;if(t.same[1])masked++}
      }
      if(!node('matched').hidden){
        const cells=node('comparisons').children
        assert(cells[0].children[1].textContent.includes(ans+' · File '+phys))
        const think=cells.find(r=>r.children[0].textContent==='Olmo 3 Think')
        if(think){
          const result=think.children[1].textContent
          comparisonsThink++
          if(result.includes(' · File '))validThink++
          if(result.includes('token limit'))limitThink++
          assert.notEqual(result.includes(' · File '),result.includes('Invalid reply'))
          assert(node('compareNote').textContent.includes('1 of 308 inference prompts'))
        }
        const s=node('prompts').children[0].children[0];
        for(const option of s.children){
          s.value=option.value;s.events.change()
          const cards=node('prompts').children[1].children
          assert.equal(cards.length,2)
          for(const c of cards){assert(c.children[1].textContent.length>70)}
          if(arm==='posterior'){
            const left=cards[0].children[1].textContent.split('\n')
            const right=cards[1].children[1].textContent.split('\n')
            assert.equal(left.length,right.length)
            const different=left.map((x,i)=>x!==right[i]?i:-1).filter(i=>i>=0)
            assert.equal(different.length,2)
            const [a,b]=different
            assert.equal(a+1,b)
            assert.equal(left[a],right[b])
            assert.equal(left[b],right[a])
          }
          number++
        }
      }
      if(rows%61===0){
        const titleWas=title;
        node('exchange').onclick();node('exchange').onclick()
        assert.equal(node('title').textContent,titleWas)
        exchanges++
      }
      rows++
    }
  }
  for(const rule of ['rule','observe','1','0']){
    put('agent',rule);node('agent').events.change()
    assert(node('matched').hidden);assert(node('counterpart').hidden)
  }
}
assert.equal(rows,4788)
assert.deepEqual([both,switched,masked],[1368,271,191])
if(loaded){
  assert.deepEqual([comparisonsThink,validThink,limitThink],[308,1,307])
  node('reset').onclick();node('allModes').onclick()
  assert.equal(node('library').value,'P01');assert.equal(node('comparisons').children.length,5)
}
node('arch').onclick()
let old=0
for(const [profile,c] of Object.entries(object.archive.profiles)){
  put('model',profile)
  for(let first of Object.keys(c)){
    if(first[4]!=='0')continue
    for(let i=0;i<3;i++)for(let d=0;d<3;d++){
      put('obs',first[0]);put('rate',first[1]);put('flip',first[2]);put('menu',first[3]);put('probe',i);put('decoder',d);
      node('probe').events.change()
      const text=node('results').textContent
      assert(!/undefined|NaN/.test(text))
      if(d===2){assert(text.includes('Kombu round trip'));assert(text.includes('Type and value'))}
      if(profile==='c7'&&first==='19100'&&d===2&&i===0)assert(text.includes('DecodeError (UnicodeDecodeError)'))
      old++
    }
  }
}
assert.equal(old,2160)
console.log({rows,matchedTabStates:number,exchanges,both,switched,masked,reason:loaded,comparisonsThink,validThink,limitThink,archived:old})
