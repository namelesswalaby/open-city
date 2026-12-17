const fs=require('fs'), vm=require('vm'),assert=require('assert/strict')
const code=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
const all={}, links=new Set()
class Widget{
  constructor(){this.style={}}
  replaceChildren(...kids){this.children=kids;this.value=0}
  get selectedOptions(){return [this.children[this.value]]}
  setAttribute(k,v){this[k]=v}
  append(child){links.add(child.href||child.src)}
}
const getElementById=k=>all[k]??=new Widget()
const document={getElementById,createElement:()=>new Widget()}
vm.runInNewContext(code,{document,Option:class{constructor(text,i){this.text=text;this.value=i}}})
let pairs=0
for(const time of ['day','rain'])for(const mode of ['lot','finish']){
  all[mode].onclick()
  all[time].onclick()
  for(const option of all.view.children){
    all.view.value=option.value
    all.view.onchange()
    assert.notEqual(all.left.src,all.right.src)
    for(const pane of ['left','right','gully'])links.add(all[pane].src)
    pairs++
  }
}
for(const link of links)assert(fs.existsSync(link),link)
all.split.oninput({target:{value:30}})
assert.equal(all.bar.style.left,'30%')
assert(links.size===44)
console.log(pairs,"comparisons,",links.size,"linked captures. Slide and source check passed.")
