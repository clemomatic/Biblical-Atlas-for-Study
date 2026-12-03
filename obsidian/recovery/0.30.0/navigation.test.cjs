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
    after(node){if(e.parent){const i=e.parent.children.indexOf(e);node.parent=e.parent;e.parent.children.splice(i+1,0,node)}},
    remove(){if(e.parent){const i=e.parent.children.indexOf(e);if(i>=0)e.parent.children.splice(i,1)}},
    querySelectorAll(s){return e.matches?.[s]||(s==='.jwsd-ux-destination, .jwsd-ux-focus'?children.filter(n=>['jwsd-ux-destination','jwsd-ux-focus'].includes(n.className)):[])},
    querySelector(s){
      if(e.targets?.[s])return e.targets[s];
      if(s==='.jwsd-ux-shortcuts')return children.find(n=>n.className==='jwsd-ux-shortcuts')||null;
      if(s.startsWith('[data-jwsd-action=')){const key=s.split('"')[1];return children.find(n=>n.getAttribute('data-jwsd-action')===key)||null;}
      if(s===':scope > .jwsd-ux-nav')return children.find(n=>n.className.split(' ').includes('jwsd-ux-nav'))||null;
      if(s===':scope > .jwsd-ux-module-nav')return children.find(n=>n.className.split(' ').includes('jwsd-ux-module-nav'))||null;
      if(s==='.biblelab-side-header')return children.find(n=>n.className==='biblelab-side-header')||null;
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

test('Shortcuts use only native handlers and reflect actual selected tab',()=>{
  const p=plugin(), root=element(), host=element(), shadow=element();
  host.className='atlas-obsidian-surface';host.shadowRoot=shadow;root.append(host);
  const timeline=element('button'), map=element('button'), search=element('button'), moment=element('button');
  timeline.textContent='Frise';map.textContent='Carte';
  timeline.setAttribute('aria-pressed','true');map.setAttribute('aria-pressed','false');
  let clicked=[];
  for(const [button,name] of [[timeline,'timeline'],[map,'map'],[search,'search'],[moment,'moment']])button.click=()=>clicked.push(name);
  shadow.matches={'nav[aria-label="Vue principale"] button':[timeline,map]};
  shadow.targets={'button[aria-label="Ouvrir la recherche globale"]':search,'[data-testid="timeline-view"] button[aria-label="À ce moment-là"]':moment};
  p._uxMount(root,'atlas-biblique');
  const tools=root.children[0].children[3];
  assert.equal(tools.children.length,6);
  assert.equal(tools.children[0].getAttribute('aria-pressed'),'true');
  assert.equal(host.getAttribute('data-jwsd-shortcuts-ready'),'');
  tools.children[1].click();tools.children[3].click();tools.children[2].click();
  assert.deepEqual(clicked,['map','moment','search']);
  timeline.setAttribute('aria-pressed','false');map.setAttribute('aria-pressed','true');
  p._uxRefresh(root);assert.equal(tools.children[1].getAttribute('aria-pressed'),'true');
  delete shadow.targets['button[aria-label="Ouvrir la recherche globale"]'];
  p._uxRefresh(root);assert.equal(tools.children[2].disabled,true);
  assert.equal(host.getAttribute('data-jwsd-shortcuts-ready'),null);
});


test('Native study panel is not given a second launcher',()=>{
  const p=plugin(), root=element(), header=element(), tabs=element();
  header.className='biblelab-side-header';tabs.className='biblelab-tabs';
  root.append(header,tabs);
  p._uxMount(root,'bible-lab-sidebar');p._uxMount(root,'bible-lab-sidebar');
  assert.deepEqual(root.children,[header,tabs]);
  p._uxClear(root);assert.deepEqual(root.children,[header,tabs]);
});

test('Filter and layer shortcuts delegate to native controls and layers require map',()=>{
  const p=plugin(), root=element(), host=element(), shadow=element();
  host.className='atlas-obsidian-surface';host.shadowRoot=shadow;root.append(host);
  const timeline=element('button'),map=element('button'),filters=element('button'),layers=element('button');
  timeline.textContent='Frise';map.textContent='Carte';
  timeline.setAttribute('aria-pressed','true');map.setAttribute('aria-pressed','false');
  let clicked=[];
  filters.click=()=>clicked.push('filters');layers.click=()=>clicked.push('layers');
  shadow.matches={'nav[aria-label="Vue principale"] button':[timeline,map]};
  shadow.targets={'button[aria-label="Déployer la légende"]':filters,'[data-testid="map-view"] button[aria-controls="atlas-map-layer-menu"]':layers};
  p._uxMount(root,'atlas-biblique');
  const buttons=root.children[0].children[3].children;
  assert.equal(buttons[4].disabled,false);assert.equal(buttons[5].disabled,true);
  buttons[4].click();assert.deepEqual(clicked,['filters']);
  timeline.setAttribute('aria-pressed','false');map.setAttribute('aria-pressed','true');
  p._uxRefresh(root);assert.equal(buttons[5].disabled,false);
  buttons[5].click();assert.deepEqual(clicked,['filters','layers']);
});

test('Modal disables outer navigation and restores it when closed',()=>{
  const p=plugin(), root=element(), host=element(), shadow=element();
  host.className='atlas-obsidian-surface';host.shadowRoot=shadow;root.append(host);
  const timeline=element('button'),map=element('button'),search=element('button'),moment=element('button');
  timeline.textContent='Frise';map.textContent='Carte';
  timeline.setAttribute('aria-pressed','true');map.setAttribute('aria-pressed','false');
  shadow.matches={'nav[aria-label="Vue principale"] button':[timeline,map]};
  shadow.targets={'button[aria-label="Ouvrir la recherche globale"]':search,'[data-testid="timeline-view"] button[aria-label="À ce moment-là"]':moment};
  p._uxMount(root,'atlas-biblique');
  const nav=root.children[0], buttons=nav.children[3].children;
  assert.equal(host.getAttribute('data-jwsd-moment-ready'),'');
  assert.equal(buttons[0].disabled,false);
  shadow.targets['[role="dialog"][aria-modal="true"]']=element('aside');
  p._uxRefresh(root);
  assert.ok(buttons.every(button=>button.disabled));
  assert.equal(nav.children[2].disabled,true);
  delete shadow.targets['[role="dialog"][aria-modal="true"]'];
  p._uxRefresh(root);
  assert.equal(buttons[0].disabled,false);
  assert.equal(nav.children[2].disabled,false);
  assert.equal(nav.children[1].disabled,true);
  delete shadow.targets['[data-testid="timeline-view"] button[aria-label="À ce moment-là"]'];
  p._uxRefresh(root);
  assert.equal(host.getAttribute('data-jwsd-moment-ready'),null);
});
