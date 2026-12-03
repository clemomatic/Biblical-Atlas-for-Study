const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname+'/navigation.js','utf8');
function element(tag='div') {
  const attrs=new Map(), children=[];
  const e={tag,children,className:'', classList:{add(){},remove(){}},
    setAttribute(k,v){attrs.set(k,v)},getAttribute(k){return attrs.get(k)??null},
    removeAttribute(k){attrs.delete(k)},toggleAttribute(k,v){if(v)attrs.set(k,'');else attrs.delete(k)},
    append(...nodes){for(const node of nodes){node.parent=e;children.push(node)}},
    prepend(node){node.parent=e;children.unshift(node)},
    remove(){if(e.parent){const i=e.parent.children.indexOf(e);if(i>=0)e.parent.children.splice(i,1)}},
    querySelector(s){
      if(s===':scope > .jwsd-ux-nav')return children.find(n=>n.className==='jwsd-ux-nav')||null;
      if(s==='.atlas-obsidian-surface')return children.find(n=>n.className==='atlas-obsidian-surface')||null;
      if(s==='style[data-jwsd-atlas-style]')return children.find(n=>n.tag==='style'&&n.getAttribute('data-jwsd-atlas-style')!==null)||null;
      return null;
    },
    addEventListener(k,fn){e[k]=fn},
    ownerDocument:{createElement:element}
  };
  return e;
}
function plugin(){
  class Base {}
  const module={exports:Base};
  vm.runInNewContext(source,{module,require:()=>({Notice:class{},setIcon(){}}),console});
  return new module.exports();
}
test('Atlas gets scoped style, one navigation, reversible focus and cleanup',()=>{
  const p=plugin(), root=element(), host=element(), shadow=element();
  host.className='atlas-obsidian-surface';host.shadowRoot=shadow;root.append(host);
  p._uxMount(root,'atlas-biblique');p._uxMount(root,'atlas-biblique');
  assert.equal(root.children.length,2);
  assert.equal(shadow.children.length,1);
  assert.equal(host.getAttribute('data-jwsd-atlas-ux'),'');
  const nav=root.children[0], focus=nav.children.find(n=>n.className==='jwsd-ux-focus');
  assert.equal(focus.getAttribute('aria-pressed'),'false');
  focus.click();assert.equal(host.getAttribute('data-jwsd-atlas-focus'),'');
  assert.equal(focus.getAttribute('aria-pressed'),'true');
  focus.click();assert.equal(host.getAttribute('data-jwsd-atlas-focus'),null);
  p._uxClear(root);
  assert.equal(root.children.length,1);
  assert.equal(shadow.children.length,0);
  assert.equal(host.getAttribute('data-jwsd-atlas-ux'),null);
});
test('Study retains only original two destinations',()=>{
  const p=plugin(), root=element();
  p._uxMount(root,'bible-lab-sidebar');
  assert.equal(root.children[0].children.length,2);
});
test('Focus state stays separate per pane',()=>{
  const p=plugin();
  const a=element(), b=element();
  p._uxMount(a,'atlas-biblique');p._uxMount(b,'atlas-biblique');
  a.children[0].children[2].click();
  assert.equal(a.children[0].children[2].getAttribute('aria-pressed'),'true');
  assert.equal(b.children[0].children[2].getAttribute('aria-pressed'),'false');
});
